"""bl tout_npz.py <blend> <sortie.npz> : triangles, normales de coin, UV, matiere de toutes les pieces visibles, en pouces H"""
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); P, N, U, K, M, no, ma = [], [], [], [], [], [], []
for o in bpy.data.objects:
    if o.type != "MESH" or not len(o.data.polygons) or o.hide_render: continue
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); t = np.empty(3 * n, np.int32); me.loop_triangles.foreach_get("loops", t); p = np.empty(n, np.int32); me.loop_triangles.foreach_get("material_index", p); v = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", v); c = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", c); W = np.array(o.matrix_world); c = c.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
    q = np.empty(3 * len(me.loops)); me.corner_normals.foreach_get("vector", q); q = q.reshape(-1, 3) @ np.linalg.inv(W[:3, :3]); u = np.zeros(2 * len(me.loops)); L = me.uv_layers.active
    if L: L.data.foreach_get("uv", u)
    b = len(ma); ma += [s.material.name if s.material else "" for s in o.material_slots] or [""]; H = lambda a, s=1: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1) / s
    P.append(H(c[v[t]], .0254).reshape(-1, 3, 3)); N.append(H(q[t]).reshape(-1, 3, 3)); U.append(u.reshape(-1, 2)[t].reshape(-1, 3, 2)); K.append(np.full(n, len(no))); M.append(p + b); no.append(o.name)
np.savez(A[1], P=np.concatenate(P), N=np.concatenate(N), U=np.concatenate(U), K=np.concatenate(K), M=np.concatenate(M), noms=np.array(no), mats=np.array(ma)); print("tout", len(no), sum(len(p) for p in P))
