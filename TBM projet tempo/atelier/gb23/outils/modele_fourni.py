# -*- coding: utf-8 -*-
"""Modele de la personne, ramene dans le repere de l'atelier, pour le rendre sous les memes cameras que le notre (reference de forme et de couleurs, jamais exporte). Ecrit refs/modele_fourni.blend."""
import bpy, os, sys
from mathutils import Matrix
F, S = sys.argv[sys.argv.index("--") + 1:][:2]; bpy.ops.wm.open_mainfile(filepath=F); R = Matrix.Rotation(-1.5707963267948966, 4, "Z"); garde = []
for c in bpy.data.collections: print(c.name, len(c.objects))
col = [c for c in bpy.data.collections if c.name.startswith("10")]; print("retenue", [c.name for c in col]); G = [o for c in col for o in c.all_objects if o.type == "MESH"]
def monde(o): return (monde(o.parent) @ o.matrix_parent_inverse if o.parent else Matrix()) @ o.matrix_basis      # les collections cachees n ont pas de matrix_world a jour
MO = {o.name: monde(o) for o in G}
for o in G: M = MO[o.name]; o.parent = None; o.matrix_world = R @ M; garde.append(o); o.hide_render = False
for o in [o for o in bpy.data.objects if o not in garde]: bpy.data.objects.remove(o)
for o in garde:
    o.name = "FOURNI_" + o.name
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
import numpy as np
B = np.array([(o.matrix_world @ v.co)[:] for o in garde for v in o.data.vertices]); print("etendue x, -a, h (m)", B.min(0).round(3), B.max(0).round(3)); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=S, copy=True); print("ecrit", S)
