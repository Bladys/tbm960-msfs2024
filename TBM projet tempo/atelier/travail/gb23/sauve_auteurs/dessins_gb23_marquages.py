# -*- coding: utf-8 -*-
"""Dessins des marquages du groupe de parc Guinault GB2/3 : dessine(dossier) écrit les images gb23_mar_*.png (Pillow, hors de Blender).

Rien n'est recopié d'une photo. Le « G » et le mot « Guinault » sont tracés par leurs sommets, relevés au pixel sur la planche du modèle de la personne (GB23_ALBD.png) ; les plaques suivent la mise en page de cette planche, recomposées avec
Bahnschrift (police de type DIN) étirée aux largeurs mesurées. Textes demandés par la fiche en plus : 60 A sur la plaque blanche, mises en garde du moteur, plaque du constructeur (numéro et année laissés vides).
Chaque forme est dessinée 4 fois plus grande puis réduite ; fond transparent quand l'encre est posée directement sur la peinture.
Les tailles (mm) et la définition (points par pouce) viennent de pieces_gb23_marquages.TAILLES, qui pose les mêmes images : une seule table pour les deux.
Repère des dessins : millimètres, x vers la droite, y vers le bas, origine en haut à gauche. Outils de tracé : ceux de l'atelier (gpu/dessins_gpu_marquages.py), avec l'étirement en plus."""
import os, math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ND
from pieces_gb23_marquages import TAILLES, LOGO_CADRE

rgb = lambda *c: np.array(c, np.float32)
BLEU, BLANC, NOIR, JAUNE = rgb(21, 47, 100), rgb(220, 225, 229), rgb(16, 20, 27), rgb(255, 206, 2)      # couleurs imposées par la fiche
GRIS, GRIS_CLAIR, ROUGE = rgb(159, 176, 192), rgb(196, 205, 214), rgb(196, 24, 20)      # filets des plaques noires ; légende secondaire ; danger


# ================================================================== outils de tracé
def bezier(p0, p1, p2, p3, n): t = np.linspace(0, 1, n + 1)[:, None]; return (1 - t) ** 3 * p0 + 3 * t * (1 - t) ** 2 * p1 + 3 * t * t * (1 - t) * p2 + t ** 3 * p3


def coins(S, n=14):
    """polygone fermé à coins arrondis : sommets (x, y[, a, b[, k]]) ; l'arrondi commence à la distance a avant le coin et finit à b après ; k : tension (0,55 = quart d'ellipse)."""
    S = np.array([list(q) + [0, 0, .5][len(q) - 2:] for q in S], float); m = len(S); P = S[:, :2]; D = np.roll(P, -1, 0) - P; L = np.maximum(np.hypot(*D.T), 1e-9); U = D / L[:, None]; a, b = S[:, 2].copy(), S[:, 3].copy()
    f = np.minimum(1, L / np.maximum(b + np.roll(a, -1), 1e-9)); b *= f; a *= np.roll(f, 1); O = []
    for i in range(m):
        ui, uo, k = U[i - 1], U[i], S[i, 4]; O.append(P[i][None] if a[i] + b[i] < 1e-6 else bezier(P[i] - a[i] * ui, P[i] - a[i] * (1 - k) * ui, P[i] + b[i] * (1 - k) * uo, P[i] + b[i] * uo, n))
    return np.concatenate(O)


def libre(N, n=40):
    """courbe ouverte : noeuds (x, y, direction en degrés (y vers le bas), poignée avant, poignée après)"""
    u = lambda a: np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); O = []
    for p, q in zip(N[:-1], N[1:]):
        p0, p3 = np.array(p[:2], float), np.array(q[:2], float); O.append(bezier(p0, p0 + p[4] * u(p[2]), p3 - q[3] * u(q[2]), p3, n)[(1 if O else 0):])
    return np.concatenate(O)


def rond(x, y, r, n=72, a0=0.0, a1=360.0): t = np.radians(np.linspace(a0, a1, n + 1)); return np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1)
def cadre(x, y, l, h, r=0.0): return coins([(x, y, r, r, .55), (x + l, y, r, r, .55), (x + l, y + h, r, r, .55), (x, y + h, r, r, .55)])      # rectangle à coins ronds, (x, y) en haut à gauche
def tourne(P, deg, c=(0, 0)): t = math.radians(deg); P = np.asarray(P, float) - c; return np.stack([P[:, 0] * math.cos(t) - P[:, 1] * math.sin(t), P[:, 0] * math.sin(t) + P[:, 1] * math.cos(t)], 1) + c


class Toile:
    """Dessin de l x h unités ; u : pouces par unité (1/25,4 = millimètres) ; o : coordonnées du coin haut gauche. Couleur prémultipliée et couverture, formes posées l'une sur l'autre."""
    def __init__(s, l, h, ppp, u=1 / 25.4, o=(0.0, 0.0), fond=None, E=4):
        s.k, s.o, s.E = ppp * u, np.array(o, float), E; s.W, s.H = round(l * s.k), round(h * s.k); s.l, s.h = l, h; s.c = np.zeros((s.H, s.W, 3), np.float32); s.a = np.zeros((s.H, s.W), np.float32)
        if fond is not None: s.a[:] = 1; s.c[:] = fond(*s.grille(0, 0, s.W, s.H)) if callable(fond) else fond

    def grille(s, x0, y0, l, h): return np.meshgrid((np.arange(x0, x0 + l) + .5) / s.k + s.o[0], (np.arange(y0, y0 + h) + .5) / s.k + s.o[1])

    def _masque(s, lo, hi):
        x0, y0 = max(0, int(math.floor(lo[0])) - 2), max(0, int(math.floor(lo[1])) - 2); x1, y1 = min(s.W, int(math.ceil(hi[0])) + 2), min(s.H, int(math.ceil(hi[1])) + 2)
        return (x0, y0, x1 - x0, y1 - y0) if x1 > x0 and y1 > y0 else None

    def _pose(s, m, x0, y0, l, h, couleur, force):
        M = np.asarray(m.reduce(s.E), np.float32) / 255 * force; z = (slice(y0, y0 + h), slice(x0, x0 + l)); C = couleur(*s.grille(x0, y0, l, h)).astype(np.float32) if callable(couleur) else couleur
        s.c[z] = C * M[..., None] + s.c[z] * (1 - M[..., None]); s.a[z] = M + s.a[z] * (1 - M)

    def forme(s, pleins, couleur, creux=(), force=1.0, maigre=0.0):
        """pleins, creux : polygones (n, 2), en unités ; couleur : trois valeurs ou fonction (X, Y) -> (..., 3) ; maigre : largeur retirée tout le long du contour"""
        pleins = [pleins] if isinstance(pleins, np.ndarray) else pleins; P = [(np.asarray(p, float) - s.o) * s.k for p in pleins]; Q = [(np.asarray(p, float) - s.o) * s.k for p in creux]; T = np.concatenate(P); b = s._masque(T.min(0), T.max(0))
        if b is None: return s
        x0, y0, l, h = b; m = Image.new("L", (l * s.E, h * s.E), 0); d = ImageDraw.Draw(m)
        for L, v in ((P, 255), (Q, 0)):
            for p in L: d.polygon([tuple(q) for q in (p - (x0, y0)) * s.E - .5], fill=v)
        if maigre:
            for p in P + Q: q = [tuple(w) for w in (p - (x0, y0)) * s.E - .5]; d.line(q + q[:2], fill=0, width=max(1, round(2 * maigre * s.k * s.E)), joint="curve")
        s._pose(m, x0, y0, l, h, couleur, force); return s

    def trait(s, P, ep, couleur, ferme=False, bouts="rond", force=1.0):
        """ligne brisée d'épaisseur ep, jointures rondes ; bouts : "rond" ou "droit" """
        P = np.asarray(P, float); P = np.vstack([P, P[:1]]) if ferme else P; L = []
        for a, b in zip(P[:-1], P[1:]):
            d = b - a; n = np.hypot(*d)
            if n < 1e-9: continue
            v = np.array([-d[1], d[0]]) / n * ep / 2; L.append(np.array([a + v, b + v, b - v, a - v]))
        J = P if ferme or bouts == "rond" else P[1:-1]; return s.forme(L + [rond(*p, ep / 2, 24) for p in J], couleur, force=force)

    def texte(s, x, y, t, haut, couleur, ancre="m", gras=700, large=100, espace=0.0, penche=0.0, force=1.0, garde=True, etire=1.0, fonte=None):
        """haut : hauteur des capitales ; y : milieu des capitales ; ancre g, m, d ; espace entre lettres et inclinaison en fractions (de haut, de la hauteur) ; etire : largeur des lettres multipliée ; fonte : fichier de police. Rend la largeur."""
        if etire != 1.0 or fonte: return s._texte_etire(x, y, t, haut, couleur, ancre, gras, large, espace, force, etire, fonte, garde)
        E = s.E; f = police(haut * s.k * E / R_CAP, gras, large); e = espace * haut * s.k * E; L = f.getlength(t) if not e else sum(f.getlength(c) for c in t) + e * (len(t) - 1); lt = L / E / s.k
        X = (x - s.o[0]) * s.k - (dict(g=0, m=.5, d=1)[ancre]) * L / E; yb = (y + haut / 2 - s.o[1]) * s.k; hc = haut * s.k; b = s._masque((X - .3 * hc, yb - 1.65 * hc), (X + L / E + .6 * hc, yb + .6 * hc))
        g, dr = X, X + L / E + penche * hc
        if garde and not (g > -.3 and dr < s.W + .3 and yb - hc > -.3 and yb < s.H + .3): raise SystemExit("texte coupé par le bord : %s (de %.1f à %.1f sur %.1f)" % (t, g / s.k, dr / s.k, s.l))
        x0, y0, l, h = b; m = Image.new("L", (l * E, h * E), 0); d = ImageDraw.Draw(m); px, py = (X - x0) * E, (yb - y0) * E
        if e:
            for c in t: d.text((px, py), c, font=f, fill=255, anchor="ls"); px += f.getlength(c) + e
        else: d.text((px, py), t, font=f, fill=255, anchor="ls")
        if penche: m = m.transform(m.size, Image.AFFINE, (1, penche, -penche * py, 0, 1, 0), Image.BICUBIC)
        s._pose(m, x0, y0, l, h, couleur, force); return lt

    def _texte_etire(s, x, y, t, haut, couleur, ancre, gras, large, espace, force, etire, fonte, garde):
        E = s.E; f, rc = _fonte(fonte, gras, large); T = haut * s.k * E / rc; f = f(T); L = sum(f.getlength(c) for c in t) + espace * haut * s.k * E * (len(t) - 1); lt = L * etire / E / s.k; X = (x - s.o[0]) * s.k - dict(g=0, m=.5, d=1)[ancre] * L * etire / E; yb = (y + haut / 2 - s.o[1]) * s.k; hc = haut * s.k
        if garde and not (X > -.3 and X + L * etire / E < s.W + .3 and yb - hc > -.3 and yb < s.H + .3): raise SystemExit("texte coupé par le bord : %s (de %.1f à %.1f sur %.1f)" % (t, X / s.k, (X + L * etire / E) / s.k, s.l))
        n = int(math.ceil(L + .8 * T)); m0 = Image.new("L", (n, int(math.ceil(2.2 * T))), 0); d = ImageDraw.Draw(m0); px = .3 * T
        for c in t: d.text((px, 1.5 * T), c, font=f, fill=255, anchor="ls"); px += f.getlength(c) + espace * haut * s.k * E
        l1 = max(1, round(n * etire)); m0 = m0.resize((l1, m0.height), Image.BICUBIC) if etire != 1 else m0; gx, gy = X * E - .3 * T * etire, yb * E - 1.5 * T; x0, y0 = max(0, int(math.floor(gx / E)) - 1), max(0, int(math.floor(gy / E)) - 1); x1, y1 = min(s.W, int(math.ceil((gx + m0.width) / E)) + 1), min(s.H, int(math.ceil((gy + m0.height) / E)) + 1)
        m = Image.new("L", ((x1 - x0) * E, (y1 - y0) * E), 0); m.paste(m0, (round(gx - x0 * E), round(gy - y0 * E))); s._pose(m, x0, y0, x1 - x0, y1 - y0, couleur, force); return lt

    def cale(s, x0, x1, y, t, haut, couleur, gras=700, large=100, fonte=None, espace=0.0, force=1.0):
        """texte amené exactement entre x0 et x1 par étirement"""
        f, rc = _fonte(fonte, gras, large); f = f(400); L = (sum(f.getlength(c) for c in t) / 400 / rc + espace * (len(t) - 1)) * haut; return s.texte(x0, y, t, haut, couleur, "g", gras, large, espace, 0.0, force, True, (x1 - x0) / L, fonte)

    def colle(s, t, x, y):
        """pose une autre toile (même définition), coin haut gauche en (x, y)"""
        x0, y0 = round((x - s.o[0]) * s.k), round((y - s.o[1]) * s.k); z = (slice(y0, y0 + t.H), slice(x0, x0 + t.W)); s.c[z] = t.c + s.c[z] * (1 - t.a[..., None]); s.a[z] = t.a + s.a[z] * (1 - t.a); return s

    def image(s, opaque=False):
        a = np.clip(s.a, 0, 1); C = s.c / np.maximum(a, 1e-4)[..., None]
        if opaque: return Image.fromarray(np.clip(s.c + .5, 0, 255).astype(np.uint8), "RGB")
        plein = a > .02
        if plein.any() and not plein.all(): ix = ND.distance_transform_edt(~plein, return_distances=False, return_indices=True); C = C[tuple(ix)]      # couleur étalée sous la transparence : pas de liseré sombre
        return Image.fromarray(np.dstack([np.clip(C + .5, 0, 255), np.clip(a * 255 + .5, 0, 255)]).astype(np.uint8), "RGBA")


POLICE = "C:/Windows/Fonts/bahnschrift.ttf"


@lru_cache(None)
def police(taille, gras=700, large=100): f = ImageFont.truetype(POLICE, taille); f.set_variation_by_axes([gras, large]); return f


R_CAP = -police(2000).getbbox("H", anchor="ls")[1] / 2000.0                       # hauteur des capitales pour un corps de 1


@lru_cache(None)
def _fonte(nom, gras, large):
    if nom is None: return (lambda T: police(T, gras, large)), R_CAP
    F = "C:/Windows/Fonts/" + nom; return lru_cache(None)(lambda T: ImageFont.truetype(F, T)), -ImageFont.truetype(F, 2000).getbbox("H", anchor="ls")[1] / 2000.0


def largeur(t, haut, gras=700, large=100, espace=0.0): f = police(400, gras, large); return (f.getlength(t) / 400 / R_CAP + espace * (len(t) - 1)) * haut


# ================================================================== logo Guinault : sommets en pixels de la planche GB23_ALBD.png (2048), relevés sur ses bords
K_G, K_L = .725, .71                                                              # tension des arrondis, réglée par superposition sur la planche (essai compare_logo.py)
def grand_g():
    c = coins([(1778.7, 187.3), (1778.7, 265.3), (1364.2, 265.3, 67, 95, K_G), (1364.2, 462.0, 98, 67, K_G), (1532.2, 462.0), (1532.2, 539.4), (1286.0, 539.4, 146, 179, K_G), (1286.0, 187.3, 173, 146, K_G)], 24)
    return [c, np.array([(1572.8, 316.8), (1785.8, 316.8), (1785.8, 539.4), (1707.2, 539.4), (1707.2, 396.0), (1572.8, 396.0)])]


def _u(x):
    """« u » : le même dessin deux fois dans le mot ; x : bord gauche"""
    return coins([(x, 650.2), (x + 21.6, 650.2), (x + 21.6, 705.6, 19, 17, K_L), (x + 80.8, 705.6), (x + 80.8, 650.2), (x + 102.4, 650.2), (x + 102.4, 727.4), (x, 727.4, 41, 41, K_L)], 18)


def mot():
    """« Guinault » : (pleins, creux)"""
    g = coins([(1273.0, 616.0), (1273.0, 640.7), (1146.0, 640.7, 21, 30, K_L), (1146.0, 703.3, 32, 20, K_L), (1197.0, 703.3), (1197.0, 727.6), (1122.0, 727.6, 45, 56, K_L), (1122.0, 616.0, 55, 46, K_L)], 18)
    sept = np.array([(1210.0, 657.3), (1275.2, 657.3), (1275.2, 727.6), (1251.0, 727.6), (1251.0, 682.3), (1210.0, 682.3)]); bloc = lambda x0, y0, x1, y1: np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    n = coins([(1452.8, 727.6), (1452.8, 649.8), (1556.2, 649.8, 43, 38, K_L), (1556.2, 727.6), (1534.7, 727.6), (1534.7, 671.7, 17, 16, K_L), (1474.4, 671.7), (1474.4, 727.6)], 18)
    a = coins([(1684.8, 649.8), (1684.8, 727.6), (1572.7, 727.6, 38, 39, K_L), (1572.7, 649.8, 39, 38, K_L)], 18); a_creux = coins([(1663.0, 671.7), (1663.0, 705.7), (1594.1, 705.7, 15, 15, K_L), (1594.1, 671.7, 15, 15, K_L)], 12)
    t = coins([(1874.0, 626.4), (1895.7, 626.4), (1895.7, 650.0), (1950.0, 650.0), (1950.0, 670.7), (1895.7, 670.7), (1895.7, 705.7, 18, 15, K_L), (1950.0, 705.7), (1950.0, 727.6), (1874.0, 727.6, 41, 40, K_L), (1874.0, 670.7), (1867.4, 670.7), (1867.4, 650.0), (1874.0, 650.0)], 18)
    return [g, sept, _u(1292.3), bloc(1413.0, 650.0, 1434.7, 727.6), bloc(1413.0, 618.3, 1434.7, 639.0), n, a, _u(1700.4), bloc(1822.0, 616.0, 1843.4, 727.6), t], [a_creux]


def pose_g(t, x, y, haut, c): e = haut / 352.1; t.forme([(p - (1286.0, 187.3)) * e + (x, y) for p in grand_g()], c); return 499.8 * e      # coin haut gauche du G ; rend sa largeur
def pose_mot(t, x, y, larg, c): e = larg / 828.0; F, C = mot(); f = lambda L: [(p - (1122.0, 616.0)) * e + (x, y) for p in L]; t.forme(f(F), c, f(C)); return 111.6 * e      # rend sa hauteur


def logo(l, h, ppp):
    """logo des flancs du capot : G, mot, ligne de métier ; encre bleue sur la peinture jaune, fond transparent"""
    e = l / (LOGO_CADRE[2] - LOGO_CADRE[0]); t = Toile(LOGO_CADRE[2] - LOGO_CADRE[0], h / e, ppp, e / 25.4, LOGO_CADRE[:2]); t.forme(grand_g(), BLEU); F, C = mot(); t.forme(F, BLEU, C)
    X = ((1162.0, 1336.0, "AIRCRAFT"), (1355.3, 1505.5, "GROUND"), (1525.0, 1690.0, "SUPPORT"), (1708.5, 1911.0, "EQUIPMENT"))
    for a, b, m in X: t.cale(a, b, 794.5, m, 31.2, BLEU, fonte="ARIALNB.TTF")
    return t.image()


# ================================================================== pictogrammes
def eclair(t, x, y, h, c, motif=0):
    """éclair de la planche : 0, celui du triangle ; 1, celui du carré jaune (hauteur 1, centré)"""
    P = (np.array([(.041, -.5), (.328, -.5), (.082, -.074), (.311, -.074), (-.238, .5), (-.082, .074), (-.311, .074)]), np.array([(-.012, -.5), (.368, -.5), (.02, -.103), (.343, -.103), (-.27, .5), (-.069, .049), (-.343, .049)]))[motif]; t.forme(P * h + (x, y), c)


def triangle(t, x0, y0, l, h, ep, c, fond=None):
    """triangle d'avertissement : pointe en (x0 + l / 2, y0), base y0 + h ; ep : largeur du trait"""
    P = np.array([(x0 + l / 2, y0), (x0 + l, y0 + h), (x0, y0 + h)]); s = math.hypot(l / 2, h); k = ep * s / (l / 2); m = ep * (s + l / 2) / h; Q = np.array([(x0 + l / 2, y0 + k), (x0 + l - m, y0 + h - ep), (x0 + m, y0 + h - ep)])
    if fond is not None: t.forme(P, fond)
    t.forme(P, c, [Q])


def exclame(t, x, y, h, c): t.forme(coins([(x - .10 * h, y - .5 * h, .05 * h, .05 * h), (x + .10 * h, y - .5 * h, .05 * h, .05 * h), (x + .055 * h, y + .20 * h, .03 * h, .03 * h), (x - .055 * h, y + .20 * h, .03 * h, .03 * h)]), c); t.forme(rond(x, y + .40 * h, .095 * h), c)
def chaleur(t, x, y, h, c):
    """surface chaude (ISO 7010 W017, redessinée) : trois ondes au-dessus d'un trait"""
    for k in (-1, 0, 1): u = np.linspace(0, 1, 25); t.trait(np.stack([x + k * h * .30 + .075 * h * np.sin(2 * math.pi * u), y - h * .42 + u * h * .60], 1), h * .085, c)
    t.trait([(x - h * .52, y + h * .40), (x + h * .52, y + h * .40)], h * .10, c, bouts="droit")


def pompe(t, x, y, h, c):
    """distributeur de carburant"""
    e = h * .10; t.forme(cadre(x - .40 * h, y - .5 * h, .52 * h, h, .05 * h), c, [cadre(x - .31 * h, y - .40 * h, .34 * h, .24 * h, .02 * h)]); t.trait([(x + .12 * h, y - .05 * h), (x + .28 * h, y - .05 * h), (x + .28 * h, y + .30 * h), (x + .42 * h, y + .30 * h), (x + .42 * h, y - .22 * h), (x + .26 * h, y - .38 * h)], e * .75, c); t.forme(cadre(x - .47 * h, y + .42 * h, .66 * h, .08 * h), c)


def crochet(t, x, y, h, c): e = h * .125; r = h * .235; t.forme(rond(x, y - h * .355, h * .145), c, [rond(x, y - h * .355, h * .06)]); t.trait(np.vstack([[(x, y - h * .20)], [(x + r * .55, y - h * .02)], rond(x, y + h * .20, r, 30, -38, 200)]), e, c)
def fleche(t, P, ep, c, tete=2.6):
    """ligne brisée finie par une pointe ; tete : longueur de la pointe en épaisseurs"""
    P = np.asarray(P, float); d = P[-1] - P[-2]; d /= np.hypot(*d); v = np.array([-d[1], d[0]]); b = P[-1] - d * ep * tete; t.trait(np.vstack([P[:-1], b[None]]), ep, c, bouts="droit"); t.forme(np.array([P[-1], b + v * ep * 1.45, b - v * ep * 1.45]), c)


def terre(t, x, y, h, c): t.trait([(x, y - .5 * h), (x, y)], h * .09, c, bouts="droit"); [t.trait([(x - w * h, y + k * h * .19), (x + w * h, y + k * h * .19)], h * .09, c, bouts="droit") for k, w in ((0, .38), (1, .25), (2, .12))]
def alu(X, Y): return np.stack([np.full_like(X, v) + 5 * np.sin(Y * 23.0) * np.sin(Y * 7.3 + X * .02) for v in (198, 202, 207)], -1)      # aluminium brossé clair


# ================================================================== plaques de la planche
def blanche(l, h, ppp):
    """plaque blanche et bleue des bacs et du nez : mise en page de la planche (tuile de 768 x 384 points -> 100 x 50 mm) ; la fiche y ajoute 60 A"""
    t = Toile(100.0, 50.0, ppp * l / 100.0, fond=GRIS); t.forme(cadre(1.6, 1.8, 96.8, 46.4, .8), BLANC); t.forme(cadre(3.4, 3.4, 93.2, 43.2), BLEU, [cadre(3.8, 3.8, 92.4, 42.4)]); t.forme(cadre(3.4, 3.4, 93.2, 12.0), BLEU)
    pose_g(t, 7.8, 6.25, 6.65, BLANC); pose_mot(t, 21.2, 7.0, 34.9, BLANC); t.cale(72.6, 91.6, 9.35, "FRANCE", 4.4, BLANC, large=84)
    t.cale(7.6, 49.2, 20.2, "GROUND POWER UNIT", 3.55, BLEU, large=84); t.cale(65.0, 90.2, 20.1, "GB2/3", 3.85, BLEU)
    for y in (25.0, 35.6): t.forme(cadre(3.8, y - .18, 92.4, .36), BLEU)
    t.forme(cadre(24.85, 25.0, .36, 21.3), BLEU)
    for y, a in ((30.35, "AC"), (41.05, "DC")): t.texte(14.3, y, a, 4.45, BLEU, etire=1.08)
    t.cale(29.4, 51.0, 30.35, "115 / 200 V", 3.0, BLEU); t.cale(57.6, 71.8, 30.35, "400 Hz", 3.0, BLEU); t.cale(78.4, 90.0, 30.35, "3 kVA", 3.0, BLEU); t.cale(29.4, 41.9, 41.1, "28 V", 3.85, BLEU); t.cale(57.6, 69.4, 41.1, "60 A", 3.85, BLEU); return t.image()


def noire(l, h, ppp):
    t = Toile(76.0, 38.0, ppp * l / 76.0, fond=NOIR); t.forme(cadre(2.15, 2.15, 71.7, 33.7), GRIS, [cadre(2.5, 2.5, 71.0, 33.0)]); pose_mot(t, 6.0, 6.25, 37.0, BLANC); t.cale(53.0, 70.3, 9.05, "GB2/3", 3.4, BLANC); t.forme(cadre(2.3, 14.1, 71.4, .28), GRIS)
    t.cale(6.0, 27.2, 19.5, "POWER UNIT", 2.75, GRIS_CLAIR, large=84, gras=600); t.cale(49.8, 70.0, 19.5, "28 V DC", 3.4, BLANC); t.cale(6.0, 28.4, 28.0, "3 kVA", 4.85, BLANC); t.trait([(33.6, 31.2), (36.8, 24.9)], .85, BLANC, bouts="droit"); t.cale(42.2, 69.7, 28.0, "400 Hz", 4.85, BLANC); return t.image()


def warning(l, h, ppp):
    t = Toile(144.0, 72.0, ppp * l / 144.0, fond=JAUNE); t.forme(cadre(4.3, 4.1, 135.4, 63.6), NOIR, [cadre(6.0, 5.8, 132.0, 60.2)]); triangle(t, 10.7, 12.2, 52.2, 44.2, 2.75, NOIR); eclair(t, 35.9, 40.6, 19.6, NOIR)
    t.cale(68.3, 131.3, 21.6, "WARNING", 10.5, NOIR, large=90); t.forme(cadre(68.6, 33.2, 62.5, 1.1), NOIR); t.cale(68.4, 131.3, 44.35, "ELECTRICAL", 6.95, NOIR); t.cale(68.4, 114.3, 55.0, "HAZARD", 6.95, NOIR); return t.image()


def tension(texte, x1, droite):
    """plaque noire longue : carré jaune à éclair, tension, filet, puis « droite » (G ou fréquence)"""
    def f(l, h, ppp):
        t = Toile(l, h, ppp, fond=NOIR); t.forme(cadre(2.4, 2.4, l - 4.8, h - 4.8), GRIS, [cadre(2.85, 2.85, l - 5.7, h - 5.7)]); t.forme(cadre(4.8, 4.8, 17.7, 19.65), JAUNE); eclair(t, 13.55, 14.65, 15.55, NOIR, 1); t.cale(26.2, x1, 14.45, texte, 13.0, BLANC, large=80); t.forme(cadre(x1 + 4.9, 7.2, .4, 14.9), GRIS); droite(t, x1 + 10.4); return t.image()
    return f


def batterie(l, h, ppp):
    """la sangle passe devant x = 46 à 70 : les mots sont resserrés de part et d'autre pour rester lisibles"""
    t = Toile(124.0, 62.0, ppp * l / 124.0, fond=BLEU); t.forme(cadre(4.85, 4.85, 114.3, 52.3), BLANC); t.forme(cadre(7.75, 7.75, 108.5, 16.6), BLEU); t.cale(10.6, 44.4, 16.15, "BATTERY", 6.2, BLANC, large=75); t.cale(98.6, 111.2, 16.15, "DC", 6.9, BLANC, large=84)
    t.forme(cadre(8.2, 28.3, 37.5, 24.7), BLEU); t.forme([cadre(15.7, 36.3, 23.1, 10.4), cadre(18.9, 33.9, 3.4, 2.6), cadre(32.3, 33.9, 3.4, 2.6)], BLANC); t.forme(cadre(18.1, 41.15, 5.2, 1.0), BLEU); t.forme([cadre(30.9, 41.15, 5.3, 1.0), cadre(33.05, 39.0, 1.0, 5.3)], BLEU)
    t.cale(75.2, 114.4, 35.6, "STARTER", 6.0, BLEU, large=84); t.cale(75.2, 114.4, 45.8, "BATTERY", 6.0, BLEU, large=84); return t.image()


# ================================================================== étiquettes ajoutées par la fiche, dans le même style
def acide(l, h, ppp):
    t = Toile(l, h, ppp, fond=NOIR); t.forme(cadre(.7, .7, l - 1.4, h - 1.4, .6), BLANC); t.forme(cadre(.7, .7, l - 1.4, 8.6), ROUGE); t.cale(16.0, l - 5.0, 5.0, "DANGER", 5.0, BLANC); triangle(t, 3.2, 1.7, 8.0, 6.8, .75, NOIR, JAUNE); exclame(t, 7.2, 5.75, 3.4, NOIR)
    t.cale(3.6, l - 3.6, 13.6, "SULFURIC ACID", 3.5, NOIR); t.cale(3.6, l - 3.6, 19.1, "CAUSES SEVERE BURNS", 2.35, NOIR, gras=600); t.cale(3.6, l - 3.6, 23.6, "WEAR GLOVES AND GOGGLES", 2.0, NOIR, gras=600); return t.image()


def reservoir(l, h, ppp):
    """décalcomanie du réservoir, dans le creux de sa face avant : encre claire et trait orange sur un film noir ; pas de marque"""
    t = Toile(l, h, ppp, fond=rgb(20, 21, 24)); t.cale(7.0, 83.0, 15.6, "DIESEL", 16.6, BLANC); t.forme(cadre(7.0, 28.6, 76.0, 1.7), rgb(233, 104, 22)); t.cale(7.0, 83.0, 34.8, "AIR COOLED   315 cm³", 3.7, GRIS_CLAIR, gras=600)
    t.forme(cadre(91.0, 7.3, .5, 29.4), GRIS_CLAIR, force=.7); t.cale(99.0, 143.0, 13.4, "15LD", 12.2, BLANC); t.cale(99.0, 143.0, 30.4, "315", 12.6, BLANC); return t.image()


def moteur_plaque(l, h, ppp):
    """petite plaque d'aluminium du boîtier de filtre à air ; valeurs de la fiche du constructeur, numéro laissé vide"""
    t = Toile(l, h, ppp, fond=alu); t.forme(cadre(.8, .8, l - 1.6, h - 1.6, .8), NOIR, [cadre(1.05, 1.05, l - 2.1, h - 2.1, .7)]); t.forme(cadre(1.05, 1.05, l - 2.1, 6.6, .7), NOIR); t.texte(l / 2, 4.4, "DIESEL ENGINE", 2.3, BLANC, espace=.04)
    L = (("TYPE", "15LD 315"), ("DISPL.", "315 cm³"), ("SPEED", "3429 rpm"), ("No", "")); y0 = 7.9; p = (h - 1.2 - y0) / len(L)
    for i, (a, b) in enumerate(L): y = y0 + p * (i + .5); t.texte(2.5, y, a, 1.75, NOIR, "g", 500, espace=.03); t.texte(12.4, y, b, 2.65, NOIR, "g") if b else t.forme(cadre(12.4, y - 2.4, l - 14.8, 4.8), rgb(222, 225, 229)); (t.forme(cadre(1.0, y0 + p * (i + 1) - .06, l - 2.0, .12), NOIR, force=.6) if i < len(L) - 1 else None)
    return t.image()


def gazole(l, h, ppp): t = Toile(l, h, ppp, fond=JAUNE); t.forme(cadre(.6, .6, l - 1.2, h - 1.2), NOIR, [cadre(1.05, 1.05, l - 2.1, h - 2.1)]); pompe(t, h * .56, h / 2, h * .62, NOIR); t.cale(h * 1.12, l - 3.0, h * .37, "DIESEL ONLY", h * .27, NOIR, large=90); t.cale(h * 1.12, l - 3.0, h * .72, "NO PETROL", h * .17, NOIR, gras=600); return t.image()
def chaud(l, h, ppp):
    """surface chaude, en hauteur : elle tient entre deux nervures du protège-pot"""
    t = Toile(l, h, ppp, fond=JAUNE); t.forme(cadre(.6, .6, l - 1.2, h - 1.2), NOIR, [cadre(1.05, 1.05, l - 2.1, h - 2.1)]); triangle(t, 2.4, 3.0, 21.2, 18.4, 1.5, NOIR); chaleur(t, 13.0, 15.0, 7.2, NOIR)
    t.forme(cadre(1.0, 24.0, l - 2.0, 7.6), NOIR); t.cale(3.6, l - 3.6, 27.85, "CAUTION", 3.4, JAUNE); t.cale(5.2, l - 5.2, 37.2, "HOT", 6.0, NOIR); t.cale(3.2, l - 3.2, 45.9, "SURFACE", 4.0, NOIR); return t.image()


def lanceur(l, h, ppp):
    """sens de tirage du lanceur : encre blanche sur le capot noir"""
    t = Toile(l, h, ppp); fleche(t, [(l - .8, 4.4), (1.0, 4.4)], 2.4, BLANC); t.cale(12.0, l - .8, 11.6, "PULL TO START", 3.5, BLANC); return t.image()


def alternateur(l, h, ppp):
    """plaque rivée de l'alternateur : valeurs de la fiche du constructeur, numéro laissé vide ; coins libres pour les quatre rivets"""
    t = Toile(l, h, ppp, fond=alu); P = np.array([(5.6, 1.2), (l - 5.6, 1.2), (l - 5.6, 5.6), (l - 1.2, 5.6), (l - 1.2, h - 5.6), (l - 5.6, h - 5.6), (l - 5.6, h - 1.2), (5.6, h - 1.2), (5.6, h - 5.6), (1.2, h - 5.6), (1.2, 5.6), (5.6, 5.6)]); t.trait(P, .3, NOIR, ferme=True)
    pose_mot(t, 7.4, 2.9, 19.0, NOIR); t.texte(l - 7.4, 4.2, "ALTERNATOR AB100", 1.75, NOIR, "d", espace=.02); t.forme(cadre(1.2, 7.4, l - 2.4, .2), NOIR)
    L = (("A.C.", "3 kVA  115/200 V  3~  400 Hz"), ("D.C.", "28,5 V   60 A   1,7 kW"), ("SPEED", "3429 rpm   14 POLES   BRUSHLESS"), ("No", "")); y0 = 7.6; p = (h - 1.4 - y0) / len(L)
    for i, (a, b) in enumerate(L): y = y0 + p * (i + .5); u = 3.0 if i < 3 else 7.4; t.texte(u, y, a, 1.55, NOIR, "g", 500, espace=.03); t.texte(12.6, y, b, 1.95, NOIR, "g", espace=.01) if b else t.forme(cadre(12.6, y - 1.9, 40.0, 3.6), rgb(222, 225, 229)); (t.forme(cadre(1.2, y0 + p * (i + 1) - .06, l - 2.4, .12), NOIR, force=.6) if i < len(L) - 1 else None)
    return t.image()


def masse(l, h, ppp): t = Toile(l, h, ppp); t.forme(rond(l / 2, h / 2, l / 2 - .15), NOIR); t.forme(rond(l / 2, h / 2, l / 2 - .9), rgb(232, 235, 238)); terre(t, l / 2, h / 2 - .02 * h, h * .55, NOIR); return t.image()
def levage(l, h, ppp):
    """encre noire sur la peinture : crochet, texte, flèche vers l'anneau"""
    t = Toile(l, h, ppp); crochet(t, 4.4, h / 2, h - .8, NOIR); t.cale(11.5, 46.5, h / 2, "LIFT HERE", 6.2, NOIR, large=90); fleche(t, [(49.5, h / 2), (l - .5, h / 2)], 2.4, NOIR); return t.image()


def constructeur(l, h, ppp):
    """plaque du constructeur ; ni numéro de série ni année inventés : cases vides"""
    t = Toile(l, h, ppp, fond=alu); t.forme(cadre(1.0, 1.0, l - 2, h - 2, 1.2), NOIR, [cadre(1.35, 1.35, l - 2.7, h - 2.7, 1.0)]); t.forme(cadre(1.35, 1.35, l - 2.7, 11.2, 1.0), BLEU); pose_g(t, 4.0, 3.2, 7.6, BLANC); pose_mot(t, 17.4, 4.4, 34.0, BLANC); t.texte(l - 4.2, 5.2, "GROUND POWER UNIT", 2.3, BLANC, "d", espace=.03); t.texte(l - 4.2, 9.4, "MADE IN FRANCE", 1.9, BLANC, "d", 600, espace=.05)
    L = (("TYPE", "GB2/3"), ("A.C. OUTPUT", "3 kVA   115 / 200 V  3~   400 Hz"), ("D.C. OUTPUT", "28,5 V   60 A   PEAK 1300 A"), ("ENGINE", "DIESEL 15LD 315   3429 rpm")); y0 = 13.2; p = (h - y0 - 11.5) / len(L)
    for i, (a, b) in enumerate(L): y = y0 + p * (i + .5); t.texte(4.0, y, a, p * .30, NOIR, "g", 500, espace=.04); t.texte(l * .285, y, b, p * .40, NOIR, "g"); t.forme(cadre(1.2, y0 + p * (i + 1) - .08, l - 2.4, .16), NOIR, force=.6)
    y = y0 + p * .5; t.texte(l * .56, y, "MASS", p * .30, NOIR, "g", 500, espace=.04); t.texte(l * .675, y, "170 kg", p * .40, NOIR, "g")
    m = h - 6.4; t.texte(4.0, m, "SERIAL No", 2.0, NOIR, "g", 500, espace=.03); t.forme(cadre(22.0, m - 2.8, 34.0, 5.6, .5), NOIR, [cadre(22.25, m - 2.55, 33.5, 5.1, .4)]); t.texte(l - 34.0, m, "YEAR", 2.0, NOIR, "g", 500, espace=.03); t.forme(cadre(l - 24.5, m - 2.8, 20.5, 5.6, .5), NOIR, [cadre(l - 24.25, m - 2.55, 20.0, 5.1, .4)]); return t.image()


def _g(t, x): pose_g(t, x, 8.4, 11.75, BLANC)
def _hz(t, x): t.cale(x - 1.2, t.l - 6.4, 14.45, "400 Hz", 7.4, BLANC, large=80)


DESSINS = {"gb23_mar_logo": logo, "gb23_mar_blanche": blanche, "gb23_mar_noire": noire, "gb23_mar_warning": warning, "gb23_mar_28v": tension("28 V DC", 79.8, _g), "gb23_mar_115v": tension("115 V AC", 87.0, _hz), "gb23_mar_batterie": batterie, "gb23_mar_acide": acide,
           "gb23_mar_reservoir": reservoir, "gb23_mar_moteur": moteur_plaque, "gb23_mar_gazole": gazole, "gb23_mar_chaud": chaud, "gb23_mar_lanceur": lanceur, "gb23_mar_alternateur": alternateur, "gb23_mar_masse": masse, "gb23_mar_levage": levage, "gb23_mar_constructeur": constructeur}


def dessine(dossier, noms=None):
    os.makedirs(dossier, exist_ok=True); assert set(DESSINS) == set(TAILLES), set(DESSINS) ^ set(TAILLES)
    for n, f in DESSINS.items():
        if noms and n not in noms: continue
        l, h, ppp = TAILLES[n]; f(l, h, ppp).save(os.path.join(dossier, n + ".png"), compress_level=6)
