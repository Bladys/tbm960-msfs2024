# -*- coding: utf-8 -*-
"""Faces confondues, nulles ou tres fines dans l'essai a sec (sans Blender). confond.py [piece...]"""
import sys, pickle, numpy as np
V_ = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/"; Q = pickle.load(open(V_ + "travail/sec.pkl", "rb"))
def analyse(nom, n=40, dist=.03):
    V, F = Q["BAS", nom][:2]; V = np.asarray(V, float); T = np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)]); A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; N = np.cross(B - A, C - A); S = np.linalg.norm(N, axis=1); L = np.max([np.linalg.norm(B - A, axis=1), np.linalg.norm(C - B, axis=1), np.linalg.norm(A - C, axis=1)], 0); print("==", nom, len(T), "triangles ; nuls", int((S < 1e-5).sum()), "; fins", int((L * L / np.maximum(S / 2, 1e-9) > 60).sum())); N = N / np.maximum(S, 1e-12)[:, None]; g = np.random.default_rng(3); X = {}
    for a in range(len(T)):
        w = g.dirichlet((1, 1, 1), n); P = w @ V[T[a]]; k = np.flatnonzero((np.abs(N @ N[a]) > .995) & (np.abs(np.einsum("ij,ij->i", N, P.mean(0) - A)) < 1.0) & (np.arange(len(T)) != a))
        for j in k:
            d = np.abs((P - A[j]) @ N[j]) < dist
            if not d.any(): continue
            u, v = B[j] - A[j], C[j] - A[j]; M = np.array([[u @ u, u @ v], [u @ v, v @ v]]); de = np.linalg.det(M)
            if de < 1e-9: continue
            q = np.linalg.solve(M, np.stack([(P - A[j]) @ u, (P - A[j]) @ v])); ins = d & (q[0] > .01) & (q[1] > .01) & (q.sum(0) < .99)
            if ins.any(): X[tuple(sorted((a, int(j))))] = max(X.get(tuple(sorted((a, int(j)))), 0), int(ins.sum()))
    for (a, j), c in sorted(X.items(), key=lambda z: -z[1])[:10]: print("  ", a, j, c, "points ;", V[T[a]].mean(0).round(1).tolist(), "/", V[T[j]].mean(0).round(1).tolist(), "normale", N[a].round(2).tolist(), N[j].round(2).tolist())
for m in sys.argv[1:] or ["PAL_001", "PAL_002", "PAL_005_FIXE", "PAL_001_FIXE", "PAL_005"]: analyse(m)
