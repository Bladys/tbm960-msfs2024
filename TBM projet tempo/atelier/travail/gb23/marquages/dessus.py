# -*- coding: utf-8 -*-
"""Ce que l'on voit en regardant dans une direction : carte des pieces touchees (essai, hors livraison).
blender -b --python dessus.py -- <blend> u0,u1,pas v0,v1,pas depart axe sens   (axe regarde : 0 x, 1 h, 2 a ; u et v = les deux autres axes, dans l'ordre x h a) ; mm"""
import sys, os
sys.path[:0] = [p for p in os.environ.get("PYTHONPATH", "").split(";") if p]
import chemin, famille as FA, file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); U, V = [np.arange(*map(float, a.split(","))) for a in A[1:3]]; d0, ax, se = float(A[3]), int(A[4]), int(A[5]); FILTRE = A[6].split("+") if len(A) > 6 else None
Q, F, N = [], [], []; k = 0
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or (FILTRE and not any(o.name.startswith(f) for f in FILTRE)): continue
    B = np.array(o.matrix_world); P = np.array([v.co for v in o.data.vertices]) @ B[:3, :3].T + B[:3, 3]; P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1) * 1000; F += [[k + v for v in p.vertices] for p in o.data.polygons]; N += [o.name] * len(o.data.polygons); Q += P.tolist(); k += len(P)
T = BVHTree.FromPolygons(Q, F); reste = [i for i in range(3) if i != ax]; L = {}; dr = [0, 0, 0]; dr[ax] = -se
print("        " + "".join("%6.0f" % u for u in U))
for v in V[::-1]:
    t = "%7.0f " % v
    for u in U:
        p = [0, 0, 0]; p[reste[0]], p[reste[1]], p[ax] = u, v, d0; h = T.ray_cast(Vector(p), Vector(dr), 2000)
        if h[0] is None: t += "     ."; continue
        n = N[h[2]]; c = L.setdefault(n, chr(65 + len(L)) if len(L) < 26 else chr(71 + len(L))); t += "%5.0f%s" % (h[0][ax], c)
    print(t)
print({v: k for k, v in L.items()})
