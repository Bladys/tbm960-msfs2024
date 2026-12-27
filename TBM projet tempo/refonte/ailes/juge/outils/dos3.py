# -*- coding: utf-8 -*-
"""Lecture seule : export de l'auteur (LOD0 aile gauche) vu comme en jeu, faces arriere invisibles, verres et etiquettes retires."""
import sys, os
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(ICI))); os.environ["FAMILLE"] = "aile"; sys.path.insert(0, R + "/atelier/commun")
src = open(ICI + "/dos.py", encoding="utf8").read(); exec(compile(src[:src.index("VUES = [")], "dos_entete", "exec"), globals())
import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=R + "/essais/ailes/projet/TBM960_AILES_EXPORT.blend"); SC, M, cam = decor()
T = bpy.data.materials.new("VIDE"); T.use_nodes = True; nt = T.node_tree; nt.nodes.clear(); o_ = nt.nodes.new("ShaderNodeOutputMaterial"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(tr.outputs[0], o_.inputs[0])
for n in ("TBM960_AILE_GAUCHE_LOD0",):
    G = {o.name for o in bpy.data.collections[n].all_objects}
for o in SC.objects:
    if o.type == "MESH":
        o.hide_render = o.name not in G
        for s in o.material_slots:
            nm = s.material.name if s.material else ""
            s.material = T if any(k in nm for k in ("GLACE", "ETIQUETTE", "VITRE")) else M
for o in SC.objects:
    if o.name in G and o.type == "MESH" and o.name.startswith("AILES"): print("MAILLAGE", o.name, len(o.data.polygons), [list(map(round, o.dimensions / IN))], flush=True)
for n, c, d, l in (("x_arr", (130, -10, -180), (0, .1, -1), 210), ("x_dessous", (138, -10, -160), (0, -1, .001), 236), ("x_dessus", (138, -3, -160), (0, 1, .001), 236), ("x_bout", (238, 4, -150), (.8, .25, -.6), 50), ("x_bout_dessous", (240, 4, -150), (.1, -1, -.1), 45), ("x_longeron", (150, -10, -172), (.1, -.35, -1), 110), ("x_arr_haut", (150, -7, -178), (-.1, .45, -1), 200)):
    vue(SC, cam, n, c, d, l)
