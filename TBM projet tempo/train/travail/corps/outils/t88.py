# -*- coding: utf-8 -*-
"""Largeur du fut de la fonderie : silhouettes gauche et droite sur F et R, coupees au plan Z 0, puis croisement F-R."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, rayons as Ry
from t71 import brut
qR, qF = "R:0,20.6,-1.0:1150:90", "F:0,20.0,1.0:1150:-90"
S = {("R", "droite"): ((205, 60), (185, 130), (165, 200), (148, 265), (130, 325)), ("R", "gauche"): ((985, 340), (962, 420), (940, 500), (915, 600), (885, 700), (858, 800), (832, 900), (812, 975)),
     ("F", "droite"): ((92, 440), (85, 520), (68, 600), (45, 700), (20, 830)), ("F", "gauche"): ((985, 100), (960, 215), (925, 365), (890, 520), (850, 690), (810, 865), (782, 985))}
T = {}
for (v, c), L in S.items():
    q = qR if v == "R" else qF; print(v, c)
    for p in L:
        a = np.asarray(Ry.sur_z(v, *brut(q, *p), 0.0)); C = Ry.CAMS[v][1]; d = a - C; T.setdefault((v, c), []).append((a[1], a[0], d[0] / d[2], d[1] / d[2])); print("   ", p, "Z0 X %.2f Y %.2f   dX/dZ %.3f" % (a[0], a[1], d[0] / d[2]))
print("croisement F-R : X et Z du flanc, en supposant une arete commune aux deux silhouettes")
for c in ("droite", "gauche"):
    f, r_ = np.array(sorted(T[("F", c)])), np.array(sorted(T[("R", c)]))
    for y in (19.0, 19.5, 20.0, 20.5, 21.0, 21.5):
        if not (max(f[0, 0], r_[0, 0]) - .3 <= y <= min(f[-1, 0], r_[-1, 0]) + .3): continue
        xf, sf, xr, sr = np.interp(y, f[:, 0], f[:, 1]), np.interp(y, f[:, 0], f[:, 2]), np.interp(y, r_[:, 0], r_[:, 1]), np.interp(y, r_[:, 0], r_[:, 2]); z = (xr - xf) / (sf - sr); print("  %-7s Y %.1f : F %.2f R %.2f -> X %.2f Z %.2f ; cercle 1.82 vu a Z0 : F %.2f R %.2f" % (c, y, xf, xr, xf + sf * z, z, np.sign(xf) * 1.82 * np.hypot(1, sf), np.sign(xf) * 1.82 * np.hypot(1, sr)))
for v in "FRAB": print(v, "camera", np.round(Ry.CAMS[v][1], 2))
