# -*- coding: utf-8 -*-
"""plus petite distance entre chaque pièce du moteur (et du châssis, du câble) et l'intérieur de mon capot, au repos et pendant l'ouverture : bl jeu_moteur.py <blend>"""
import sys, os; sys.path[:0] = [os.environ["FD"], os.environ["CO"]]
import bpy, numpy as np, cotes_gb23 as G
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
def lit(o):
    me = o.data; c = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", c); w = np.array(o.matrix_world); c = c.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.empty(3 * len(me.loop_triangles), np.int64); me.loop_triangles.foreach_get("vertices", t); return c, t.reshape(-1, 3)
O = {o.name: lit(o) for o in bpy.data.objects if o.type == "MESH"}; CAP = [n for n in O if n in ("CAR_CAPOT", "CAR_CAPOT_MOUSSE", "CAR_CAPOT_RAIDISSEURS", "CAR_CAPOT_AGRAFES", "CAR_CAPOT_GARNITURE", "CAR_VERIN_PATTE_MOBILE")]
B = {n: BVHTree.FromPolygons(O[n][0].tolist(), O[n][1].tolist()) for n in CAP}
def densifie(c, t):      # sommets, milieux d'arêtes et centres des triangles
    p = c[t]; return np.concatenate([c, (p[:, 0] + p[:, 1]) / 2, (p[:, 1] + p[:, 2]) / 2, (p[:, 0] + p[:, 2]) / 2, p.mean(1)])
R = {}
for e in (0, .12, .15, .2, .3, .45, .6, .8, 1.0):
    M = np.linalg.inv(G.matrice(*G.CHARNIERE_CAPOT, G.angle_capot(dict(capot=e))))
    for n, (c, t) in O.items():
        if not n.startswith("MOT_") or not len(t): continue
        q = densifie(c, t) @ M[:3, :3].T + M[:3, 3]; q = q[(np.abs(q[:, 0]) < 9) & (q[:, 1] > 5.5) & (q[:, 1] < 24.5) & (q[:, 2] > 3) & (q[:, 2] < 22)]
        for k, b in B.items():
            d, i = min(((b.find_nearest(Vector(z.tolist()), 1.5)[3] or 9), j) for j, z in enumerate(q)) if len(q) else (9, -1)
            if d < R.get((n, k), (9,))[0]: R[(n, k)] = (d, e, tuple(np.round(q[i] * 25.4)))
for (n, k), (d, e, p) in sorted(R.items(), key=lambda z: z[1][0])[:16]: print("JEU %-26s %-24s %5.1f mm  capot %.2f  en (x, h, a du capot fermé) %s" % (n, k, d * 25.4, e, tuple(int(z) for z in p)))
