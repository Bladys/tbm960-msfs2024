"""Moteur seul vu par les cameras calees sur les vues officielles g, d, q (cams_pwc3.npy) ou une vue libre. -- <blend> <sortie.png> vue=g|d|q [k=.5] [ech=32] [zone=x0,y0,x1,y1] [sans=A,B] [src=]   ou   centre=x,y,e dir=dx,dy,de large=20"""
import sys, os, math
sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; F, OUT = A[:2]; O = dict(x.split("=", 1) for x in A if "=" in x); ICI = os.path.dirname(os.path.abspath(__file__)); IN = .0254
bpy.ops.wm.open_mainfile(filepath=F); SC = bpy.context.scene; SC.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA"):
    try:
        pr.compute_device_type = t; pr.get_devices()
        if any(d.type == t for d in pr.devices): break
    except Exception: pass
for d in pr.devices: d.use = d.type != "CPU"
SC.cycles.device = "GPU"; SC.cycles.samples = int(O.get("ech", 32)); SC.cycles.use_denoising = True; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"; SC.render.image_settings.file_format = "PNG"
for l in [o for o in bpy.data.objects if o.type == "LIGHT"]: l.hide_render = True
w = bpy.data.worlds.new("CIEL"); SC.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links; n.clear(); e = n.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(r"C:\Program Files\Blender Foundation\Blender 5.2\5.2\datafiles\studiolights\world\studio.exr")
b = n.new("ShaderNodeBackground"); b.inputs[1].default_value = float(O.get("force", 1.0)); u = n.new("ShaderNodeOutputWorld"); fond = n.new("ShaderNodeBackground"); fond.inputs[0].default_value = (1, 1, 1, 1); mx = n.new("ShaderNodeMixShader"); lp = n.new("ShaderNodeLightPath")
tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(float(O.get("ciel", 60)))); l.new(tc.outputs["Generated"], mp.inputs[0]); l.new(mp.outputs[0], e.inputs[0]); l.new(e.outputs[0], b.inputs[0])
l.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); l.new(b.outputs[0], mx.inputs[1]); l.new(fond.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], u.inputs[0])
sys.path.insert(0, O["src"]); import finitions as FI
for m in bpy.data.materials:
    f = FI.F.get(m.name)
    if not f: continue
    m.use_nodes = True; b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        b = m.node_tree.nodes.new("ShaderNodeBsdfPrincipled"); s_ = next((x for x in m.node_tree.nodes if x.type == "OUTPUT_MATERIAL"), None) or m.node_tree.nodes.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(b.outputs[0], s_.inputs[0])
    b.inputs["Base Color"].default_value = (*f[0], 1); b.inputs["Roughness"].default_value = f[1]; b.inputs["Metallic"].default_value = f[2]
sans = [x for x in O.get("sans", "").split(",") if x]; seul = [x for x in O.get("seul", "").split(",") if x]
for q in bpy.data.objects:
    if q.type == "MESH": q.hide_render = q.get("groupe") != "MOTEUR" or any(q.name.startswith(c) for c in sans) or bool(seul and not any(q.name.startswith(c) for c in seul)) or any(q.name.startswith(c) for c in ("CALCULATEUR", "BOITIER_ALLUMAGE", "BALAIS"))
for c in bpy.data.collections: c.hide_render = False
cam = bpy.data.objects.new("CAM_P", bpy.data.cameras.new("CAM_P")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.clip_start = .01; cam.data.clip_end = 100
B = lambda p: Vector((p[0] * IN, (p[2] + 3.66) * IN, p[1] * IN)); D = lambda d: Vector((d[0], d[2], d[1]))
if "vue" in O:
    v = np.load(os.path.join(ICI, "cams_pwc3.npy")); i = "gdq".index(O["vue"]); T = {"g": (3449, 1940), "d": (3177, 1787), "q": (3009, 1693)}[O["vue"]]
    f, yaw, pit, rol, tx, ty, dd = (np.load(os.path.join(ICI, "camd.npy"))[:7] if O["vue"] == "d" and O.get("camd") else v[7 * i:7 * i + 7])
    a, c_ = np.cos, np.sin
    Ry = np.array([[a(yaw), 0, c_(yaw)], [0, 1, 0], [-c_(yaw), 0, a(yaw)]]); Rx = np.array([[1, 0, 0], [0, a(pit), -c_(pit)], [0, c_(pit), a(pit)]]); Rz = np.array([[a(rol), -c_(rol), 0], [c_(rol), a(rol), 0], [0, 0, 1]]); R = Rz @ Rx @ Ry
    t = np.array([tx, ty, dd * 100]); C = -R.T @ t; dr, ha, av = R[0], R[1], R[2]
    if O["vue"] == "q":                                   # l'angle de la vue trois quarts est decale de 43,1 degres autour de l'axe
        g = math.radians(float(O.get("tourne", 43.1))); G = np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]]) if O.get("tourne", "") != "0" else np.eye(3); C, dr, ha, av = G @ C, G @ dr, G @ ha, G @ av
    x, y, z = D(dr), D(ha), -D(av); cam.matrix_world = Matrix.Translation(B(C)) @ Matrix((x, y, z)).transposed().to_4x4(); cam.data.lens = f * 1000 * 36 / T[0]; k = float(O.get("k", .5))
    SC.render.resolution_x, SC.render.resolution_y = int(T[0] * k), int(T[1] * k)
    if "zone" in O:
        x0, y0, x1, y1 = (float(s) for s in O["zone"].split(",")); r = SC.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / T[0], x1 / T[0], 1 - y1 / T[1], 1 - y0 / T[1]
else:
    c = [float(s) for s in O["centre"].split(",")]; d = Vector([float(s) for s in O["dir"].split(",")]).normalized(); L = float(O.get("large", 20)); dist = L * 5
    P = Vector(c) + d * dist; z = D(d); x = Vector((0, 0, 1)).cross(z).normalized(); y = z.cross(x); cam.matrix_world = Matrix.Translation(B(P)) @ Matrix((x, y, z)).transposed().to_4x4(); cam.data.lens = 36 * 5
    n_ = int(O.get("taille", 1000)); SC.render.resolution_x, SC.render.resolution_y = n_, int(n_ * float(O.get("ratio", .75)))
SC.render.resolution_percentage = 100; SC.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("ecrit", OUT)
