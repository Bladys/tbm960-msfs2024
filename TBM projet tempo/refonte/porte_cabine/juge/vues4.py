# -*- coding: utf-8 -*-
"""Rendu 'comme le jeu' : les faces vues de dos disparaissent (matieres a une face)."""
import sys, os
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(D, "vues_juge.py"), encoding="utf-8").read(); src = src[:src.index('lot = OPT["lot"]')]
exec(compile(src, os.path.join(D, "vues_juge.py"), "exec"))
n = d = 0
for m in bpy.data.materials:
    if not m.use_nodes: continue
    if not m.use_backface_culling: d += 1; continue
    nt = m.node_tree; so = next((x for x in nt.nodes if x.type == "OUTPUT_MATERIAL" and x.is_active_output), None)
    if not so or not so.inputs[0].links: continue
    s = so.inputs[0].links[0].from_socket; g = nt.nodes.new("ShaderNodeNewGeometry"); tb = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(g.outputs["Backfacing"], mx.inputs[0]); nt.links.new(s, mx.inputs[1]); nt.links.new(tb.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], so.inputs[0]); n += 1
SC.cycles.transparent_max_bounces = 32
print("materiaux a une face", n, "double face", d)
plan("jeu_face_1m", (-32, 4, -218), (22, 4, -218), 32, taille=(1400, 1400))
plan("jeu_bas_1m", (-12, -28, -202), (21, -6, -218), 35, taille=(1400, 1100))
plan("jeu_tablette", (-4, -8, -214), (21, 9, -218), 60, taille=(1400, 800))
plan("tablette_normal_ref", (-4, -8, -214), (21, 9, -218), 60, taille=(1400, 800))
