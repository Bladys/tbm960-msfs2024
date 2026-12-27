# -*- coding: utf-8 -*-
"""bords.py : bords libres des formes basses, une piece et ses joints reunis ; ou sont-ils (z local, mm) ? Un bord libre visible serait un trou."""
import sys
sys.dont_write_bytecode = True
import essai as ES, construit as CN, numpy as np
CN.HAUTES = False; CN.construit(); G = {}
for o in ES.OBJ:
    if o.ou == "BAS" and not o.get("copie"): G.setdefault(o.name.replace("_JOINTS", ""), []).append(o)
for n, L in G.items():
    if n.endswith(("_VERRE", "_LUM")) or "_LUM_" in n: continue
    V, F = [], []; k = 0
    for o in L: V.append(o.piece.v); F += [tuple(i + k for i in f) for f in o.piece.f]; k += len(o.piece.v)
    V = np.vstack(V); _, q = np.unique(np.round(V * 2e3).astype(int), axis=0, return_inverse=True); q = q.ravel(); E = {}
    for f in F:
        f = [q[i] for i in f]; f = [a for i, a in enumerate(f) if a != f[i - 1]]
        for a, b in zip(f, f[1:] + f[:1]): E.setdefault((min(a, b), max(a, b)), []).append(a < b)
    W = np.zeros((q.max() + 1, 3)); W[q] = V; l = [e for e, s in E.items() if len(s) == 1]; m = sum(len(s) > 2 for s in E.values()); r = sum(len(s) == 2 and s[0] == s[1] for s in E.values()); Z = {}
    for a, b in l: z = "%.1f" % ((W[a, 2] + W[b, 2]) / 2); d = Z.setdefault(z, [0, 0.0, W[a, :2].round(1).tolist()]); d[0] += 1; d[1] += float(np.linalg.norm(W[a] - W[b]))
    print("%-18s libres %3d, a plus de deux faces %d, sens contraire %d ; par hauteur : %s" % (n, len(l), m, r, {z: (d[0], round(d[1], 1), d[2]) for z, d in sorted(Z.items(), key=lambda t: float(t[0]))} if len(Z) < 14 else len(Z)))
