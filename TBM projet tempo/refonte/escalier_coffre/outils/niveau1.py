# -*- coding: utf-8 -*-
"""Ce que le jeu montre de loin : bl niveau1.py <dossier contenant TBM960_FUSELAGE.blend> <sortie.blend> [niveaux=1] [modeles=TBM960_PORTES]
Reprend tel quel le calcul de exporter_fus.py (visibilite de loin, allegement), sans ecrire de glTF, et rend un fichier dont chaque piece garde son nom et son groupe : regarde2.py brut=1 le pose et le montre."""
import sys, os; sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A[2:] if "=" in a); R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SF = os.path.join(R, "avion", "src", "fuselage"); F = os.path.join(SF, "exporter_fus.py")
s = open(F, encoding="utf-8").read(); i = s.index("NIVEAUX = {}\n"); sys.argv = sys.argv[:sys.argv.index("--") + 1] + [os.path.abspath(A[0]), "tout"]; __file__ = F; exec(compile(s[:i], F, "exec"))
import bpy, numpy as np
Q_ = [int(x) for x in O.get("niveaux", "1").split(",")]; MO = O.get("modeles", "TBM960_PORTES").split(","); SORT = []
for q in range(1, max(Q_) + 1):                                                  # un niveau part de celui d'avant
    g.M = LISSE[M0]; C_ = {m: niveau(m, q) for m in DC.MODELES}; arbre(q, [C_[m][0] for m in DC.MODELES]); [C_[m].extend([etiquettes(m, q), relief(m, q)] + films(m, q)) for m in DC.MODELES]
    coll = bpy.data.collections.new("NIVEAU%d" % q); bpy.context.scene.collection.children.link(coll)
    for m in DC.MODELES:
        n0 = int((g.modele == m).sum()); L = [c for c in C_[m] if c]; print("NIVEAU %d %s : %d triangles sur %d" % (q, m, sum(len(c["T"]) for c in L), n0), flush=True)
        for k, f in enumerate(g.pieces):
            if f["modele"] != m: continue
            P_, N_, U_, T_, M_, z = [], [], [], [], [], 0
            for c in L:
                w = c["Q"] == k
                if not w.any(): continue
                v, j = np.unique(c["T"][w], return_inverse=True); P_.append(c["P"][v]); N_.append(c["N"][v]); U_.append(c["U"][v]); T_.append(j.reshape(-1, 3) + z); M_.append(c["M"][w]); z += len(v)
            tot = int((g.Q == k).sum())
            if m in MO: print("PIECE %d %-34s %6d %6d" % (q, f["nom"], tot, sum(len(t) for t in T_)))
            if not z: continue
            P_, N_, U_, T_, M_ = [np.concatenate(x) for x in (P_, N_, U_, T_, M_)]; a2 = np.linalg.norm(np.cross(P_[T_[:, 1]] - P_[T_[:, 0]], P_[T_[:, 2]] - P_[T_[:, 0]]), axis=1); T_, M_ = T_[a2 > 1e-12], M_[a2 > 1e-12]; V_ = lambda x: np.stack([x[:, 0], -x[:, 2], x[:, 1]], 1)
            me = bpy.data.meshes.new(f["nom"] + "_N%d" % q); me.from_pydata(V_(P_).tolist(), [], T_.tolist()); mm, jm = np.unique(M_, return_inverse=True); [me.materials.append(MATS[x]) for x in mm]; me.polygons.foreach_set("material_index", jm.reshape(-1).astype(np.int32)); me.polygons.foreach_set("use_smooth", [True] * len(T_)); u = me.uv_layers.new(name="UVMap"); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); u.data.foreach_set("uv", U_[li].astype(np.float32).ravel()); me.normals_split_custom_set_from_vertices(V_(N_).tolist())
            o = bpy.data.objects.new("N%d_" % q + f["nom"], me); coll.objects.link(o)
            for x in ("os", "atlas", "module"):
                if x in SRC[f["nom"]]: o[x] = SRC[f["nom"]][x]
            if q in Q_: SORT.append(o)
            else: o.name = "_" + o.name
for o in list(bpy.data.objects):
    if o not in SORT: bpy.data.objects.remove(o)
for o in SORT: o.name = o.name.split("_", 1)[1] if len(Q_) == 1 else o.name
CO = {}                                                                         # l'ombre peinte (couleur de sommet) n'est pas reprise ici : blanc, sinon tout est noir
for m_ in bpy.data.materials:
    CO[m_.name] = {getattr(n, "layer_name", "") or getattr(n, "attribute_name", "") for n in (m_.node_tree.nodes if m_.node_tree else []) if n.type in ("VERTEX_COLOR", "ATTRIBUTE")}
print("COULEURS", sorted({c for v in CO.values() for c in v}))
for o in SORT:
    for c in {c for x in o.data.materials if x for c in CO.get(x.name, ())} | {"Color"}:
        if c and c not in o.data.attributes: l_ = o.data.color_attributes.new(name=c, type="BYTE_COLOR", domain="CORNER"); l_.data.foreach_set("color", [1.0] * (4 * len(l_.data)))
for im in bpy.data.images:
    p = bpy.path.abspath(im.filepath); b = os.path.basename(p.replace("\\", "/")); ou = [d for d in O.get("textures", "").split("|") if d and os.path.exists(os.path.join(d, b))]
    if b and ou and (not os.path.exists(p) or "loin" in p or "essais" not in p): im.filepath = os.path.join(ou[0], b)
    if im.users: print("IMAGE", im.name, im.size[:], os.path.exists(bpy.path.abspath(im.filepath)), im.filepath[-90:])
bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[1]), compress=True); shutil_ = __import__("shutil"); shutil_.rmtree(TMP, ignore_errors=True); print("ecrit", A[1], len(SORT), "pieces", flush=True)
