import bpy, sys, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import cotes_train as K
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); IN = .0254; H2T = np.linalg.inv(K.T2H)
def pts(n):
    o = bpy.data.objects[n]; me = o.data; B = np.array(o.matrix_world); c = np.array([v.co for v in me.vertices]) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; c = c @ H2T[:3, :3].T + H2T[:3, 3]; me.calc_loop_triangles(); return c, np.array([tuple(x.vertices) for x in me.loop_triangles])
c, t = pts("CORPS_FUT"); b = BVHTree.FromPolygons(c.tolist(), t.tolist())
for n in a[1].split(","):
    q, u = pts(n); print(n, "lo", np.round(q.min(0), 2), "hi", np.round(q.max(0), 2)); g = BVHTree.FromPolygons(q.tolist(), u.tolist()); L = b.overlap(g)
    if not L: continue
    z = np.array([q[u[j]].mean(0) for _, j in L]); print("croisements par tranche de Y (T)")
    for y in np.arange(np.floor(z[:, 1].min()), z[:, 1].max() + .5, .5):
        m = (z[:, 1] >= y) & (z[:, 1] < y + .5)
        if m.any(): print("  y %.1f : %3d  x %.2f..%.2f z %.2f..%.2f" % (y, m.sum(), z[m, 0].min(), z[m, 0].max(), z[m, 2].min(), z[m, 2].max()))
    pire = []
    for v in q:
        r = b.find_nearest(Vector(v))
        if r[0] is not None:
            d = (Vector(v) - r[0]).dot(r[1])
            if d < 0: pire.append((d, *v))
    pire.sort(); print("sommets dedans", len(pire), "pires", [tuple(np.round(p, 2)) for p in pire[:6]])
