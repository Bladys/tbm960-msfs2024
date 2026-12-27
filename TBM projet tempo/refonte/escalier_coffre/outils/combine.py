# -*- coding: utf-8 -*-
"""Avion entier d'avant la refonte, ou mes pieces remplacent les anciennes : combine.py <avion/travail_fus/fus1.blend> <essai escalier,coffre fus1.blend> <essai issue fus1.blend> <sortie.blend>"""
import sys; sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]
import bpy
bpy.ops.wm.open_mainfile(filepath=A[0]); moi = lambda o: o.get("module") in ("escalier", "coffre") or o.name.startswith(("ISSUE_", "ETIQUETTE_ISSUE"))
v = [o for o in bpy.data.objects if moi(o)]; print("retires", len(v)); [bpy.data.objects.remove(o) for o in v]
for f, garde in ((A[1], lambda n: True), (A[2], lambda n: n.startswith(("ISSUE_", "ETIQUETTE_ISSUE")))):
    with bpy.data.libraries.load(f, link=False) as (s, d): d.objects = [n for n in s.objects if garde(n)]
    k = 0
    for o in d.objects:
        if o is not None and o.type == "MESH": bpy.context.scene.collection.objects.link(o); k += 1
    print("ajoutes", k, f[-40:])
bpy.ops.wm.save_as_mainfile(filepath=A[3], compress=True); print("ecrit", len(bpy.data.objects))
