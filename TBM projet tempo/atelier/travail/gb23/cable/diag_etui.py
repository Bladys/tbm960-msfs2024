"""CAB_FICHE_CORPS contre CAB_LOGE_ETUI a cable 0 : coques fermees ?, parite dans plusieurs directions, distance mini, croisements"""
import sys
sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun"]
import chemin, file_attente
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def lit(n):
    o = bpy.data.objects[n]; me = o.data; me.calc_loop_triangles(); c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); B = np.array(o.matrix_world); c = c @ B[:3, :3].T + B[:3, 3]
    return c[:, [0, 2, 1]] * [1, 1, -1] / .0254, np.array([t.vertices[:] for t in me.loop_triangles])
P, T = lit("CAB_FICHE_CORPS"); E, F = lit("CAB_LOGE_ETUI"); G = K.etat(cable=0.0); M = np.asarray(G["FICHE"]); P = P @ M[:3, :3].T + M[:3, 3]
for nom, V, t in (("corps", P, T), ("etui", E, F)):
    k = {}; r = {}; 
    for v in V: k.setdefault(tuple(np.round(v, 4)), len(k))
    ix = np.array([k[tuple(np.round(v, 4))] for v in V]); a = {}
    for f in ix[t]:
        for i, j in zip(f, np.roll(f, -1)): a[tuple(sorted((i, j)))] = a.get(tuple(sorted((i, j))), 0) + 1
    L = [e for e, n in a.items() if n % 2]; inv = {v: q for q, v in k.items()}; print(nom, len(t), "triangles, aretes impaires", len(L), [(inv[i], inv[j]) for i, j in L[:6]])
B = BVHTree.FromPolygons(E.tolist(), F.tolist()); C = BVHTree.FromPolygons(P.tolist(), T.tolist()); print("croisements", len(B.overlap(C)))
rng = np.random.default_rng(1); D = rng.normal(size=(15, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
def parite(v, d):
    n = 0; o = Vector(v); d = Vector(d)
    while n < 60:
        h = B.ray_cast(o, d)
        if h[0] is None: break
        n += 1; o = h[0] + d * 1e-4
    return n % 2
S = [(i, sum(parite(v, d) for d in D)) for i, v in enumerate(P)]; print("sommets du corps avec parite impaire majoritaire :", [(i, n) for i, n in S if n > 7], "| parite impaire au moins une fois :", [(i, n, np.round(P[i], 2).tolist()) for i, n in S if n][:8])
dm = min((B.find_nearest(Vector(v))[3], i) for i, v in enumerate(P)); de = min((C.find_nearest(Vector(v))[3], i) for i, v in enumerate(E)); print("distance mini corps-etui (sommets) : %.3f in ; etui-corps %.3f in = %.2f mm en %s" % (dm[0], de[0], de[0] * 25.4, np.round(E[de[1]], 2).tolist()))
di = Vector((.3713, .7319, .5714)).normalized(); ech = P[:: max(1, len(P) // 1500)]
for i, v in enumerate(ech):
    r = B.find_nearest(Vector(v)); d = (Vector(v) - r[0]).dot(r[1])
    if d < -.04:
        n = 0; o = Vector(v); L = []
        while n < 40:
            h = B.ray_cast(o, di)
            if h[0] is None: break
            n += 1; L.append((round(h[3], 5), h[2], [round(x, 2) for x in h[1]], [round(x, 3) for x in h[0]])); o = h[0] + di * 1e-4
        if n % 2: print("RAYON sommet", i, np.round(v, 3).tolist(), "distance", round(d, 3), "traversees", n); [print("   ", q) for q in L]
