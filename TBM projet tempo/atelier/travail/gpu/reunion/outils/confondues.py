# faces confondues : meme plan (a r pres), meme sens, qui se recouvrent, et visibles (rien juste devant) : confondues.py -- <blend> r=.006 cle=val ...
import bpy, sys, numpy as np, collections
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement as K, famille as FA
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q = dict(a.split("=") for a in A[1:]); r = float(Q.pop("r", .006)); et = {k: float(v) for k, v in Q.items()}; M = K.etat(**et); e = {**FA.CLES, **et}
V, F, N = [], [], []; o_ = 0
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or o.name.startswith("ETIQUETTE"): continue
    if o["os"] in FA.CACHES and FA.CACHES[o["os"]](e): continue
    me = o.data; B = np.array(o.matrix_world); c = np.array([v.co[:] for v in me.vertices]) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
    if o["os"] in K.CHAINES: c = K.deforme("CABLE", et.get("cable", 0), c)
    else: R = M[o["os"]]; c = c @ R[:3, :3].T + R[:3, 3]
    me.calc_loop_triangles(); t = np.array([x.vertices[:] for x in me.loop_triangles]); V.append(c); F.append(t + o_); N += [o.name] * len(t); o_ += len(c)
V, F = np.vstack(V), np.vstack(F); T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); aire = np.linalg.norm(n, axis=1) / 2; n /= np.maximum(2 * aire[:, None], 1e-12); b = BVHTree.FromPolygons(V.tolist(), F.tolist()); S = collections.defaultdict(lambda: [0.0, None, 9]); w = [(1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)]
for i in np.where(aire > .004)[0]:
    for q in w:
        p = q[0] * T[i, 0] + q[1] * T[i, 1] + q[2] * T[i, 2]
        for loc, nn, j, d in b.find_nearest_range(Vector(p), r):
            if j == i or n[i] @ n[j] < .9995: continue
            z = np.array(loc) - p; h = z @ n[i]
            if np.linalg.norm(z - h * n[i]) > 1e-4: continue
            h_ = b.ray_cast(Vector(p + n[i] * (r + .002)), Vector(n[i]), .5)
            if h_[0] is not None and N[i] not in ("",): continue
            k = tuple(sorted((N[i], N[j]))); s = S[k]; s[0] += aire[i] / 4; s[1] = (np.round(p, 1).tolist(), 'normale', np.round(n[i], 1).tolist()) if s[1] is None else s[1]; s[2] = min(s[2], abs(h))
for k, s in sorted(S.items(), key=lambda z: -z[1][0])[:40]: print("CONFONDUES %-28s %-28s aire %.2f in2  ecart mini %.4f in  vers %s" % (*k, s[0], s[2], str(s[1])))
print("CONFONDUES total", len(S), "couples ; r =", r)
