# -*- coding: utf-8 -*-
"""Vues interieures rapides. blender --background --python voir_int.py -- <fichier.blend> <dossier> taille=1200 ech=32 [rose=1] [cache=NOM,NOM] [seul=..] [etat=..] vue=nom:ox,oy,oa:cx,cy,ca:focale vue=...   (rose : l'appret de la peau devient rose vif)"""
import sys, os, math, time
ICI = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(os.path.dirname(ICI), "src", "fuselage"); sys.path.insert(0, S)
import bpy, numpy as np
from mathutils import Matrix, Vector
import mouvement_fus as K
A = sys.argv[sys.argv.index("--") + 1:]; BL, OUT = A[0], A[1]; Q = dict(a.split("=", 1) for a in A[2:] if not a.startswith("vue=")); VUES = [a[4:] for a in A[2:] if a.startswith("vue=")]; IN = .0254; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BL); SC = bpy.context.scene; VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); VB = np.array(VB3); P = [o for o in SC.objects if o.type == "MESH" and "os" in o]
M = K.etat(**K.lit(Q.get("etat", "")))
for o in P:
    m = M[o["os"]]; B = np.eye(4); B[:3, :3] = VB @ m[:3, :3] @ VB.T; B[:3, 3] = VB @ m[:3, 3] * IN; o.matrix_world = Matrix(B.tolist()) @ o.matrix_world
    o.hide_render = ("seul" in Q and not any(o.name.startswith(n) for n in Q["seul"].split(","))) or any(o.name.startswith(n) for n in Q.get("cache", "-").split(","))
if "rose" in Q:
    for m in bpy.data.materials:
        if m.name.startswith(("primaire", "structure")):
            m.use_nodes = True; b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if b: b.inputs["Emission Color"].default_value = (1, 0, .6, 1); b.inputs["Emission Strength"].default_value = 2.0
SC.render.engine = "CYCLES"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices: d.use = d.type != "CPU"
    SC.cycles.device = "GPU"
except Exception as e: print(e)
SC.cycles.samples = int(Q.get("ech", 32)); SC.cycles.use_denoising = True; SC.cycles.max_bounces = 5; SC.render.image_settings.file_format = "JPEG"; SC.render.image_settings.quality = 90; SC.view_settings.view_transform = "AgX"; w = bpy.data.worlds.new("I"); SC.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.75, .85, 1, 1); b.inputs[1].default_value = float(Q.get("ciel", 1.0))
cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .004; cam.data.clip_end = 100; L = []
for i in range(2): l = bpy.data.objects.new("P%d" % i, bpy.data.lights.new("P%d" % i, "POINT")); l.data.shadow_soft_size = .12; SC.collection.objects.link(l); L.append(l)
W = int(Q.get("taille", 1200))
for v in VUES:
    nom, o, c, f = v.split(":"); o, c = (VB3 @ Vector([float(x) for x in q.split(",")]) * IN for q in (o, c)); z = (o - c).normalized(); x = Vector((0, 0, 1)).cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x); cam.data.sensor_width = 36; cam.data.lens = float(f); cam.matrix_world = Matrix.Translation(o) @ Matrix((x, y, z)).transposed().to_4x4()
    d = (o - c).length; L[0].location = o + y * .12 + x * .1; L[0].data.energy = float(Q.get("lampe", 6)) * max(d, .3) ** 2; L[1].location = o - x * .2 + y * .02; L[1].data.energy = L[0].data.energy * .3; H = int(W * float(Q.get("ratio", .72))); SC.render.resolution_x, SC.render.resolution_y = W, H; SC.render.filepath = os.path.join(OUT, nom + ".jpg"); bpy.ops.render.render(write_still=True); print("RENDU", nom, flush=True)
