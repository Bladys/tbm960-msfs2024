# tirets qui flottent le plus au-dessus de leur brin : tirets_hauts.py -- <blend> cable=<v>
import bpy, sys, numpy as np
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); v = float(A[1])
def geom(n):
    o = bpy.data.objects[n]; me = o.data; B = np.array(o.matrix_world); c = np.array([q.co[:] for q in me.vertices]) @ B[:3, :3].T + B[:3, 3]; me.calc_loop_triangles(); return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254, np.array([t.vertices[:] for t in me.loop_triangles]), [p.vertices[:] for p in me.polygons]
for s in ("CABLE_DEROULE", "CABLE_SOUPLE", "CABLE_ENROULE"):
    f = (lambda c: K.deforme("CABLE", v, c)) if s == "CABLE_SOUPLE" else (lambda c: c); c, t, _ = geom(s); b = BVHTree.FromPolygons(f(c).tolist(), t.tolist()); c, t, F = geom(s + "_TIRETS"); c = f(c); R = []
    for q in F:
        m = c[list(q)]; z = [b.find_nearest(Vector(x)) for x in list(m) + [m.mean(0)]]; h = [(Vector(x) - p[0]).dot(p[1]) for x, p in zip(list(m) + [m.mean(0)], z)]; R.append((max(h), min(h), *m.mean(0)))
    R = np.array(R); i = np.argsort(-R[:, 0]); print("HAUTS", s, "cable", v, "tirets", len(R), "au-dessus de .04 :", (R[:, 0] > .04).sum(), "; de .06 :", (R[:, 0] > .06).sum())
    for k in i[:6]: print("HAUTS   max %.3f min %.3f en (%.1f, %.1f, %.1f)" % tuple(R[k]))
