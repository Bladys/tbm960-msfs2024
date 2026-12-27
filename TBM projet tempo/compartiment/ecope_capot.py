"""Pieces du compartiment dans le volume des ecopes et de leurs conduits. blender -b -P ecope_capot.py -- <moteur0.blend>"""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
import pieces_capot as PC
from pieces_capot import *
T = [("ecope %s" % n, PC.outil_ecope(c, .15, PC.INT)) for c, n in ((1, "G"), (-1, "D"))] + [("conduit %s" % n, PC.outil_conduit(c, .15, PC.INT)) for c, n in ((1, "G"), (-1, "D"))]; B = []
for n, p in T:
    o = objet(p, n, souder=1e-4); me = o.data; v = np.array([q.co for q in me.vertices]) / .0254; me.calc_loop_triangles(); B.append((n, BVHTree.FromPolygons(v.tolist(), [t.vertices for t in me.loop_triangles]), v.min(0), v.max(0)))
for o in sorted(bpy.data.objects, key=lambda q: q.name):
    if o.type != "MESH" or o.get("groupe") is None or o.name in ("CAPOT_AV_INF", "CAPOT_AV_INF_INT", "LAMES_ECOPES"): continue
    c = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3) / .0254
    for n, t, lo, hi in B:
        m = np.all((c > lo) & (c < hi), 1); pire = 0
        for v in c[m][:4000]:
            r = t.find_nearest(Vector(v)); d = (Vector(v) - r[0]).dot(r[1])
            if d < pire: pire = d; ou = v
        if pire < -.03: print("ECOPE %-22s dans %-10s de %.2f in en (x %.1f, y %.1f, s %.1f)" % (o.name, n, -pire, ou[0], ou[2], A_S + ou[1]), flush=True)
