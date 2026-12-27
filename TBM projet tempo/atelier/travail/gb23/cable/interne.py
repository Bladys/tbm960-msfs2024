"""Croisements entre pieces du meme groupe du module (croise.py ne les teste pas) et d'un cable avec lui-meme. interne.py -- cable.blend"""
import sys
sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun"]
import chemin, file_attente
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
import mouvement as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); O = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("CAB_"): continue
    me = o.data; me.calc_loop_triangles(); c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = (c @ M[:3, :3].T + M[:3, 3])[:, [0, 2, 1]] * [1, 1, -1] * 1000; t = np.array([q.vertices[:] for q in me.loop_triangles]); O[o.name] = (o["os"], c, t, BVHTree.FromPolygons(c.tolist(), t.tolist()))
def lieu(P, T, k): return np.round(P[T[sorted({i for i, _ in k})]].mean(1).mean(0)).astype(int).tolist()
N = sorted(O)
for i, a in enumerate(N):
    for b in N[i + 1:]:
        if O[a][0] != O[b][0]: continue
        k = O[a][3].overlap(O[b][3])
        if k: print("INTERNE %-22s %-22s %4d couples vers (x, h, a) mm %s" % (a, b, len(k), lieu(O[a][1], O[a][2], k)))
for a in ("CAB_ROULEAU_FOND", "CAB_ROULEAU_HAUT", "CAB_ALT_CABLE"):
    _, P, T, B = O[a]; k = [(i, j) for i, j in B.overlap(B) if i < j and not set(T[i]) & set(T[j]) and np.linalg.norm(P[T[i]].mean(0) - P[T[j]].mean(0)) > 0]; q = [(i, j) for i, j in k if min(np.linalg.norm(P[x] - P[y]) for x in T[i] for y in T[j]) > 1e-3]; print("SOI %-20s %d couples de triangles non voisins" % (a, len(q)), "" if not q else lieu(P, T, q))
for v in (0.0, .1, .2, .3, .5, .7, .9, 1.0):
    _, P, T, _ = O["CAB_CABLE_28V"]; Q = K.deforme("CABLE", v, P / 25.4) * 25.4; B = BVHTree.FromPolygons(Q.tolist(), T.tolist()); vis = Q[:, 2] < -600; k = [(i, j) for i, j in B.overlap(B) if i < j and not set(T[i]) & set(T[j]) and vis[T[i]].all() and vis[T[j]].all()]; print("SOI cable sorti a %.2f : %d couples hors du passe-cable" % (v, len(k)), "" if not k else lieu(Q, T, k))
