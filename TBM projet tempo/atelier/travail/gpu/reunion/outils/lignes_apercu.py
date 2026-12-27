# lignes_apercu.py -- <dossier modules> <sortie.blend> : les joints peints (LIGNES) sous forme de fils noirs tres fins, pour les rendus de controle seulement (voir.py avec=...). Ne fait pas partie du modele.
import bpy, sys, json, os, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; D, S = A[:2]; IN = .0254
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
m = bpy.data.materials.new("JOINT_PEINT_APERCU"); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.012, .012, .013, 1); b.inputs["Roughness"].default_value = .8
V, F = [], []
for f in sorted(os.listdir(D)):
    if not f.endswith(".json"): continue
    for l in json.load(open(os.path.join(D, f), encoding="utf-8"))["lignes"]:
        P = np.array(l["P"], float); r = l.get("largeur", .05) / 2 * .8; P = P[np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6]]
        T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; h = np.where(np.abs(T[:, 1:2]) < .8, np.array([[0, 1.0, 0]]), np.array([[1.0, 0, 0]])); N = np.cross(T, h); N /= np.linalg.norm(N, axis=1)[:, None]; B = np.cross(T, N); i0 = len(V)
        for p, n, q in zip(P, N, B): V += [p + r * n, p + r * q, p - r * n, p - r * q]
        F += [(i0 + 4 * i + j, i0 + 4 * i + (j + 1) % 4, i0 + 4 * i + 4 + (j + 1) % 4, i0 + 4 * i + 4 + j) for i in range(len(P) - 1) for j in range(4)]
V = np.array(V); W = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1) * IN; me = bpy.data.meshes.new("LIGNES_APERCU"); me.from_pydata(W.tolist(), [], F); me.materials.append(m); o = bpy.data.objects.new("LIGNES_APERCU", me); bpy.context.scene.collection.objects.link(o)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=S, compress=True); print("LIGNES", len(F), "faces")
