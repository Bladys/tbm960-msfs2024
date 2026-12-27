# -*- coding: utf-8 -*-
"""Taches rouges et boulon bas du phare sur 7b222a, silhouette du flanc droit : lecture de w52.jpg (case haut gauche) et w51.jpg."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo, Vue
P = Photo("7b222a"); V = Vue("7b222a", 1.0)
def lecteur(c, demi, t=900):
    a, b = V.px(np.array([c, (c[0], c[1] + 1, c[2])])); u = np.hypot(*(a - b)); r = demi * u; x0, y0 = int(a[0] - r), int(a[1] - r); return lambda X, Y: (x0 + X * 2 * r / t, y0 + Y * 2 * r / t)
q = lecteur((0, 16.2, 2.4), 1.3)
print("rondelle du boulon bas : haut, centre, bas (plan Z 2.60)")
for p in ((353, 172), (353, 292), (353, 412)): print("  ", np.round(P.sur(*q(*p), "Z", 2.60), 2))
print("taches (plan Z 2.92)")
for p in ((362, 215), (375, 245), (395, 224), (352, 200)): print("  ", np.round(P.sur(*q(*p), "Z", 2.92), 2))
print("aretes de la nervure, plan Z 2.92 :", [np.round(P.sur(*q(*p), "Z", 2.92), 2)[:2].tolist() for p in ((362, 100), (513, 100), (513, 425))])
q = lecteur((-1.3, 16.2, 1), 1.9)
print("silhouette du flanc droit, plan Z 0 puis Z .3")
for p in ((352, 0), (350, 100), (340, 150), (320, 190), (302, 240), (293, 300), (290, 400), (285, 500), (285, 512), (240, 520), (200, 530), (175, 555), (162, 600), (157, 680), (152, 850)): print("  ", p, np.round(P.sur(*q(*p), "Z", 0), 2)[:2], np.round(P.sur(*q(*p), "Z", .3), 2)[:2], " corne Z 1.8 :", np.round(P.sur(*q(*p), "Z", 1.8), 2)[:2])
