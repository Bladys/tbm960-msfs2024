# -*- coding: utf-8 -*-
"""Reglage de l'helice a cinq pales avec la formule recalee (refit.py, forme n) : table d'air CFD refaite avec cette formule, puis recherche de cd0, efficacite (multiplicateur) et thrust_scalar."""
import sys, glob, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
from refit_base import pale, R, A, kt
from entree_cfd2 import pts
from scipy.optimize import brentq, least_squares
P = np.load("H:/TBM 980/TBM 960/TBM projet tempo/helice5/refit_n.npy"); RHO0 = .0023769
def entree(Z, c):
    L = []
    for z in Z:
        rh = z[8] * 3386.39 / (287.05 * (z[7] + 273.15)) / 515.379; f = lambda V: pale(P, V, z[2], z[6], rh, c)[1] - z[4]; v0 = z[1] * kt; V = np.linspace(max(0, v0 - 30), v0 + 160, 300); F = np.array([f(v) for v in V]); i = np.where(np.diff(np.sign(F)))[0]
        if not len(i): continue
        T = max(z[5], 0); vi = .5 * (-v0 + np.sqrt(v0 * v0 + 2 * T / (rh * A))); sol = [brentq(f, V[k], V[k + 1]) for k in i]; th = [pale(P, v, z[2], z[6], rh, c)[0] for v in sol]; j = int(np.argmin(abs(np.array(th) - z[5]))); L.append((z[1], z[4] / 24.42, z[5], th[j], (sol[j] - v0) / kt, vi / kt))
    return np.array(L)
import os
F = "H:/TBM 980/TBM 960/TBM projet tempo/helice5/entree_070.npy"
if not os.path.exists(F):
    E = [entree(np.vstack([pts(m) for m in ("tenue_Rays_Essai_F3_*.csv", "decollage_Rays_Essai_F3_*.csv", "vol_Rays_Essai_F3_*.csv")]), dict(pales=4, AR=3.6, cd0=.01, e=.5, ks=1.69, pw=2., thr=1.02))]
    E.append(entree(pts("tenue_Rays_TBM_960_Complet_Sons_930_1750*.csv"), dict(pales=5, AR=4.5, cd0=.0069, e=.70, ks=2., pw=4., thr=.971))); E.append(entree(pts("tenue_Rays_Essai_J1_*.csv"), dict(pales=5, AR=4.5, cd0=.0087, e=.61, ks=3., pw=8., thr=.996))); np.save(F, np.vstack(E)); print([len(x) for x in E])
E = np.load(F); E = E[E[:, 5] > 1.5]; UU = E[:, 5] / (np.maximum(E[:, 0], 0) + E[:, 5]); RR = E[:, 4] / E[:, 5]; CC = E[:, 2] / np.maximum(E[:, 3], 1)
s0 = UU > .95; pol = np.polyfit(E[s0, 5], RR[s0], 1); charge = lambda vi, u: pol[0] * (vi - 60) * np.clip((u - .5) * 2, 0, 1)
b = np.array([0, .03, .045, .065, .09, .12, .15, .18, .22, .28, .36, .5, .7, .95, 1.001]); XU, XR, XC = [0.], [.35], [1.]
for i in range(len(b) - 1):
    m = (UU >= b[i]) & (UU < b[i + 1])
    if m.sum() > 1: XU.append(np.median(UU[m])); XR.append(np.median(RR[m] - charge(E[m, 5], UU[m]))); XC.append(np.median(CC[m]))
XU, XR, XC = map(np.array, (XU, XR, XC))
def equilibre(V, Q=None, rpm=1925., rho=RHO0, beta=None, **c):
    T = 1500. if Q else 150.
    for _ in range(80):
        v0 = V * kt; vi = .5 * (-v0 + np.sqrt(v0 * v0 + 2 * max(T, 0) / (rho * A))) / kt; u = vi / (V + vi + 1e-6); ve = (V + (np.interp(u, XU, XR) + charge(vi, u)) * vi) * kt
        if Q:
            B = np.linspace(0, 60, 61); G = pale(P, ve, rpm, B, rho, c)[1] - Q; i = np.where((G[:-1] < 0) & (G[1:] >= 0))[0]
            if not len(i): return np.nan, np.nan, np.nan
            be = brentq(lambda z: pale(P, ve, rpm, z, rho, c)[1] - Q, B[i[0]], B[i[0] + 1], xtol=1e-3)
        else: be = beta
        t, q, _ = pale(P, ve, rpm, be, rho, c); Tn = t * np.interp(u, XU, XC)
        if abs(Tn - T) < .5: break
        T = .5 * T + .5 * Tn
    return Tn, (be if Q else q), (ve / kt - V)
CIB = ((0, 15, 760, .4), (0, 37, 1590, 1), (0, 69, 2330, 1), (0, 100, 2830, 2), (30, 100, 2610, 1), (50, 100, 2440, 1), (70, 100, 2265, 1), (92, 100, 2045, 1.5), (106, 100, 1900, 1.5), (138, 100, 1600, 2), (165, 100, 1435, 1.5), (200, 100, 1240, 1.5), (228, 100, 1110, 1.5))
if __name__ == "__main__":
    print("table", np.round(np.c_[XU, XR, XC], 3).tolist(), "pente charge", pol.round(4))
    MES = ((0, 35.7, 1410), (0, 69.3, 2133), (0, 100, 2528), (30, 100, 2383), (50, 100, 2236), (70, 100, 2092), (92, 100, 1914), (106, 100, 1804), (103, 57, 1127), (138, 100, 1550), (165, 100, 1387), (228, 100, 1069))
    print("controle F3 :", " ".join("%d/%d %.0f(%+.1f%%)" % (V, q, t, 100 * t / m - 100) for V, q, m in MES for t in [equilibre(V, q * 24.42, pales=4, AR=3.6, cd0=.01, e=.5, ks=1.69, pw=2., thr=1.02)[0]]))
    k1 = dict(pales=5, AR=4.5, cd0=.0069, e=.70, ks=2., pw=4., thr=.971); j1 = dict(pales=5, AR=4.5, cd0=.0087, e=.61, ks=3., pw=8., thr=.996)
    print("controle K1 :", " ".join("%.0f(%+.1f%%)" % (t, 100 * t / m - 100) for q, m in ((19.7, 839), (43.2, 1455), (60.3, 1789), (80, 2119), (99.4, 2378)) for t in [equilibre(0, q * 24.42, **k1)[0]]), "| J1 :", " ".join("%.0f(%+.1f%%)" % (t, 100 * t / m - 100) for q, m in ((66.7, 2098), (100, 2540)) for t in [equilibre(0, q * 24.42, **j1)[0]]))
    def ec(x, fixe):
        c = dict(zip(("cd0", "e", "thr"), x)); c.update(fixe); L = []
        for V, q, m, w in CIB: t = equilibre(V, q * 24.42, **c)[0]; L.append(5. if np.isnan(t) else w * (t / m - 1) * 100 / (2 if q >= 99 else 4))
        return np.array(L)
    for ks, pw in ((1.69, 2.), (2., 4.)):
        s = least_squares(ec, [.008, .35, 1.], bounds=([.003, .05, .9], [.03, 1.2, 1.15]), args=(dict(pales=5, AR=4.5, ks=ks, pw=pw),), diff_step=.02, max_nfev=14, x_scale=[.01, .3, .1]); c = dict(zip(("cd0", "e", "thr"), s.x)); c.update(pales=5, AR=4.5, ks=ks, pw=pw); print("ks %.2f pw %.0f cout %.1f : " % (ks, pw, s.cost), {k: round(float(v), 4) for k, v in c.items()})
        print("   ", " ".join("%d/%d:%.0f(%+.1f%%)" % (V, q, t, 100 * t / m - 100) for V, q, m, w in CIB for t in [equilibre(V, q * 24.42, **c)[0]])); t, bb, d = equilibre(0, 2442, **c); print("    point fixe : calage %.1f ; ralenti pas 4.0 a 1120 tr : poussee %.0f couple %.0f" % ((bb,) + tuple(equilibre(0, None, 1120., beta=4., **c)[:2])))
