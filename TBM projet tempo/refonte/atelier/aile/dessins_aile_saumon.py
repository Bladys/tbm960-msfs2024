# -*- coding: utf-8 -*-
"""Marquages de l'aile, module « saumon » : « TBM » noir et « 960 » rouge des deux faces du winglet.
dessine(dossier) écrit logo_winglet_tbm.png et logo_winglet_960.png (Pillow, hors de Blender), fond transparent.
Lettres larges penchées redessinées point par point (contours à coins arrondis) ; proportions relevées sur F-HAHF : lettres penchées de 24 degrés, mot long de 8,8 fois sa hauteur."""
import os, math
from PIL import Image, ImageDraw
MARGE = .30                                                                      # marge transparente tout autour (hauteurs de lettre) : la decalcomanie s'arrete dedans, l'etiquette voisine de la planche ne deborde plus de loin
PENTE, LARG, HAUT, PX, E = .44, 9.264 + 2 * MARGE, 1.04 + 2 * MARGE, 150, 4                              # pente des lettres ; toile du mot TBM en hauteurs de lettre ; points par hauteur de lettre ; suréchantillonnage
LARG_960 = 10.28 + 2 * MARGE; X_960 = -.528 - MARGE                                                  # toile du nombre et son début dans le repère du mot. Les deux toiles sont centrées à 4,612 hauteurs : c'est le point qui tombe au même endroit vu de gauche et vu de droite (F-HAHF, N961PG), donc celui qui reste en place quand l'aile droite retourne l'image
NOIR, ROUGE = (17, 17, 19), (178, 26, 40)


def arrondi(P):
    """contour [(x, y, rayon)] -> points, coins arrondis"""
    Q = []; n = len(P)
    for i, (x, y, r) in enumerate(P):
        if r <= 0: Q.append((x, y)); continue
        a, b = P[i - 1], P[(i + 1) % n]; ua, ub = (a[0] - x, a[1] - y), (b[0] - x, b[1] - y); la, lb = math.hypot(*ua), math.hypot(*ub); ua, ub = (ua[0] / la, ua[1] / la), (ub[0] / lb, ub[1] / lb); t = min(r, .49 * la, .49 * lb); A, B = (x + ua[0] * t, y + ua[1] * t), (x + ub[0] * t, y + ub[1] * t)
        Q += [((1 - k) ** 2 * A[0] + 2 * k * (1 - k) * (x + .20 * (ua[0] + ub[0]) * t * 0) + k * k * B[0], (1 - k) ** 2 * A[1] + 2 * k * (1 - k) * y + k * k * B[1]) for k in [j / 10 for j in range(11)]]
    return Q


def cadre(x0, y0, x1, y1, r):                                                    # r : un rayon ou quatre (bas gauche, bas droit, haut droit, haut gauche)
    r = r if isinstance(r, tuple) else (r,) * 4; return [(x0, y0, r[0]), (x1, y0, r[1]), (x1, y1, r[2]), (x0, y1, r[3])]


# lettres dans leur repère droit, hauteur 1 : (pleins, vides)
T = ([cadre(0, .70, 2.73, 1, 0), cadre(1.15, 0, 1.58, .75, 0)], [])
B = ([[(0, 0, 0), (2.62, 0, .26), (2.62, .46, .14), (2.50, .50, 0), (2.66, .54, .14), (2.66, 1, .26), (0, 1, 0)]], [cadre(.34, .265, 2.20, .405, (0, .07, .07, 0)), cadre(.34, .595, 2.22, .735, (0, .07, .07, 0))])
M = ([[(0, 0, 0), (0, 1, .20), (1.22, 1, .10), (1.325, .92, 0), (1.43, 1, .10), (2.65, 1, .38), (2.65, 0, 0), (2.23, 0, 0), (2.23, .70, .18), (1.54, .70, .18), (1.54, 0, 0), (1.11, 0, 0), (1.11, .70, .18), (.42, .70, .18), (.42, 0, 0)]], [])
NEUF = ([cadre(0, .40, 1.2, 1, (.24, .1, .28, .24)), [(0, 0, 0), (1.2, 0, .26), (1.2, .68, 0), (1.005, .68, 0), (1.005, .185, .10), (0, .185, 0)]], [cadre(.195, .585, 1.005, .815, (.09, .09, .11, .09))])
SIX = ([[(1.2 - x, 1 - y, r) for x, y, r in C] for C in NEUF[0]], [[(1.2 - x, 1 - y, r) for x, y, r in C] for C in NEUF[1]])
ZERO = ([cadre(0, 0, 1.13, 1, (.34, .20, .34, .20))], [cadre(.195, .19, .935, .81, (.18, .07, .18, .07))])


def image(lettres, larg, x0, teinte):
    """lettres : [(dessin, abscisse)] ; image RGBA teinte unie, transparence = dessin"""
    k = PX * E; W, H = round(larg * PX) * E, round(HAUT * PX) * E; m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); pose = lambda C, a: [((x + a + PENTE * y - x0) * k, H - (y + (HAUT - 1) / 2) * k) for x, y in arrondi(C)]
    for (pleins, vides), a in lettres:
        for C in pleins: d.polygon(pose(C, a), fill=255)
        for C in vides: d.polygon(pose(C, a), fill=0)
    m = m.resize((W // E, H // E), Image.LANCZOS); i = Image.new("RGBA", m.size, teinte + (0,)); i.putalpha(m); return i


def dessine(dossier):
    image([(T, -.32), (B, 2.69), (M, 5.72)], LARG, -.02 - MARGE, NOIR).save(os.path.join(dossier, "logo_winglet_tbm.png"))
    image([(NEUF, 5.22), (SIX, 6.70), (ZERO, 8.17)], LARG_960, X_960, ROUGE).save(os.path.join(dossier, "logo_winglet_960.png"))
