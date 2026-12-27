# -*- coding: utf-8 -*-
"""Fichier maitre : materiaux MSFS 2024, textures, lumieres et camera.
blender --background --python finaliser.py -- <dossier de travail> <dossier du projet>"""
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix
import msfs, cotes as C

T, PROJET = sys.argv[-2], sys.argv[-1]
msfs.active()
bpy.ops.wm.open_mainfile(filepath=os.path.join(T, "etape1.blend"))
SC = bpy.context.scene; M = msfs.materiaux(os.path.join(PROJET, "texture"))
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    m = M["cone"] if o["groupe"] == "CONE" else M["interne"] if o["groupe"] == "INTERNE" else M["helice"]
    me = o.data
    if "finitions" not in me:                         # une piece peut partager son maillage avec les quatre autres pales
        me["finitions"] = "|".join(x.name for x in me.materials if x)
    o["finitions"] = me["finitions"]; me.materials.clear(); me.materials.append(m)
    me.polygons.foreach_set("material_index", [0] * len(me.polygons)); me.update()
    if "prim" in me.attributes:
        me.attributes.remove(me.attributes["prim"])
    msfs.couleur_blanche(me)
for m in list(bpy.data.materials):
    if m.name not in {x.name for x in M.values()}:
        bpy.data.materials.remove(m)

# lumieres et camera de presentation
pres = bpy.data.collections.new("PRESENTATION"); SC.collection.children.link(pres)
for n, p, e, t in (("LUMIERE_CLE", (-2.5, -3, 3.5), 170, 1.6), ("LUMIERE_CONTRE", (3.5, -1.5, 1.0), 80, 2.0), ("LUMIERE_ARRIERE", (0, 3.5, 2.0), 90, 1.5)):
    l = bpy.data.lights.new(n, "AREA"); l.energy = e; l.size = t; o = bpy.data.objects.new(n, l); pres.objects.link(o)
    o.location = p; o.rotation_euler = (-Vector(p)).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.objects.new("CAMERA", bpy.data.cameras.new("CAMERA")); pres.objects.link(cam); SC.camera = cam; cam.data.lens = 42; cam.data.clip_start = .005
pos = Vector((-1.7, -2.9, .75)); z = (pos - Vector((0, -.05, 0))).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); y = z.cross(x)
cam.matrix_world = Matrix.Translation(pos) @ Matrix((x, y, z)).transposed().to_4x4()
if SC.world is None:
    SC.world = bpy.data.worlds.new("MONDE")
w = SC.world; w.use_nodes = True; nt = w.node_tree
bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); tc = nt.nodes.new("ShaderNodeTexCoord"); s = nt.nodes.new("ShaderNodeSeparateXYZ")
r = nt.nodes.new("ShaderNodeValToRGB"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
e = r.color_ramp.elements; e[0].color = (.10, .10, .10, 1); e[1].position = 1; e[1].color = (.95, 1, 1.1, 1)
for p, c in ((.49, (.16, .155, .15, 1)), (.52, (.75, .8, .85, 1))):
    k = e.new(p); k.color = c
nt.links.new(tc.outputs["Generated"], s.inputs[0]); nt.links.new(s.outputs["Z"], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .7
SC.render.engine = "CYCLES"; SC.cycles.samples = 64; SC.cycles.use_denoising = True; SC.render.resolution_x, SC.render.resolution_y = 1600, 1600; SC.view_settings.view_transform = "AgX"

bpy.data.collections["INTERNE"].hide_render = False
SC.frame_set(int(round(90 - C.BETA_PETIT_PAS)))
for o in bpy.data.objects:
    o.select_set(False)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
os.makedirs(PROJET, exist_ok=True); f = os.path.join(PROJET, "TBM960_HELICE.blend")
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()
print("fichier maitre :", f, [i.filepath for i in bpy.data.images][:6])
