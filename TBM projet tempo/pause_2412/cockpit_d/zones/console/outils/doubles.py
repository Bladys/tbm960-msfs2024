# -*- coding: utf-8 -*-
"""doubles.py : faces paralleles a moins de 0,03 mm l'une de l'autre, avec leur place (repere de la piece). Lit pieces_0.npz."""
import sys, numpy as np, json, os
from heurts import ICI_
A = np.load(ICI_ + "brouillon/pieces_0.npz"); L = json.loads(bytes(A["__j"]).decode()); D = {}
for k, par, fins in L:
    n = A[k + "|n"]; o = np.r_[0, np.cumsum(n)]; f = A[k + "|f"]; V = A[k + "|v"]; T, F = [], []
    for z, (a, b) in enumerate(zip(o[:-1], o[1:])):
        for i in range(1, b - a - 1): T.append((f[a], f[a + i], f[a + i + 1])); F.append(z)
    T, F = np.array(T, int), np.array(F); P = V[T]; N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); S = np.linalg.norm(N, axis=1); ok = S > 1e-9; T, F, P, N, S = T[ok], F[ok], P[ok], N[ok], S[ok]; N /= S[:, None]; g = np.random.default_rng(0); w = np.vstack([[1 / 3] * 3, g.dirichlet((3, 3, 3), 6)]); lo, hi = P.min(1), P.max(1); R = []
    for i in range(len(P)):
        c = np.nonzero(((lo <= hi[i] + .03) & (hi >= lo[i] - .03)).all(1) & (np.abs(N @ N[i]) > .995) & (F != F[i]))[0]; c = c[c > i]
        if not len(c): continue
        q = w @ P[i]; a = P[c, 0]; d = np.einsum("jk,ijk->ij", N[c], q[:, None] - a[None]); e1, e2 = P[c, 1] - a, P[c, 2] - a; r = q[:, None] - a[None]; d00, d01, d11 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); d20, d21 = np.einsum("jk,ijk->ij", e1, r), np.einsum("jk,ijk->ij", e2, r); de = d00 * d11 - d01 ** 2; v = (d11 * d20 - d01 * d21) / de; u = (d00 * d21 - d01 * d20) / de; m = (np.abs(d) < .03) & (v > .01) & (u > .01) & (u + v < .99)
        for j in np.nonzero(m.any(0))[0]: R.append((i, c[j], q[m[:, j]][0]))
    if R: X = np.array([r[2] for r in R]); print(k, len(R), "paires ; exemples :", X[:: max(1, len(X) // 6)].round(1).tolist(), "matieres", {fins[A[k + "|m"][F[r[0]]]] + "/" + fins[A[k + "|m"][F[r[1]]]] for r in R}, "de", X.min(0).round(1), "a", X.max(0).round(1))
