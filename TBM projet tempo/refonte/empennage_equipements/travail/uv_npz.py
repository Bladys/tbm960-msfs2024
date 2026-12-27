"""bl uv_npz.py <blend> <sortie.npz> : triangles, UV, nom et propriete miroir/jumeau des pieces de la planche Q"""
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); P, U, K, no, mi = [], [], [], [], []
for o in bpy.data.objects:
    if o.type != "MESH" or not len(o.data.polygons): continue
    if o.get("atlas", "Q") != "Q" or "UVMap" not in o.data.uv_layers: continue
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); t = np.empty(3 * n, np.int32); me.loop_triangles.foreach_get("loops", t); v = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", v); c = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]; u = np.empty(2 * len(me.loops)); me.uv_layers["UVMap"].data.foreach_get("uv", u); X = c[v[t]] / .0254
    P.append(np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1).reshape(-1, 3, 3)); U.append(u.reshape(-1, 2)[t].reshape(-1, 3, 2)); K.append(np.full(n, len(no))); no.append(o.name); mi.append(str(o.get("miroir", "") or o.get("jumeau", "")))
np.savez(A[1], P=np.concatenate(P), U=np.concatenate(U), K=np.concatenate(K), noms=np.array(no), mi=np.array(mi)); print("uv", len(no))
