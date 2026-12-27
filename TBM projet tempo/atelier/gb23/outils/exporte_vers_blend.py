# -*- coding: utf-8 -*-
"""Relit les fichiers glTF exportés (tous les niveaux) et en fait un fichier que voir.py ou studio.py savent montrer : c'est le modèle du jeu que l'on voit, pas le fichier maître.
Objets nommés N0_..., N1_... : voir.py ... seul=N2_ ne montre que le niveau 2. Vraies textures du projet ; matières simplifiées (couleur, rugosité, métal, relief, transparence).
    blender --background --python exporte_vers_blend.py -- <dossier model> <dossier texture> <sortie.blend> [etat=GPU_CABLE:0,GPU_CAPOT:100] [allume=1] [clics=1 : montre aussi les boîtes de clic]"""
import sys, os, json
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "..", "..", "commun")]
import chemin, file_attente, bpy, famille as FA
import numpy as np
from verifier_export import G
from verifier_pente import mondes

A = sys.argv[sys.argv.index("--") + 1:]; D, TX, SORTIE = A[:3]; Q = dict(a.split("=", 1) for a in A[3:]); ETAT = {"GPU_CABLE": 0.0, **{k: float(v) for k, v in (x.split(":") for x in Q.get("etat", "").split(",") if x)}}; IN = .0254
S = np.diag([IN, IN, IN, 1.0]); PL = np.linalg.inv(S @ np.asarray(FA.MODELES["TBM960_GROUPE_PARC"]["place"], float) @ np.linalg.inv(S))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
SC = bpy.context.scene; MAT = {}


def matiere(m, j):
    if m["name"] in MAT: return MAT[m["name"]]
    x = MAT[m["name"]] = bpy.data.materials.new(m["name"]); x.use_nodes = True; nt = x.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); pb = m.get("pbrMetallicRoughness", {}); L = nt.links

    def image(t, donnees):
        im = j["textures"][t]; i = im.get("source", im.get("extensions", {}).get("MSFT_texture_dds", {}).get("source")); n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(os.path.join(TX, os.path.basename(j["images"][i]["uri"])), check_existing=True); n.image.colorspace_settings.name = "Non-Color" if donnees else "sRGB"; return n
    if "baseColorTexture" in pb:
        c = image(pb["baseColorTexture"]["index"], False); L.new(c.outputs[0], b.inputs["Base Color"])
        if m.get("alphaMode") in ("BLEND", "MASK") or "decal" in json.dumps(m.get("extensions", {})): L.new(c.outputs[1], b.inputs["Alpha"])
    else: q = pb.get("baseColorFactor", [1, 1, 1, 1]); b.inputs["Base Color"].default_value = q; b.inputs["Alpha"].default_value = .12 if "GLACE" in m["name"] else 1
    b.inputs["Roughness"].default_value = pb.get("roughnessFactor", .4) if "GLACE" not in m["name"] else .03; b.inputs["Metallic"].default_value = 0
    if "metallicRoughnessTexture" in pb: c = image(pb["metallicRoughnessTexture"]["index"], True); s = nt.nodes.new("ShaderNodeSeparateColor"); L.new(c.outputs[0], s.inputs[0]); L.new(s.outputs[1], b.inputs["Roughness"]); L.new(s.outputs[2], b.inputs["Metallic"])
    if "normalTexture" in m:                                                      # carte DirectX : le vert est retourné
        c = image(m["normalTexture"]["index"], True); s, k, i, n = (nt.nodes.new("ShaderNode" + z) for z in ("SeparateColor", "CombineColor", "Math", "NormalMap")); i.operation = "SUBTRACT"; i.inputs[0].default_value = 1; L.new(c.outputs[0], s.inputs[0]); L.new(s.outputs[0], k.inputs[0]); L.new(s.outputs[1], i.inputs[1]); L.new(i.outputs[0], k.inputs[1]); L.new(s.outputs[2], k.inputs[2]); L.new(k.outputs[0], n.inputs["Color"]); L.new(n.outputs[0], b.inputs["Normal"])
    if "VOYANT" in m["name"] and Q.get("allume"): b.inputs["Emission Color"].default_value = (*pb.get("baseColorFactor", [1, 1, 1, 1])[:3], 1); b.inputs["Emission Strength"].default_value = 2.5
    return x


for q in range(9):
    f = os.path.join(D, "TBM960_GROUPE_PARC_LOD%d.gltf" % q)
    if not os.path.exists(f): break
    g = G(f); W = [PL @ w for w in mondes(g, ETAT)]; nt = 0
    for i, n in enumerate(g.N):
        if "mesh" not in n or (n["name"].startswith("CLIC_") and not Q.get("clics")) or ("VOYANT" in n["name"] and not Q.get("allume")): continue
        for k, p in enumerate(g.j["meshes"][n["mesh"]]["primitives"]):
            a = p["attributes"]; X, N = g.acc(a["POSITION"]).astype(float), g.acc(a["NORMAL"]).astype(float); T = g.acc(p["indices"])[:, 0].astype(int).reshape(-1, 3)
            if "skin" in n:
                s = g.j["skins"][n["skin"]]; B = g.acc(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); M = np.array([W[o] @ b for o, b in zip(s["joints"], B)]); w, jt = g.acc(a["WEIGHTS_0"]).astype(float), g.acc(a["JOINTS_0"]).astype(int); MM = sum(w[:, r, None, None] * M[jt[:, r]] for r in range(4)); X = np.einsum("nij,nj->ni", MM[:, :3, :3], X) + MM[:, :3, 3]; N = np.einsum("nij,nj->ni", MM[:, :3, :3], N)
            else: X = X @ W[i][:3, :3].T + W[i][:3, 3]; N = N @ W[i][:3, :3].T
            b_ = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1); me = bpy.data.meshes.new("N%d_%s_%d" % (q, n["name"], k)); me.from_pydata(b_(X).tolist(), [], T.tolist()); nt += len(T); li = T.ravel()
            if "TEXCOORD_0" in a: uv = g.acc(a["TEXCOORD_0"]).astype(float); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.stack([uv[li, 0], 1 - uv[li, 1]], 1).astype(np.float32).ravel())
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.normals_split_custom_set(b_(N)[li].tolist()) if len(me.loops) == len(li) else None; me.materials.append(matiere(g.j["materials"][p["material"]], g.j)); o = bpy.data.objects.new(me.name, me); SC.collection.objects.link(o); o["os"] = "SOL"; o["atlas"] = "P"; o["module"] = "niveau%d" % q; o["cote"] = ""
    print("NIVEAU %d : %d triangles relus" % (q, nt), flush=True)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=SORTIE, compress=True); print("ECRIT", SORTIE)
