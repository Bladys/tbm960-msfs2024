# -*- coding: utf-8 -*-
"""Vitesse d'air ajoutee par la CFD devant l'helice, du point fixe au palier : retrouvee par le couple, puis mise en loi f(vi/V)."""
import sys, glob, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
import optimise2 as o
from points import lis, D
from scipy.optimize import brentq, least_squares
o.COEF[:] = list(np.load("H:/TBM 980/TBM 960/TBM projet tempo/helice5/coef.npy")); kt = 1.68781; A = np.pi * o.R ** 2
def pts(motif, pas=.5):
    P = []
    for f in sorted(glob.glob(D + motif)):
        a = lis(f); t = a[:, 0]
        for x in np.arange(t[0] + 1, t[-1] - 1, pas):
            B = a[(t > x - .25) & (t < x + .25)]
            if len(B) < 4: continue
            s = B.std(0)
            if s[2] > 6 or s[4] > 25 or s[5] > 90 or s[6] > .4 or B[:, 2].mean() < 1700 or B[:, 6].mean() < 5: continue
            P.append(B.mean(0))
    return np.array(P)
def entree(P):
    R = []
    for p in P:
        rho = p[8] * 3386.39 / (287.05 * (p[7] + 273.15)) / 515.379; f = lambda V: o.forces(V, p[2], p[6], rho, pales=4, AR=3.6)[1] - p[4]; v0 = p[1] * kt
        V = np.linspace(max(0, v0 - 30), v0 + 160, 400); F = np.array([f(v) for v in V]); i = np.where(np.diff(np.sign(F)))[0]
        if not len(i): continue
        T = max(p[5], 0); vi = .5 * (-v0 + np.sqrt(v0 * v0 + 2 * T / (rho * A))); sol = [brentq(f, V[k], V[k + 1]) for k in i]; th = [o.forces(v, p[2], p[6], rho, pales=4, AR=3.6)[0] for v in sol]; j = int(np.argmin(abs(np.array(th) - p[5]))); R.append((p[1], p[4] / 24.42, p[5], th[j], (sol[j] - v0) / kt, vi / kt, p[2], p[6], rho))
    return np.array(R)
if __name__ == "__main__":
    P = np.vstack([pts(m) for m in ("tenue_Rays_Essai_F3_*.csv", "decollage_Rays_Essai_F3_*.csv", "vol_Rays_Essai_F3_*.csv")]); R = entree(P); print(len(P), "points", len(R), "resolus"); np.save("H:/TBM 980/TBM 960/TBM projet tempo/helice5/entree.npy", R)
    print("  TAS  couple  poussee mesuree / modele    surplus vu (kt)   theorie du disque (kt)  rapport")
    for a, b in ((-1, 1), (1, 20), (20, 40), (40, 60), (60, 80), (80, 100), (100, 115), (115, 145), (145, 200), (200, 260)):
        for q0, q1 in ((5, 25), (25, 45), (45, 62), (62, 80), (80, 97), (97, 104)):
            B = R[(R[:, 0] >= a) & (R[:, 0] < b) & (R[:, 1] >= q0) & (R[:, 1] < q1)]
            if len(B) > 1: m = B.mean(0); print("%5.0f  %5.0f   %6.0f / %6.0f     %6.1f       %6.1f     %5.2f   (%d)" % (m[0], m[1], m[2], m[3], m[4], m[5], m[4] / m[5] if m[5] > .5 else 0, len(B)))
