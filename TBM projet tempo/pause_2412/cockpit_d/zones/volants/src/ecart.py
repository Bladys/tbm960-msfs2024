# -*- coding: utf-8 -*-
"""Ecart signe (mm, + = la forme haute depasse) entre la grille basse et la forme haute, par rang."""
import pickle, numpy as np
from scipy.spatial import cKDTree
V_ = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/"
z = np.load(V_ + "travail/haute.npz"); g = np.load(V_ + "travail/grille_bas.npz"); A = g["A"].astype(float); pil, nez = g["pil"].astype(float), g["nez"].astype(float)
def surf(G, boucle):
    G = np.asarray(G, float); H = np.concatenate([G, G[:, :1]], 1) if boucle else G; a = np.gradient(H, axis=0); b = np.gradient(H, axis=1); n = np.cross(b, a); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12; return H.reshape(-1, 3), n.reshape(-1, 3)
P, N = [], []
for k, b in (("cuir0", 1), ("bague", 1), ("pil", 0), ("nez", 0), ("corps", 1)): p, n = surf(z[k], b); P.append(p); N.append(n)
P, N = np.vstack(P), np.vstack(N); T = cKDTree(P)
def signe(X, n0=None):
    d, i = T.query(X); return d, i
def rang(X):                                              # normale sortante approchee : du centre du rang
    c = X.mean(0); d, i = T.query(X); r = np.linalg.norm(P[i] - c, axis=1) - np.linalg.norm(X - c, axis=1); return r
if __name__ == "__main__":
    print("formes hautes :", {k: z[k].shape for k in z.files}); print("rangs de A :", A.shape)
    for i in range(len(A)):
        r = rang(A[i, :-1]); s = ""
        if i < len(A) - 1: m = (A[i, :-1] + A[i + 1, :-1]) / 2; q = rang(m); s = " ; entre rangs %+.2f (%+.2f a %+.2f)" % (q.mean(), q.min(), q.max())
        m = (A[i, :-1] + A[i, 1:]) / 2; t = rang(m); print("rang %2d  x %.0f y %.0f : sommets %+.2f (%+.2f a %+.2f) ; milieux %+.2f (max %+.2f)%s" % (i, *A[i].mean(0)[:2], r.mean(), r.min(), r.max(), t.mean(), t.max(), s))
