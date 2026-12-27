# -*- coding: utf-8 -*-
"""compte les triangles de chaque morceau (corps detache) des objets nommes : bl morceaux.py x.blend sortie.txt nom1,nom2"""
import bpy, sys, numpy as np, collections
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a.pop(0)); out = open(a[0], "w", encoding="utf-8"); IN = .0254
for nom in a[1].split(","):
    o = bpy.data.objects.get(nom)
    if not o: out.write("absent %s\n" % nom); continue
    m = o.data; co = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get("co", co); co = co.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1] / IN
    k = np.unique(np.round(co * 1e4).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); p = np.arange(k.max() + 1)
    def r(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for f in m.polygons:
        v = [r(k[i]) for i in f.vertices]
        for w in v[1:]: p[r(w)] = r(v[0])
    G = collections.defaultdict(list)
    for f in m.polygons: G[r(k[f.vertices[0]])].append(f)
    L = []
    for g in G.values():
        t = sum(len(f.vertices) - 2 for f in g); v = np.array(sorted({i for f in g for i in f.vertices})); c = co[v]; mats = collections.Counter(m.materials[f.material_index].name for f in g); L.append((t, len(g), c.min(0), c.max(0), ",".join(mats)))
    L.sort(key=lambda q: -q[0]); out.write("== %s %d tri %d morceaux\n" % (nom, sum(q[0] for q in L), len(L)))
    for t, n, b, c, s in L[:26]: out.write("  %5d tri  min %s max %s  %s\n" % (t, np.round(b, 2).tolist(), np.round(c, 2).tolist(), s[:60]))
out.close()
