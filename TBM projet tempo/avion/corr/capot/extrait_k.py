# triangles de l'atlas K : UV, position, normale de coin, objet, finition -> npz
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; U, P, N, O, M, noms, fins = [], [], [], [], [], [], []
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or o.get("atlas") != "K" or not len(o.data.polygons): continue
    m = o.data; m.calc_loop_triangles(); n = len(m.loop_triangles); L = np.empty(n * 3, np.int32); m.loop_triangles.foreach_get("loops", L); V = np.empty(n * 3, np.int32); m.loop_triangles.foreach_get("vertices", V); mi = np.empty(n, np.int32); m.loop_triangles.foreach_get("material_index", mi)
    uv = np.empty(len(m.loops) * 2, np.float32); m.uv_layers["UVMap"].data.foreach_get("uv", uv); c = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", c); c = c.reshape(-1, 3) / IN; c = np.c_[c[:, 0], c[:, 2], -c[:, 1]]; cn = np.empty(len(m.loops) * 3, np.float32); m.corner_normals.foreach_get("vector", cn); cn = cn.reshape(-1, 3); cn = np.c_[cn[:, 0], cn[:, 2], -cn[:, 1]]
    U.append(uv.reshape(-1, 2)[L].reshape(-1, 3, 2)); P.append(c[V].reshape(-1, 3, 3)); N.append(cn[L].reshape(-1, 3, 3)); O.append(np.full(n, len(noms))); noms.append(o.name); M += [m.materials[i].name for i in mi]
np.savez(A[1], u=np.concatenate(U), p=np.concatenate(P), n=np.concatenate(N), o=np.concatenate(O), noms=np.array(noms), m=np.array(M)); print("ecrit", sum(map(len, U)), "triangles")
