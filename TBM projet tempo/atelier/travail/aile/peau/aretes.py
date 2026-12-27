"""exporte les aretes caracteristiques (bord libre, angle vif, changement de matiere) de chaque objet, en pouces dans le repere H"""
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; D = {}
for o in bpy.data.objects:
    if o.type != "MESH": continue
    me = o.data; M = np.array(o.matrix_world); V = np.array([v.co[:] for v in me.vertices]); V = (V @ M[:3, :3].T + M[:3, 3]) / IN; X = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1); E = {}
    N = np.array([p.normal[:] for p in me.polygons]); m = np.array([p.material_index for p in me.polygons])
    for p in me.polygons:
        for k in p.edge_keys: E.setdefault(k, []).append(p.index)
    K = [k for k, f in E.items() if len(f) != 2 or m[f[0]] != m[f[1]] or float(N[f[0]] @ N[f[1]]) < .82]; D[o.name + "|S"] = np.array([[X[i], X[j]] for i, j in K]) if K else np.zeros((0, 2, 3)); me.calc_loop_triangles(); D[o.name + "|T"] = np.array([X[list(t.vertices)] for t in me.loop_triangles], np.float32)
np.savez(A[1], **D); print(len(D) // 2, "objets")
