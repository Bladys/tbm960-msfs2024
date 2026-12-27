"""vue_masques.py (Blender) : masques, boites et casque avec la coque deposee, vus des sieges. Coque en rouge, sieges en gris : tout rouge dans une coupe est une paroi qui passe devant. -> travail/vm_*.png"""
import sys, os
sys.dont_write_bytecode = True; SOC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"; sys.path.insert(0, SOC)
import bpy
from atelier import *
import assemble as AS, rendu as RE
vide(); S, d = AS.reunit(["sieges", "coque"])
def mat(n, c): m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .6; return m
R, G, B = mat("t_rouge", (.6, .04, .03)), mat("t_gris", (.5, .5, .5)), mat("t_bleu", (.05, .15, .6))
for z in S:
    for o in S[z]:
        if o.type != "MESH": continue
        m = R if z == "coque" else (B if "MASQUE" in o.name or o.name.startswith(("SIE_016", "SIE_017", "SIE_018", "SIE_019", "SIE_02")) and not o.name in ("SIE_023_01", "SIE_023_02") else G); o.data.materials.clear(); o.data.materials.append(m)
        for p in o.data.polygons: p.material_index = 0
RE.prepare("studio", 24, (900, 900))
for n, o, c, f in (("droite_pilote", (8, 25.2, -135), (-18, 27, -153), 26), ("droite_pres", (-6, 27, -143), (-19, 27, -154), 60), ("gauche_copilote", (-8, 25.2, -135), (18, 27, -153), 26), ("gauche_pres", (6, 27, -143), (19, 27, -154), 60)):
    RE._camera(o, c, f, d_lum=1.0); RE.fait("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/vm_%s.png" % n)
