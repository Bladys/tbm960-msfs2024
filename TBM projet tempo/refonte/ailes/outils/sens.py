# -*- coding: utf-8 -*-
"""Coques dont les faces regardent dedans. Pour chaque groupe de faces relie : volume signe par rapport au centre de son bord (ou volume, s'il est ferme). Negatif = retourne (ou creux voulu : a juger). bl sens.py -- <mod_x.blend> [debuts de nom,…] [mini=0.002 pouces cubes]"""
import bpy, sys, collections
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); pre = tuple(A[1].split(",")) if len(A) > 1 and "=" not in A[1] else ("",)
for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(pre) and str(o.get("atlas", "")) not in "EHNLV"), key=lambda o: o.name):
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); V = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) / .0254; T = np.zeros(3 * n, int); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3)
    _, w = np.unique(np.round(V, 4), axis=0, return_inverse=True); w = w.ravel(); W = w[T]; P = list(range(w.max() + 1))
    def r(i):
        while P[i] != i: P[i] = P[P[i]]; i = P[i]
        return i
    for a, b, c in W.tolist(): P[r(a)] = r(b); P[r(b)] = r(c)
    G = collections.defaultdict(list)
    for i, t in enumerate(W): G[r(t[0])].append(i)
    X = np.zeros((w.max() + 1, 3)); X[w] = V; mauvais = []
    for g in G.values():
        t = W[g]; E = collections.Counter()
        for a, b, c in t.tolist():
            for x, y in ((a, b), (b, c), (c, a)): E[(x, y)] += 1
        bord = sorted({k for (x, y), m in E.items() if E.get((y, x), 0) == 0 for k in (x, y)}); incoh = sum(m > 1 for m in E.values()); c0 = X[bord].mean(0) if bord else X[t].mean((0, 1)); q = X[t] - c0; v = float(np.einsum("ij,ij->i", q[:, 0], np.cross(q[:, 1], q[:, 2])).sum() / 6)
        if v < -1e-7 or incoh: mauvais.append((len(g), round(v, 6), len(bord), incoh, np.round(X[t].mean((0, 1)) * [1, 1, -1], 2).tolist()))
    print("%-32s %4d groupes  retournes %3d  %s" % (o.name, len(G), len(mauvais), sorted(mauvais, reverse=True)[:5])) if mauvais else None
print("sens verifie", len(bpy.data.objects))
