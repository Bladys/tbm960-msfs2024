# le cable traverse-t-il ses frettes ? evalue la partie souple a plusieurs valeurs de cable et cherche les points des brins hors des frettes, entre leurs deux bouts : perce.py -- <blend>
import bpy, sys, numpy as np
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [CO + "commun", CO + "gpu"]
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouv_gpu_cable as C
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def pr(n):
    o = bpy.data.objects[n]; me = o.data; B = np.array(o.matrix_world); c = np.array([v.co[:] for v in me.vertices]) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; me.calc_loop_triangles(); t = np.array([x.vertices[:] for x in me.loop_triangles])
    return c, t
import mouvement as K
c0, t0 = pr("CABLE_SOUPLE"); c1, t1 = pr("CABLE_SOUPLE_FRETTES")
def pose(c, v): return K.deforme("CABLE", v, c, K.etat(cable=v))
# coques des frettes
par = list(range(len(c1)))
def rac(i):
    while par[i] != i: i = par[i]
    return i
for a, b, d in t1: par[rac(a)] = rac(b); par[rac(b)] = rac(d)
co = {}; [co.setdefault(rac(a), []).append((a, b, d)) for a, b, d in t1]
w = np.array([(a, b, 1 - a - b) for a in np.linspace(0, 1, 9) for b in np.linspace(0, 1, 9) if a + b <= 1])
for v in (.001, .15, .3, .45, .6, .8, 1.0):
    p0, p1 = pose(c0, v), pose(c1, v); P = np.einsum("wk,tkj->twj", w, p0[t0]).reshape(-1, 3); s = []
    for k, T in co.items():
        T = np.array(T); i = np.unique(T); q = p1[i]; n = len(q) // 10; bouts = [q[j * 10:(j + 1) * 10].mean(0) for j in (0, n - 1)]; ax = bouts[1] - bouts[0]; L = np.linalg.norm(ax); ax /= L; z = (P - bouts[0]) @ ax; m = (z > .10) & (z < L - .10) & (np.linalg.norm(P - (bouts[0] + bouts[1]) / 2, axis=1) < 3.2); arb = BVHTree.FromPolygons(p1.tolist(), T.tolist()); pire = 0
        for x in P[m]:
            h = arb.find_nearest(Vector(x)); d = (Vector(x) - h[0]).dot(h[1])
            if d > 0 and h[3] < .3: pire = max(pire, d)
        s.append("%.3f" % pire)
    print("PERCE cable %.2f : depassement par frette (in) %s" % (v, " ".join(s)))
