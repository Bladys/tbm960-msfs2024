# bl ombre.py <fus1.blend>   qui fait de l'ombre au panneau garni de l'escalier et au bas du dossier arriere ?
import bpy, sys, collections, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); T = []; nom = []; V = []; k = 0
for o in bpy.data.objects:
    if o.type != "MESH" or not len(o.data.polygons): continue
    M = o.matrix_world; V += [M @ v.co for v in o.data.vertices]
    for p in o.data.polygons: T.append([i + k for i in p.vertices]); nom.append(o.name)
    k += len(o.data.vertices)
B = BVHTree.FromPolygons(V, T); rng = np.random.default_rng(1); print("echelle", max(v.length for v in V))
def sonde(n, cond, lib):
    o = bpy.data.objects[n]; c = collections.Counter(); m = collections.defaultdict(list); u = 0; e = 1 / o.matrix_world.to_scale()[0]
    for p in o.data.polygons:
        q = o.matrix_world @ p.center; nn = (o.matrix_world.to_3x3() @ p.normal).normalized()
        if not cond(q, nn, p): continue
        u += 1
        for _ in range(24):
            d = Vector(rng.normal(size=3)).normalized(); d = d if d @ nn > 0 else -d; d = (d + nn).normalized(); r = B.ray_cast(q + nn * L * 2e-4, d, L * .3)
            if r[0] is not None: c[nom[r[2]]] += 1; m[nom[r[2]]].append(r[3] / L)
            else: c["(libre)"] += 1
    print(lib, u, "faces :", [(a, b, "%.1f mm" % (1000 * np.median(m[a])) if a in m else "") for a, b in c.most_common(7)])
S_ = [v for v in bpy.data.objects["CABINE_ACCOUDOIR_CENTRAL"].data.vertices]; h = max(v.co.z for v in S_) - min(v.co.z for v in S_); L = h / .371 if h > 1 else 1.0; print("unites par metre", L)
P = [p for p in bpy.data.objects["ESC_MARCHE_BAS_DESSOUS"].data.polygons]; print("aires", len(P))
for a in ("ESC_MARCHE_BAS_DESSOUS", "ESC_MARCHE_MI_DESSOUS"): sonde(a, lambda q, n, p: abs(n.x) > .8, a)
sonde("CABINE_SIEGES_ARRIERE", lambda q, n, p: .03 < q.x / L < .16 and -.08 < q.z / L < .06 and q.y / L > 5.82 and n.y < -.4, "bas de dossier")
