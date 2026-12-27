# bouchon pose sur le caisson, portes fermees : croisements et piece la plus proche
import bpy, sys, numpy as np
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, A[1]); IN = .0254
from mathutils import Vector; from mathutils.bvhtree import BVHTree
import articulations as AR
bpy.ops.wm.open_mainfile(filepath=A[0]); d = np.load(A[2]); Q, tr = d["Q"], [tuple(int(i) for i in t) for t in d["T"]]; P = np.array(((1, 0, 0), (0, 0, 1), (0, -1, 0.)))
def mat(M): M = np.array(M); return P @ M[:3, :3] @ P.T, P @ M[:3, 3] / IN
R0, t0 = mat(AR.pose_bouchon(0)); R1, t1 = mat(AR.pose_bouchon(AR.IMAGES)); q = (Q - t0) @ R0 @ R1.T + t1; print("BOUCHON pose, centre", t1.round(3), "boite", q.min(0).round(2), q.max(0).round(2)); B = BVHTree.FromPolygons(q.tolist(), tr); L = []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name in ("BOUCHON_HUILE", "GOULOTTE_HUILE") or not len(o.data.polygons): continue
    c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3) / IN; c = np.c_[c[:, 0], c[:, 2], -c[:, 1]]
    if (c.min(0) > q.max(0) + 2).any() or (c.max(0) < q.min(0) - 2).any(): continue
    T = BVHTree.FromPolygons(c.tolist(), [tuple(p.vertices) for p in o.data.polygons]); n = len(T.overlap(B)); m = min((T.find_nearest(Vector(p), 2.0)[3] or 9) for p in q.tolist()); L.append((round(m, 3), o.name, n))
for e in sorted(L)[:10]: print("BOUCHON", e)
