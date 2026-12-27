# -*- coding: utf-8 -*-
"""Vues obligatoires de l'helice, memes cameras et meme lumiere avant et apres.
bl vues_helice.py <TBM960_HELICE.blend> <dossier images> <prefixe> [livree=<dossier de textures qui passe devant>] [vues=face,troisquarts,...] [passes=64] [taille=1500x1000] [capot=<TBM960_MOTEUR.blend>] [lumiere=soleil|couvert]
Repere H en pouces : x gauche, y haut, z nez ; origine au centre de l'helice ; sol a y = -54."""
import sys, os, math
sys.dont_write_bytecode = True
import bpy
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src"); import cotes as C
A = sys.argv[sys.argv.index("--") + 1:]; F, D, PRE = A[:3]; O = dict(a.split("=", 1) for a in A[3:]); IN = .0254; B = lambda p: Vector((p[0], -p[2], p[1]))
bpy.ops.wm.open_mainfile(filepath=F); SC = bpy.context.scene
for o in bpy.data.objects:
    if o.type == "LIGHT": o.hide_render = True
liv = O.get("livree")
if liv:
    for im in bpy.data.images:
        n = os.path.basename(im.filepath.replace("\\", "/"))
        if n and os.path.exists(os.path.join(liv, n)): im.filepath = os.path.join(liv, n).replace("/", "\\"); im.reload()
cal = bpy.data.objects.new("CALAGE", None); SC.collection.objects.link(cal); cal.matrix_world = Matrix(C.calage_blender().tolist()); T = bpy.data.objects.new("TOUR", None); SC.collection.objects.link(T); T.parent = cal; bpy.context.view_layer.update()
for o in [o for o in bpy.data.objects if o.parent is None and o not in (cal, T) and o.type in ("MESH", "ARMATURE")]: o.parent = T
if O.get("capot"):
    with bpy.data.libraries.load(O["capot"], link=False) as (a, b): b.collections = [c for c in a.collections if c in ("CAPOT", "ENTOURAGE", "MOTEUR")]
    n = 0
    for c in b.collections:
        SC.collection.children.link(c); n += len(c.all_objects)
        if c.name != "CAPOT" and not O.get("moteur"): c.hide_render = True
    if liv:
        for im in bpy.data.images:
            q = os.path.basename(im.filepath.replace("\\", "/"))
            if q and "HELICE" not in q and "CONE" not in q and os.path.exists(os.path.join(O.get("livree_capot", liv), q)): im.filepath = os.path.join(O.get("livree_capot", liv), q).replace("/", "\\")
    print("capot :", n, "objets")
W, H = (int(x) for x in O.get("taille", "1500x1000").split("x")); SC.render.engine = "CYCLES"; SC.cycles.samples = int(O.get("passes", 64)); SC.cycles.use_denoising = True; SC.render.resolution_x, SC.render.resolution_y = W, H; SC.render.resolution_percentage = 100; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"
P = bpy.context.preferences.addons["cycles"].preferences
try:
    P.compute_device_type = "OPTIX"; P.get_devices()
    for d in P.devices: d.use = d.type == "OPTIX"
    SC.cycles.device = "GPU"
except Exception as e: print("carte graphique indisponible :", e)
SC.world = bpy.data.worlds.new("M2"); SC.world.use_nodes = True; nt = SC.world.node_tree; nt.nodes.clear(); bg = nt.nodes.new("ShaderNodeBackground"); so = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], so.inputs[0]); r = nt.nodes.new("ShaderNodeValToRGB"); tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1
nt.links.new(tc.outputs["Generated"], sx.inputs[0]); nt.links.new(sx.outputs["Z"], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); e = r.color_ramp.elements; e[0].color = (.16, .15, .14, 1); e[1].color = (.36, .52, .80, 1); k = e.new(.49); k.color = (.24, .23, .21, 1); k = e.new(.53); k.color = (.86, .90, .95, 1)
s = bpy.data.lights.new("SOLEIL", "SUN"); s.angle = math.radians(1.0); S = bpy.data.objects.new("SOLEIL", s); SC.collection.objects.link(S)
sol = bpy.data.meshes.new("SOL"); sol.from_pydata([(-20, -20, -54 * IN), (20, -20, -54 * IN), (20, 20, -54 * IN), (-20, 20, -54 * IN)], [], [(0, 1, 2, 3)]); so_ = bpy.data.objects.new("SOL", sol); SC.collection.objects.link(so_); m = bpy.data.materials.new("SOL"); m.use_nodes = True; q = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value = (.17, .165, .16, 1); q.inputs["Roughness"].default_value = .9; sol.materials.append(m)
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .01; cam.data.clip_end = 200


def pol(R, t, a): return np.array([R * math.cos(math.radians(t)), R * math.sin(math.radians(t)), a])


# nom : (oeil, cible, champ horizontal en degres, calage des pales, tour de l'helice, direction du soleil, force du soleil, force du ciel)
c18 = pol(9.2, 18, -.6); r18 = pol(1, 18, 0); t18 = pol(1, 108, 0); Z = np.array([0, 0, 1.0])
from cameras import VUES
for n in O.get("vues", ",".join(VUES)).split(","):
    o, c, ch, beta, tour, sd, fs, fc = VUES[n]; SC.frame_set(int(90 - beta), subframe=(90 - beta) % 1); T.rotation_euler = (0, math.radians(-tour), 0); s.energy = fs; bg.inputs[1].default_value = fc; S.rotation_euler = (-B(sd)).to_track_quat("-Z", "Y").to_euler()
    o, c = B(o) * IN, B(c) * IN; z = (o - c).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); y = z.cross(x); cam.matrix_world = Matrix.Translation(o) @ Matrix((x, y, z)).transposed().to_4x4(); cam.data.sensor_width = 36; cam.data.lens = 18 / math.tan(math.radians(ch / 2)); SC.render.filepath = os.path.join(D, PRE + n + ".png"); bpy.ops.render.render(write_still=True); print("image", PRE + n, flush=True)
