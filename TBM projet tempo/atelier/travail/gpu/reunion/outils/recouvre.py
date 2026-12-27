# recouvre.py -- <blend> A B axe(+x,-x,+y,-y,+z,-z en repere H : x gauche, y haut, a avant)  : la ou les deux pieces sont vues au meme endroit depuis cet axe, ecart de profondeur (mm)
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def pr(n):
    o = bpy.data.objects[n]; me = o.data; B = np.array(o.matrix_world); c = np.array([v.co[:] for v in me.vertices]) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
    return BVHTree.FromPolygons(c.tolist(), [p.vertices[:] for p in me.polygons]), c.min(0), c.max(0)
a, la, ha = pr(A[1]); b, lb, hb = pr(A[2]); s, k = (1 if A[3][0] == "+" else -1), "xyz".index(A[3][1]); u, v = [i for i in range(3) if i != k]
lo, hi = np.maximum(la, lb), np.minimum(ha, hb); print("RECOUVRE boite commune (in)", np.round(lo, 3), np.round(hi, 3))
if (hi - lo)[[u, v]].min() > 0:
    R = []
    for p in np.linspace(lo[u] + 1e-4, hi[u] - 1e-4, 60):
        for q in np.linspace(lo[v] + 1e-4, hi[v] - 1e-4, 200):
            o = np.zeros(3); o[u], o[v], o[k] = p, q, s * 500.0; d = np.zeros(3); d[k] = -s; h1, h2 = a.ray_cast(Vector(o), Vector(d)), b.ray_cast(Vector(o), Vector(d))
            if h1[0] is not None and h2[0] is not None: R.append((s * (h1[0][k] - h2[0][k]) * 25.4, p, q))
    R = np.array(R)
    if len(R):
        e = R[:, 0]; print("RECOUVRE", A[1], "devant", A[2], "de (mm) min %.2f max %.2f ; points %d ; a moins de 0,3 mm : %d ; A devant %d, B devant %d" % (e.min(), e.max(), len(e), (abs(e) < .3).sum(), (e > 0).sum(), (e < 0).sum()))
        for (c, p, q) in R[np.argsort(abs(e))][:6]: print("RECOUVRE   %.2f mm en %s=%.2f %s=%.2f" % (c, "xyz"[u], p, "xyz"[v], q))
    else: print("RECOUVRE rien de commun")
