# -*- coding: utf-8 -*-
"""Avec la CFD, l'helice voit un air deja accelere. Combien ? On retrouve la vitesse vue par les pales a partir du calage, du regime et du couple."""
import sys, glob, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
import optimise2 as o
from points import points, D
from scipy.optimize import brentq
o.COEF[:] = list(np.load("H:/TBM 980/TBM 960/TBM projet tempo/helice5/coef.npy")); kt = 1.68781; A = np.pi * o.R ** 2
P = np.vstack([p for p in (points("decollage_Rays_Essai_F3_*.csv"), points("vol_Rays_Essai_F3_*.csv"), points("tenue_Rays_Essai_F3_*.csv")) if len(p)]); P = P[(P[:, 6] > 5) & (P[:, 2] > 1700)]
R = []
for p in P:
    rho = p[8] * 3386.39 / (287.05 * (p[7] + 273.15)) / 515.379; f = lambda V: o.forces(V, p[2], p[6], rho, pales=4, AR=3.6)[1] - p[4]
    try: V = brentq(f, max(0, p[1] * kt - 40), p[1] * kt + 200)
    except ValueError: continue
    T = o.forces(V, p[2], p[6], rho, pales=4, AR=3.6)[0]; v0 = p[1] * kt; vi = .5 * (-v0 + np.sqrt(v0 * v0 + 2 * max(p[5], 0) / (rho * A))); R.append((p[1], p[4] / 24.42, p[5], T, (V - v0) / kt, vi / kt))
R = np.array(R); print(len(P), "points,", len(R), "resolus"); np.save("H:/TBM 980/TBM 960/TBM projet tempo/helice5/entree.npy", R)
print("  TAS  couple  poussee mesuree / modele a la vitesse retrouvee   surplus de vitesse vu (kt)   theorie du disque (kt)  rapport")
for a, b in ((-1, 5), (5, 20), (20, 40), (40, 60), (60, 80), (80, 100), (100, 115), (115, 130), (130, 145), (145, 170), (170, 200), (200, 230), (230, 260)):
    for q0, q1 in ((0, 20), (20, 60), (60, 85), (85, 104)):
        B = R[(R[:, 0] >= a) & (R[:, 0] < b) & (R[:, 1] >= q0) & (R[:, 1] < q1)]
        if len(B) > 2: m = B.mean(0); print("%5.0f  %5.0f   %6.0f / %6.0f     %6.1f       %6.1f     %5.2f   (%d)" % (m[0], m[1], m[2], m[3], m[4], m[5], m[4] / m[5] if m[5] > .5 else 0, len(B)))
