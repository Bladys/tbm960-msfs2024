# hauteur des tirets rouges au-dessus de leur brin, une fois le cable deforme : tirets.py -- <blend> [cable=...]  (pouces ; compte des sommets et des centres de faces enfonces)
import bpy, sys, numpy as np
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def geom(n):
    o = bpy.data.objects[n]; me = o.data; B = np.array(o.matrix_world); c = np.array([v.co[:] for v in me.vertices]) @ B[:3, :3].T + B[:3, 3]; me.calc_loop_triangles(); return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254, np.array([t.vertices[:] for t in me.loop_triangles])
N = [o.name for o in bpy.data.objects if o.type == "MESH" and o.get("os") in ("CABLE", "CABLE_FIXE", "CABLE_RANGE")]; print("TIRETS objets", N)
T = [n for n in N if "TIRET" in n]; S = [n for n in N if n in ("CABLE_DEROULE", "CABLE_ENROULE", "CABLE_SOUPLE")]
P = {n: geom(n) for n in T + S}
for v in [float(a) for a in A[1:]] or [0.001, .25, .55, .8, 1]:
    for t in T:
        r = bpy.data.objects[t]["os"]; s = [n for n in S if bpy.data.objects[n]["os"] == r]
        if not s: continue
        f = (lambda c: K.deforme("CABLE", v, c)) if r == "CABLE" else (lambda c: c)
        V, F, o = [], [], 0
        for n in s: c, q = P[n]; V.append(f(c)); F.append(q + o); o += len(c)
        b = BVHTree.FromPolygons(np.vstack(V).tolist(), np.vstack(F).tolist()); c, q = P[t]; c = f(c); m = c[q].mean(1); w = np.array([(a, d, 1 - a - d) for a in np.linspace(0, 1, 7) for d in np.linspace(0, 1, 7) if a + d <= 1.0001]); e = np.einsum("kj,njc->nkc", w, c[q]).reshape(-1, 3)
        def h(X): R = [b.find_nearest(Vector(x)) for x in X]; return np.array([(Vector(x) - p[0]).dot(p[1]) for x, p in zip(X, R)])
        hs = h(e); i = np.argsort(hs)[:3]; print("TIRETS cable %.3f %-24s hauteur min %.4f  5 %% %.4f  mediane %.4f max %.4f ; enfonces %.2f %% ; pire en %s" % (v, t, hs.min(), np.percentile(hs, 5), np.median(hs), hs.max(), 100 * (hs < 0).mean(), np.round(e[i[0]], 1)))
        if r != "CABLE": continue
