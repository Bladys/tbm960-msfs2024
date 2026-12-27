# -*- coding: utf-8 -*-
"""controles du cable souple : longueur, sol, avion, helice"""
import sys, pickle; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]
import os; os.environ.setdefault("FAMILLE", "gpu")
import numpy as np, cotes_gpu as G, mouvement as K, mouv_gpu_cable as C
def tri_dist(P, A, B, D):
    """distance minimale de chaque point P aux triangles (A, B, D)"""
    out = np.full(len(P), 1e9)
    ab, ad = B - A, D - A; n = np.cross(ab, ad); nn = np.maximum((n * n).sum(1), 1e-18)
    for i, p in enumerate(P):
        w = p - A; g = (np.cross(ab, w) * n).sum(1) / nn; b = (np.cross(w, ad) * n).sum(1) / nn; a = 1 - b - g; d = np.abs((w * n).sum(1)) / np.sqrt(nn); ins = (a >= 0) & (b >= 0) & (g >= 0); d = np.where(ins, d, 1e9)
        for Q, E in ((A, ab), (A, ad), (B, D - B)): t = np.clip(((p - Q) * E).sum(1) / np.maximum((E * E).sum(1), 1e-18), 0, 1); d = np.minimum(d, np.linalg.norm(p - Q - t[:, None] * E, axis=1))
        out[i] = d.min()
    return out
if __name__ == "__main__":
    P0 = np.array([m[:3, 3] for m in C.OS_SOL]); F0 = C.FICHE_SOL; D0 = C.pentes(P0, C.S_OS, C.T_JONCTION, -F0[:3, 2]); u = np.linspace(0, C.S_OS[-1], 97); X = C.courbe(P0, C.S_OS, D0, u); T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = C.cotes_a_plat(T); brins = [X + s * C.ECART * N for s in (1, -1)]; lg = lambda Q: np.linalg.norm(np.diff(Q, axis=0), axis=1).sum()
    AV = pickle.load(open(W + "travail/gpu/cable/avion.pkl", "rb")); T3 = []
    for nom, q in AV.items():
        H, tri = np.asarray(q[0]), np.asarray(q[1])
        if "GPU_CABLE_PARC" in nom or len(tri) == 0: continue
        a, b, d = H[tri[:, 0]], H[tri[:, 1]], H[tri[:, 2]]; lo = np.minimum(np.minimum(a, b), d); hi = np.maximum(np.maximum(a, b), d); m = np.all((hi > [-145, -2, -95]) & (lo < [-60, 48, -20]), 1)
        if m.any(): T3.append((nom, a[m], b[m], d[m]))
    pire = {}
    for v in np.linspace(0, 1, 21):
        B = [K.deforme("CABLE", v, q) for q in brins]; axe = K.deforme("CABLE", v, X); M = C.fiche(v); al = [lg(b) / lg(q) - 1 for b, q in zip(B, brins)]; bas = min(b[:, 1].min() for b in B) - .591
        s = "v %.3f allongement axe %+.2f %% brins %+.2f %+.2f %% ; dessous %.3f" % (v, 100 * (lg(axe) / lg(X) - 1), 100 * al[0], 100 * al[1], bas); d = {}
        for n, a, b, c in T3:
            e = min(tri_dist(q[::2], a, b, c).min() for q in B) - .64; d[n] = e
            if e < pire.get(n, (9e9,))[0]: pire[n] = (e, v)
        k = min(d, key=d.get); H = G.applique(G.VERS_AVION, np.vstack(B)); h = H[np.abs(H[:, 0]) < 50, 2]; print(s, "; avion le plus proche %s %.2f in ; helice : a avion max %.1f" % (k, d[k], h.max() if len(h) else -99))
    print("plus petites distances", sorted(((round(float(e), 2), round(float(v), 2), n) for n, (e, v) in pire.items()))[:8])
