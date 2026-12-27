# -*- coding: utf-8 -*-
"""etire.py [0|1] : pour chaque finition, combien les coordonnees de texture etirent la matiere (1 = vraie grandeur), pondere par l'aire ; signale les faces a plus de 1,5 ou moins de 0,65"""
import sys, json, numpy as np
for N in [int(a) for a in sys.argv[1:]] or [0, 1]:
    P = np.load("../brouillon/pieces_%d.npz" % N); print("niveau", N)
    for k, par, fins in json.loads(bytes(P["__j"]).decode()):
        v, n, f, u, m = (P[k + "|" + c] for c in "vnfum"); o = np.r_[0, np.cumsum(n)]; i0 = o[:-1]; R = np.zeros((len(n), 3)); 
        for d in range(2, n.max()):          # eventail de triangles, par rang
            q = np.nonzero(n > d)[0]; a, b, c = i0[q], i0[q] + d - 1, i0[q] + d; E = np.stack([v[f[b]] - v[f[a]], v[f[c]] - v[f[a]]], 1); U = np.stack([u[b] - u[a], u[c] - u[a]], 1); D = np.linalg.det(U); g = np.abs(D) > 1e-9; J = np.zeros((len(q), 2, 3)); J[g] = np.linalg.solve(U[g], E[g]); s = np.linalg.svd(J, compute_uv=False); A = np.linalg.norm(np.cross(E[:, 0], E[:, 1]), axis=1) / 2; z = A > R[q, 2]; R[q[z]] = np.c_[s[z], A[z]]
        for i, fi in enumerate(fins):
            r = R[m == i]; A = r[:, 2]; b = (r[:, 0] > 1.5) | (r[:, 1] < .65)
            if A[b].sum() > 4: print("  %-15s %-18s %6.0f mm2, %5.1f %% deformes ; etirement max %.2f, min %.2f ; vers %s" % (k, fi, A.sum(), 100 * A[b].sum() / A.sum(), r[b, 0].max(), r[b, 1].min(), v[f[i0[np.nonzero(m == i)[0][b]]]][:1].round(0).tolist()))
