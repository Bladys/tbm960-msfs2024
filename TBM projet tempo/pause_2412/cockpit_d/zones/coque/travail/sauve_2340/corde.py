# -*- coding: utf-8 -*-
"""corde.py : ecart (mm) entre la forme basse et la vraie surface, par nappe, et par intervalle en U et en V"""
import exporte, noyau, numpy as np, sys
from noyau import unit
def ecart(n, k=4):
    U, V = n.U, n.V; fu = np.arange(k) / k + .5 / k; m, l = len(U) - 1, len(V) - 1; uu = (U[:-1, None] + np.diff(U)[:, None] * fu).ravel(); vv = (V[:-1, None] + np.diff(V)[:, None] * fu).ravel(); X = n.surface(uu, vv, False).reshape(m, k, l, k, 3); P = n.surface(U, V, False); a, b, c, d = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]; s, t = fu[:, None], fu[None, :]
    def tri(p, q, r, x): N = np.cross(q - p, r - p); N = N / (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12); return np.abs(((x - p) * N).sum(-1))
    X = np.moveaxis(X, 2, 1); e = lambda y: y[:, :, None, None]; D1 = tri(e(a), e(b), e(c), X); D2 = tri(e(a), e(c), e(d), X); g = (s >= t)[None, None]; D = np.where(g, D1, D2)
    for i0, i1, j0, j1 in n.trous: D[i0:i1, j0:j1] = 0
    return D.max((2, 3)) * 25.4
if __name__ == "__main__":
    exporte.tout(); L = []
    for n in noyau.NAPPES:
        if getattr(n, "haut_seul", False) or n.sym or not hasattr(n, "f"): continue
        E = ecart(n); L.append((E.max(), n, E))
    L.sort(key=lambda x: -x[0]); print(sum(n.tris for n in noyau.NAPPES))
    for m, n, E in L[:26]: print("%6.2f mm  moyenne %.2f  %-18s %-22s %5d tri  U %s | V %s" % (m, E.mean(), n.noeud, n.ile, n.tris, np.round(E.max(1), 1).tolist()[:44], np.round(E.max(0), 1).tolist()))
