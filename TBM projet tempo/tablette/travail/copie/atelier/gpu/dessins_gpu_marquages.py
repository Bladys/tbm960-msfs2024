# -*- coding: utf-8 -*-
"""Dessins des marquages du groupe de parc Raystudio « GPU TBM SERIES » : dessine(dossier) écrit les images gpu_*.png (Pillow, hors de Blender).

Rien n'est recopié : le logo, l'alphabet de « GPU TBM SERIES » et les chiffres de « 28 VDC / 400 A » sont tracés par leurs sommets (coins arrondis en courbes de Bézier), mesurés sur les planches de la
personne ; le reste (pupitre, écran, plaques) est composé avec Bahnschrift, police de type DIN proche des légendes de la planche C. Chaque forme est dessinée 4 fois plus grande puis réduite ; fond transparent.
Les tailles (mm) et la définition (points par pouce) viennent de pieces_gpu_marquages.TAILLES, qui pose les mêmes images sur le chariot : une seule table pour les deux.
Repère des dessins : millimètres, x vers la droite, y vers le bas, origine en haut à gauche."""
import os, math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ND
from pieces_gpu_marquages import TAILLES, LOGO_CADRE, LOGO_MM, SEL, ARC


def hexa(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


NOIR, BLANC, ROUGE, JAUNE, GRIS = (hexa(c) for c in ("#0F1114", "#E6E7EB", "#D71920", "#F8CF00", "#57595E"))      # palette de la planche C (faits C08, B28) et gris de la bande (C09)
CLAIR, DISCRET = hexa("#E6E7EB"), hexa("#A9ADB5")                                 # légendes du pupitre : principale, secondaire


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

    def texte(s, x, y, t, haut, couleur, ancre="m", gras=700, large=100, espace=0.0, penche=0.0, force=1.0, garde=True):
        """haut : hauteur des capitales ; y : milieu des capitales ; ancre g, m, d ; espace entre lettres et inclinaison en fractions (de haut, de la hauteur). Rend la largeur."""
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


def largeur(t, haut, gras=700, large=100, espace=0.0): f = police(400, gras, large); return (f.getlength(t) / 400 / R_CAP + espace * (len(t) - 1)) * haut


# ================================================================== logo Raystudio : sommets en pixels de la planche « 06_Logo_Raystudio » (mot de 3 043 px), écart moyen 0,2 à 0,5 px, maximum 2,6 px
LOGO = {
    "R": [(619.5, 1442.5), (815.3, 1061.2, 16, 38, .51), (1254.9, 1061.2, 144, 102, .65), (1191.5, 1286.1, 121, 149, .6), (1005.1, 1297.3), (1140.9, 1442.5), (995.8, 1442.5), (877.6, 1303.2, 3, 4), (803.5, 1303.2, 8, 7, .49), (729.4, 1442.5)],
    "R_trou": [(890.9, 1131, 12, 6, .57), (1132.8, 1131, 49, 36, .37), (1088.5, 1233.3, 57, 86, .71), (837.7, 1233.3)],
    "a": [(1258.3, 1235), (1298.7, 1181.6, 12, 14, .6), (1605.8, 1181.6, 105, 89, .58), (1491, 1442.5), (1414.2, 1442.5), (1406.9, 1429.4), (1374, 1442.5, 13, 55, .56), (1136.7, 1442.5, 96, 86, .59), (1212.3, 1281.4, 80, 113, .67), (1466.1, 1281.4, 5, 6, .4), (1493.2, 1235, 26, 36, .36)],
    "a_trou": [(1448.3, 1330.5, 8, 9, .39), (1421.6, 1387.3, 12, 56, .44), (1254.1, 1387.3, 45, 26, .52), (1284.2, 1330.5, 28, 39, .65)],
    "y": [(1609.8, 1181.8), (1708.9, 1181.8), (1730.1, 1358.1), (1896.7, 1181.8), (1998.9, 1181.8), (1636.1, 1558.7, 94, 88, .71), (1478.8, 1558.7), (1512.3, 1502.2, 14, 5, .58), (1582.6, 1502.2, 52, 22, .58), (1648.8, 1445.9)],
    "s": [(1908, 1442.5), (1935.6, 1389.4, 6, 8, .48), (2142.9, 1389.4, 27, 27, .41), (2155.2, 1334.6, 29, 43, .71), (1962.2, 1334.6, 95, 87, .66), (2015.7, 1181.5, 75, 99, .62), (2283.1, 1181.5), (2260.6, 1233.4), (2073.8, 1233.4, 29, 23, .36), (2071, 1282.5, 16, 24, .42), (2256, 1282.5, 122, 80, .67), (2210.1, 1442.5, 82, 99, .63)],
    "t": [(2376.2, 1111.3, 14, 6, .46), (2456.2, 1111.3), (2428.4, 1181.5), (2502.1, 1181.5), (2482.2, 1234.5), (2405.4, 1234.5, 6, 13, .57), (2346.1, 1384.3, 39, 38, .61), (2435.5, 1384.3), (2412.2, 1442.5), (2238.9, 1442.5, 101, 110, .62), (2325.4, 1234.5, 6, 17, .48), (2293, 1234.5), (2314.6, 1181.5), (2347.9, 1181.5)],
    "u": [(2545.3, 1182), (2626.3, 1182), (2548, 1383, 31, 39, .44), (2679.6, 1383, 51, 43, .71), (2760.6, 1182), (2838.9, 1182), (2736.3, 1442.5, 78, 102, .6), (2442.7, 1442.5, 120, 92, .56)],
    "d": [(3148.7, 1085.8), (3230.1, 1085.8), (3087.3, 1442.5, 80, 114, .61), (2778.1, 1442.5, 120, 113, .6), (2878.6, 1181.5, 101, 113, .65), (3100.4, 1181.5, 22, 11, .48), (3105.3, 1191.5)],
    "d_trou": [(3087.9, 1236.2, 27, 18, .3), (3026.6, 1383, 45, 50, .81), (2881.5, 1383, 35, 30, .36), (2940.5, 1236.2, 41, 39, .55)],
    "i": [(3241.4, 1184.5, 7, 8, .34), (3323.9, 1184.5), (3223.9, 1442.5), (3138.5, 1442.5)],
    "i_point": [(3264.2, 1083, 34, 35, .45), (3372.7, 1083, 23, 19, .35), (3343.4, 1146.6, 10, 27, .63), (3263.1, 1146.6, 41, 16, .68)],
    "o": [(3374.3, 1181.5, 89, 105, .6), (3691.3, 1181.5, 109, 92, .54), (3589.6, 1442.5, 95, 116, .65), (3265.7, 1442.5, 129, 113, .61)],
    "o_trou": [(3430.4, 1236.3, 52, 47, .57), (3588.1, 1236.3, 38, 31, .3), (3527.3, 1382.5, 41, 44, .6), (3376.5, 1382.5, 45, 35)],
    "avion": [(2480, 914.5), (2560.4, 921.6, 27, 75, .3), (2698, 854.8), (2585.5, 815.1, 5, 5), (2540.7, 825.4, 14, 8, .46), (2526.4, 811.5, 10, 10, .45), (2543.5, 807.6, 2, 3), (2551.2, 803.3, 6, 6, .47), (2544.6, 794.6), (2299.8, 690.6, 4, 4), (2302.4, 677.6, 4, 4), (2663.4, 756.7), (2692.2, 747.2, 20, 10, .42), (2786, 775),
              (2990, 617, 119, 12, .42), (3111.3, 620.2, 82, 33, .64), (2926.7, 818.4, 7, 8, .47), (3060.6, 861.8, 13, 13, .36), (3036, 883, 12, 12, .43), (3241.6, 973.9, 132, 10, .3), (3242, 996.2, 4, 88, .3), (2834.2, 891.8, 8, 8), (2639.9, 980.5, 141, 64, .61), (2480, 960.8)],
}
GRIS_HAUT = [(140, 1309, -44.7, 0, 278.5), (758.7, 874.8, -24.7, 219.1, 217.4), (1485.5, 718.3, 1.2, 274.8, 367.1), (2182, 853, 20, 90, 0)]
GRIS_BAS = [(140, 1309, -40.8, 0, 260.1), (826.9, 904.2, -20.3, 214.5, 222.6), (1528.6, 770.8, .2, 261.9, 188.9), (2182, 853, 11.7, 228.3, 0)]
ROUGE_HAUT = [(1226, 946.5, -19.5, 0, 145), (1749, 866.2, -1.1, 90, 253.8), (2536, 921, 7.4, 448, 0)]
ROUGE_BAS = [(1226, 946.5, -10.5, 0, 222.4), (1888.1, 905.7, 1.5, 223.2, 172.4), (2528, 969, 9.9, 153.6, 0)]


def teinte_arc(X, Y):
    """gris de l'arc : anthracite moyen au milieu, plus sombre vers les deux pointes (mesuré sur la planche)"""
    return np.stack([np.interp(X, (140, 330, 460, 1800, 2000, 2182), v) for v in ((52, 52, 75, 75, 48, 48), (52, 52, 76, 76, 50, 50), (55, 55, 80, 80, 56, 56))], -1)


def teinte_filet(noir, rouge):
    """filet rouge qui devient noir en rejoignant l'avion : passage en biais, de (2318, 893) en haut à (2450, 957) en bas, fondu sur 40 px"""
    def f(X, Y): t = np.clip((X - (2318 + (Y - 893) * 2.06)) / 40 + .5, 0, 1)[..., None]; t = t * t * (3 - 2 * t); return rouge * (1 - t) + noir * t
    return f


def logo(t, noir=NOIR, rouge=ROUGE, arc=teinte_arc):
    """trace le logo sur la toile t, en pixels de la planche source"""
    L = {k: coins(v) for k, v in LOGO.items()}
    F = [np.vstack([q[q[:, 0] < 2492], [2492, np.interp(2492, q[:, 0], q[:, 1])]]) for q in (libre(ROUGE_HAUT), libre(ROUGE_BAS))]      # le filet s'arrête dans la queue de l'avion, déjà noir
    t.forme(np.vstack([libre(GRIS_HAUT), libre(GRIS_BAS)[::-1]]), arc); t.forme(L["avion"], noir); t.forme(np.vstack([F[0], F[1][::-1]]), teinte_filet(noir, rouge))
    t.forme([L["R"]], noir, [L["R_trou"]]); t.forme([L["a"]], noir, [L["a_trou"]]); t.forme([L["y"]], noir)
    for n, c in (("s", ()), ("t", ()), ("u", ()), ("d", ("d_trou",)), ("i", ()), ("i_point", ()), ("o", ("o_trou",))): t.forme([L[n]], rouge, [L[q] for q in c])
    return t


# ================================================================== alphabet de « GPU TBM SERIES » et chiffres de « 28 VDC / 400 A » : (u, v, a, b, k), u sans l'inclinaison, v vers le haut, hauteur de capitale = 1
PENTE = .231                                                                      # inclinaison mesurée : 13 degrés
SERIE = {                                                                         # lettre : (largeur, contour, trous) ; mesurées sur l'en-tête de la planche B (écart moyen inférieur à 1 px sur 496)
    "G": (1.003, [(.955, .94), (.795, 1.012, .135, .19, .4), (0, 1.008, .53, .51, .62), (0, -.012, .52, .51, .64), (1.003, -.012, .42, .13, .45), (1.003, .566), (.575, .566), (.575, .376), (.762, .376), (.762, .19, .10, .2, .65), (.255, .19, .25, .28, .58), (.255, .804, .25, .25, .56), (.70, .804, .1, .11, .7), (.93, .735)], []),
    "P": (.92, [(0, 0), (0, 1), (.92, 1, .37, .34, .6), (.92, .32, .34, .34, .61), (.242, .32), (.242, 0)], [[(.242, .799), (.68, .799, .135, .14, .45), (.665, .519, .11, .11, .45), (.242, .519)]]),
    "U": (.932, [(0, 1), (0, -.01, .35, .40, .6), (.932, -.01, .40, .35, .6), (.932, 1), (.69, 1), (.69, .195, .21, .21, .6), (.242, .195, .175, .17, .5), (.242, 1)], []),
    "T": (.907, [(0, .795), (0, 1), (.907, 1), (.907, .795), (.57, .795), (.57, 0), (.325, 0), (.325, .795)], []),
    "B": (.945, [(0, 0), (0, 1), (.893, 1, .29, .24, .6), (.925, .518, .215, .14, .42), (.80, .514), (.942, .485, .11, .18, .55), (.955, 0, .27, .33, .6)], [[(.242, .417), (.685, .417, .12, .10, .65), (.70, .204, .12, .115, .42), (.242, .204)], [(.242, .802), (.657, .802, .085, .08, .42), (.652, .607, .105, .09, .55), (.242, .607)]]),
    "M": (1.10, [(0, 0), (0, 1), (.303, 1), (.556, .525), (.803, 1), (1.10, 1), (1.10, 0), (.86, 0), (.865, .695), (.641, .225), (.456, .225), (.238, .692), (.242, 0)], []),
    "S": (.915, [(-.005, 0), (.012, .207), (.675, .19, .135, .115, .42), (.65, .395, .09, .145, .65), (-.025, .43, .295, .285, .57), (-.008, 1.01, .295, .38, .66), (.848, .995), (.818, .80), (.242, .82, .2, .11, .64), (.242, .61, .10, .15, .55), (.915, .592, .305, .285, .59), (.915, -.01, .32, .43, .66)], []),
    "E": (.80, [(0, 0), (0, 1), (.788, 1), (.788, .796), (.244, .796), (.244, .614), (.728, .614), (.712, .413), (.242, .413), (.242, .2), (.804, .2), (.804, 0)], []),
    "R": (.95, [(0, 0), (0, 1), (.903, 1, .31, .29, .64), (.93, .383, .29, .2, .54), (.722, .40), (.981, 0), (.705, 0), (.461, .371), (.242, .371), (.242, 0)], [[(.243, .805), (.674, .805, .135, .115, .55), (.678, .564, .125, .125, .52), (.243, .564)]]),
    "I": (.246, [(0, 0), (0, 1), (.246, 1), (.246, 0)], []),
}
SERIE_POSE = "GPU TBM SERIES", [0, 1.186, 2.330, 4.237, 5.155, 6.278, 8.290, 9.392, 10.443, 11.536, 12.021, 13.010]      # bord gauche de chaque lettre sur le flanc gauche de la planche B, en hauteurs de capitale
SERIE_L = dict(S=.92, R=.95); MAIGRE = .0215                                      # sur le flanc, S et R sont plus étroits et le trait plus maigre que dans l'en-tête (0,20 au lieu de 0,243)
CHIFFRES = {                                                                      # planches A (coins coupés) et C (vue droite) ; petites lettres dans leur propre hauteur
    "2": (.85, [(0, 0), (0, .50, .36, .30, .5), (.635, .588, .2, .12, .5), (.635, .83, .08, .08), (.21, .83, .05, .06), (.21, .725), (.045, .725), (.045, 1, .19, .19, .35), (.85, 1, .2, .2, .35), (.85, .40, .27, .32, .45), (.265, .35, .16, .10), (.265, .185), (.80, .185), (.80, 0)], []),
    "8": (.815, [(0, 0, .16, .17, .35), (0, .515, .2, .10, .3), (.10, .53, .03, .03), (.035, .545, .06, .16, .3), (.035, 1, .2, .22, .35), (.80, 1, .17, .17, .35), (.80, .545, .16, .08, .3), (.715, .53, .03, .03), (.815, .515, .08, .15, .3), (.815, 0, .2, .22, .35)], [[(.195, .18, .05, .06), (.195, .435, .08, .09), (.62, .435, .06, .06), (.62, .18, .09, .1)], [(.225, .60, .05, .06), (.225, .83, .08, .09), (.605, .83, .06, .06), (.605, .60, .09, .1)]]),
    "4": (.835, [(0, .19), (0, .38), (.47, 1), (.72, 1), (.72, .365), (.835, .365), (.835, .19), (.72, .19), (.72, 0), (.505, 0), (.505, .19)], [[(.225, .365), (.505, .365), (.505, .735)]]),
    "0": (.765, [(0, 0, .17, .18, .35), (0, 1, .27, .29, .35), (.765, 1, .18, .2, .35), (.765, 0, .27, .29, .35)], [[(.195, .18, .07, .08, .4), (.195, .82, .13, .14, .4), (.57, .82, .07, .08, .4), (.57, .18, .13, .14, .4)]]),
    "V": (.86, [(0, 1), (.235, 1), (.43, .30), (.625, 1), (.86, 1), (.555, 0), (.305, 0)], []),
    "D": (.82, [(0, 0), (0, 1), (.82, 1, .26, .24, .4), (.82, 0, .30, .32, .4)], [[(.21, .185), (.21, .815), (.61, .815, .10, .10, .4), (.61, .185, .14, .15, .4)]]),
    "C": (.80, [(.80, .70), (.80, 1, .22, .22, .35), (0, 1, .30, .30, .4), (0, 0, .22, .22, .35), (.80, 0, .25, .24, .4), (.80, .30), (.59, .30), (.59, .185, .07, .08, .4), (.21, .185, .09, .10, .4), (.21, .815, .14, .15, .4), (.59, .815, .08, .07, .4), (.59, .70)], []),
    "A": (.87, [(0, 0), (.30, 1), (.57, 1), (.87, 0), (.645, 0), (.59, .20), (.28, .20), (.225, 0)], [[(.335, .375), (.535, .375), (.435, .74)]]),
}


def lettre(t, table, c, x, yb, cap, couleur, pente=PENTE, large=1.0, maigre=0.0, bord=False):
    """lettre c, bas gauche en (x, yb) (bord : x est le point le plus à gauche), capitales de hauteur cap ; rend sa largeur"""
    l, P, T = table[c]; f = lambda S: [((x + cap * (q[0] * large + pente * q[1])), yb - cap * q[1]) + tuple(cap * w for w in q[2:4]) + tuple(q[4:]) for q in S]; A = [coins(f(P))]; B = [coins(f(q)) for q in T]
    if bord: d = np.array([x - A[0][:, 0].min(), 0]); A, B = [A[0] + d], [q + d for q in B]
    t.forme(A, couleur, B, maigre=maigre * cap); return l * cap * large


def serie(t, x, yb, cap, couleur):
    """« GPU TBM SERIES », bas gauche en (x, yb), capitales de hauteur cap une fois le trait maigri"""
    k = cap / (1 - 2 * MAIGRE)
    for c, u in zip(SERIE_POSE[0].replace(" ", ""), SERIE_POSE[1]): lettre(t, SERIE, c, x + (u - MAIGRE) * cap, yb + MAIGRE * k, k, couleur, large=SERIE_L.get(c, 1.0), maigre=MAIGRE, bord=True)


L_SERIE = 14.05                                                                   # longueur du texte, en hauteurs de capitale


def puissance(t, x, y1, y2, cap, couleur, k=.52):
    """« 28 VDC » (ligne de base y1) et « 400 A » (ligne de base y2) ; x : bas gauche du 4"""
    e = .125 * cap; q = x + .245 * cap
    for c in "28": q += lettre(t, CHIFFRES, c, q, y1, cap, couleur) + e
    q += .10 * cap
    for c in "VDC": q += lettre(t, CHIFFRES, c, q, y1, cap * k, couleur) + .115 * cap * k * (.6 if c == "V" else 1.6)
    q = x
    for c in "400": q += lettre(t, CHIFFRES, c, q, y2, cap, couleur) + (e * .55 if c == "4" else e)
    q += .10 * cap; lettre(t, CHIFFRES, "A", q, y2, cap * k, couleur)


# ================================================================== grands marquages des flancs
def gpu_logo(l, h, ppp): return logo(Toile(l / LOGO_MM, h / LOGO_MM, ppp, LOGO_MM / 25.4, LOGO_CADRE[:2])).image()


def gpu_serie(l, h, ppp): t = Toile(l, h, ppp); cap = 43.0; serie(t, (l - L_SERIE * cap) / 2, (h + cap) / 2, cap, NOIR); return t.image()


def gpu_puissance(l, h, ppp):
    # barre mesurée sur la planche C, en hauteurs de capitale depuis le pied du 4 : pied (3,417 ; -0,428), tête (4,79 ; 1,874), largeur 0,182 ; tête rabaissée de 0,045 avec l'interligne
    t = Toile(l, h, ppp); x, y, c = 6.0, 177.0, 74.0; puissance(t, x, y - 99, y, c, BLANC); t.trait([(x + 3.417 * c, y + .428 * c), (x + 4.79 * c, y - 1.829 * c)], .182 * c, ROUGE, bouts="droit"); return t.image()


def bande(P, couleur): return lambda l, h, ppp: Toile(l, h, ppp).forme(np.array(P(l, h), float), couleur).image()      # P : sommets dans l'image de l x h


# bandes des flancs : parallélogrammes de la planche B (faits B12 et B31), mm ; à droite la rouge est un trapèze qui suit le biais du montant avant
BANDES = {"gpu_bande_rouge_g": (lambda l, h: [(40, 0), (l, 0), (l - 43, h), (0, h)], ROUGE), "gpu_bande_grise_g": (lambda l, h: [(40, 0), (l, 0), (l - 34, h), (0, h)], GRIS),
          "gpu_bande_grise_d": (lambda l, h: [(0, 0), (l - 29, 0), (l, h), (27, h)], GRIS), "gpu_bande_rouge_d": (lambda l, h: [(0, 0), (l, 0), (l - 20, h), (35, h)], ROUGE)}


# ================================================================== pictogrammes : (x, y) = centre
ECLAIR = np.array([(.3275, 0), (0, .522), (.2, .5495), (.044, 1), (.407, .44), (.231, .407)]) - (.2, .5)                       # éclair de l'écran, planche B, hauteur 1
ECLAIR_ISO = (np.array([(570, 408), (602, 408), (574, 503), (628, 483), (594, 583), (608, 580), (576, 619), (561, 573), (576, 580), (596, 516), (536, 542)]) - (583, 513)) / 211      # éclair fléché du triangle, planche B


def eclair(t, x, y, h, c, ep=None): P = ECLAIR * h + (x, y); return t.forme(P, c) if ep is None else t.trait(P, ep, c, ferme=True)


def triangle(t, x, y, cote, fond, bord, ep, r, motif="eclair", k=.64):
    """triangle d'avertissement à coins ronds ; y : milieu de la hauteur ; motif : éclair ou point d'exclamation"""
    H = cote * math.sqrt(3) / 2; f = lambda e: coins([(x, y - H / 2 + 2 * e, r, r, .55), (x + cote / 2 - e * math.sqrt(3), y + H / 2 - e, r, r, .55), (x - cote / 2 + e * math.sqrt(3), y + H / 2 - e, r, r, .55)])
    t.forme(f(0), bord); r = r * .75; t.forme(f(ep), fond)
    if motif == "eclair": t.forme(ECLAIR_ISO * H * k + (x, y + H * .115), bord)
    else: t.forme(coins([(x - .055 * H, y - .20 * H, .03 * H, .03 * H), (x + .055 * H, y - .20 * H, .03 * H, .03 * H), (x + .032 * H, y + .16 * H, .02 * H, .02 * H), (x - .032 * H, y + .16 * H, .02 * H, .02 * H)]), bord); t.forme(rond(x, y + .265 * H, .058 * H), bord)


def lampe(t, x, y, r, c):
    t.forme(rond(x, y, r), c, [rond(x, y, r * .80)]); q = r * .62
    for a in (45, 135): t.trait(tourne([(x - q, y), (x + q, y)], a, (x, y)), r * .2, c)
    for a in (-155, -122.5, -90, -57.5, -25): t.trait([(x + r * k * math.cos(math.radians(a)), y + r * k * math.sin(math.radians(a))) for k in (1.32, 1.66)], r * .2, c)


def sinus(t, x, y, l, h, ep, c): u = np.linspace(-.5, .5, 49); t.trait(np.stack([x + u * l, y - h / 2 * np.sin(2 * math.pi * (u + .5))], 1), ep, c)


def continu(t, x, y, l, ep, c):
    """symbole normalisé du courant continu : un trait plein au-dessus de trois tirets"""
    t.trait([(x - l / 2, y - ep * 1.5), (x + l / 2, y - ep * 1.5)], ep, c, bouts="droit")
    for i in (-1, 0, 1): t.trait([(x + l * (i / 2.6 - .115), y + ep * 1.5), (x + l * (i / 2.6 + .115), y + ep * 1.5)], ep, c, bouts="droit")


def fleche(t, x, y, l, ep, c, a=0.0):
    P = tourne([(x - l / 2, y), (x + l / 2 - ep, y)], a, (x, y)); t.trait(P, ep, c, bouts="droit"); t.forme(tourne([(x + l / 2 + ep * .3, y), (x + l / 2 - ep * 2.2, y - ep * 1.9), (x + l / 2 - ep * 2.2, y + ep * 1.9)], a, (x, y)), c)


def crochet(t, x, y, h, c):
    """crochet de levage"""
    e = h * .125; r = h * .235; t.forme(rond(x, y - h * .355, h * .145), c, [rond(x, y - h * .355, h * .06)]); t.trait(np.vstack([[(x, y - h * .20)], [(x + r * .55, y - h * .02)], rond(x, y + h * .20, r, 30, -38, 200)]), e, c)


def roue(t, x, y, r, c):
    t.forme(rond(x, y, r), c, [rond(x, y, r * .70)]); t.forme(rond(x, y, r * .52), c, [rond(x, y, r * .40)]); t.forme(rond(x, y, r * .16), c)


def arrimage(t, x, y, h, c):
    """point d'arrimage : anneau tenu par deux sangles tendues vers le sol"""
    e = h * .11; t.forme(rond(x, y - h * .22, h * .24), c, [rond(x, y - h * .22, h * .13)]); t.trait([(x - h * .17, y - h * .05), (x - h * .56, y + h * .36)], e, c); t.trait([(x + h * .17, y - h * .05), (x + h * .56, y + h * .36)], e, c); t.trait([(x - h * .74, y + h * .44), (x + h * .74, y + h * .44)], e, c, bouts="droit")


_A = [(0, 0), (.03, .03), (.062, .10), (.10, .27), (.106, .47), (.50, .515), (1.0, .575), (1.0, .70), (.50, .765), (.104, .80), (.075, 1.15), (.045, 1.44), (.389, 1.50), (.389, 1.60), (.04, 1.63), (0, 1.70)]      # avion vu de dessus, demi-envergure 1 (proportions du TBM 960 : 12,84 m d'envergure, 10,74 m de long)
AVION_DESSUS = np.array(_A + [(-x, y) for x, y in _A[-2:0:-1]]) - (0, .80)


def avion(t, x, y, demi, c, helice=True):
    t.forme(AVION_DESSUS * demi + (x, y), c)
    if helice: t.trait([(x - .20 * demi, y - .765 * demi), (x + .20 * demi, y - .765 * demi)], .03 * demi, c)


# ================================================================== pupitre
ITAL = .16                                                                        # les légendes des planches sont légèrement penchées


def lignes(*L, fond=None):
    """lignes de texte centrées : (texte, hauteur des capitales, y du milieu, couleur[, graisse[, inclinaison[, espace]]])"""
    def f(l, h, ppp):
        t = Toile(l, h, ppp)
        if fond is not None: t.forme(cadre(0, 0, l, h, min(l, h) * .12), fond)
        for q in L: txt, haut, y, c = q[:4]; g, p, e = tuple(q[4:]) + (700, ITAL, .06)[len(q) - 4:]; t.texte(l / 2 - p * haut * .5, y, txt, haut, c, gras=g, penche=p, espace=e)
        return t.image()
    return f


def pictogramme(genre):
    """pictogrammes blancs, posés sur les capuchons des touches et des deux boutons"""
    def f(l, h, ppp):
        t = Toile(l, h, ppp); x, y, c = l / 2, h / 2, CLAIR
        if genre == "lampe": lampe(t, x, y + l * .11, l * .27, c)
        elif genre == "defaut": H = l * .74; t.trait(coins([(x, y - H * .52, .8, .8), (x + l * .40, y + H * .42, .8, .8), (x - l * .40, y + H * .42, .8, .8)]), l * .085, BLANC, ferme=True); t.trait([(x, y - H * .16), (x, y + H * .10)], l * .10, BLANC); t.forme(rond(x, y + H * .27, l * .058), BLANC)
        elif genre == "secteur": t.forme(rond(x, y, l * .44), c, [rond(x, y, l * .36)]); sinus(t, x, y, l * .47, l * .28, l * .08, c)
        elif genre == "sortie": continu(t, x - l * .05, y - l * .15, l * .68, l * .09, c); fleche(t, x, y + l * .25, l * .76, l * .09, c)
        elif genre == "marche": t.trait([(x, y - h * .36), (x, y + h * .36)], h * .16, hexa("#06351A"), bouts="droit")
        elif genre == "arret": t.forme(rond(x, y, l * .44), c, [rond(x, y, l * .29)])
        return t.image()
    return f


def gpu_crochet(l, h, ppp):
    """filet clair en crochet, à côté de chaque touche (planches A, B et C) ; tracé pour les touches de gauche, l'image est retournée à droite"""
    t = Toile(l, h, ppp); e = 1.15; t.trait([(e, e), (l - 2.4, e), (l - e, 2.4), (l - e, h - 2.4), (l - 2.4, h - e), (e, h - e)], e, CLAIR); return t.image()


def gpu_selecteur(l, h, ppp):
    """graduation du sélecteur : l'axe du bouton est en SEL ; repère droit au repos (0), puis 60 degrés à droite (28 V)"""
    t = Toile(l, h, ppp); x, y = SEL; p = lambda q, a: (x + q * math.sin(math.radians(a)), y - q * math.cos(math.radians(a)))
    t.trait([p(33.5, a) for a in np.linspace(6, 54, 25)], .8, CLAIR)
    for a in (0, 60): t.trait([p(32.2, a), p(38.5, a)], 1.5, CLAIR, bouts="droit")
    t.texte(x, y - 44.6, "0", 6.0, CLAIR); t.texte(x + 28.6, y - 27.0, "28 V", 5.2, CLAIR, "g", espace=.02); return t.image()


def arc_arret(txt, haut, bas):
    """texte en arc de la collerette jaune ; ARC : distance du centre de la collerette au bord de l'image"""
    def f(l, h, ppp): t = Toile(l, h, ppp); arc_texte(t, l / 2, -ARC[1] if bas else ARC[0], 38.6 if bas else 37.8, txt, haut, NOIR, bas=bas); return t.image()
    return f


def arc_texte(t, x, y, r, txt, haut, c, bas=False, espace=.10, gras=700, large=84):
    """texte en arc de cercle, milieu des capitales au rayon r ; bas : lisible en bas du cercle"""
    L = [largeur(q, haut, gras, large) + espace * haut for q in txt]; a = -sum(L) / 2 / r
    for q, w in zip(txt, L):
        b = a + w / 2 / r; a += w / r; g = Toile(haut * 2.4, haut * 3.0, t.k, 1.0); g.texte(haut * 1.2, haut * 1.6, q, haut, np.array([255, 255, 255], np.float32), gras=gras, large=large, garde=False); m = Image.fromarray(np.clip(g.a * 255, 0, 255).astype(np.uint8), "L"); th = -b if bas else b
        px, py = (x + r * math.sin(th), y - r * math.cos(th)) if not bas else (x + r * math.sin(b), y + r * math.cos(b)); n = int(math.ceil(max(m.size) * 1.5)) | 1; K = Image.new("L", (n, n), 0); ox, oy = haut * 1.2 * t.k, haut * 1.6 * t.k; K.paste(m, (round(n / 2 - ox), round(n / 2 - oy)))
        K = K.rotate(-math.degrees(th), Image.BICUBIC); X0, Y0 = round((px - t.o[0]) * t.k - n / 2), round((py - t.o[1]) * t.k - n / 2); x0, y0, x1, y1 = max(0, X0), max(0, Y0), min(t.W, X0 + n), min(t.H, Y0 + n); M = np.asarray(K, np.float32)[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] / 255; z = (slice(y0, y1), slice(x0, x1))
        t.c[z] = c * M[..., None] + t.c[z] * (1 - M[..., None]); t.a[z] = M + t.a[z] * (1 - M)




# ================================================================== pages de l'écran, 1200 x 760 pixels (5 par millimètre)
VERT, VERT_M, VERT_F, NEIGE, SOMBRE = (hexa(c) for c in ("#22E35C", "#17994A", "#125C38", "#F2FBF5", "#062116"))


def fond_ecran(X, Y):
    k = np.clip(.35 * X / 1200 + .65 * Y / 760, 0, 1)[..., None]; v = np.clip(1.06 - .30 * (((X - 600) / 760) ** 2 + ((Y - 380) / 560) ** 2), .6, 1)[..., None]; return (hexa("#144231") * (1 - k) + hexa("#0A3122") * k) * v


def ecran(mode):
    """mode 0 : attente (secteur présent, sortie coupée) ; 1 : branché (28 V, prêt) ; 2 : en service (42 A)"""
    V, A = ("0.0", "28.0", "28.0")[mode], (0, 0, 42)[mode]; vif = (VERT_M, VERT, VERT)[mode]; blanc = (hexa("#A9C4B4"), NEIGE, NEIGE)[mode]

    def f(l, h, ppp):
        t = Toile(1200, 760, 1, 1, fond=fond_ecran)
        # en-tête : secteur, nom, sortie
        t.forme(cadre(0, 0, 1200, 86), SOMBRE, force=.75); t.forme(cadre(0, 86, 1200, 4), VERT_M); t.forme(rond(52, 43, 15), VERT); t.texte(84, 43, "SECTEUR 400 V", 27, NEIGE, "g", 600, espace=.04); t.texte(612, 43, "GPU TBM 960", 27, VERT, "m", 700, espace=.06)
        t.texte(1116, 43, ("SORTIE COUPÉE", "SORTIE PRÊTE", "SORTIE ACTIVE")[mode], 27, NEIGE if mode else hexa("#A9C4B4"), "d", 600, espace=.04); t.forme(rond(1148, 43, 15), VERT_M if mode == 0 else VERT, [rond(1148, 43, 10)] if mode == 0 else ())
        # éclair, tension et intensité : la page simple de la planche B
        eclair(t, 122, 315, 372, vif, None if mode else 9); cap = 146
        for val, uni, y in ((V, "VDC", 222), (str(A), "A", 418)): t.texte(612, y, val, cap, blanc, "d", 700); t.texte(632, y + cap / 2 - 33, uni, 66, blanc, "g", 600, espace=.02)
        # avion raccordé : l'anneau s'allume avec la sortie
        x, y, R = 992, 318, 176
        if mode == 0:
            for a in range(0, 360, 20): t.trait(rond(x, y, R - 9, 6, a, a + 10), 12, VERT_F, bouts="droit")
        else: t.forme(rond(x, y, R), VERT if mode == 2 else VERT_M, [rond(x, y, R - (26 if mode == 2 else 14))])
        avion(t, x, y - 4, 118, VERT_F if mode == 0 else VERT)
        if mode == 2:
            for a in (45, 135, 225, 315): t.forme(tourne([(x + R - 46, y), (x + R - 74, y - 17), (x + R - 74, y + 17)], a, (x, y)) * 1.0, VERT)      # quatre flèches vers l'extérieur de l'anneau
        # barre de charge, 40 segments de 10 A
        t.texte(40, 566, "CHARGE", 25, VERT, "g", 600, espace=.04); n = round(A / 10); L0, L1 = 196, 1036; p = (L1 - L0) / 40
        for i in range(40): t.forme(cadre(L0 + i * p + 2, 544, p - 4, 44, 3), VERT if i < n else VERT_F, force=1.0 if i < n else .85)
        for a in range(0, 401, 100): q = L0 + (L1 - L0) * a / 400; t.trait([(q, 596), (q, 606)], 3, VERT_M, bouts="droit"); t.texte(q, 624, str(a), 19, hexa("#8FE3AC"), "m", 500)
        t.texte(1160, 566, "%d %%" % round(100 * A / 400), 34, blanc, "d", 700)
        # état
        b = cadre(40, 656, 1120, 78, 14)
        if mode == 2: t.forme(b, VERT); t.texte(600, 695, "AVION ALIMENTÉ", 38, SOMBRE, "m", 700, espace=.08)
        else: t.forme(b, (VERT_M, VERT)[mode], [cadre(45, 661, 1110, 68, 10)]); t.texte(600, 695, ("SORTIE COUPÉE", "PRÊT - AVION BRANCHÉ")[mode], 36, (hexa("#A9C4B4"), VERT)[mode], "m", 700, espace=.08)
        return t.image(opaque=True)
    return f


# ================================================================== arrière, sortie du câble, intérieur, châssis
def gpu_triangle(l, h, ppp): t = Toile(l, h, ppp); triangle(t, l / 2, h / 2, l - 1, JAUNE, NOIR, 5.0, 9.0); return t.image()


def gpu_arrivee(l, h, ppp):
    t = Toile(l, h, ppp); t.forme(cadre(0, 0, l, 14.5, 2.5), ROUGE); t.texte(l / 2, 7.25, "ARRIVÉE SECTEUR", 6.6, BLANC, espace=.08); t.texte(l / 2, 24.5, "400 V ~  3P+N+T", 8.0, BLANC, espace=.03); t.texte(l / 2, 38.0, "50/60 Hz   63 A", 8.0, BLANC, espace=.03); return t.image()


def gpu_charge(l, h, ppp):
    t = Toile(l, h, ppp); triangle(t, h * .57, h / 2, h * 1.08, JAUNE, NOIR, 1.6, 2.6, "alerte"); x = h * 1.24; t.texte(x, h / 2 - 5.0, "NE PAS DÉBRANCHER", 5.4, CLAIR, "g", espace=.04); t.texte(x, h / 2 + 5.0, "EN CHARGE", 5.4, CLAIR, "g", espace=.04); return t.image()


def gpu_danger(l, h, ppp):
    t = Toile(l, h, ppp); t.forme(cadre(0, 0, l, h, 3), NOIR); t.forme(cadre(1.2, 1.2, l - 2.4, h - 2.4, 2), JAUNE); triangle(t, 23, h / 2, 34, JAUNE, NOIR, 2.0, 2.4, k=.56); x = 45
    t.texte(x, 11.5, "DANGER  400 V", 7.0, NOIR, "g", espace=.02); t.texte(x, 23.0, "Couper le sectionneur général", 3.6, NOIR, "g", 600); t.texte(x, 29.6, "avant toute intervention", 3.6, NOIR, "g", 600); return t.image()


def gpu_levage(l, h, ppp):
    t = Toile(l, h, ppp); crochet(t, h * .48, h * .5, h * .84, CLAIR); x = h * 1.02; w = t.texte(x, h / 2, "LEVAGE 4 POINTS", 4.8, CLAIR, "g", espace=.04); t.texte(l - 1.5, h / 2, "720 kg", 4.8, DISCRET, "d", 600, espace=.02); return t.image()


def gpu_pneus(l, h, ppp): t = Toile(l, h, ppp); roue(t, h * .5, h / 2, h * .44, CLAIR); x = h * 1.14; t.texte(x, h * .29, "PNEUS", 3.8, DISCRET, "g", 600, espace=.08); t.texte(x, h * .71, "2,5 bar", 5.6, CLAIR, "g", espace=.03); return t.image()
def gpu_arrimage(l, h, ppp): t = Toile(l, h, ppp); arrimage(t, h * .80, h / 2, h * .92, CLAIR); t.texte(h * 1.75, h / 2, "POINT D'ARRIMAGE", 6.0, CLAIR, "g", espace=.06); return t.image()


def gpu_sortie(l, h, ppp):
    """petite légende du capot de sortie du câble, entre ses deux vis (planche A)"""
    t = Toile(l, h, ppp); x = l / 2; t.texte(x, 3.6, "SORTIE", 3.4, DISCRET, "m", 600, espace=.12); t.texte(x - 15.75, 12.0, "28 V", 5.0, CLAIR, "m"); continu(t, x - 2.65, 12.0, 6.4, .95, CLAIR); t.texte(x + 13.25, 12.0, "400 A", 5.0, CLAIR, "m"); return t.image()


def alu(X, Y): return np.stack([np.full_like(X, v) + 5 * np.sin(Y * 23.0) * np.sin(Y * 7.3 + X * .02) for v in (201, 205, 210)], -1)      # aluminium brossé clair


def gpu_plaque(l, h, ppp):
    """plaque signalétique : valeurs des planches B et C et du cahier ; le numéro de série et l'année restent vides"""
    t = Toile(l, h, ppp); t.forme(cadre(0, 0, l, h, 2.5), alu); p8 = lambda e, c: np.array([(e + c, e), (l - e - c, e), (l - e, e + c), (l - e, h - e - c), (l - e - c, h - e), (e + c, h - e), (e, h - e - c), (e, e + c)]); t.forme(p8(1.5, 7.0), NOIR, [p8(1.9, 6.85)])      # pans coupés : place des quatre vis
    e = 41.0 / (LOGO_CADRE[2] - LOGO_CADRE[0]); t.colle(logo(Toile(41.0 / e, (LOGO_CADRE[3] - LOGO_CADRE[1]), ppp, e / 25.4, LOGO_CADRE[:2])), 8.5, 4.4)
    t.texte(l - 9.5, 8.2, "GROUPE DE PARC 28 V", 3.5, NOIR, "d", espace=.03); t.texte(l - 9.5, 13.6, "GROUND POWER UNIT", 2.3, NOIR, "d", 500, espace=.10); t.forme(cadre(1.5, 18.0, l - 3, .4), NOIR)
    L = [("MODÈLE", "GPU TBM 960"), ("ENTRÉE", "400 V ~  3P+N+T  50/60 Hz  63 A"), ("SORTIE", "28 V          ±0,5 V   400 A   11,2 kW"), ("CRÊTE", "600 A"), ("MASSE", "720 kg"), ("SERVICE", "-20 °C à +50 °C   VENTILATION FORCÉE")]; p = 7.35; y = 18.4
    for i, (a, b) in enumerate(L):
        m = y + p * (i + .5); t.texte(5.5, m, a, 2.05, NOIR, "g", 500, espace=.06); t.texte(27.0, m, b, 2.55, NOIR, "g", 700, espace=.02); t.forme(cadre(1.5, y + p * (i + 1) - .1, l - 3, .2), NOIR, force=.7)
        if a == "SORTIE": continu(t, 38.2, m, 4.0, .55, NOIR)
    t.forme(cadre(24.0, 18.2, .25, p * 6 + .2), NOIR, force=.7); m = y + p * 6 + (h - 1.9 - y - p * 6) / 2
    t.texte(9.5, m, "N° DE SÉRIE", 2.05, NOIR, "g", 500, espace=.04); t.texte(75.0, m, "ANNÉE", 2.05, NOIR, "g", 500, espace=.04)
    for a, b in ((30.0, 40.0), (87.5, 27.0)): t.forme(cadre(a, m - 3.1, b, 6.2, .6), NOIR, [cadre(a + .3, m - 2.8, b - .6, 5.6, .4)]); t.forme(cadre(a + .3, m - 2.8, b - .6, 5.6, .4), hexa("#DADDE1"))
    return t.image()


DESSINS = {"gpu_logo": gpu_logo, "gpu_serie": gpu_serie, "gpu_puissance": gpu_puissance, **{n: bande(*b) for n, b in BANDES.items()},
           "gpu_ecran_attente": ecran(0), "gpu_ecran_branche": ecran(1), "gpu_ecran_service": ecran(2),
           "gpu_txt_urgence": lignes(("ARRÊT D'URGENCE", 6.0, 6.0, CLAIR)), "gpu_txt_marche": lignes(("MARCHE", 6.4, 5.5, CLAIR)), "gpu_txt_arret": lignes(("ARRÊT", 6.4, 7.0, CLAIR)), "gpu_txt_tension": lignes(("TENSION", 6.0, 4.0, CLAIR), ("DE SORTIE", 3.2, 12.5, DISCRET, 600, 0, .08)),
           "gpu_txt_lampes": lignes(("TEST LAMPES", 5.0, 4.5, CLAIR)), "gpu_txt_defaut": lignes(("DÉFAUT", 5.0, 5.6, CLAIR)), "gpu_txt_secteur": lignes(("SECTEUR", 5.0, 4.5, CLAIR)), "gpu_txt_sortie": lignes(("SORTIE", 5.0, 4.5, CLAIR)),
           "gpu_txt_voyants": lignes(("VOYANTS", 3.2, 3.5, DISCRET, 600, 0, .10)), "gpu_txt_acquitter": lignes(("ACQUITTER", 3.2, 3.5, DISCRET, 600, 0, .10)), "gpu_txt_400v": lignes(("400 V ~", 3.6, 3.5, DISCRET, 600, 0, .06)), "gpu_txt_28v": lignes(("28 VDC", 3.6, 3.5, DISCRET, 600, 0, .06)),
           "gpu_txt_mise": lignes(("MISE SOUS TENSION", 3.0, 3.5, DISCRET, 600, 0, .08)), "gpu_txt_coupure": lignes(("COUPURE DE SORTIE", 3.0, 3.5, DISCRET, 600, 0, .08)),
           **{"gpu_picto_" + g: pictogramme(g) for g in ("lampe", "defaut", "secteur", "sortie", "marche", "arret")}, "gpu_selecteur": gpu_selecteur, "gpu_crochet": gpu_crochet, "gpu_arret_haut": arc_arret("ARRÊT D'URGENCE", 4.2, False), "gpu_arret_bas": arc_arret("TOURNER POUR RÉARMER", 2.8, True),
           "gpu_triangle": gpu_triangle, "gpu_arrivee": gpu_arrivee, "gpu_txt_distance": lignes(("COMMANDE À DISTANCE", 4.6, 6.0, CLAIR, 700, 0, .06)), "gpu_txt_sectionneur": lignes(("SECTIONNEUR GÉNÉRAL", 5.6, 6.6, CLAIR, 700, 0, .06)),
           "gpu_txt_o": lignes(("O", 6.0, 4.0, CLAIR, 700, 0, 0)), "gpu_txt_i": lignes(("I", 6.0, 4.0, CLAIR, 700, 0, 0)),
           "gpu_charge": gpu_charge, "gpu_sortie": gpu_sortie, "gpu_plaque": gpu_plaque, "gpu_danger": gpu_danger, "gpu_levage": gpu_levage, "gpu_pneus": gpu_pneus, "gpu_arrimage": gpu_arrimage,
           "gpu_contacteur": lignes(("K1", 7.0, 6.0, NOIR, 700, 0, .04), ("28 VDC   400 A", 2.7, 14.5, NOIR, 700, 0, .03), ("BOBINE 24 V", 2.3, 19.8, NOIR, 600, 0, .06)),
           "gpu_filtre": lignes(("Z1", 7.0, 6.0, NOIR, 700, 0, .04), ("FILTRE RÉSEAU", 3.2, 14.6, NOIR, 700, 0, .05), ("3 x 400 V ~  50/60 Hz  63 A", 2.3, 20.6, NOIR, 600, 0, .03))}


def dessine(dossier, noms=None):
    os.makedirs(dossier, exist_ok=True); assert set(DESSINS) == set(TAILLES), set(DESSINS) ^ set(TAILLES)
    for n, f in DESSINS.items():
        if noms and n not in noms: continue
        l, h, ppp = TAILLES[n]; f(l, h, ppp).save(os.path.join(dossier, n + ".png"), compress_level=6)
