"""paire.py -- <blend> sf=<dossier> A B [etat=gpu:0] : sommets de A dans B et de B dans A (indice d'enroulement), dans le repere avion, et triangles qui se coupent."""
import sys, numpy as np, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q = dict(a.split("=", 1) for a in A[1:] if "=" in a); N = [a for a in A[1:] if "=" not in a]; sys.path.insert(0, Q["sf"]); import mouvement_fus as K; IN = .0254
k, v = Q.get("etat", "gpu:0").split(":"); M = K.etat(**{k: float(v)})
def lit(n):
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); g = o.get("os", "FUSELAGE"); g = g if g in K.GROUPES else "FUSELAGE"; W = M[g]; return c @ W[:3, :3].T + W[:3, 3], t.reshape(-1, 3), g
def enroule(T3, v):
    t = T3 - v; a, c, d = t[:, 0], t[:, 1], t[:, 2]; la, lc, ld = (np.linalg.norm(x, axis=1) for x in (a, c, d)); num = np.einsum("ij,ij->i", a, np.cross(c, d)); den = la * lc * ld + np.einsum("ij,ij->i", a, c) * ld + np.einsum("ij,ij->i", c, d) * la + np.einsum("ij,ij->i", d, a) * lc; return float(np.arctan2(num, den).sum() / (2 * np.pi))
(ca, ta, ga), (cb, tb, gb) = lit(N[0]), lit(N[1]); print(N[0], ga, len(ta), "|", N[1], gb, len(tb))
arb = [BVHTree.FromPolygons(c.tolist(), t.tolist()) for c, t in ((ca, ta), (cb, tb))]; X = arb[0].overlap(arb[1]); print("triangles qui se coupent :", len(X)); print("   vers", [np.round(ca[ta[i]].mean(0), 2).tolist() for i, _ in X[:6]])
for (na, c), (nb, c2, t2, ar) in (((N[0], ca), (N[1], cb, tb, arb[1])), ((N[1], cb), (N[0], ca, ta, arb[0]))):
    lo, hi = c2.min(0) - .02, c2.max(0) + .02; m = np.all((c > lo) & (c < hi), 1); T3 = c2[t2]; L = []
    for p in c[m]:
        w = enroule(T3, p)
        if w > .5: r = ar.find_nearest(Vector(p)); L.append((round(float(r[3]), 3), round(w, 2), np.round(p, 2).tolist()))
    L.sort(reverse=True); print(na, "dans", nb, ":", len(L), "sommets", L[:8])
