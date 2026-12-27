"""Faces confondues (meme plan a moins de .0015 in, normales paralleles, qui se recouvrent) dans une piece et entre pieces : risque de scintillement et de fausses alertes. coplanaires.py -- fichier.blend"""
import sys
sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun"]
import chemin, file_attente
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); MOD = A[1] if len(A) > 1 else None; G = K.etat(cable=0.0)
V, T, N, NOMS, DEC = [], [], [], [], []
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or o["os"] in K.CHAINES: continue
    me = o.data; me.calc_loop_triangles(); c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); B = np.array(o.matrix_world); c = (c @ B[:3, :3].T + B[:3, 3])[:, [0, 2, 1]] * [1, 1, -1] / .0254; M = np.asarray(G[o["os"]]) if o["os"] in G else np.eye(4); c = c @ M[:3, :3].T + M[:3, 3]
    b = sum(len(v) for v in V); V.append(c); t = np.array([q.vertices[:] for q in me.loop_triangles]).reshape(-1, 3) + b; T.append(t); NOMS += [o.name] * len(t); DEC += [o.name.startswith("ETIQ")] * len(t)
V = np.vstack(V); T = np.vstack(T); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; n = np.cross(b - a, c - a); aire = np.linalg.norm(n, axis=1) / 2; ok = aire > 1e-5; n = n / np.maximum(2 * aire, 1e-12)[:, None]; B = BVHTree.FromPolygons(V.tolist(), T.tolist()); R = {}
rng = np.random.default_rng(2)
for i in np.nonzero(ok)[0]:
    for u, v in ((1 / 3, 1 / 3), (.6, .2), (.2, .6), (.2, .2)):
        p = a[i] + u * (b[i] - a[i]) + v * (c[i] - a[i])
        for h in B.find_nearest_range(Vector(p), .0015):
            j = h[2]
            if j == i or not ok[j] or abs(n[i] @ n[j]) < .999 or len(set(T[i]) & set(T[j])) : continue
            q = h[0]; d = np.linalg.norm(np.array(q) - p - (np.array(q) - p) @ n[i] * n[i])
            if d < 1e-4: k = tuple(sorted((NOMS[i], NOMS[j]))); R.setdefault(k, []).append((aire[i], np.round(p, 2).tolist(), round(float(n[i] @ n[j])), DEC[i] or DEC[j]))
for k, L in sorted(R.items(), key=lambda t: -max(x[0] for x in t[1])):
    if MOD and not any(x.startswith("CAB") for x in k): continue
    m = max(L); print("CONFONDUES %-26s %-26s %3d points, plus grand triangle %.3f in2 en %s, sens %d%s" % (*k, len(L), m[0], m[1], m[2], "  (etiquette)" if m[3] else ""))
print("RESULTAT", len(R), "couples")
