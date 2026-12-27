# -*- coding: utf-8 -*-
"""Lecture seule : memes fentes du saumon, maitre contre export LOD0 ; rayons pour nommer les trous ; vue peinte de l'export avec ciel derriere."""
import sys, os
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(ICI))); os.environ["FAMILLE"] = "aile"; sys.path.insert(0, R + "/atelier/commun")
src = open(ICI + "/dos.py", encoding="utf8").read(); exec(compile(src[:src.index("VUES = [")], "dos_entete", "exec"), globals())
import bpy
from mathutils import Vector
def preparer(garde):
    SC, M, cam = decor()
    T = bpy.data.materials.new("VIDE"); T.use_nodes = True; nt = T.node_tree; nt.nodes.clear(); o_ = nt.nodes.new("ShaderNodeOutputMaterial"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(tr.outputs[0], o_.inputs[0])
    for o in SC.objects:
        if o.type == "MESH":
            o.hide_render = not garde(o)
            if not o.material_slots: o.data.materials.append(M)
            for s in o.material_slots:
                nm = s.material.name if s.material else ""; s.material = T if any(k in nm for k in ("GLACE", "ETIQUETTE", "VITRE")) else M
    return SC, M, cam
VS = (("saumon_dessous", (238, 3, -137), (.1, -1, -.1), 16), ("saumon_dessous_ar", (238, 3, -150), (.1, -1, -.6), 24), ("saumon_dessus", (238, 5, -145), (0, 1, .3), 24), ("racine_dessus", (40, -10, -175), (0, 1, -.3), 30))
bpy.ops.wm.open_mainfile(filepath=R + "/essais/juge_ailes/projet/TBM960_AILES.blend")
SC, M, cam = preparer(lambda o: "os" in o and o.get("cote", "") != "d")
for n, c, d, l in VS: vue(SC, cam, "maitre_" + n, c, d, l)
bpy.ops.wm.open_mainfile(filepath=R + "/essais/ailes/projet/TBM960_AILES_EXPORT.blend")
G = {o.name for o in bpy.data.collections["TBM960_AILE_GAUCHE_LOD0"].all_objects}
SC, M, cam = preparer(lambda o: o.name in G)
for n, c, d, l in VS: vue(SC, cam, "export_" + n, c, d, l)
