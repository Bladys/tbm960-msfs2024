# -*- coding: utf-8 -*-
"""Regarde des modeles EXPORTES (glTF source et leurs textures), avec la meme lumiere avant et apres.
bl vues_modele.py <dossier images> <prefixe> "modeles=<a.gltf>@<dossier textures>[@axe:<tour en degres> | @avion (piece de l'avion ramenee dans le repere de l'helice) | @pose:x,y,z,lacet];<b.gltf>@<dossier>" "vues=nom:ox,oy,oz:cx,cy,cz:champ;..." | helice=face,decoupe,...  (cameras.py : pouces, axe de l'helice, calage et soleil compris) [temps=ANIM:secondes,...] [taille=1400x1000] [passes=48] [sdir=x,y,z] [soleil=3.2] [ciel=.8] [sol=<y en m>] [expo=0] [cache=noeud,noeud] [gris=1]
Repere du jeu, en metres : x gauche, y haut, z avant ; sdir : vers le soleil. Le materiau suit les cartes du jeu : ALBD, COMP (occlusion, rugosite, metal), NORM DirectX ; une face vue de dos est transparente."""
import sys, os, math
sys.dont_write_bytecode = True
import bpy
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils"); from gltf_np import Modele, trs
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cameras as CAM
A = sys.argv[sys.argv.index("--") + 1:]; D, PRE = A[:2]; O = dict(a.split("=", 1) for a in A[2:]); B = lambda p: Vector((p[0], -p[2], p[1])); TEX = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/projet/texture"
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
SC = bpy.context.scene; temps = {x.split(":")[0]: float(x.split(":")[1]) for x in O.get("temps", "").split(",") if x}; cache = set(x for x in O.get("cache", "").split(",") if x); tri = 0


def matiere(m, j, dos):
    nom = m.get("name", "sans"); cle = nom + "@" + dos
    if cle in bpy.data.materials: return bpy.data.materials[cle]
    q = bpy.data.materials.new(cle); q.use_nodes = True; nt = q.node_tree; pr = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); so = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); p = m.get("pbrMetallicRoughness", {}); ext = m.get("extensions", {})

    def img(t, srgb):
        if not t: return None
        f = os.path.basename(j["images"][j["textures"][t["index"]]["source"]]["uri"] if "source" in j["textures"][t["index"]] else j["images"][j["textures"][t["index"]]["extensions"]["MSFT_texture_dds"]["source"]]["uri"]); c = next((x for x in (os.path.join(dos, f), os.path.join(os.path.dirname(dos.rstrip("/")), "texture", f), os.path.join(TEX, f)) if os.path.exists(x)), None)      # livree, puis textures de base du meme projet
        if not c: print("texture absente", f); return None
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(c, check_existing=True); n.image.colorspace_settings.name = "sRGB" if srgb else "Non-Color"; return n
    a, c, n = img(p.get("baseColorTexture"), 1), img(p.get("metallicRoughnessTexture"), 0), img(m.get("normalTexture"), 0); f = p.get("baseColorFactor", [1, 1, 1, 1]); pr.inputs["Base Color"].default_value = (*f[:3], 1); pr.inputs["Roughness"].default_value = p.get("roughnessFactor", 1); pr.inputs["Metallic"].default_value = p.get("metallicFactor", 1)
    if a and not O.get("gris"):
        if a.image.channels == 4 and m.get("alphaMode", "OPAQUE") != "OPAQUE": nt.links.new(a.outputs[1], pr.inputs["Alpha"])
        nt.links.new(a.outputs[0], pr.inputs["Base Color"])
    if O.get("gris"): pr.inputs["Base Color"].default_value = (.5, .5, .5, 1); pr.inputs["Metallic"].default_value = 0; pr.inputs["Roughness"].default_value = .45
    elif c: s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(c.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], pr.inputs["Roughness"]); nt.links.new(s.outputs[2], pr.inputs["Metallic"])
    if n:
        s = nt.nodes.new("ShaderNodeSeparateColor"); k = nt.nodes.new("ShaderNodeCombineColor"); v = nt.nodes.new("ShaderNodeMath"); v.operation = "SUBTRACT"; v.inputs[0].default_value = 1; nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(n.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], v.inputs[1]); nt.links.new(s.outputs[0], k.inputs[0]); nt.links.new(v.outputs[0], k.inputs[1]); nt.links.new(s.outputs[2], k.inputs[2]); nt.links.new(k.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], pr.inputs["Normal"])
    if "ECRAN" in nom: pr.inputs["Emission Color"].default_value = (.10, .13, .17, 1); pr.inputs["Emission Strength"].default_value = .5; pr.inputs["Metallic"].default_value = 0; pr.inputs["Roughness"].default_value = .12
    g = nt.nodes.new("ShaderNodeNewGeometry"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(g.outputs["Backfacing"], mx.inputs[0]); nt.links.new(pr.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2])
    if not m.get("doubleSided"): nt.links.new(mx.outputs[0], so.inputs[0])
    return q


def charge(temps):
    """tous les modeles, animations a l'instant voulu"""
    global tri
    tri = 0
    for o in [o for o in bpy.data.objects if o.type == "MESH" and o.name != "SOL"]: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    for x in O["modeles"].split(";"):
        f, dos, pose = (x.split("@") + ["", ""])[:3]; m = Modele(f); dos = dos or os.path.join(os.path.dirname(os.path.dirname(f)), "texture"); an = {a["name"] for a in m.j.get("animations", [])}; W = m.mondes({k: v for k, v in temps.items() if k in an}); base = np.eye(4)
        if pose.startswith("axe:"): a = math.radians(float(pose[4:])) / 2; base = trs((-.0057153, -.0019062, -.0001663), (.00872355, -.02617595, .00022843, .99961926)) @ trs(r=(0, 0, math.sin(a), math.cos(a)))      # TBM960_AXE_HELICE
        elif pose == "avion": base = np.linalg.inv(trs((-.0057153, -.0019062, -.0001663), (.00872355, -.02617595, .00022843, .99961926)))
        elif pose.startswith("pose:"): v = [float(k) for k in pose[5:].split(",")] + [0.0]; a = math.radians(v[3]) / 2; base = trs(v[:3], (0, math.sin(a), 0, math.cos(a)))
        for nom, (i, k), ma, X, I in m.morceaux({k: v for k, v in temps.items() if k in an}, base):
            if cache & set(m.ancetres(i)) or "ASOBO_material_invisible" in ma.get("extensions", {}) or "CLIC" in ma.get("name", ""): continue
            p = m.j["meshes"][m.N[i]["mesh"]]["primitives"][k]; N = m.lit(p["attributes"]["NORMAL"]).astype(float); N = N / 127.0 if np.abs(N).max() > 2 else N; U = m.lit(p["attributes"]["TEXCOORD_0"]).astype(float) if "TEXCOORD_0" in p["attributes"] else np.zeros((len(X), 2))
            if "skin" in m.N[i]:
                s = m.j["skins"][m.N[i]["skin"]]; BM = m.lit(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); J = np.stack([W[q] @ b for q, b in zip(s["joints"], BM)]); N = np.einsum("vj,vjab,vb->va", m.lit(p["attributes"]["WEIGHTS_0"]).astype(float), J[m.lit(p["attributes"]["JOINTS_0"])][:, :, :3, :3], N[:, :3])
            else: N = N[:, :3] @ np.linalg.inv(W[i][:3, :3])
            N = N @ base[:3, :3].T
            me = bpy.data.meshes.new(nom); me.from_pydata(np.stack([X[:, 0], -X[:, 2], X[:, 1]], 1).tolist(), [], I.tolist()); me.materials.append(matiere(ma, m.j, dos)); me.polygons.foreach_set("use_smooth", [True] * len(I)); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.c_[U[I.ravel(), 0], 1 - U[I.ravel(), 1]].astype(np.float32).ravel()); n = np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); me.normals_split_custom_set(n[I.ravel()].tolist()); o = bpy.data.objects.new(nom, me); SC.collection.objects.link(o); tri += len(I)
    print("triangles charges :", tri)


W_, H_ = (int(x) for x in O.get("taille", "1400x1000").split("x")); SC.render.engine = "CYCLES"; SC.cycles.samples = int(O.get("passes", 48)); SC.cycles.use_denoising = True; SC.cycles.transparent_max_bounces = 32; SC.render.resolution_x, SC.render.resolution_y = W_, H_; SC.render.resolution_percentage = 100; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"; SC.view_settings.exposure = float(O.get("expo", 0)); P = bpy.context.preferences.addons["cycles"].preferences
try:
    P.compute_device_type = "OPTIX"; P.get_devices()
    for d in P.devices: d.use = d.type == "OPTIX"
    SC.cycles.device = "GPU"
except Exception as e: print("carte graphique indisponible :", e)
SC.world = bpy.data.worlds.new("M2"); SC.world.use_nodes = True; nt = SC.world.node_tree; nt.nodes.clear(); bg = nt.nodes.new("ShaderNodeBackground"); so = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], so.inputs[0]); r = nt.nodes.new("ShaderNodeValToRGB"); tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1
nt.links.new(tc.outputs["Generated"], sx.inputs[0]); nt.links.new(sx.outputs["Z"], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(O.get("ciel", .8)); e = r.color_ramp.elements; e[0].color = (.16, .15, .14, 1); e[1].color = (.36, .52, .80, 1); k = e.new(.49); k.color = (.24, .23, .21, 1); k = e.new(.53); k.color = (.86, .90, .95, 1)
s = bpy.data.lights.new("SOLEIL", "SUN"); s.angle = math.radians(1.0); s.energy = float(O.get("soleil", 3.2)); so_ = bpy.data.objects.new("SOLEIL", s); SC.collection.objects.link(so_); so_.rotation_euler = (-B([float(v) for v in O.get("sdir", ".9,1.6,1.0").split(",")])).to_track_quat("-Z", "Y").to_euler()
if O.get("sol"):
    y = float(O["sol"]); sol = bpy.data.meshes.new("SOL"); sol.from_pydata([(-20, -20, y), (20, -20, y), (20, 20, y), (-20, 20, y)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new("SOL", sol); SC.collection.objects.link(o); m = bpy.data.materials.new("SOL"); m.use_nodes = True; q = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); q.inputs["Roughness"].default_value = .92; n = m.node_tree.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 160; n.inputs["Detail"].default_value = 4; c = m.node_tree.nodes.new("ShaderNodeValToRGB"); c.color_ramp.elements[0].color = (.10, .098, .094, 1); c.color_ramp.elements[1].color = (.27, .262, .25, 1); tc_ = m.node_tree.nodes.new("ShaderNodeTexCoord"); m.node_tree.links.new(tc_.outputs["Object"], n.inputs["Vector"]); m.node_tree.links.new(next(x for x in n.outputs if x.name in ("Factor", "Fac")), c.inputs[0]); m.node_tree.links.new(c.outputs[0], q.inputs["Base Color"]); sol.materials.append(m)
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .005; cam.data.clip_end = 200
def prend(n, o, c, ch): z = (o - c).normalized(); h = Vector((0, 0, 1)) if abs(z.z) < .985 else Vector((0, -1, 0)); x = h.cross(z).normalized(); y = z.cross(x); cam.matrix_world = Matrix.Translation(o) @ Matrix((x, y, z)).transposed().to_4x4(); cam.data.sensor_width = 36; cam.data.lens = 18 / math.tan(math.radians(float(ch) / 2)); SC.render.filepath = os.path.join(D, PRE + n + ".png"); bpy.ops.render.render(write_still=True); print("image", PRE + n, flush=True)


if "helice" in O:
    pris = None
    for n in sorted(O["helice"].split(","), key=lambda n: CAM.VUES[n][3]):
        o, c, ch, beta, tour, sd, fs, fc = CAM.VUES[n]
        if beta != pris: charge(dict(temps, PROPELLER_PITCH=(90 - beta) / 30)); pris = beta
        s.energy = fs; bg.inputs[1].default_value = fc; so_.rotation_euler = (-B(sd)).to_track_quat("-Z", "Y").to_euler(); prend(n, B(o) * .0254, B(c) * .0254, ch)
else:
    charge(temps)
    for v in O["vues"].split(";"): n, o, c, ch = v.split(":")[:4]; o, c = (B([float(x) for x in w.split(",")]) for w in (o, c)); prend(n, o, c, ch)
