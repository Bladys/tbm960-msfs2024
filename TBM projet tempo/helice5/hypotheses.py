# -*- coding: utf-8 -*-
"""Quelle formule de trainee de pale explique les paliers mesures avec les nouvelles cles ? Points : base 4 pales (points.npy), H3 (5 pales, ks .9), K1 (candidate, CFD, au point fixe)."""
import sys, csv, glob, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
import optimise2 as o
from optimise_cfd import XU, XR, XC, kt, charge
from scipy.optimize import least_squares, brentq
R = o.R; C0 = list(o.COEF)
def pale(V, n, be, rho, pales, AR, cd0, e, ks, pw, thr, forme, C=C0, delta=1.5, pente=3.1, rat=.659):
    k = C; r = k[0] * rat * R; U = n * np.pi / 30 * r; W2 = U * U + V * V; ph = np.arctan2(V, U); al = np.radians(be + delta + k[5]) - ph
    st = 1 / (1 + np.abs(ks * al) ** pw); cl0 = pente * np.sin(al) * np.cos(al); cl = cl0 * st
    if "D" in forme: ci = cl * cl / (np.pi * AR * e)          # e au denominateur
    else: ci = cl * cl / (np.pi * AR * .5) * (e / .5)         # e en facteur
    if "0" in forme: ci = ci / st                              # la trainee induite suit la portance d'avant decrochage
    cs = np.sin(al) ** 2 * (1 - st); cd = k[2] * cd0 + k[3] * ci + k[4] * cs; q = .5 * rho * W2 * pales * R * R / AR * k[1]
    return q * (cl * np.cos(ph) - cd * np.sin(ph)) * thr, q * r * (cl * np.sin(ph) + cd * np.cos(ph)), np.degrees(al)
f = "H:/TBM 980/TBM 960/TBM projet tempo/enregistreur/fadec_K1_pas.csv"; L = list(csv.reader(open(f, encoding="utf-8"), delimiter=";")); X = np.array([[float(x) for x in r[:14]] for r in L[1:] if len(r) == len(L[0])])
P = np.array([X[np.argmin(abs(X[:, 0] - t))][[2, 3, 4, 5]] for t in (15.5, 25.5, 35.5, 45.5, 59.5)])        # couple, tours, poussee, pas
K = dict(rho=.00231, pales=5, AR=4.5, cd0=.0069, e=.70, ks=2., pw=4., thr=.971)
A = np.pi * R * R
for forme in ("D", "M"):
    print("forme", forme)
    for q, n, T, be in P:
        # air a l'entree : table CFD du point fixe (u = 1), poussee mesuree
        vi = np.sqrt(T / (2 * .00231 * A)) / kt; ve = (np.interp(1., XU, XR) + charge(vi, 1.)) * vi
        t, qq, al = pale(ve * kt, n, be, forme=forme, **K); print("  couple %5.1f %% poussee %5.0f pas %4.1f | vi %.0f air %.0f kt inc %.1f : poussee %5.0f (%+.0f %%) couple %5.1f (%+.0f %%)" % (q / 24.42, T, be, vi, ve, al, t * np.interp(1., XU, XC), 100 * (t * np.interp(1., XU, XC) / T - 1), qq / 24.42, 100 * (qq / q - 1)))
