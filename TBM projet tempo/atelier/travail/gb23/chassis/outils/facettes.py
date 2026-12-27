# aretes vives d'angle faible (facettes visibles sur les formes rondes) : pour chaque objet, longueur d'arete vive par tranche d'angle
import sys; sys.dont_write_bytecode = True
i = sys.argv.index("--"); import bpy, numpy as np, math
bpy.ops.wm.open_mainfile(filepath=sys.argv[i + 1]); IN = .0254
T = [(5, 25), (25, 40), (40, 55), (55, 80), (80, 181)]
print("%-30s %s" % ("longueur d'aretes vives (pouces)", "  ".join("%d-%d" % t for t in T)))
for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and o.get("module", "") == "chassis"), key=lambda o: o.name):
    me = o.data; at = me.attributes.get("sharp_edge"); v = [at.data[k].value for k in range(len(me.edges))] if at else [False] * len(me.edges); F = {}
    for p in me.polygons:
        for k in p.edge_keys: F.setdefault(k, []).append(p.normal.copy())
    S = [0.0] * len(T); L = [0.0] * len(T)
    for e in me.edges:
        n = F.get(tuple(sorted(e.vertices)), [])
        if len(n) != 2: continue
        a = math.degrees(math.acos(max(-1, min(1, n[0].dot(n[1]))))); l = (me.vertices[e.vertices[0]].co - me.vertices[e.vertices[1]].co).length / IN
        for q, (x, y) in enumerate(T):
            if x <= a < y: (S if v[e.index] else L)[q] += l
    print("%-30s %s     lisses : %s" % (o.name, "  ".join("%6.1f" % s for s in S), "  ".join("%6.1f" % s for s in L)))
