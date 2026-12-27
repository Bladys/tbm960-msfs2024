# -*- coding: utf-8 -*-
"""Cinq pales AVEC la CFD : l'air vu par l'helice est V + r.vi (table tiree de entree.npy), la poussee du modele est corrigee de 1 + .08.u^.45. Cherche les reglages qui donnent la poussee voulue du point fixe au palier."""
import sys, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
import optimise2 as o
from scipy.optimize import least_squares, brentq
o.COEF[:] = list(np.load("H:/TBM 980/TBM 960/TBM projet tempo/helice5/coef.npy")); kt = 1.68781; A = np.pi * o.R ** 2; RHO0 = .0023769
R = np.load("H:/TBM 980/TBM 960/TBM projet tempo/helice5/entree.npy"); R = R[R[:, 5] > 1.5]; UU = R[:, 5] / (np.maximum(R[:, 0], 0) + R[:, 5]); RR = R[:, 4] / R[:, 5]; CC = R[:, 2] / np.maximum(R[:, 3], 1)
charge = lambda vi, u: .0095 * (vi - 60) * np.clip((u - .5) * 2, 0, 1)
b = np.array([0, .03, .045, .065, .09, .12, .15, .18, .22, .28, .36, .5, .7, .95, 1.001]); XU, XR, XC = [0.], [.35], [1.]
for i in range(len(b) - 1):
    m = (UU >= b[i]) & (UU < b[i + 1])
    if m.sum() > 1: XU.append(np.median(UU[m])); XR.append(np.median(RR[m] - charge(R[m, 5], UU[m]))); XC.append(np.median(CC[m]))
XU, XR, XC = map(np.array, (XU, XR, XC))
def equilibre(V, Q=None, rpm=1925., rho=RHO0, beta=None, **k):
    """couple Q donne (lb.ft) : cherche le calage ; ou calage beta donne : rend le couple"""
    T = 1500. if Q else 150.
    for _ in range(80):
        v0 = V * kt; vi = .5 * (-v0 + np.sqrt(v0 * v0 + 2 * max(T, 0) / (rho * A))) / kt; u = vi / (V + vi + 1e-6); ve = (V + (np.interp(u, XU, XR) + charge(vi, u)) * vi) * kt
        if Q:
            B = np.linspace(0, 60, 61); G = o.forces(ve, rpm, B, rho, **k)[1] - Q; i = np.where((G[:-1] < 0) & (G[1:] >= 0))[0]
            if not len(i): return np.nan, np.nan, np.nan
            x, y = B[i[0]], B[i[0] + 1]; be = brentq(lambda z: o.forces(ve, rpm, z, rho, **k)[1] - Q, x, y, xtol=1e-3)
        else: be = beta
        t, q, _ = o.forces(ve, rpm, be, rho, **k); Tn = t * np.interp(u, XU, XC)
        if abs(Tn - T) < .5: break
        T = .5 * T + .5 * Tn
    return Tn, (be if Q else q), (ve / kt - V)
MES = ((0, 35.7, 1410), (0, 69.3, 2133), (0, 100, 2528), (30, 100, 2383), (50, 100, 2236), (70, 100, 2092), (92, 100, 1914), (106, 100, 1804), (103, 57, 1127), (138, 100, 1550), (135, 30, 499), (165, 100, 1387), (228, 100, 1069), (183, 40, 507), (180, 75, 1011))
CIB = ((0, 15, 760, .4), (0, 37, 1590, 1), (0, 69, 2330, 1), (0, 100, 2830, 2), (30, 100, 2610, 1), (50, 100, 2440, 1), (70, 100, 2265, 1), (92, 100, 2045, 1.5), (106, 100, 1900, 1.5), (138, 100, 1600, 2), (165, 100, 1435, 1.5), (200, 100, 1240, 1.5), (228, 100, 1110, 2), (103, 57, 1165, 1), (135, 30, 512, 1), (183, 40, 523, 1), (180, 75, 1045, 1))
if __name__ == "__main__":
    print("table d'entree", np.round(np.c_[XU, XR, XC], 3).tolist()); print("controle, 4 pales actuelles : V couple poussee | mesure")
    for V, q, m in MES: t, be, d = equilibre(V, q * 24.42, pales=4, AR=3.6); print("  %4d %5.0f  %6.0f | %5d  %+.1f %%  calage %.1f, air ajoute %.1f kt" % (V, q, t, m, 100 * t / m - 100, be, d))
    print("ralenti 4 pales, calage .1, 1168 tr :", np.round(equilibre(0, None, 1168., beta=.1, pales=4, AR=3.6), 1))
