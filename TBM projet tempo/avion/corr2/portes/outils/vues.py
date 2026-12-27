# -*- coding: utf-8 -*-
"""plusieurs vues dans un seul Blender, comme le simulateur : les faces vues de dos ne sont pas dessinees. vues.py -- <sources> <fus0.blend> <dossier> <suffixe>"""
import sys, os
SRC, BL, OUT, SUF = sys.argv[sys.argv.index("--") + 1:][:4]; f = os.path.join(SRC, "voir_fus.py"); src = open(f, encoding="utf-8").read(); i = src.index("\npose(ETAT)\n")
sys.argv = [f, "--", BL, OUT, "taille=1000", "ech=36"]; G = {"__name__": "voir", "__file__": f}; exec(compile(src[:i], f, "exec"), G); import bpy
for m in bpy.data.materials:
    if not m.use_nodes or m.name.split(".")[0] in ("vitre", "vitre_cabine", "verre_feu"): continue
    nt = m.node_tree; s = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if s is None or not s.inputs[0].links: continue
    a = s.inputs[0].links[0].from_socket; x = nt.nodes.new("ShaderNodeMixShader"); g = nt.nodes.new("ShaderNodeNewGeometry"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(g.outputs["Backfacing"], x.inputs[0]); nt.links.new(a, x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], s.inputs[0])
K = G["K"]
V = [("joue", (20.6, 1.0, -145.5), (-1, .45, .22), 26, "", 40, .9), ("encoche", (20.0, 25.0, -135.2), (-.55, -.62, .56), 3.2, "", 70, .8), ("phare", (26, -5.4, -128.4), (1, .05, .2), 2.6, "", 70, .9), ("couture", (41, 2, -117.5), (.30, .25, -.95), 18, "pilote:1", 70, .6),
     ("tablette", (10, 6.5, -83), (.62, -.55, .22), 26, "soute:1", 60, .7), ("rivets", (24, 17, -146.2), (.45, .05, .9), 9, "pilote:1", 70, .9), ("poignee", (26, 5.5, -133.0), (1, .45, .15), 7, "", 70, .6), ("joue_av", (21.0, -4.0, -117.0), (.35, .25, -.9), 22, "pilote:1", 50, .8)]
for nom, c, d, l, e, fo, ra in V: G["pose"](K.lit(e) if e else {}); G["vue"](nom + "_" + SUF, c, d, l, focale=fo, ratio=ra)
