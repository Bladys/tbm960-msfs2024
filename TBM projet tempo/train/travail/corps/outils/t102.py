# -*- coding: utf-8 -*-
"""Bride du haut : hauteur de son arete avant sur la vue F, et bord du col, pour savoir si sa face est au niveau du sommet."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from t71 import brut
np.set_printoptions(precision=2, suppress=True); q = "F:1.8,28.2,2.8:800:-90"; t = "T:2.0,28.8,2.2:1100:0"; b = "B:2.2,28.0,2.6:1100:-90"
for nom in ("sym", "sym_libre", "tourillons_a_K"):
    S.CAMS = S.charge(nom); print("==", nom)
    print("  arete avant de la bride", [S.sur("F", brut(q, *p), "Z", z) for p, z in (((280, 305), 2.5), ((500, 345), 2.65), ((700, 380), 2.8), ((800, 405), 2.88), ((860, 470), 2.85), ((855, 545), 2.6))])
    print("  col : bord haut", [S.cyl("F", brut(q, *p), rr) for p, rr in (((20, 185), 2.05), ((100, 215), 2.05), ((200, 265), 2.05), ((20, 215), 2.07), ((60, 235), 2.07))])
    for y in (29.15, 28.95, 28.75): print("  contour de la bride vu de dessus, Y %.2f" % y, [np.round(S.sur("T", brut(t, *p), "Y", y)[[0, 2]], 2).tolist() for p in ((620, 0), (780, 205), (960, 245), (895, 440), (810, 540), (775, 700), (740, 755), (620, 772), (60, 570), (0, 470), (0, 390), (110, 285), (560, 130), (1125 - 1000, 475), (645, 660), (442, 425))])
