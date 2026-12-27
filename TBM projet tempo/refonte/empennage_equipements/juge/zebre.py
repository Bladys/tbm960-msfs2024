# lecture seule : rayures de reflet (chrome sous un ciel raye). usage : zebre.py <blend> vue=<img>;centre;dir;large;axe ...  (repere H en pouces)
import bpy, sys, math
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; SC = bpy.context.scene; B = lambda p: Vector((p[0], -p[2], p[1]))
ch = bpy.data.materials.new("CHROME"); ch.use_nodes = True; p = next(x for x in ch.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); p.inputs["Metallic"].default_value = 1; p.inputs["Roughness"].default_value = 0.0; p.inputs["Base Color"].default_value = (.95, .95, .95, 1)
for o in bpy.data.objects:
    if o.type == "LIGHT": o.hide_render = True
    if o.type != "MESH": continue
    m = o.data.materials[0].name if o.data.materials and o.data.materials[0] else ""
    if any(k in m for k in ("TOLE", "COUTURE", "ETIQ", "verre", "VERRE", "GLACE")) or o.name.startswith("ETIQUETTE"): o.hide_render = True; continue
    for i in range(len(o.data.materials)): o.data.materials[i] = ch
    if not o.data.materials: o.data.materials.append(ch)
if SC.world is None: SC.world = bpy.data.worlds.new("W")
SC.world.use_nodes = True; nt = SC.world.node_tree; nt.nodes.clear(); tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sx.inputs[0])
mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; si = nt.nodes.new("ShaderNodeMath"); si.operation = "SINE"; gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0; bg = nt.nodes.new("ShaderNodeBackground"); so = nt.nodes.new("ShaderNodeOutputWorld")
mu.inputs[1].default_value = 40; nt.links.new(mu.outputs[0], si.inputs[0]); nt.links.new(si.outputs[0], gt.inputs[0]); nt.links.new(gt.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], so.inputs[0])
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .004
SC.render.engine = "CYCLES"; SC.cycles.samples = 16; SC.cycles.use_denoising = False; SC.render.resolution_x, SC.render.resolution_y = 1600, 1100; SC.view_settings.view_transform = "Standard"
try:
    P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices()
    for d in P.devices: d.use = d.type == "OPTIX"
    SC.cycles.device = "GPU"
except Exception as e: print(e)
for a in A[1:]:
    f, c, d, l, axe = a.split("=", 1)[1].split(";")
    for k in list(mu.inputs[0].links): nt.links.remove(k)
    nt.links.new(sx.outputs[axe], mu.inputs[0])
    c = B([float(x) for x in c.split(",")]) * IN; d = B([float(x) for x in d.split(",")]).normalized(); cam.data.lens = 70; dist = float(l) * IN * 70 / 36; z = d; h = Vector((0, 0, 1)) if abs(z.z) < .98 else Vector((0, 1, 0)); x = h.cross(z).normalized(); y = z.cross(x); cam.matrix_world = Matrix.Translation(c + d * dist) @ Matrix((x, y, z)).transposed().to_4x4(); SC.render.filepath = f; bpy.ops.render.render(write_still=True); print("image", f)
