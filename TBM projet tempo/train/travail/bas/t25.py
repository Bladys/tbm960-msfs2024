import sys, os, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); import bpy
import cotes_train as K
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"
bpy.ops.wm.open_mainfile(filepath=W + "tout.blend"); IN = .0254; H2T = np.linalg.inv(np.array(K.T2H))
def co(n):
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); M = np.array(o.matrix_world); c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); return c @ H2T[:3, :3].T + H2T[:3, 3], t.reshape(-1, 3)
v, t = co("ROUE_MARQUES_EXT"); r = np.hypot(v[:, 1] - K.AXE[1], v[:, 2] - K.AXE[2]); print("MARQUES r", r.min(), r.max(), len(t)); e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); u, k = np.unique(e, axis=0, return_counts=True); print("aretes ouvertes", (k == 1).sum())
v, t = co("CORPS_FUT"); m = (np.abs(v[:, 0]) < .55) & (v[:, 2] > 1.5) & (v[:, 1] < 16.5)
for a, b in ((14.1, 14.35), (14.35, 14.45), (14.45, 14.6), (14.6, 14.8), (14.8, 15.0), (15.0, 15.3), (15.3, 15.8), (15.8, 16.5)):
    q = m & (v[:, 1] >= a) & (v[:, 1] < b); print("FUT devant Y %.2f-%.2f" % (a, b), "Z %.3f..%.3f" % (v[q, 2].min(), v[q, 2].max()) if q.any() else "-", q.sum())
from mathutils.bvhtree import BVHTree; from mathutils import Vector
B = BVHTree.FromPolygons(v.tolist(), t.tolist())
for y in (14.36, 14.40, 14.45, 14.5, 14.6, 14.7, 14.8, 14.9, 14.95, 15.0, 15.1, 15.2, 15.3, 15.5):
    L = []
    for x in (-.35, 0, .35):
        h = B.ray_cast(Vector((x, y, 6)), Vector((0, 0, -1))); L.append("%.3f" % h[0].z if h[0] else "-")
    print("rayon Y", y, L)
for n in ("CORPS_BUTEES", "CORPS_JOINT_JUPE", "CORPS_BAGUE"):
    for o in bpy.data.objects:
        if o.name.startswith(n): w, _ = co(o.name); print(o.name, w.min(0).round(3), w.max(0).round(3))
