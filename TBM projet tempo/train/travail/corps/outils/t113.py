# -*- coding: utf-8 -*-
"""Bord arriere des goussets : silhouette droite vue de dessus (T) portee sur le contour |X| = f(Y) releve de face ; Y et Z du bord."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from t71 import brut
np.set_printoptions(precision=2, suppress=True); S.CAMS = S.charge("sym")
G = ((13.0, 23.45, 23.80, 24.06, 24.28, 24.47, 24.65, 24.85, 25.22, 25.67, 25.90, 26.16, 26.35, 26.46), (1.87, 1.87, 1.885, 1.935, 2.00, 2.09, 2.24, 2.46, 2.93, 3.50, 3.80, 4.20, 4.72, 5.40))
FG = lambda y: np.interp(y, (20, 24.0, 24.30, 24.50, 24.65, 24.80, 25.0, 28.6), (.225, .225, .205, .215, .26, .375, .56, 3.98))
def sur_bord(q, p, s):
    c, d = S.rayon("T", brut(q, *p)); L = np.linspace(9, 20, 4000); P = c + d * L[:, None]; e = s * P[:, 0] - np.interp(P[:, 1], *G); R = []
    for i in np.nonzero(e[:-1] * e[1:] < 0)[0]: R.append(P[i] + (P[i + 1] - P[i]) * e[i] / (e[i] - e[i + 1]))
    return R
d, g = "T:-2.7,27.0,.1:1100:0", "T:2.7,27.0,.1:1100:0"
print("droite : silhouette arriere")
for p in ((240,705), (300,645), (400,545), (500,452), (600,355), (700,258), (760,195), (800,140)): print(p, [("X %.2f Y %.2f Z %.2f" % tuple(P), "avant %.2f" % FG(P[1])) for P in sur_bord(d, p, -1)], "Y25", S.sur("T", brut(d, *p), "Y", 25.0)[[0, 2]], "Y24", S.sur("T", brut(d, *p), "Y", 24.0)[[0, 2]])
print("gauche : silhouette arriere")
for p in ((750,745), (700,680), (600,545), (500,405), (400,255), (350,180), (300,95), (250,20)): print(p, [("X %.2f Y %.2f Z %.2f" % tuple(P), "avant %.2f" % FG(P[1])) for P in sur_bord(g, p, 1)], "Y25", S.sur("T", brut(g, *p), "Y", 25.0)[[0, 2]], "Y24", S.sur("T", brut(g, *p), "Y", 24.0)[[0, 2]])
