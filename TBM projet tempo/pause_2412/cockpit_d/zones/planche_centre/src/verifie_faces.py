# -*- coding: utf-8 -*-
"""verifie_faces.py : sur les formes basses, sans Blender. Faces paralleles a moins de 0,03 mm qui se recouvrent vraiment (voisines exclues), faces fines, et faces vues de dos depuis les yeux."""
import sys
sys.dont_write_bytecode = True
import essai as ES, construit as CN, numpy as np
CN.HAUTES = False; CN.construit()
if "grav" in sys.argv: ES.graves(CN); O = [o for o in ES.OBJ if o.name.endswith(("_GRAV", "_GRAVURES"))]      # les gravures entre elles
else: O = [o for o in ES.OBJ if o.ou == "BAS"]
T, I, S = [], [], []
for i, o in enumerate(O):
    V = o.piece.v @ o.M[:3, :3].T + o.M[:3, 3]
    for f in o.piece.f:
        for k in range(1, len(f) - 1): T.append(V[[f[0], f[k], f[k + 1]]]); I.append(i)
T = np.array(T) * 25.4; I = np.array(I); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A2 = np.linalg.norm(N, axis=1); g = A2 > 1e-9; T, I, N, A2 = T[g], I[g], N[g], A2[g]; N = N / A2[:, None]; lo, hi = T.min(1), T.max(1); X = {}; P0 = {}
C = np.floor(T.mean(1) / 12).astype(int); W = np.random.default_rng(0).dirichlet((1, 1, 1), 24)
ordre = np.argsort(lo[:, 0]); LO, HI, NO, TO, IO = lo[ordre], hi[ordre], N[ordre], T[ordre], I[ordre]; lmax = (hi - lo)[:, 0].max()
for a in range(len(T)):
    k0, k1 = np.searchsorted(LO[:, 0], (lo[a, 0] - lmax - .1, hi[a, 0] + .05)); q = np.arange(k0, k1); q = q[(HI[q] > lo[a] - .03).all(1) & (LO[q] < hi[a] + .03).all(1)]; q = q[np.abs(NO[q] @ N[a]) > .995]; q = q[ordre[q] > a]
    if not len(q): continue
    p = W @ T[a]
    for b in q:
        t, n = TO[b], NO[b]
        if (np.abs(t[:, None] - T[a][None]).max(2) < 1e-4).any(): continue      # un sommet commun : voisines
        h = (p - t[0]) @ n
        if np.abs(h).min() > .03: continue
        r = p - h[:, None] * n; e = np.array([np.cross(t[(k + 1) % 3] - t[k], r - t[k]) @ n for k in range(3)]); d = (e > 1e-3).all(0) & (np.abs(h) < .03)
        if d.any(): c = tuple(sorted((O[I[a]].name, O[IO[b]].name))); X[c] = X.get(c, 0) + 1; P0.setdefault(c, []).append(np.round(p[d][0], 2).tolist())
print("faces confondues qui se recouvrent :", {k: (v, P0[k][:2]) for k, v in sorted(X.items(), key=lambda z: -z[1])} or "aucune")
