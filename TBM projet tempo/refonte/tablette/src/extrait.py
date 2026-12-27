# -*- coding: utf-8 -*-
"""Lit le fichier Blender de la tablette (jamais enregistre) et ecrit travail/brut.pkl : pour chaque piece, ses polygones tels que dessines, avec un biseau d'un seul pan, et sans biseau ; reperes des articulations ; matieres."""
import bpy, pickle, sys, os
S = sys.argv[sys.argv.index("--") + 1]; dg = bpy.context.evaluated_depsgraph_get()


def polys(o):
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh()
    r = dict(v=[tuple(v.co) for v in m.vertices], f=[tuple(p.vertices) for p in m.polygons], m=[p.material_index for p in m.polygons], lisse=[p.use_smooth for p in m.polygons]); e.to_mesh_clear(); return r


D = dict(objets={}, reperes={}, matieres={})
for o in bpy.data.objects:
    if o.type == "EMPTY": D["reperes"][o.name] = dict(parent=o.parent.name if o.parent else None, monde=[list(r) for r in o.matrix_world])
    if o.type != "MESH" or o.name.startswith("M_Window plane"): continue
    d = dict(parent=o.parent.name if o.parent else None, monde=[list(r) for r in o.matrix_world], matieres=[s.material.name if s.material else None for s in o.material_slots], biseau=[(k.segments, k.width) for k in o.modifiers if k.type == "BEVEL"], normal=polys(o))
    if d["biseau"]:
        for k in o.modifiers:
            if k.type == "BEVEL": k.segments = 1
        d["pan1"] = polys(o)
        for k in o.modifiers: k.show_viewport = k.show_render = False
        d["nu"] = polys(o)
    D["objets"][o.name] = d
for m in bpy.data.materials:
    n = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None
    if n:
        g = lambda k: n.inputs[k].default_value if k in n.inputs else None
        D["matieres"][m.name] = dict(couleur=list(g("Base Color")), metal=g("Metallic"), rugosite=g("Roughness"), emission=list(g("Emission Color") or (0, 0, 0, 0)), force=g("Emission Strength"), vernis=g("Coat Weight"), noeuds=[k.type for k in m.node_tree.nodes])
pickle.dump(D, open(S, "wb")); print("ECRIT", len(D["objets"]), "pieces", len(D["reperes"]), "reperes", len(D["matieres"]), "matieres")
