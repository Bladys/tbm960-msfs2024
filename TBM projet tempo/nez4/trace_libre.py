# place libre autour d'un trace : distance de la ligne aux autres pieces, moins le rayon.  blender -b -P trace_libre.py -- <blend> <src> <rayon> sauf=NOM,.. "x,y,s;x,y,s;..." ["autre trace"]
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); sys.dont_write_bytecode = True; sys.path.insert(0, A[1]); import formes as FO
R = float(A[2]); sauf = [a[5:].split(",") for a in A if a.startswith("sauf=")]; sauf = sauf[0] if sauf else []; T = [a for a in A[3:] if not a.startswith("sauf=")]; ARB = {}
for o in bpy.data.objects:
    if o.type != "MESH" or any(o.name.startswith(s) for s in sauf): continue
    v = np.empty(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); v = v @ M[:3, :3].T + M[:3, 3]; h = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) / .0254
    if len(h): ARB[o.name] = BVHTree.FromPolygons([Vector(p) for p in h], [tuple(p.vertices) for p in o.data.polygons])
for t in T:
    P = np.array([[float(v) for v in q.split(",")] for q in t.split(";")]); P[:, 2] = -3.85 - P[:, 2]; L = np.array(FO.souple([np.array(p) for p in P], .25)); print("TRACE", t); D = {}
    for p in L:
        for n, b in ARB.items():
            h = b.find_nearest(Vector(p), R + 1.0)
            if h[0] is not None and (n not in D or h[3] < D[n][0]): D[n] = (h[3], p)
    for n, (d, p) in sorted(D.items(), key=lambda x: x[1][0])[:9]: print("TRACE   %-24s jeu %.2f en (%.1f, %.1f, s %.1f)" % (n, d - R, p[0], p[1], -3.85 - p[2]))
