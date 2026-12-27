# brins qui depassent de leurs frettes, pour les trois morceaux du cable : perce_tout.py -- <blend>
import bpy, sys, numpy as np
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def geom(n):
    o = bpy.data.objects[n]; me = o.data; B = np.array(o.matrix_world); c = np.array([q.co[:] for q in me.vertices]) @ B[:3, :3].T + B[:3, 3]; me.calc_loop_triangles(); return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254, np.array([t.vertices[:] for t in me.loop_triangles])
def iles(n, F):
    p = list(range(n))
    def f(x):
        while p[x] != x: p[x] = p[p[x]]; x = p[x]
        return x
    for t in F:
        for a, b in ((t[0], t[1]), (t[1], t[2])): p[f(a)] = f(b)
    r = np.array([f(i) for i in range(n)]); return [np.where(r[F[:, 0]] == k)[0] for k in np.unique(r[F[:, 0]])]
w = np.array([(a, d, 1 - a - d) for a in np.linspace(0, 1, 6) for d in np.linspace(0, 1, 6) if a + d <= 1.0001])
for s, etats in (("CABLE_DEROULE", (0.001,)), ("CABLE_ENROULE", (0.0,)), ("CABLE_SOUPLE", (0.001, .3, .6, 1.0))):
    for v in etats:
        g = (lambda c: K.deforme("CABLE", v, c)) if s == "CABLE_SOUPLE" else (lambda c: c); c, t = geom(s); b = BVHTree.FromPolygons(g(c).tolist(), t.tolist()); c, t = geom(s + "_FRETTES"); me = bpy.data.objects[s + "_FRETTES"].data
        cle = {tuple(np.round(q, 4)): i for i, q in enumerate(c)}; u = np.array([cle[tuple(np.round(q, 4))] for q in c]); I = iles(len(c), u[t]); d = g(c); R = []
        for k in I:
            i_ = np.unique(t[k]); y = d[i_]; q = d[t[k]]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); aire = np.linalg.norm(n, axis=1) / 2; n /= np.maximum(2 * aire[:, None], 1e-12); axe = y[-10:].mean(0) - y[:10].mean(0); axe /= np.linalg.norm(axe); q = q[abs(n @ axe) < .6]; x = np.einsum("kj,njc->nkc", w, q); m = np.zeros(x.shape[:2])
            for i in range(len(x)):
                for j in range(x.shape[1]):
                    z = b.find_nearest(Vector(x[i, j])); m[i, j] = max(0.0, (z[0] - Vector(x[i, j])).dot(z[1]))      # le brin est au-dessus de la frette
            ax = q.reshape(-1, 3).mean(0); R.append((m.max(), (m > .002).mean(), *ax))
        print("PERCE %s cable %.3f : " % (s, v) + " | ".join("%.3f in, %2.0f %% cache, (%.0f,%.0f,%.0f)" % (r[0], 100 * r[1], *r[2:]) for r in R))
