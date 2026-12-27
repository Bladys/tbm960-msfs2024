# -*- coding: utf-8 -*-
"""Ce qui depasse du grand bac par dehors (essai, hors livraison) : rayons venus de l'exterieur, vers chaque tole ; toute piece CAB_ touchee avant la tole, a moins de 6 mm, est un percement."""
import sys, os
sys.path[:0] = [p for p in os.environ.get("PYTHONPATH", "").split(";") if p]
import chemin, famille as FA, file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); T = {}
def lit(o):
    B = np.array(o.matrix_world); P = np.array([v.co for v in o.data.vertices]) @ B[:3, :3].T + B[:3, 3]; return np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1) * 1000, [tuple(p.vertices) for p in o.data.polygons]
for tole in ("CAR_BAC", "CAR_BAC_G"):
    P, F = lit(bpy.data.objects[tole]); b = BVHTree.FromPolygons(P.tolist(), F); c0 = P.mean(0)
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.name.startswith("CAB_"): continue
        Q, G = lit(o); lo, hi = P.min(0) - 5, P.max(0) + 5
        if (Q.max(0) < lo).any() or (Q.min(0) > hi).any(): continue
        q = BVHTree.FromPolygons(Q.tolist(), G); S = []
        for f in F:                                                              # points de chaque face de la tole, tournee vers l'exterieur
            p = P[list(f)]; n = np.cross(p[1] - p[0], p[2] - p[0]); s = np.linalg.norm(n)
            if s < 400: continue
            n /= s; r = np.random.default_rng(3); w = r.dirichlet(np.ones(len(p)), int(min(4000, s / 12)))
            for x in w @ p:
                h = q.ray_cast(Vector(x + n * 6), Vector(-n), 6.0)
                if h[0] is not None:
                    if n[1] < .5 and b.ray_cast(Vector(x + n * .3), Vector(n), 1000)[0] is None: S.append(np.r_[x, 6 - h[3], n])      # rien devant : face exterieure
        if S: S = np.array(S); print("%-20s sort de %-10s : %3d points, jusqu'a %.1f mm dehors ; x %.0f..%.0f h %.0f..%.0f a %.0f..%.0f ; normales %s" % (o.name, tole, len(S), S[:, 3].max(), S[:, 0].min(), S[:, 0].max(), S[:, 1].min(), S[:, 1].max(), S[:, 2].min(), S[:, 2].max(), np.unique(S[:, 4:].round(1), axis=0).tolist()[:4]))
