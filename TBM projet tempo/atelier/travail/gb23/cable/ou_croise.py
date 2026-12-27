"""Ou deux pieces se croisent (repos) : centres des triangles de la premiere, en mm, regroupes. ou_croise.py -- fichier.blend A B [A B ...]"""
import sys
sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun"]
import chemin, file_attente
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def lit(n):
    o = bpy.data.objects[n]; me = o.data; me.calc_loop_triangles(); c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = c @ M[:3, :3].T + M[:3, 3]; return c[:, [0, 2, 1]] * [1, 1, -1] * 1000, np.array([t.vertices[:] for t in me.loop_triangles])
def coupe(P, T):
    """points de croisement approches : segments des aretes de P,T contre l'autre"""
    return P[T].mean(1)
for n, m in zip(A[1::2], A[2::2]):
    (P, T), (Q, U) = lit(n), lit(m); a, b = BVHTree.FromPolygons(P.tolist(), T.tolist()), BVHTree.FromPolygons(Q.tolist(), U.tolist()); L = a.overlap(b); S = []
    for i, j in L:                                                                # vrais points communs : aretes de chaque triangle contre l'autre arbre
        for V, F, k, t in ((P, T, i, b), (Q, U, j, a)):
            for x, y in ((0, 1), (1, 2), (2, 0)):
                p, q = V[F[k][x]], V[F[k][y]]; d = q - p; l = np.linalg.norm(d)
                if l < 1e-6: continue
                h = t.ray_cast(p.tolist(), (d / l).tolist(), float(l))
                if h[0] is not None: S.append(np.array(h[0]))
    S = np.array(S) if S else np.zeros((0, 3)); print("COUPLES", n, m, len(L), "points", len(S)); G_ = []
    for s in S:
        for g in G_:
            if np.linalg.norm(np.mean(g, 0) - s) < 60: g.append(s); break
        else: G_.append([s])
    for g in G_: g = np.array(g); print("   groupe de", len(g), "points : centre (x, h, a) mm", np.round(g.mean(0)).astype(int).tolist(), "de", np.round(g.min(0)).astype(int).tolist(), "a", np.round(g.max(0)).astype(int).tolist())
