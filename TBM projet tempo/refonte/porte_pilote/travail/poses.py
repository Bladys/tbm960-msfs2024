# hauteurs des surfaces portantes sous l'anneau du cadre et les fixations dorees ; sens des creux de vis
import sys
sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
def lit(nom):
    o = bpy.data.objects[nom]; me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3) / IN; V = np.c_[V[:, 0], V[:, 2], -V[:, 1]]; T = np.array([t.vertices[:] for t in me.loop_triangles]); m = np.array([t.material_index for t in me.loop_triangles]); n = np.array([t.normal[:] for t in me.loop_triangles]); return V, T, m, [x.name for x in o.data.materials], np.c_[n[:, 0], n[:, 2], -n[:, 1]]
def plan(P): c = P.mean(0); u, s, v = np.linalg.svd(P - c); return c, v[2], v[0], v[1]
def anneaux(nom, mat, porte, r):
    V, T, m, M, n = lit(nom); k = m == M.index(mat); W, U, _, _, _ = lit(porte); t = BVHTree.FromPolygons(W.tolist(), U.tolist()); return V, T[k], n[k], t
V, T, n, t = anneaux("PP_FERRURES_CADRE", "joint_blanc", "PP_HABILLAGE_GRIS", 1.4); P = V[np.unique(T)]; k = np.linalg.norm(P - np.array([22.9, -3.8, -139.5]), axis=1) < 2; P = P[k]; c, z, x, y = plan(P); z = z if z @ n.mean(0) > 0 else -z; print("anneau du cadre : centre", np.round(c, 2), "normale", np.round(z, 2), "epaisseur", np.ptp((P - c) @ z).round(3), "rayon", np.linalg.norm((P - c) - ((P - c) @ z)[:, None] * z, axis=1).max().round(3))
for r in (.0, .5, .92, 1.15, 1.37):
    h = []
    for a in np.arange(0, 360, 30 if r else 360):
        p = c + r * (np.cos(np.radians(a)) * x + np.sin(np.radians(a)) * y); q = t.ray_cast(Vector(p + 1.5 * z), Vector(-z), 4.0); h.append(1.5 - q[3] if q[3] is not None else np.nan)
    print("  r %.2f : hauteur de l'habillage" % r, np.round(h, 3))
print("  hauteurs des sommets de l'anneau", np.round(np.percentile((P - c) @ z, [0, 25, 50, 75, 100]), 3))
V, T, n, t = anneaux("PP_FERRURES_PORTE", "cadmium_jaune", "PP_CAISSON", .19); lab = np.arange(len(V)); _, w = np.unique(np.round(V * 4000).astype(int), axis=0, return_inverse=True); w = w.reshape(-1); P = V[np.unique(T)]; G = []
for p in P:
    for g in G:
        if np.linalg.norm(g[0] - p) < .42: g.append(p); break
    else: G.append([p])
for g in G:
    Q = np.array(g); c, z, x, y = plan(Q[np.argsort(-np.linalg.norm(Q - Q.mean(0), axis=1))[:22]]); ns = n[np.linalg.norm(V[T].mean(1) - Q.mean(0), axis=1) < .3].mean(0); z = z if z @ ns > 0 else -z; h = []
    for a in np.arange(0, 360, 45):
        p = c + .185 * (np.cos(np.radians(a)) * x + np.sin(np.radians(a)) * y); q = t.ray_cast(Vector(p + 1.0 * z), Vector(-z), 3.0); h.append(1.0 - q[3] if q[3] is not None else np.nan)
    print("fixation", np.round(Q.mean(0), 2), "bas de la rondelle %.3f" % ((Q - c) @ z).min(), "caisson dessous", np.round(h, 3))
for nom, c in (("PP_VOYANTS", (19.02, 25.42, -135.49)), ("PP_VOYANTS", (22.33, -1.61, -118.19)), ("PP_FERRURES_PORTE", None)):
    V, T, m, M, n = lit(nom)
    if c is None: continue
    k = np.linalg.norm(V[T].mean(1) - c, axis=1) < .27; z = n[k].mean(0); z /= np.linalg.norm(z); C = V[T[k]].mean(1); print(nom, c, "axe", np.round(z, 2)); o = C.mean(0)
    for f in np.argsort((C - o) @ z)[::4]: print("   z %.3f r %.3f n.z %.2f %s" % ((C[f] - o) @ z, np.linalg.norm((C[f] - o) - ((C[f] - o) @ z) * z), n[k][f] @ z, M[m[k][f]]))
