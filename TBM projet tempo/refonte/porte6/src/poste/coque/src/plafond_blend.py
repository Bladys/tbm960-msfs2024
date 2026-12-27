# -*- coding: utf-8 -*-
"""plafond_blend.py (Blender, par bl) : etape 3. Ouvre src/poste/coque/sortie/coque_bas.blend, retire COQ_PAROI_G et COQ_PAROI_D, remplace la maille de COQ_PLAFOND, enregistre sortie/coque_plafond.blend. N'appelle pas le socle, n'ecrit pas ailleurs."""
import bpy, json, numpy as np
Q = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/coque/"; bpy.ops.wm.open_mainfile(filepath=Q + "sortie/coque_bas.blend", load_ui=False)
import bmesh
for n in ("COQ_PAROI_G", "COQ_PAROI_D", "COQ_ARRIERE_PROVISOIRE"): o = bpy.data.objects[n]; m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
o = bpy.data.objects["COQ_PLAFOND"]; v0 = o.data; fin = v0["finitions"]; z = np.load(Q + "travail/plafond_maille.npz"); P, N, U, T = z["P"], z["N"], z["U"], z["T"]
B = lambda X: np.stack([X[:, 0], -X[:, 2], X[:, 1]], 1); M = np.array(o.matrix_world); assert np.allclose(M, np.eye(4)) or True; Mi = np.linalg.inv(M); X = B(P) * .0254 @ Mi[:3, :3].T + Mi[:3, 3]; key, iu, inv = np.unique(np.round(X * 1e6).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); st = np.r_[0, np.cumsum(T)[:-1]]
F = [inv[a:a + b].tolist() for a, b in zip(st, T)]; ok = np.array([len(set(f)) == len(f) for f in F]); print("faces ecrasees retirees", int((~ok).sum())); garde = np.repeat(ok, T); F = [f for f, k in zip(F, ok) if k]; me = bpy.data.meshes.new("COQ_PLAFOND"); me.from_pydata(X[iu].tolist(), [], F)
me.uv_layers.new(name="UVMap").data.foreach_set("uv", (U[garde] * [1, -1] + [0, 1]).astype(np.float32).ravel())
for n in ("CKP_COQUE", "CKP_COQUE__GARNITURE"): me.materials.append(bpy.data.materials[n])
me.polygons.foreach_set("material_index", z["m"][ok].astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); a = me.attributes.new("fin", "INT", "FACE"); a.data.foreach_set("value", z["f"][ok].astype(np.int32)); me["finitions"] = fin
for k in v0.keys():
    if k != "finitions": me[k] = v0[k]
me["px_mm"] = 1.1      # densite de l ilot neuf (plafond_pose.py)
me.update(); nb = B(N[garde]) @ np.linalg.inv(Mi[:3, :3].T).T if False else B(N[garde]); me.normals_split_custom_set(nb.tolist()); print("proprietes", list(v0.keys()), "faces", len(me.polygons), "verifie", me.validate(verbose=False)); o.data = me; bpy.data.meshes.remove(v0); me.name = "COQ_PLAFOND"
p = bpy.data.objects["COQ_PLANCHER"]; bm = bmesh.new(); bm.from_mesh(p.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=(0, 151.6 * .0254, 0), plane_no=(0, 1, 0), clear_outer=True); bm.to_mesh(p.data); bm.free(); print("plancher coupe a", round(-max(v.co.y for v in p.data.vertices) / .0254, 2), "attributs", [a.name for a in p.data.attributes if not a.name.startswith(".")])      # la moquette de cabine (CABINE_PLANCHER_POSTE) continue dessous, meme hauteur
print([x.name for x in bpy.data.objects]); bpy.ops.wm.save_as_mainfile(filepath=Q + "sortie/coque_plafond.blend", compress=True, copy=True); print("ecrit")
