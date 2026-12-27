# -*- coding: utf-8 -*-
"""Refait les vues du juge, choisies par leur nom (toutes celles de vues_juge.py et vues2.py), en un seul chargement.  bl vues5.py <blend> <prefixe> noms=a,b,c [photos930=1] [jeu=1] contexte=... remplace=...
jeu=1 : matieres a une face, comme le jeu."""
import sys, os
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "juge"); SRC = open(os.path.join(D, "vues_juge.py"), encoding="utf-8").read(); lignes = [l.strip() for l in SRC.splitlines() if l.strip().startswith('plan("')] + [l.strip() for l in open(os.path.join(D, "vues2.py"), encoding="utf-8").read().splitlines() if l.strip().startswith('plan("')]
lignes += ['plan("tab_ar_30", (14, 16, -252), (21.4, 8.8, -238), 60)', 'plan("sangle_30", (8, -4, -205), (22.5, -4, -214), 45)', 'plan("tablette_dessous", (-4, -8, -214), (21, 9, -218), 60, taille=(1400, 800))', 'plan("hublot_face", (-14, 14, -217), (20.5, 16, -217), 50)', 'plan("dehors_0", (108, 18, -172), (20, 8, -218), 50, etat=0.0, porte=False, taille=(1100, 1100), sol=(.8, .7, .3))', 'plan("dedans_50", (-20, 18, -252), (20, 2, -208), 24, etat=.5, porte=False, taille=(1200, 1000), sol=(-.3, .8, .2))', 'plan("goujon_30", (24.5, 11, -249), (22.3, 7.6, -238.6), 70)']
tete = SRC[:SRC.index('lot = OPT["lot"]')]; _r = D
exec(compile(tete, os.path.join(D, "vues_juge.py"), "exec"))
if OPT.get("jeu"):
    for m in bpy.data.materials:
        if not m.use_nodes or not m.use_backface_culling: continue
        nt = m.node_tree; so = next((x for x in nt.nodes if x.type == "OUTPUT_MATERIAL" and x.is_active_output), None)
        if not so or not so.inputs[0].links: continue
        s = so.inputs[0].links[0].from_socket; g = nt.nodes.new("ShaderNodeNewGeometry"); tb = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(g.outputs["Backfacing"], mx.inputs[0]); nt.links.new(s, mx.inputs[1]); nt.links.new(tb.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], so.inputs[0])
    SC.cycles.transparent_max_bounces = 32
if OPT.get("photos930"):
    a = SRC.index('    for v in ("930_8", "930_9"):'); b = SRC.index('elif lot == "pres":'); exec(compile("if 1:\n" + SRC[a:b], "p930", "exec"))
vu = set()
for n in [q for q in OPT.get("noms", "").split(",") if q]:
    l = next((x for x in lignes if x.startswith('plan("%s"' % n)), None)
    if l is None: print("vue inconnue", n); continue
    exec(l)
