# vues.py -- <projet> <sortie> <vues.json> [remplace=<module.blend>:NOM,NOM ...] : plusieurs vues libres de l'ensemble en une seule ouverture ; les pieces nommees sont remplacees par celles d'un module fraichement construit
import sys, os, json
sys.dont_write_bytecode = True
BASE = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion"; ICI = BASE + "/corr/queue/src/fuselage"; sys.path.insert(0, ICI)
ARG = sys.argv[sys.argv.index("--") + 1:]; VUES = json.load(open(ARG[2], encoding="utf-8")); REMP = [a.split("=", 1)[1] for a in ARG if a.startswith("remplace=")]; CACHE = sum([a.split("=", 1)[1].split(",") for a in ARG if a.startswith("cache=")], []); LARG = next((a.split("=")[1] for a in ARG if a.startswith("larg=")), "1100"); BR = [a for a in ARG if a.startswith("brut=")]
src = open(BASE + "/src/rendre_avion.py", encoding="utf-8").read(); src = src[:src.index("OUVERT = dict(PORTE_CABINE")]
sys.argv = ["blender", "--", ARG[0], ARG[1], "-", LARG, "40"]; exec(compile(src, "rendre_avion_debut", "exec"))
import numpy as np
from finitions import F as FINI
import atlas as AT
TEINTE = {"fuselage_ext": (.50, .515, .53), "ventre_ext": (.035, .035, .04)}      # teintes de la livree autour des pieces remplacees
def mat(n):
    k = "N_" + n; m = bpy.data.materials.get(k)
    if m is None:
        c, r, me = FINI[n][:3]; m = bpy.data.materials.new(k); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*TEINTE.get(n, c), 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me
        if n == "fuselage_ext": b.inputs["Base Color"].default_value = (.42, .44, .47, 1); b.inputs["Metallic"].default_value = .85; b.inputs["Roughness"].default_value = .24
    return m
for q in REMP:
    f, noms = q.rsplit(":", 1); noms = noms.split(",")
    with bpy.data.libraries.load(f, link=False) as (s_, d_): d_.objects = [n for n in s_.objects if any(n.startswith(x) for x in noms)]; charges = list(d_.objects)
    for n, o in zip(charges, d_.objects):
        SC.collection.objects.link(o); bpy.context.view_layer.update(); AT.normales_ponderees(o)
        for i, sl in enumerate(o.material_slots): b = sl.material.name; b = b[:-4] if b[-4:-3] == "." else b; o.data.materials[i] = mat(b)
        v = bpy.data.objects.get(n)
        if v is not None and v is not o: v.hide_render = True; v.hide_viewport = True
        print("REMPLACE", n, "->", o.name, len(o.data.polygons), "faces")
for n in CACHE:
    for o in bpy.data.objects:
        if o.name.startswith(n): o.hide_render = True
CHOIX = None
for v in VUES: v = dict(v); nom = v.pop("nom"); c = v.pop("centre"); d = v.pop("dir"); g = v.pop("large"); vue(nom, c, d, g, **v)
