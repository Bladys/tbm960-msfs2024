# -*- coding: utf-8 -*-
"""final_blend.py (Blender, par bl) : coque_plafond.blend + pieds neufs + retouches de pieces6_porte.py (casquette, pare-soleil, pieds de pare-soleil) -> sortie/coque_final.blend. N'ecrit pas ailleurs."""
import bpy, sys, numpy as np; sys.dont_write_bytecode = True
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"; Q = T + "src/poste/coque/"; sys.path[:0] = [T + "src", T + "../avion/src/fuselage"]; import pieces6_porte as PO
bpy.ops.wm.open_mainfile(filepath=Q + "sortie/coque_plafond.blend", load_ui=False); z = np.load(Q + "travail/pieds_maille.npz"); B = lambda X: np.stack([X[:, 0], -X[:, 2], X[:, 1]], 1)
for g in "GD":
    o = bpy.data.objects["COQ_PIEDS_" + g]; v0 = o.data; assert np.allclose(np.array(o.matrix_world), np.eye(4)); P, N, U, L, f = (z[g + k] for k in "PNUTf"); X = B(P) * .0254; key, iu, inv = np.unique(np.c_[np.round(X * 1e6), np.repeat(f, L)].astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); st = np.r_[0, np.cumsum(L)[:-1]]
    F = [inv[a:a + b].tolist() for a, b in zip(st, L)]; ok = np.array([len(set(x)) == len(x) for x in F]); ga = np.repeat(ok, L); F = [x for x, k in zip(F, ok) if k]; me = bpy.data.meshes.new("x"); me.from_pydata(X[iu].tolist(), [], F); me.uv_layers.new(name="UVMap").data.foreach_set("uv", (U[ga] * [1, -1] + [0, 1]).astype(np.float32).ravel())
    for n in ("CKP_COQUE", "CKP_COQUE__GARNITURE"): me.materials.append(bpy.data.materials[n])
    me.polygons.foreach_set("material_index", (1 - f[ok]).astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); a = me.attributes.new("fin", "INT", "FACE"); a.data.foreach_set("value", f[ok].astype(np.int32)); me["finitions"] = v0["finitions"]      # 0 coque_bas, 1 coque_noir_mat, comme avant
    me["px_mm"] = 1.1; me.update(); me.normals_split_custom_set(B(N[ga]).tolist()); print(g, "faces", len(F), "ecrasees", int((~ok).sum()), "corrige par Blender", me.validate(verbose=False)); o.data = me; bpy.data.meshes.remove(v0); me.name = "COQ_PIEDS_" + g
D = bpy.data.objects; print("casquette (avant, apres, retires)", PO.retouche_casquette(D["COQ_CASQUETTE"]))
for n in ("SUP_032_01", "SUP_032_02"): print(n, "deplacement mm", round(PO.retouche_pare_soleil(D[n]), 1)); print(n + "_FIXE", round(PO.retouche_pied_soleil(D[n + "_FIXE"]), 1))
print("objets", len(D), sorted(o.name for o in D), "triangles", sum(len(p.vertices) - 2 for o in D if o.type == "MESH" for p in o.data.polygons)); print("finitions gardees", [(o.name, "finitions" in o.data, "fin" in o.data.attributes) for o in D if o.type == "MESH" and not ("finitions" in o.data and "fin" in o.data.attributes)])
bpy.ops.wm.save_as_mainfile(filepath=Q + "sortie/coque_final.blend", compress=True, copy=True); print("ecrit")
