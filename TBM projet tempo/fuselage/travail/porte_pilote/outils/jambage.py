# -*- coding: utf-8 -*-
"""positions e du joint tubulaire de la porte et des levres du cadre, sur n330kt_ml_pil (camera calee) ; cadre : camera ramenee dans le repere fixe par l'angle d'ouverture"""
from relief_test import *
from relief_test import _n
import cam330 as c3, cotes_fuselage as F
R = Relief(); np.set_printoptions(precision=2, suppress=True)
A, B, _ = F.AXES["PORTE_PILOTE"]; MO = F.matrice(np.array(A), np.array(B), -121.8)
def sur_d(o, d, prof, fixe=False):
    """point du rayon ou la hauteur sur la peau vaut prof"""
    if fixe: o = F.applique(MO, o[None])[0]; d = MO[:3, :3] @ d
    t = np.arange(20, 200, .1); P = o + t[:, None] * d; ok = (P[:, 0] > 15) & (P[:, 0] < 27.3) & (P[:, 1] > -14.5) & (P[:, 1] < 31) & (P[:, 2] > -148) & (P[:, 2] < -112.8); v = np.where(ok, R(P)[2] - prof, np.nan); i = np.nonzero((v[:-1] * v[1:] <= 0) & ok[1:])[0]
    if not len(i): return None
    i = i[-1] if fixe else i[0]; k = v[i] / (v[i] - v[i + 1]); return P[i] + k * (P[i + 1] - P[i])
def dit(nom, uv, prof, fixe=False):
    o, d = c3.r330(uv); P = sur_d(o, d[0], prof, fixe)
    if P is None: print("%-26s %s rate" % (nom, uv)); return
    r = [v[0] for v in R(P[None])]; print("%-26s %-12s d %5.2f : H %s  e %5.2f  s %6.1f" % (nom, uv, prof, P, r[3], abscisse(P[None])[0]))
if __name__ == "__main__":
    print("--- tube de la porte : bord interieur puis exterieur, d -.4 ; bord de tole d 0")
    for y, L in {200: (400, 470), 300: (520, 580), 400: (582, 618), 500: (598, 632), 560: (596, 636), 620: (600, 632), 700: (606, 638), 800: (622, 648), 900: (628, 658), 1000: (632, 662), 1100: (636, 668), 1200: (645, 685), 1300: (668, 700)}.items():
        dit("tube int", (L[0], y), -.45); dit("tube ext", (L[1], y), -.35)
    print("--- bord noir exterieur")
    for uv in ((640, 560), (655, 700), (668, 850), (680, 1000), (690, 1140), (697, 1250)): dit("bord", uv, -.05)
    print("--- cadre fixe : bord de peau (d 0), levres (d -.8), bord de l'habillage (d -1.7)")
    for y, L in {40: (852, 893), 200: (780, 812), 300: (745, 775), 400: (728, 757), 480: (720, 752), 560: (712, 790), 650: (712, 803), 750: (715, 803), 850: (722, 806)}.items():
        dit("peau", (L[0], y), 0.0, True); dit("habillage", (L[1], y), -1.75, True)
    for y, L in {560: (755, 775), 650: (768, 785), 750: (770, 790), 900: (782, 805), 1000: (795, 820), 1100: (810, 835), 1200: (820, 840)}.items(): dit("levres g", (L[0], y), -.95, True); dit("levres d", (L[1], y), -.95, True)
