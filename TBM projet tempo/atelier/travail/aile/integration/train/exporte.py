import sys; W_ = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W_ + "commun", W_ + "aile"]
import chemin, file_attente
# maillages du .blend -> npz (repere H, pouces) : sommets par triangle, normales par coin, matiere, groupe, piece
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; T, N, M, G, O, noms, gr, mats = [], [], [], [], [], [], [], []
for o in bpy.context.scene.objects:
    if o.type != "MESH" or "os" not in o: continue
    me = o.data; me.calc_loop_triangles(); W = np.array(o.matrix_world); v = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) / IN
    n = len(me.loop_triangles); t = np.empty(3 * n, int); me.loop_triangles.foreach_get("vertices", t); l = np.empty(3 * n, int); me.loop_triangles.foreach_get("loops", l); mi = np.empty(n, int); me.loop_triangles.foreach_get("material_index", mi)
    cn = np.empty(3 * len(me.loops)); me.corner_normals.foreach_get("vector", cn); cn = cn.reshape(-1, 3) @ W[:3, :3].T; cn = np.stack([cn[:, 0], cn[:, 2], -cn[:, 1]], 1)
    k = [s.material.name if s.material else "?" for s in o.material_slots] or ["?"]
    for q in k:
        if q not in mats: mats.append(q)
    if o["os"] not in gr: gr.append(o["os"])
    noms.append(o.name); T.append(v[t].reshape(-1, 3, 3)); N.append(cn[l].reshape(-1, 3, 3)); M.append(np.array([mats.index(q) for q in k])[np.clip(mi, 0, len(k) - 1)]); G.append(np.full(n, gr.index(o["os"]))); O.append(np.full(n, len(noms) - 1))
np.savez(A[1], T=np.concatenate(T), N=np.concatenate(N), M=np.concatenate(M), G=np.concatenate(G), O=np.concatenate(O), noms=np.array(noms), groupes=np.array(gr), matieres=np.array(mats)); print("exporte", sum(map(len, T)), "triangles", len(noms), "objets")
