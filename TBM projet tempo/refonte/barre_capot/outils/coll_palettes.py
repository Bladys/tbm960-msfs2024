# -*- coding: utf-8 -*-
"""bl coll_palettes.py <moteur1.blend> [images] : chaque palette de loquet contre tout le reste (parties fixes, porte, barre), en mouvement. Pouces."""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import vue_bc, bpy, numpy as np
from mathutils.bvhtree import BVHTree
IN = .0254; a = sys.argv[sys.argv.index("--") + 1:]; IM = [float(x) for x in (a[1] if len(a) > 1 else "0,2,4,6,8,20,40,70,86,100").split(",")]; bpy.ops.wm.open_mainfile(filepath=a[0])


def tri(o):
    me = o.data; me.calc_loop_triangles(); X = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", X); X = X.reshape(-1, 3); T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", T); M = np.array(o.matrix_world); return (X @ M[:3, :3].T + M[:3, 3]) / IN, T.reshape(-1, 3)


P = {o.name: tri(o) for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons)}
def os_(n):
    k = "G" if "_G" in n else "D"; return n if n.startswith(("PALETTE_", "TIRANT_", "TIGE_")) else "PORTE_" + k if n.startswith(("PORTE_", "FERRURE_TIRANT", "VIS_PORTE")) else None
for i in IM:
    Q = {}
    for n, (X, T) in P.items():
        if os_(n): M = np.array(vue_bc.pose_os(os_(n), i)); X = (X * IN @ M[:3, :3].T + M[:3, 3]) / IN
        Q[n] = (X, T, X.min(0), X.max(0))
    for n in [n for n in Q if n.startswith("PALETTE_")]:
        X, T, lo, hi = Q[n]; b = BVHTree.FromPolygons(X.tolist(), T.tolist()); L = []
        for m, (Y, U, l2, h2) in Q.items():
            if m == n or (lo > h2).any() or (l2 > hi).any(): continue
            g = ((Y[U].max(1) > lo) & (Y[U].min(1) < hi)).all(1)
            if g.any():
                c = b.overlap(BVHTree.FromPolygons(Y.tolist(), U[g].tolist()))
                if c: L.append("%s %d" % (m, len(c)))
        print("image %5.1f  %-13s %s" % (i, n, ", ".join(L) or "libre"), flush=True)
