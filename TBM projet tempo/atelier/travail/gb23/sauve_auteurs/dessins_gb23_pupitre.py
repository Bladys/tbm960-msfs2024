# -*- coding: utf-8 -*-
"""Dessins des étiquettes du pupitre du groupe de parc Guinault GB2/3 : dessine(dossier) écrit les images gb23_*.png (Pillow, hors de Blender).

Rien n'est recopié : le logo est retracé par ses sommets et ses courbes, mesurés sur la planche du modèle fourni ; les textes sont composés avec Bahnschrift (type DIN) et Arial (chiffres des cadrans), les échelles sont calculées.
Chaque forme est dessinée quatre fois plus grande puis réduite ; fond transparent : seules les encres sont posées sur la pièce.
Tailles, définition, places des cadrans et des boutons : mouv_gb23_pupitre (une seule table pour le dessin, la pièce et l'aiguille).
Repère des dessins : millimètres, x vers la droite, y vers le bas ; sur la face, x = u et y = H_FACE - v."""
import os, math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ND
import cotes_gb23 as G
import mouv_gb23_pupitre as K


def hexa(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


BLANC, FILET, ARDOISE, GRIS_BLEU, BLEU, NUIT, JAUNE, NOIR, ROUGE, VERT, GRIS = (hexa(c) for c in ("#EDF1F5", "#BECAD6", "#46546A", "#A3B4C6", "#243454", "#0B1118", "#FFCE05", "#14181E", "#CF2A20", "#1FA556", "#B4B8B9"))


# ================================================================== outils de tracé
def bezier(p0, p1, p2, p3, n=16): p0, p1, p2, p3 = (np.asarray(p, float) for p in (p0, p1, p2, p3)); t = np.linspace(0, 1, n + 1)[:, None]; return (1 - t) ** 3 * p0 + 3 * t * (1 - t) ** 2 * p1 + 3 * t * t * (1 - t) * p2 + t ** 3 * p3
def rond(x, y, r, n=72, a0=0.0, a1=360.0): t = np.radians(np.linspace(a0, a1, n + 1)); return np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1)
def anneau(x, y, r0, r1, a0, a1, n=40): return np.concatenate([rond(x, y, r1, n, a0, a1), rond(x, y, r0, n, a1, a0)])      # secteur d'anneau
def cadre(x0, y0, x1, y1, r=0.0):
    if r <= 0: return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)
    return np.concatenate([rond(x1 - r, y0 + r, r, 10, -90, 0), rond(x1 - r, y1 - r, r, 10, 0, 90), rond(x0 + r, y1 - r, r, 10, 90, 180), rond(x0 + r, y0 + r, r, 10, 180, 270)])


class Toile:
    """Dessin de l x h millimètres à ppmm points par millimètre ; o : coordonnées du coin haut gauche. Couleur prémultipliée et couverture, formes posées l'une sur l'autre."""
    def __init__(s, l, h, ppmm, o=(0.0, 0.0), E=4): s.k, s.o, s.E = ppmm, np.array(o, float), E; s.W, s.H = round(l * ppmm), round(h * ppmm); s.l, s.h = l, h; s.c = np.zeros((s.H, s.W, 3), np.float32); s.a = np.zeros((s.H, s.W), np.float32)

    def _pose(s, m, x0, y0, couleur, force=1.0):
        """m : masque agrandi E fois dont le coin tombe sur le point (x0, y0) de l'image"""
        M = np.asarray(m.reduce(s.E), np.float32) / 255 * force; h, l = M.shape; ax, ay, bx, by = max(0, x0), max(0, y0), min(s.W, x0 + l), min(s.H, y0 + h)
        if bx <= ax or by <= ay: return
        M = M[ay - y0:by - y0, ax - x0:bx - x0]; z = (slice(ay, by), slice(ax, bx)); s.c[z] = couleur * M[..., None] + s.c[z] * (1 - M[..., None]); s.a[z] = M + s.a[z] * (1 - M)

    def forme(s, pleins, couleur, creux=(), force=1.0):
        pleins = [pleins] if isinstance(pleins, np.ndarray) else pleins; P = [(np.asarray(p, float) - s.o) * s.k for p in pleins]; Q = [(np.asarray(p, float) - s.o) * s.k for p in creux]; T = np.concatenate(P); x0, y0 = (np.floor(T.min(0)) - 1).astype(int); l, h = (np.ceil(T.max(0)) + 2).astype(int) - (x0, y0)
        m = Image.new("L", (int(l) * s.E, int(h) * s.E), 0); d = ImageDraw.Draw(m)
        for L, v in ((P, 255), (Q, 0)):
            for p in L: d.polygon([tuple(q) for q in (p - (x0, y0)) * s.E - .5], fill=v)
        s._pose(m, int(x0), int(y0), couleur, force); return s

    def trait(s, P, ep, couleur, ferme=False, force=1.0):
        P = np.asarray(P, float); P = np.vstack([P, P[:1]]) if ferme else P; L = []
        for a, b in zip(P[:-1], P[1:]):
            d = b - a; n = np.hypot(*d)
            if n > 1e-9: v = np.array([-d[1], d[0]]) / n * ep / 2; e = d / n * (ep / 2 if ferme else 0); L.append(np.array([a - e + v, b + e + v, b + e - v, a - e - v]))
        return s.forme(L, couleur, force=force)

    def masque_texte(s, t, haut, gras, large, espace, largeur, arial):
        """masque du texte à l'échelle E, ligne de base en y = base ; rend (masque, marge à gauche, base, largeur)"""
        f = police(round(haut * s.k * s.E / (R_ARIAL if arial else R_CAP)), gras, large, arial); e = espace * haut * s.k * s.E; L = sum(f.getlength(c) for c in t) + e * (len(t) - 1) if e else f.getlength(t); hc = haut * s.k * s.E; g = round(.4 * hc); base = round(1.5 * hc)
        m = Image.new("L", (math.ceil(L) + 2 * g, round(2.1 * hc)), 0); d = ImageDraw.Draw(m); x = g
        if e:
            for c in t: d.text((x, base), c, font=f, fill=255, anchor="ls"); x += f.getlength(c) + e
        else: d.text((x, base), t, font=f, fill=255, anchor="ls")
        b = m.getbbox(); g, L = b[0], b[2] - b[0]                                 # largeur vraie de l'encre
        if largeur: r = largeur * s.k * s.E / L; m = m.resize((round(m.width * r), m.height), Image.LANCZOS); g, L = g * r, L * r
        return m, g, base, L

    def texte(s, x, y, t, haut, couleur, ancre="m", gras=700, large=100, espace=0.0, largeur=None, arial=False, force=1.0):
        """haut : hauteur des capitales ; y : milieu des capitales ; largeur : le mot est élargi ou resserré pour la tenir. Rend la largeur en mm."""
        E = s.E; m, g, base, L = s.masque_texte(t, haut, gras, large, espace, largeur, arial); X = (x - s.o[0]) * s.k * E - dict(g=0, m=.5, d=1)[ancre] * L; Yb = (y + haut / 2 - s.o[1]) * s.k * E
        if X < -1 or X + L > s.W * E + 1 or Yb > s.H * E + 1 or Yb - haut * s.k * E < -1: raise SystemExit("texte coupé par le bord : " + t)
        px, py = round(X - g), round(Yb - base); x0, y0 = px // E - 1, py // E - 1; T = Image.new("L", ((m.width // E + 4) * E, (m.height // E + 4) * E), 0); T.paste(m, (px - x0 * E, py - y0 * E)); s._pose(T, x0, y0, couleur, force); return L / E / s.k

    def arc(s, cx, cy, r, milieu, t, haut, couleur, dehors=True, gras=700, espace=.08, etire=1.0):
        """texte posé sur un cercle de rayon r (milieu des capitales), centré sur l'angle milieu (degrés depuis le haut, sens horaire) ; dehors : tête des lettres vers l'extérieur"""
        E = 4; f = police(round(haut * s.k * E / R_CAP), gras, 100, False); A = [f.getlength(c) * etire / E / s.k + espace * haut for c in t]; tot = sum(A) - espace * haut; sens = 1 if dehors else -1; x = -tot / 2
        for c, l in zip(t, A):
            w = l - espace * haut; th = math.radians(milieu) + sens * (x + w / 2) / r; x += l
            if c == " ": continue
            H = round(haut * s.k * E); q = Image.new("L", (6 * H, 6 * H), 0); ImageDraw.Draw(q).text((3 * H, 3.5 * H), c, font=f, fill=255, anchor="ms"); a = math.degrees(th) + (0 if dehors else 180)
            if etire != 1: q = q.resize((round(6 * H * etire), 6 * H), Image.LANCZOS)
            q = q.rotate(-a, Image.BICUBIC, expand=False, center=(q.width / 2, 3 * H)); X = (cx + r * math.sin(th) - s.o[0]) * s.k * E - q.width / 2; Y = (cy - r * math.cos(th) - s.o[1]) * s.k * E - 3 * H
            px, py = round(X), round(Y); x0, y0 = px // E - 1, py // E - 1; T = Image.new("L", ((q.width // E + 4) * E, (q.height // E + 4) * E), 0); T.paste(q, (px - x0 * E, py - y0 * E)); s._pose(T, x0, y0, couleur)

    def image(s):
        a = np.clip(s.a, 0, 1); C = s.c / np.maximum(a, 1e-4)[..., None]; plein = a > .02
        if plein.any() and not plein.all(): ix = ND.distance_transform_edt(~plein, return_distances=False, return_indices=True); C = C[tuple(ix)]      # couleur étalée sous la transparence : pas de liseré sombre
        return Image.fromarray(np.dstack([np.clip(C + .5, 0, 255), np.clip(a * 255 + .5, 0, 255)]).astype(np.uint8), "RGBA")


@lru_cache(None)
def police(taille, gras=700, large=100, arial=False):
    if arial: return ImageFont.truetype("C:/Windows/Fonts/arial.ttf", taille)
    f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", taille); f.set_variation_by_axes([gras, large]); return f


R_CAP, R_ARIAL = (-police(2000, arial=a).getbbox("H", anchor="ls")[1] / 2000.0 for a in (False, True))

# ================================================================== logo : sommets et courbes mesurés sur la planche du modèle fourni (points de l'image agrandie deux fois), y vers le bas
_q = lambda x0, y0, x1, y1: np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def _crochet(xd, y0, y1, xb, yi0, yi1, xg, xi, xc, xci, kh, kv, khi, kvi):
    """grand C du G : barre haute jusqu'à xd, barre basse jusqu'à xb, dos en xg, creux en xi ; xc, xci : début des courbes ; k* : longueurs des poignées"""
    ym, yn = (y0 + y1) / 2, (yi0 + yi1) / 2
    return np.concatenate([[(xd, y0), (xd, yi0)], bezier((xci, yi0), (xci - khi, yi0), (xi, yn - kvi), (xi, yn)), bezier((xi, yn), (xi, yn + kvi), (xci - khi, yi1), (xci, yi1)), [(xb, yi1), (xb, y1)], bezier((xc, y1), (xc - kh, y1), (xg, ym + kv), (xg, ym)), bezier((xg, ym), (xg, ym - kv), (xc - kh, y0), (xc, y0))])


def _u(x): return np.concatenate([[(x, 1000), (x + 43, 1000)], bezier((x + 43, 1075), (x + 43, 1103), (x + 53, 1111), (x + 84, 1111)), [(x + 162, 1111), (x + 162, 1000), (x + 205, 1000), (x + 205, 1156)], bezier((x + 84, 1156), (x + 28, 1156), (x, 1130), (x, 1075))])


LOGO_G = [_crochet(1358, 74, 780, 864, 230, 624, 372, 528, 664.8, 658.9, 212.6, 253.6, 109.6, 142.9), np.array([(946, 334), (1372, 334), (1372, 780), (1214, 780), (1214, 491), (946, 491)], float)]
LOGO_MOT = ([_crochet(346, 932, 1156, 195, 981, 1107, 44, 92, 135.6, 135.6, 66.5, 78.8, 36.8, 46.1), np.array([(220, 1014), (351, 1014), (351, 1156), (302, 1156), (302, 1065), (220, 1065)], float), _u(385), _u(1200), _q(626, 936, 669, 978), _q(626, 1000, 669, 1156), _q(1443, 932, 1487, 1156),
             np.concatenate([[(705, 1156), (705, 999)], bezier((828, 999), (884, 999), (912, 1025), (912, 1080)), [(912, 1156), (869, 1156)], bezier((869, 1080), (869, 1051), (859, 1043), (828, 1043)), [(749, 1043), (749, 1156)]]),
             np.concatenate([[(1170, 999), (1170, 1156)], bezier((1020, 1156), (968, 1156), (946, 1130), (946, 1078)), bezier((946, 1078), (946, 1025), (968, 999), (1020, 999))]),
             np.concatenate([[(1548, 953), (1591, 953), (1591, 1000), (1700, 1000), (1700, 1042), (1591, 1042)], bezier((1591, 1075), (1591, 1103), (1600, 1111), (1630, 1111)), [(1700, 1111), (1700, 1156)], bezier((1630, 1156), (1574, 1156), (1548, 1130), (1548, 1075)), [(1548, 1042), (1534, 1042), (1534, 1000), (1548, 1000)]])],
            [np.concatenate([[(1126, 1111), (1126, 1043)], bezier((1020, 1043), (997, 1043), (989, 1052), (989, 1078)), bezier((989, 1078), (989, 1103), (997, 1111), (1020, 1111))])])
CADRE_G, CADRE_MOT = (372, 74, 1372, 780), (44, 932, 1700, 1156)


def logo(t, quoi, x, y, haut, couleur):
    """pose le G ou le mot, coin haut gauche en (x, y), de hauteur haut ; rend sa largeur"""
    (pleins, creux), b = ((LOGO_G, []), CADRE_G) if quoi == "G" else (LOGO_MOT, CADRE_MOT); k = haut / (b[3] - b[1]); f = lambda P: (np.asarray(P, float) - (b[0], b[1])) * k + (x, y)
    t.forme([f(p) for p in pleins], couleur, [f(p) for p in creux]); return (b[2] - b[0]) * k


# ================================================================== les images
def toile(nom, o=(0.0, 0.0)): l, h, p = K.TAILLES[nom]; return Toile(l, h, p, o)


def triangle(t, x, y, l, h, fond=JAUNE):
    """triangle d'avertissement à l'éclair : pointe en haut en (x, y)"""
    t.forme(np.array([(x, y), (x + l / 2, y + h), (x - l / 2, y + h)]), fond); e = np.array([(.03, .30), (.30, .30), (.12, .53), (.27, .53), (-.26, .89), (-.07, .62), (-.27, .62)]) * (.5 * l, h); t.forme(e + (x, y), NOIR)


def face():
    H, L = G.H_FACE, K.LIGNES; t = toile("gb23_face", (K.MARGE, K.MARGE)); y = lambda v: H - v; (u0, u1), (v0, v1), um, vm, (b0, b1) = L["u"], L["v"], L["u_mil"], L["v_mil"], L["u_bas"]
    t.trait(cadre(4.9, y(H - 4.9), G.L_FACE - 4.9, y(4.9), 2.0), 1.3, ARDOISE, True); t.forme(cadre(20.4, y(162.2), 134.8, y(119.6)), NUIT)
    for P in ([(u0, y(vm)), (u1, y(vm))], [(um, y(vm)), (um, y(v1))], *[[(b, y(v0)), (b, y(vm))] for b in (b0, b1)]): t.trait(P, .5, FILET)
    t.trait(cadre(u0, y(v1), u1, y(v0)), .5, FILET, True)
    # marque, désignation, danger électrique
    t.forme(cadre(17.3, y(233.2), 140.3, y(208.5)), BLEU); hg, hm = 15.4, 10.9; lg, lm = hg * 1000 / 706, hm * 1656 / 224; x = (17.3 + 140.3 - lg - lm - 7.5) / 2; yc = y((233.2 + 208.5) / 2); logo(t, "G", x, yc - hg / 2, hg, BLANC); logo(t, "mot", x + lg + 7.5, yc - hm / 2 + .6, hm, BLANC)
    t.texte(21.8, y(198.6), "GB2/3", 6.6, BLANC, "g", largeur=36.9); t.texte(134.6, y(197.6), "GROUND POWER UNIT", 4.7, GRIS_BLEU, "d", 600, largeur=68.0); t.trait([(21.7, y(189.3)), (135.5, y(189.3))], .5, FILET)
    triangle(t, 33.2, y(186.4), 21.8, 17.2); t.texte(50.2, y(181.3), "WARNING", 5.1, BLANC, "g", largeur=36.0); t.texte(50.3, y(172.7), "ELECTRICAL HAZARD", 4.1, BLANC, "g", largeur=76.4)
    # protection et réarmement
    r = G.BOUTON_RESET; t.trait(cadre(20.4, y(162.2), 134.8, y(119.6)), .45, ARDOISE * 1.35, True); t.trait([(89.7, y(159.4)), (89.7, y(122.4))], .45, ARDOISE * 1.35); t.texte(25.9, y(156.0), "PROTECTION", 4.2, GRIS_BLEU, "g", 600, largeur=44.6)
    for m, v, l in zip(("VOLTAGE", "FREQUENCY", "OVERLOAD"), K.VOYANTS_P["v"], (26.9, 34.6, 30.8)): t.texte(38.5, y(v), m, 3.9, BLANC, "g", largeur=l)
    t.texte(r["u"], y(r["v"] + 16.4), "RESET", 4.0, BLANC, largeur=21.4)
    # contacteurs
    for b, x0, x1, m, l, n in ((G.BOUTON_DC, 17.6, 86.7, "28 VDC", 40.8, "DC"), (G.BOUTON_AC, 198.0, 273.4, "400 Hz", 44.2, "AC")):
        t.forme(cadre(x0, y(107.0), x1, y(92.6)), BLEU); t.texte((x0 + x1) / 2, y(99.8), m, 7.2, BLANC, largeur=l); c = b["u"]; vo = (92.6 + b["v"] + 20.0) / 2      # bande 3 mm plus bas que sur le modèle fourni : la barre du couvercle la cachait à un opérateur debout
        t.texte(c - 20.7, y(vo), n, 4.3, BLANC, "g", largeur=9.4); t.texte(c + 20.7, y(vo), "OUTPUT", 4.3, BLANC, "d", largeur=27.2); t.texte(c, y(b["v"] - 20.0 - 6.4), "CONTACTOR", 4.3, BLANC, largeur=41.8)
    # marque au centre
    c = (b0 + b1) / 2; hg, hm = 23.6, 8.7; logo(t, "G", c - hg * 500 / 706, y(96.0), hg, BLANC); logo(t, "mot", c - hm * 828 / 224, y(65.4), hm, BLANC); t.texte(c, y(49.3), "GROUND POWER", 4.3, GRIS_BLEU, gras=600, largeur=57.5); t.trait([(c - 37, y(38.1)), (c + 37, y(38.1))], .5, FILET); t.texte(c, y(29.0), "GB2/3", 4.7, BLANC, largeur=28.8)
    return t


def cadran(nom):
    """échelle à arc calculée : 0 à gauche, fin à droite, balayage et pivot de mouv_gb23_pupitre"""
    q = K.CADRANS[nom]; F = K.FENETRE; t = toile("gb23_cadran_" + nom.lower(), (-F / 2, -F / 2)); px, py = K.PIVOT[0], -K.PIVOT[1]; R = K.R_ECHELLE; a, b = q["echelle"]; ang = lambda v: K.angle(K.part(nom, v))
    P = lambda th, r: (px + r * math.sin(math.radians(th)), py - r * math.cos(math.radians(th)))
    for z, c, r0, r1 in ((q["rouge"], ROUGE, R - 2.3, R + .2), (q["vert"], VERT, R - 2.3, R + .2)):
        if z: t.forme(anneau(px, py, r0, r1, ang(z[0]) - 90, ang(z[1]) - 90), c)
    n = round((b - a) / q["grand"]) * q["petits"]
    for i in range(n + 1):
        th = -K.DEMI + 2 * K.DEMI * i / n; g = i % q["petits"] == 0; m = q["petits"] % 2 == 0 and i % (q["petits"] // 2) == 0; t.trait([P(th, R + .2), P(th, R - (4.0 if g else 2.9 if m else 2.2))], .52 if g else .2, NOIR)
        if g: v = a + (b - a) * i / n; s = "%d" % round(v); x, y = P(th, R + 3.25 + .35 * (len(s) - 1) * abs(math.sin(math.radians(th))) * 2); t.texte(x, y, s, 2.75, NOIR, arial=True)
    t.trait(rond(px, py, R + .1, 60, -90 - K.DEMI, -90 + K.DEMI), .22, NOIR)
    t.texte(0, -4.0, q["lettre"], 5.7, NOIR, largeur=None if q["lettre"] == "Hz" else 8.2); t.texte(0, 1.9, q["legende"], 1.9, NOIR, gras=600, largeur=13.8 if nom != "HZ" else 13.0); t.forme(cadre(-12.4, 15.2, 12.4, 19.0), GRIS); t.texte(0, 17.1, "MOVING COIL", 1.85, NOIR * 1.6, gras=600, espace=.42, largeur=22.0)
    return t


def bandeau():
    l, h, p = K.TAILLES["gb23_pup_bandeau"]; am, hm = sum(K.BANDEAU["a"]) / 2, sum(K.BANDEAU["h"]) / 2; t = toile("gb23_pup_bandeau", (am - l / 2, -hm - h / 2)); c = G.CLE; y = lambda v: -v; a0, h0 = c["a"], c["h"]
    t.trait(cadre(am - l / 2 + 1.2, y(hm + h / 2 - 1.2), am + l / 2 - 1.2, y(hm - h / 2 + 1.2), 2.0), .9, ARDOISE, True)
    for th, m, dx, dy in ((-45, "OFF", -5.4, 1.2), (0, "ON", 0, 1.4), (45, "START", 7.6, 1.2)):
        s, k = math.sin(math.radians(th)), math.cos(math.radians(th)); t.trait([(a0 + 15.8 * s, y(h0 + 15.8 * k)), (a0 + 19.2 * s, y(h0 + 19.2 * k))], .8, BLANC); t.texte(a0 + 21 * s + dx, y(h0 + 21 * k + dy), m, 3.7, BLANC)
    t.trait(rond(a0, y(h0), 15.8, 40, -135, -45), .5, BLANC); [t.texte(a0 - 51.0, y(h0 + d), m, 4.0, GRIS_BLEU, gras=600, largeur=l) for m, d, l in (("ENGINE", 3.6, 23.0), ("START", -3.6, 19.0))]
    q = K.PRISE_AUX; t.texte(q["a"], y(q["h"] + 25.0), "28 V AUX", 3.6, BLANC, largeur=24.0); t.texte(q["a"], y(q["h"] - 26.0), "10 A MAX", 3.4, GRIS_BLEU, gras=600)
    q = G.HORAMETRE; t.texte(q["a"], y(q["h"] + 25.0), "ENGINE HOURS", 3.6, BLANC, largeur=37.0); q = K.DISJONCTEUR; t.texte(q["a"], y(q["h"] + 25.0), "BREAKER", 3.6, BLANC, largeur=24.0); t.texte(q["a"], y(q["h"] - 26.0), "28 V 10 A", 3.4, GRIS_BLEU, gras=600)
    return t


def horametre():
    """six tambours : cinq noirs à chiffres blancs, le dernier (dixièmes) blanc à chiffre rouge ; ombre des tambours en haut et en bas"""
    t = toile("gb23_horametre"); l, h, p = K.TAILLES["gb23_horametre"]; w = l / 6
    for i, c in enumerate("001846"): d = i == 5; t.forme(cadre(i * w + .18, 0, (i + 1) * w - .18, h), BLANC * .93 if d else NOIR * .8); t.texte((i + .5) * w, h / 2, c, 2.75, ROUGE if d else BLANC, gras=600)
    return t


def arret():
    """deux fois EMERGENCY STOP sur l'anneau jaune : en bas lisible par l'opérateur, en haut par-dessus la tête"""
    l, h, p = K.TAILLES["gb23_pup_arret"]; t = toile("gb23_pup_arret", (-l / 2, -h / 2)); [t.arc(0, 0, 34.2, m, "EMERGENCY STOP", 4.3, NOIR, d, espace=.16, etire=1.12) for m, d in ((0, True), (180, False))]; [t.forme(rond(34.2 * s, 0, .9, 24), NOIR) for s in (-1, 1)]; return t


def fleches():
    """deux flèches courbes : tourner à droite pour déverrouiller"""
    l, h, p = K.TAILLES["gb23_pup_fleches"]; t = toile("gb23_pup_fleches", (-l / 2, -h / 2)); r, e = 10.6, 1.25
    for d in (0, 180):
        a0, a1 = d - 160, d - 48; t.forme(anneau(0, 0, r - e, r + e, a0, a1), BLANC); u = math.radians(a1 + 27); P = [((r + x) * math.cos(math.radians(a1)), (r + x) * math.sin(math.radians(a1))) for x in (-3.1, 3.1)] + [(r * math.cos(u), r * math.sin(u))]; t.forme(np.array(P), BLANC)
    return t


def plaque():
    """mode d'emploi en six lignes, encre noire et bleue sur aluminium"""
    l, h, p = K.TAILLES["gb23_pup_plaque"]; t = toile("gb23_pup_plaque"); t.trait(cadre(1.0, 1.0, l - 1.0, h - 1.0, 1.5), .45, BLEU, True); t.forme(cadre(1.0, 1.0, l - 1.0, 11.2, 1.5), BLEU); x = 4.5; x += logo(t, "G", x, 3.1, 5.9, BLANC) + 2.6; logo(t, "mot", x, 4.1, 4.2, BLANC); t.texte(l - 4.5, 6.1, "OPERATING INSTRUCTIONS", 3.3, BLANC, "d", 600, largeur=57.0)
    for i, m in enumerate(("CHECK FUEL, OIL LEVEL AND CABLE", "START ENGINE: KEY TO START, THEN ON", "CHECK 28 V AND 400 Hz IN GREEN ZONE", "PLUG CABLE INTO AIRCRAFT", "PRESS DC OUTPUT OR AC OUTPUT", "BEFORE UNPLUGGING: CONTACTOR OFF")):
        y = 15.9 + 6.45 * i; t.forme(rond(6.4, y, 2.3, 40), BLEU); t.texte(6.4, y, str(i + 1), 2.7, BLANC); t.texte(11.2, y, m, 3.35, NOIR, "g", 600)
    return t


def dessine(dossier):
    I = {"gb23_face": face, "gb23_pup_bandeau": bandeau, "gb23_horametre": horametre, "gb23_pup_arret": arret, "gb23_pup_fleches": fleches, "gb23_pup_plaque": plaque, **{"gb23_cadran_" + k.lower(): (lambda k=k: cadran(k)) for k in K.CADRANS}}
    for n, f in I.items(): i = f().image(); i.save(os.path.join(dossier, n + ".png"), compress_level=6); print("   ", n, i.size)
