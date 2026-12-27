"""mon modele vu par les cameras de la video. blender -b -P rendre_video.py -- <ensemble.blend> <cameras.json> <dossier> <images> [ech] [sans=A,B] [portes=100]"""
import sys, os, json, math
sys.dont_write_bytecode = True
import bpy
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; F, J, OUT, IMS = A[:4]; ECH = int(A[4]) if len(A) > 4 and "=" not in A[4] else 64; O = dict(x.split("=", 1) for x in A if "=" in x)
bpy.ops.wm.open_mainfile(filepath=F); SC = bpy.context.scene; CMD = bpy.data.objects.get("COMMANDES"); IN = .0254; VB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
SC.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA"):
    try:
        pr.compute_device_type = t; pr.get_devices()
        if any(d.type == t for d in pr.devices): break
    except Exception: pass
for d in pr.devices: d.use = d.type != "CPU"
SC.cycles.device = "GPU"; SC.cycles.samples = ECH; SC.cycles.use_denoising = True; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"; SC.render.image_settings.file_format = "PNG"
w = bpy.data.worlds.new("CIEL"); SC.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links; n.clear(); e = n.new("ShaderNodeTexEnvironment"); d_ = r"C:\Program Files\Blender Foundation\Blender 5.2\5.2\datafiles\studiolights\world"; e.image = bpy.data.images.load(os.path.join(d_, [f for f in sorted(os.listdir(d_)) if "court" in f or "forest" in f or "city" in f][0])); b = n.new("ShaderNodeBackground"); b.inputs[1].default_value = float(O.get("ciel", 1.0)); o = n.new("ShaderNodeOutputWorld"); l.new(e.outputs[0], b.inputs[0]); l.new(b.outputs[0], o.inputs[0])
if CMD:
    P = float(O.get("portes", 100)); CMD["PORTE_GAUCHE"] = P; CMD["PORTE_DROITE"] = 0.0; CMD["BOUCHON_HUILE"] = 0.0; CMD.update_tag(); SC.frame_set(70)
cache = [x for x in O.get("sans", "").split(",") if x]
for q in bpy.data.objects:
    if q.type == "MESH": q.hide_render = any(q.name.startswith(c) for c in cache)
for c in bpy.data.collections: c.hide_render = False
C = json.load(open(J)); cam = SC.camera or bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM"))
if cam.name not in SC.collection.all_objects: SC.collection.objects.link(cam)
SC.camera = cam; cam.data.clip_start = .01; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36
for im in IMS.split(","):
    c = C[im]; W, H = c["taille"]; g = float(O.get("k", 1.5)); R = Matrix(c["R"]); ctr = VB @ Vector(c["C"]) * IN; x, y, z = (VB @ Vector(R[i]) for i in range(3)); cam.matrix_world = Matrix.Translation(ctr) @ Matrix((x, -y, -z)).transposed().to_4x4(); m = max(W, H)
    cam.data.lens = c["f"] * 36 / W; cam.data.shift_x = -(c["cx"] - W / 2) / W; cam.data.shift_y = (c["cy"] - H / 2) / W; SC.render.resolution_x, SC.render.resolution_y = int(W * g), int(H * g); SC.render.resolution_percentage = 100; SC.render.filepath = os.path.join(OUT, "m_%s.png" % im); bpy.ops.render.render(write_still=True); print("RENDU", im, flush=True)
