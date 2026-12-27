"""bl exporte_npz.py <blend> <sortie.npz> [PIECE,PIECE] : triangles de chaque maillage, repere H en pouces, etat ferme"""
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; F, S = A[:2]; Q = set(A[2].split(",")) if len(A) > 2 else None
bpy.ops.wm.open_mainfile(filepath=F); O = {}
for o in bpy.context.scene.objects:
    if o.type != "MESH" or (Q and o.name.split(".")[0] not in Q): continue
    me = o.data; me.calc_loop_triangles(); n = len(me.vertices); X = np.empty(3 * n, np.float32); me.vertices.foreach_get("co", X); X = X.reshape(-1, 3); M = np.array(o.matrix_world); X = X @ M[:3, :3].T + M[:3, 3]; X = X / .0254; X = np.c_[X[:, 0], X[:, 2], -X[:, 1]]; t = np.empty(3 * len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("vertices", t); O[o.name.split(".")[0]] = X[t.reshape(-1, 3)].astype(np.float32)
np.savez_compressed(S, **O); print(len(O), "pieces", sum(len(v) for v in O.values()), "triangles")
