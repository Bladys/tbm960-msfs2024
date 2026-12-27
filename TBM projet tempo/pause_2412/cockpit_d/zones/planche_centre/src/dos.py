# -*- coding: utf-8 -*-
"""dos.py : ou les yeux voient-ils le dos d'une face ? Lancer de rayons (numpy) sur les pieces choisies."""
import sys
sys.dont_write_bytecode = True
import essai as ES, construit as CN, numpy as np, repere as R
CN.HAUTES = False; CN.construit(); N0 = sys.argv[1:] or ["DRO_012", "DRO_012_FIXE", "DRO_012_FIXE_JOINTS", "PLANCHE_BANDEAU", "PLANCHE_DESSOUS", "PLANCHE_STRUCTURE"]
T, I = [], []
for i, n in enumerate(N0):
    o = next(q for q in ES.OBJ if q.name == n); V = o.piece.v @ o.M[:3, :3].T + o.M[:3, 3]
    for f in o.piece.f:
        for k in range(1, len(f) - 1): T.append(V[[f[0], f[k], f[k + 1]]]); I.append(i)
T, I = np.array(T), np.array(I); e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; N = np.cross(e1, e2); g = np.random.default_rng(3); Bi = np.linalg.inv(CN.B.M()); cible = np.isin(I, [k for k, n in enumerate(N0) if n.startswith("DRO_012")])
for nom, y in (("oeil", R.OEIL), ("oeil du jeu", R.OEIL_JEU), ("oeil droit", R.OEIL_DROIT)):
    y = np.asarray(y, float); A = np.linalg.norm(N, axis=1) * cible; q = g.choice(len(T), 9000, p=A / A.sum()); w = g.dirichlet((1, 1, 1), len(q)); P = np.einsum("nk,nkc->nc", w, T[q]); D = P - y; D /= np.linalg.norm(D, axis=1)[:, None]; mal = []
    for d in D:
        h = np.cross(d, e2); a = (e1 * h).sum(1); ok = np.abs(a) > 1e-12; f = np.where(ok, 1 / np.where(ok, a, 1), 0); s = y - T[:, 0]; u = f * (s * h).sum(1); k = np.cross(s, e1); v = f * (k @ d); t = f * (e2 * k).sum(1); m = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6)
        if m.any():
            j = np.where(m)[0][t[m].argmin()]
            if N[j] @ d > 0: p = y + d * t[j]; mal.append((N0[I[j]], np.round(Bi[:3, :3] @ p + Bi[:3, 3], 1).tolist()))
    print(nom, len(mal), mal[:8])
