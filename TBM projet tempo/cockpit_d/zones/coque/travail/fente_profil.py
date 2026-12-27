# -*- coding: utf-8 -*-
"""fente_profil.py : dans le repere du contour (e vers le montant, d profondeur), place de la garniture de porte fermee a chaque profondeur, et de son passage quand la porte s'ouvre"""
import numpy as np, sys; sys.dont_write_bytecode = True
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage")
from noyau import sad, peau
import porte
import cotes_fuselage as F
P = np.load("porte_coin.npz"); L = porte.Levre()
def pts(T, pas=.1):
    o = []
    for t in T:
        l = max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[0]), np.linalg.norm(t[2] - t[1])); n = min(int(l / pas) + 1, 80); i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); g = i + j <= n; a, b = i[g] / n, j[g] / n; o.append(t[0] + np.outer(a, t[1] - t[0]) + np.outer(b, t[2] - t[0]))
    return np.concatenate(o)
cad = lambda T: T[(T[:, :, 1].max(1) > 14) & (T[:, :, 2].max(1) > -143)]
G = {n: pts(cad(P[n + "|v"][P[n + "|t"]]), .15 if "GARN" in n else .3) for n in ("PP_GARNITURE_HAUT", "PP_PENE_AV", "PP_PENE_HAUT", "PP_GACHES")}
U = np.array([.24, .30, .335, .38, .42, .46, .54, .62, .70, .78, .86, .94, 1.0, 1.1, 1.3, 1.5]); X = peau(*porte.B_PP(U, 0).T, 0); k = np.floor(L.place(X)).astype(int) % L.n
A, B, w = F.AXES["PORTE_PILOTE"]
def rep(i):
    c = L.P[k[i]]; h = lambda e, d: peau(*np.array([[*(L.c[k[i]] + L.o[k[i]] * e), d]]).T)[0]; a, b, o = h(0, -2.6), h(.5, -2.6), h(0, -1.6); w = b - a; w /= np.linalg.norm(w); n = o - a; n -= (n @ w) * w; n /= np.linalg.norm(n); return a, w, n
REP = [rep(i) for i in range(len(U))]
def vue(Q, i): a, w, n = REP[i]; t = np.cross(w, n); m = np.abs((Q - a) @ t) < .12; q = Q[m] - a; return q @ w, q @ n - 2.6
import time; T0 = time.time(); print({n: len(g) for n, g in G.items()}, flush=True)
if __name__ == "__main__":
    for i, u in enumerate(U):
        e, d = vue(G["PP_GARNITURE_HAUT"][np.abs(G["PP_GARNITURE_HAUT"] - X[i]).max(1) < 6], i); r = []
        for z in np.arange(-3.3, -1.4, .2): m = np.abs(d - z) < .07; r.append("%.2f" % e[m].max() if m.any() else " -- ")
        print("U %.2f y %.1f s %.1f  e garniture a d -3.3..-1.5 :" % (u, X[i, 1], L.s[k[i]]), " ".join(r), flush=True)
    for n in ("PP_GACHES", "PP_PENE_AV", "PP_PENE_HAUT"):
        for i, u in enumerate(U):
            e, d = vue(G[n][np.abs(G[n] - X[i]).max(1) < 4], i)
            if len(e): print(n, "U %.2f e %.2f/%.2f d %.2f/%.2f" % (u, e.min(), e.max(), d.min(), d.max()))
    print("ouverture : e maxi de la garniture entre d -3.3 et -2.2")
    for an in (0, 1, 2, 4, 7, 12, 20):
        M = F.matrice(A, B, an * np.sign(w)); r = []
        for i in (2, 4, 6, 8, 10, 12):
            g = G["PP_GARNITURE_HAUT"]; g = g[np.abs(g - X[i]).max(1) < 5]; e, d = vue(F.applique(M, g), i); m = (d < -2.2) & (d > -3.3); r.append("%.2f" % e[m].max() if m.any() else " -- ")
        print(an, r, flush=True)
