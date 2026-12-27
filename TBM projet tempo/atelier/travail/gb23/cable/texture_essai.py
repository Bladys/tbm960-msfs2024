# -*- coding: utf-8 -*-
"""Pose les textures peintes de l'essai sur les pieces du module, pour les voir avec voir.py. texture_essai.py -- ens1.blend dossier_tex sortie.blend"""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente
import bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); m = bpy.data.materials.new("essai_N"); m.use_nodes = True; T = m.node_tree; b = next(n for n in T.nodes if n.type == "BSDF_PRINCIPLED")
def im(s, lin): n = T.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(os.path.join(A[1], "TBM960_GB23_MECANIQUE_%s.png" % s)); n.image.colorspace_settings.name = "Non-Color" if lin else "sRGB"; return n
a, c, n = im("ALBD", False), im("COMP", True), im("NORM", True); s = T.nodes.new("ShaderNodeSeparateColor"); T.links.new(c.outputs[0], s.inputs[0]); mx = T.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = .8
T.links.new(a.outputs[0], mx.inputs[6]); g = T.nodes.new("ShaderNodeCombineColor"); [T.links.new(s.outputs[0], g.inputs[k]) for k in range(3)]; T.links.new(g.outputs[0], mx.inputs[7]); T.links.new(mx.outputs[2], b.inputs["Base Color"]); T.links.new(s.outputs[1], b.inputs["Roughness"]); T.links.new(s.outputs[2], b.inputs["Metallic"])
q = T.nodes.new("ShaderNodeSeparateColor"); T.links.new(n.outputs[0], q.inputs[0]); i = T.nodes.new("ShaderNodeMath"); i.operation = "SUBTRACT"; i.inputs[0].default_value = 1.0; T.links.new(q.outputs[1], i.inputs[1]); k = T.nodes.new("ShaderNodeCombineColor"); T.links.new(q.outputs[0], k.inputs[0]); T.links.new(i.outputs[0], k.inputs[1]); k.inputs[2].default_value = 1.0
N = T.nodes.new("ShaderNodeNormalMap"); T.links.new(k.outputs[0], N.inputs["Color"]); T.links.new(N.outputs[0], b.inputs["Normal"]); u = 0
for o in bpy.data.objects:
    if o.type == "MESH" and o.get("atlas") == "N": o.data.materials.clear(); o.data.materials.append(m); u += 1; o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=A[2]); print("pieces texturees", u, [l.name for l in bpy.data.objects["CAB_FICHE_CORPS"].data.uv_layers])
