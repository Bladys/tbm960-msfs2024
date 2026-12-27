"""bl planche_pieces.py <blend> <dossier> <liste.txt> [passes=16] [taille=640x480] : une image par ligne ; NOM[,NOM];dir;marge[;centre;large]  (dir du centre vers l'oeil, repere H)"""
import sys, os, math
sys.dont_write_bytecode = True
import bpy
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; F, D, L = A[:3]; O = dict(a.split("=", 1) for a in A[3:]); IN = .0254
bpy.ops.wm.open_mainfile(filepath=F); SC = bpy.context.scene; B = lambda p: Vector((p[0], -p[2], p[1])); v3 = lambda s: [float(x) for x in s.split(",")]
W, H = (int(x) for x in O.get("taille", "640x480").split("x")); SC.render.engine = "CYCLES"; SC.cycles.samples = int(O.get("passes", 16)); SC.cycles.use_denoising = True; SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = W, H, 100; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"; SC.view_settings.exposure = float(O.get("expo", .3))
try:
    P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices()
    for d in P.devices: d.use = d.type == "OPTIX"
    SC.cycles.device = "GPU"
except Exception as e: print("carte graphique indisponible", e)
if SC.world is None: SC.world = bpy.data.worlds.new("MONDE")
SC.world.use_nodes = True; nt = SC.world.node_tree; nt.nodes.clear(); bg = nt.nodes.new("ShaderNodeBackground"); so = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], so.inputs[0]); r = nt.nodes.new("ShaderNodeValToRGB"); tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; nt.links.new(tc.outputs["Generated"], sx.inputs[0]); nt.links.new(sx.outputs["Z"], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
e = r.color_ramp.elements; e[0].color = (.16, .15, .14, 1); e[1].color = (.55, .68, .9, 1); m = e.new(.5); m.color = (.75, .75, .74, 1)
for o in SC.objects:
    if o.type == "LIGHT": o.hide_render = True
s = bpy.data.lights.new("S", "SUN"); s.energy = 3.2; s.angle = .03; so_ = bpy.data.objects.new("S", s); SC.collection.objects.link(so_)
cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .01; cam.data.clip_end = 100; cam.data.lens = 70
M = {o.name: o for o in SC.objects if o.type == "MESH"}
for li in open(L, encoding="utf-8"):
    q = [x.strip() for x in li.split("#")[0].strip().split(";")]
    if len(q) < 2 or not q[0]: continue
    noms = q[0].split(","); G = [M[n] for n in noms if n in M]
    if not G: print("absent", q[0]); continue
    for o in M.values(): o.hide_render = o not in G
    P = [o.matrix_world @ v.co for o in G for v in o.data.vertices]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)])
    c = (lo + hi) / 2 if len(q) < 4 else B(v3(q[3])) * IN; d = B(v3(q[1])).normalized(); z = d; h = Vector((0, 0, 1)) if abs(z.z) < .98 else Vector((0, 1, 0)); x = h.cross(z).normalized(); y = z.cross(x)
    if len(q) > 4: large = float(q[4]) * IN
    else: a = max(abs((p - c) @ x) for p in P) * 2; b = max(abs((p - c) @ y) for p in P) * 2 * W / H; large = max(a, b) * float(q[2] or 1.12)
    p = c + d * large * 70 / 36; cam.matrix_world = Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4(); so_.rotation_euler = (-(d + y * .9 + x * .5)).to_track_quat("-Z", "Y").to_euler(); NUM = globals().get("NUM", 0) + 1; f = os.path.join(D, "p%02d_" % NUM + noms[0] + (("_" + q[5]) if len(q) > 5 else "") + ".png"); SC.render.filepath = f; bpy.ops.render.render(write_still=True); print("image", f, flush=True)
