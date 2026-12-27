import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); import bpy, cotes_train as K
from mathutils import Vector; from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; T2H = np.array(K.T2H); H2T = np.linalg.inv(T2H)
def lit(n):
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); M = np.array(o.matrix_world); c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); return c, t.reshape(-1, 3), o["os"]
c1, t1, o1 = lit("BAS_BOULON_BAS"); c2, t2, o2 = lit("BAS_COMPAS_BAS"); T1, T2 = BVHTree.FromPolygons(c1.tolist(), t1.tolist()), BVHTree.FromPolygons(c2.tolist(), t2.tolist())
for comp in (2.1, 2.3):
    M = K.etat(1, comp, 0, 0)
    for a, oa, arb, ob, nom in ((c1, o1, T2, o2, "boulon dans compas"), (c2, o2, T1, o1, "compas dans boulon")):
        R = np.linalg.inv(M[ob]) @ M[oa]; c = a @ R[:3, :3].T + R[:3, 3]; L = []
        for i, v in enumerate(c):
            r = arb.find_nearest(Vector(v)); d = (Vector(v) - r[0]).dot(r[1])
            if d < -.05: L.append((d, i, r[2], r[3], v, np.array(r[0]), np.array(r[1])))
        L.sort(key=lambda q: q[0]); print("CAS", comp, nom, len(L))
        for d, i, k, dist, v, p, n in L[:4]: print("   d %.3f dist %.3f sommet %d T %s face %d pt %s n %s" % (d, dist, i, np.round((H2T @ np.r_[v, 1])[:3], 3), k, np.round((H2T @ np.r_[p, 1])[:3], 3), np.round(H2T[:3, :3] @ n, 3)))
