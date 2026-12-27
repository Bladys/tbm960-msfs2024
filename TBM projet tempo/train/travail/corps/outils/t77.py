# -*- coding: utf-8 -*-
"""Flanc gauche du 960 : silhouettes lues sur w51.jpg (7b222a), w55.jpg (3l95vt) et w56.jpg (gar_haut), ramenees a X, Y pour un Z donne."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo, Vue
def lecteur(n, c, demi, t=900):
    V = Vue(n, 1.0); a, b = V.px(np.array([c, (c[0], c[1] + 1, c[2])])); u = np.hypot(*(a - b)); r = demi * u; x0, y0 = int(a[0] - r), int(a[1] - r); P = Photo(n); return lambda X, Y, z: P.sur(x0 + X * 2 * r / t, y0 + Y * 2 * r / t, "Z", z)
q = lecteur("7b222a", (1.3, 16.2, 1), 1.9)
print("7b222a flanc gauche (photo) : Z -.24, .37")
for p in ((615, 194), (640, 224), (658, 274), (672, 329), (680, 339), (690, 342), (780, 344), (795, 360), (800, 500), (803, 760)): print("  ", p, *[np.round(q(*p, z), 2)[:2] for z in (-.24, .37, 1.05)])
print("7b222a, modele au meme cadrage")
for p in ((589, 94), (594, 174), (619, 264), (632, 344), (634, 384), (760, 389), (778, 480)): print("  ", p, *[np.round(q(*p, z), 2)[:2] for z in (-.24, .37, 1.05)])
q = lecteur("3l95vt", (0, 20.4, 0), 3.4)
print("3l95vt : flanc droit du fut puis gauche (photo)")
for p in ((160, 600), (160, 740), (150, 790), (130, 850), (122, 895), (785, 850), (795, 870), (805, 895)): print("  ", p, *[np.round(q(*p, z), 2)[:2] for z in (-.24, .37)])
q = lecteur("gar_haut", (1.2, 18.6, .6), 2.6)
print("gar_haut flanc gauche (photo)")
for p in ((712, 0), (690, 130), (665, 260), (640, 390), (612, 520), (612, 560), (620, 620), (635, 675), (690, 690), (730, 780), (755, 890)): print("  ", p, *[np.round(q(*p, z), 2)[:2] for z in (-.24, .37)])
print("gar_haut, modele")
for p in ((733, 0), (700, 200), (660, 420), (630, 600), (622, 680), (625, 770), (655, 780)): print("  ", p, *[np.round(q(*p, z), 2)[:2] for z in (-.24, .37)])
