# bl mod2npz.py <mod_x.blend> <sortie.npz>   triangles d'un module (repere du modele, metres), normales, UV, finition et planche
import sys, os, json; sys.dont_write_bytecode = True
import bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); sys.path.insert(0, A[2]); from finitions import F
P, N, U, K, I = [], [], [], [], []
for o in bpy.data.objects:
    if o.type != "MESH" or not len(o.data.polygons): continue
    me = o.data; me.calc_loop_triangles(); g = lambda c, p, k, t=np.float32: (lambda a: (c.foreach_get(p, a), a.reshape(-1, k) if k > 1 else a)[1])(np.empty(len(c) * k, t)); t = g(me.loop_triangles, "loops", 3, np.int32); v = g(me.loops, "vertex_index", 1, np.int32); co = g(me.vertices, "co", 3); no = g(me.corner_normals, "vector", 3); uv = g(me.uv_layers["UVMap"].data, "uv", 2); mi = g(me.loop_triangles, "material_index", 1, np.int32); mo = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1)
    for i, m in enumerate(me.materials):
        k = mi == i
        if not k.any(): continue
        n = m.name.split(".")[0]; c = F.get(n, F.get(m.name, ((.5, .5, .5), .5, 0))); K.append(dict(noeud=o.name, mat=n, planche=o["atlas"], coul=[float(x) for x in c[0]], rug=float(c[1]), met=float(c[2]))); P.append(mo(co[v[t[k]]])); N.append(mo(no[t[k]])); U.append(uv[t[k]]); I.append(np.full(k.sum(), len(K) - 1))
np.savez(A[1], P=np.concatenate(P), N=np.concatenate(N), U=np.concatenate(U), I=np.concatenate(I), K=json.dumps(K)); print("triangles", sum(map(len, P)), "objets", len(K))
