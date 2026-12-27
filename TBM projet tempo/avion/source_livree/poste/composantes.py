# -*- coding: utf-8 -*-
"""Composantes connexes de CABINE_MESH (sommets soudes par position), en pouces dans le repere H.
python composantes.py <niveau> [zone]    ecrit travail/comp_L<q>.npz et une liste."""
import sys, os
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/allege")
import numpy as np
from gltf_np import Modele
D = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model"; ICI = os.path.dirname(os.path.abspath(__file__)); TR = os.path.join(ICI, "..", "travail"); os.makedirs(TR, exist_ok=True)

def soude(P, tol=1e-6):
    _, inv = np.unique(np.round(P / tol).astype(np.int64), axis=0, return_inverse=True); return inv.reshape(-1)

def composantes(I, n):
    """I : triangles (indices soudes) ; rend le numero de composante de chaque triangle : le plus petit sommet de la composante."""
    p = np.arange(n); I = np.asarray(I)
    while True:
        r = p[I]; m = r.min(1); q = p.copy(); np.minimum.at(q, r.ravel(), np.repeat(m, 3))
        while True:
            z = q[q]
            if (z == q).all(): break
            q = z
        if (q == p).all(): return p[I[:, 0]]
        p = q

def charge(q, noeud="CABINE_MESH", tol=1e-6):
    m = Modele("%s/TBM960_FUSELAGE_LOD%d.gltf" % (D, q))
    for n, cle, mat, X, I in m.morceaux():
        if n == noeud:
            s = soude(X, tol); J = s[I]; lab = composantes(J, s.max() + 1); u, k = np.unique(lab, return_inverse=True); return m, cle, X / .0254, I, k.reshape(-1)

if __name__ == "__main__":
    q = int(sys.argv[1]); m, cle, X, I, k = charge(q); n = k.max() + 1; print("niveau", q, "composantes", n, "triangles", len(I))
    lo, hi = np.full((n, 3), 1e9), np.full((n, 3), -1e9); T = X[I]; np.minimum.at(lo, k, T.min(1)); np.maximum.at(hi, k, T.max(1)); nt = np.bincount(k)
    np.savez(os.path.join(TR, "comp_L%d.npz" % q), k=k, lo=lo, hi=hi, nt=nt)
    f = open(os.path.join(TR, "comp_L%d.txt" % q), "w", encoding="utf-8")
    for i in np.lexsort((lo[:, 0], -hi[:, 1])): f.write("%5d %6d tri x %7.2f..%7.2f y %7.2f..%7.2f a %8.2f..%8.2f\n" % (i, nt[i], lo[i, 0], hi[i, 0], lo[i, 1], hi[i, 1], lo[i, 2], hi[i, 2]))
