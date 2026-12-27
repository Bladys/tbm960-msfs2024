# -*- coding: utf-8 -*-
"""triangles et arêtes ouvertes par objet : bl compte.py <blend> [DEBUT]"""
import sys, bpy, collections
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); s = 0; L = []
for o in bpy.data.objects:
    if o.type != "MESH" or (len(A) > 1 and not o.name.startswith(A[1])): continue
    n = sum(len(p.vertices) - 2 for p in o.data.polygons); s += n; E = collections.Counter(tuple(sorted(k)) for p in o.data.polygons for k in p.edge_keys); ouv = [k for k, v in E.items() if v == 1]; L.append((n, o.name, len(ouv), o))
for n, nom, k, o in sorted(L, key=lambda q: -q[0]): print("%5d  %-28s ouvertes %d" % (n, nom, k))
print("TOTAL", s)
for n, nom, k, o in L:
    if nom == "CAR_CHARNIERE_MOBILE":
        E = collections.Counter(tuple(sorted(q)) for p in o.data.polygons for q in p.edge_keys)
        for q in [q for q, v in E.items() if v == 1][:8]: print([tuple(round(c * 1000, 1) for c in o.data.vertices[i].co) for i in q])
