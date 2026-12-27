# -*- coding: utf-8 -*-
"""Matieres du moteur vues par les cameras de la video du vrai 960, capot ouvert, sous un ciel couvert comme le jour du film (image sans courbe de contraste, pour des mesures justes), avec la carte des pieces qui permet de mesurer chacune dans la meme zone que sur la photo (compare_matieres.py).
    blm matieres_video.py <fichier.blend> <dossier des images> vues=874,865d,854 [nom=apres] [direct=1] [large=1200] [passes=64] [expo=0] [sol=.25 : clarte du parking, qui eclaire par dessous]
fichier.blend : fichier maitre fini (TBM960_MOTEUR.blend, textures cuites), ou moteur1.blend avec direct=1 : les matieres sont alors calculees sans cuisson, a la finesse de l'image (reglage rapide des valeurs).
Images ecrites : <vue>_<nom>.png, et <vue>_<nom>_pieces.npz (numero de piece et de matiere de chaque pixel, noms)."""
import sys, os, json, math
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(os.path.dirname(ICI), "avion", "src"); sys.path.insert(0, S)
import bpy
import numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A[2:] if "=" in a); IN = .0254; NOM = O.get("nom", "apres"); os.makedirs(A[1], exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(A[0])); SC = bpy.context.scene; M_ = [o for o in SC.objects if o.type == "MESH" and len(o.data.polygons)]; B = lambda p: Vector((p[0], -p[2], p[1]))
for o in [o for o in SC.objects if o.type == "LIGHT"]: o.hide_render = True
if O.get("direct"):
    import matieres_moteur as MM, articulations as AR, faces_moteur as FM
    MM.pose_matieres(os.path.dirname(os.path.abspath(A[0]))); ART = AR.liste(SC["portes"])
    for m in bpy.data.materials:
        nt = m.node_tree
        if not nt or "PBR" not in nt.nodes: continue
        p = nt.nodes["PBR"]; s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(nt.nodes["COULEUR"].outputs[0], p.inputs["Base Color"]); nt.links.new(nt.nodes["ORM"].outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], p.inputs["Roughness"]); nt.links.new(s.outputs[2], p.inputs["Metallic"]); nt.links.new(p.outputs[0], nt.nodes["SORTIE"].inputs[0])
        if m.name == "capot_ext":
            for l in list(p.inputs["Base Color"].links): nt.links.remove(l)
            p.inputs["Base Color"].default_value = (.035, .037, .042, 1)      # l'avion filme est gris fonce
    for o in M_:
        MM.repos(o.data)
        if "atlas" in o: o.matrix_world = Matrix(FM.pose(o, ART, AR.IMAGES).tolist())
else:
    c = bpy.data.objects.get("COMMANDES")
    if c is not None: c["PORTE_GAUCHE"] = c["PORTE_DROITE"] = 100.0; c.update_tag()
bpy.context.view_layer.update()
# ciel couvert : clair partout au-dessus de l'horizon, un peu plus d'un cote, sol de parking sombre
SC.render.engine = "CYCLES"; SC.cycles.samples = int(O.get("passes", 64)); SC.cycles.use_denoising = True; SC.cycles.use_adaptive_sampling = True; SC.view_settings.view_transform = "Standard"; SC.view_settings.look = "None"; SC.view_settings.exposure = float(O.get("expo", 0)); SC.render.film_transparent = False; SC.render.resolution_percentage = 100
P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices()
for d in P.devices: d.use = d.type == "OPTIX"
SC.cycles.device = "GPU"
if SC.world is None: SC.world = bpy.data.worlds.new("MONDE")
SC.world.use_nodes = True; nt = SC.world.node_tree; nt.nodes.clear(); L = nt.links.new; N = nt.nodes.new; tc = N("ShaderNodeTexCoord"); sx = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sx.inputs[0]); mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; L(sx.outputs["Z"], mr.inputs[0]); r = N("ShaderNodeValToRGB"); L(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements
e[0].color = (.10, .095, .088, 1); e[1].color = (.62, .72, .86, 1)
for x, c in ((.485, (.15, .145, .135, 1)), (.505, (.70, .72, .74, 1)), (.62, (.92, .95, 1.0, 1))): k = e.new(x); k.color = c
vm = N("ShaderNodeVectorMath"); vm.operation = "DOT_PRODUCT"; L(tc.outputs["Generated"], vm.inputs[0]); vm.inputs[1].default_value = Vector((.55, .55, .63)).normalized(); m2 = N("ShaderNodeMapRange"); m2.inputs[1].default_value = .1; m2.inputs[2].default_value = 1; m2.inputs[3].default_value = .80; m2.inputs[4].default_value = 1.9; m2.interpolation_type = "SMOOTHSTEP"; L(vm.outputs["Value"], m2.inputs[0]); bg = N("ShaderNodeBackground"); L(r.outputs[0], bg.inputs[0]); L(m2.outputs[0], bg.inputs[1]); L(bg.outputs[0], N("ShaderNodeOutputWorld").inputs[0])
sol = bpy.data.lights.new("SOL", "SUN"); cam = bpy.data.objects.new("CAM_VIDEO", bpy.data.cameras.new("CAM_VIDEO")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .004; cam.data.clip_end = 200
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -1.75)); pl = bpy.context.object; pl.name = "SOL_PARKING"; m = bpy.data.materials.new("SOL_PARKING"); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); g_ = float(O.get("sol", .25)); b.inputs["Base Color"].default_value = (g_, g_ * .98, g_ * .93, 1); b.inputs["Roughness"].default_value = .9; pl.data.materials.append(m)
Q = json.load(open(os.path.join(ICI, "video_moteur", "cameras.json"), encoding="utf8")); VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
E = bpy.data.objects.new("ETIRE_VIDEO", None); SC.collection.objects.link(E); E.scale = (1, 1 / .967, 1); E.location = (0, (31.53 + 3.85 - (31.6 + 3.85) / .967) * IN, 0)
for o in [o for o in SC.objects if o.parent is None and o not in (E, cam, pl)]: o.parent = E; o.matrix_parent_inverse = Matrix()
# carte des pieces : une couleur unie par piece (rouge et vert) et par matiere (bleu : attribut de face fin_no, s'il existe)
idm = bpy.data.materials.new("CARTE_PIECES"); idm.use_nodes = True; n = idm.node_tree; n.nodes.clear(); oi = n.nodes.new("ShaderNodeObjectInfo"); at = n.nodes.new("ShaderNodeAttribute"); at.attribute_name = "fin_no"; sp = n.nodes.new("ShaderNodeSeparateColor"); co = n.nodes.new("ShaderNodeCombineColor"); em = n.nodes.new("ShaderNodeEmission"); ou = n.nodes.new("ShaderNodeOutputMaterial"); n.links.new(oi.outputs["Color"], sp.inputs[0]); n.links.new(sp.outputs[0], co.inputs[0]); n.links.new(sp.outputs[1], co.inputs[1]); dv = n.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = 256; n.links.new(at.outputs["Fac"], dv.inputs[0]); n.links.new(dv.outputs[0], co.inputs[2]); n.links.new(co.outputs[0], em.inputs[0]); n.links.new(em.outputs[0], ou.inputs[0])
FIN = sorted({s.material.name for o in M_ for s in o.material_slots if s.material}) if O.get("direct") else json.loads(SC.get("finitions", "[]")); NP = ["fond"] + [o.name for o in M_]
for i, o in enumerate(M_):
    o.color = (((i + 1) % 256) / 256, ((i + 1) // 256) / 256, 0, 1)
    if O.get("direct"):
        k = np.zeros(len(o.data.polygons), np.int32); o.data.polygons.foreach_get("material_index", k); a = o.data.attributes.get("fin_no") or o.data.attributes.new("fin_no", "FLOAT", "FACE"); a.data.foreach_set("value", (np.array([FIN.index(s.material.name) + 1 for s in o.material_slots])[k]).astype(np.float32))
pl.color = (0, 0, 0, 1)


def deforme(P, a, b, a0, a1, b0, b1, W2, H2, net):
    u = np.clip((a - a0) / (a1 - a0) * W2 - .5, 0, W2 - 1.001); w = np.clip((b - b0) / (b1 - b0) * H2 - .5, 0, H2 - 1.001)
    if net: return P[np.round(w).astype(int), np.round(u).astype(int)]
    i, j = w.astype(int), u.astype(int); fi, fj = (w - i)[..., None], (u - j)[..., None]; return (P[i, j] * (1 - fi) + P[i + 1, j] * fi) * (1 - fj) + (P[i, j + 1] * (1 - fi) + P[i + 1, j + 1] * fi) * fj


def lis(f, W, H):
    I = bpy.data.images.load(f, check_existing=False); I.colorspace_settings.name = "Non-Color"; x = np.empty(W * H * 4, np.float32); I.pixels.foreach_get(x); bpy.data.images.remove(I); return x.reshape(H, W, 4)[::-1]


for vue in O.get("vues", "874").split(","):
    v = Q["vues"][vue]; c = Q["cameras"][v["cam"]]; W1 = int(O.get("large", 1200)); H1 = int(round(W1 * v["taille"][1] / v["taille"][0])); X, Y = np.meshgrid((np.arange(W1) + .5) / W1 * v["taille"][0] / v["k"] + v["x0"], (np.arange(H1) + .5) / H1 * v["taille"][1] / v["k"] + v["y0"]); a, b = (X - c["cx"]) / c["f"], (Y - c["cy"]) / c["f"]; q = 1 - c["k1"] * (a * a + b * b); a, b = a * q, b * q
    m = .004; a0, a1, b0, b1 = a.min() - m, a.max() + m, b.min() - m, b.max() + m; W2 = int(W1 * 1.15); H2 = int(W2 * (b1 - b0) / (a1 - a0)); M = (VB3 @ Matrix(c["R"]).transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ Vector(c["C"])) * IN; cam.matrix_world = M
    cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = 36 / (a1 - a0); cam.data.shift_x = (a0 + a1) / 2 / (a1 - a0); cam.data.shift_y = -(b0 + b1) / 2 / (a1 - a0); R = SC.render; R.resolution_x, R.resolution_y = W2, H2; g = os.path.join(A[1], "%s_%s.png" % (vue, NOM)); R.filepath = g; R.image_settings.file_format = "PNG"; R.image_settings.color_mode = "RGB"; bpy.ops.render.render(write_still=True); P = deforme(lis(g, W2, H2), a, b, a0, a1, b0, b1, W2, H2, False)
    J = bpy.data.images.new("v" + vue, W1, H1); J.colorspace_settings.name = "Non-Color"; P[..., 3] = 1; J.pixels.foreach_set(P[::-1].astype(np.float32).ravel()); J.filepath_raw = g; J.file_format = "PNG"; J.save(); print("image", g, flush=True)
    s = (SC.cycles.samples, SC.cycles.use_denoising, SC.view_settings.view_transform, SC.view_settings.look, SC.view_settings.exposure); SC.cycles.samples = 1; SC.cycles.use_denoising = False; SC.cycles.pixel_filter_type = "BOX"; SC.view_settings.look = "None"; SC.view_settings.view_transform = "Raw"; SC.view_settings.exposure = 0; SC.view_layers[0].material_override = idm; k = os.path.join(A[1], "_carte.exr"); R.image_settings.file_format = "OPEN_EXR"; R.image_settings.color_depth = "32"; R.filepath = k; bpy.ops.render.render(write_still=True)
    K = np.round(deforme(lis(k, W2, H2), a, b, a0, a1, b0, b1, W2, H2, True)[..., :3] * 256).astype(int); os.remove(k); np.savez_compressed(os.path.join(A[1], "%s_%s_pieces.npz" % (vue, NOM)), piece=(K[..., 0] + 256 * K[..., 1]).astype(np.uint16), matiere=K[..., 2].astype(np.uint8), noms=np.array(NP), finitions=np.array(["?"] + list(FIN)))
    SC.view_layers[0].material_override = None; SC.cycles.samples, SC.cycles.use_denoising, SC.view_settings.view_transform, SC.view_settings.look, SC.view_settings.exposure = s; SC.cycles.pixel_filter_type = "BLACKMAN_HARRIS"; R.image_settings.file_format = "PNG"
