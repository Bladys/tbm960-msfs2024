# -*- coding: utf-8 -*-
"""Fuselage fini d'avant la refonte ou mes pieces FINIES remplacent les anciennes : ensemble.py <TBM960_FUSELAGE.blend du depart> <essai escalier_coffre fini> <essai issue fini> <sortie.blend>. Seules les mailles comptent : ni os, ni animation (l'exportateur les jette et les refait)."""
import sys; sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]
import bpy
base = lambda n: n[:-4] if len(n) > 4 and n[-4] == "." and n[-3:].isdigit() else n
bpy.ops.wm.open_mainfile(filepath=A[0]); moi = lambda o: o.get("module") in ("escalier", "coffre") or base(o.name).startswith(("ISSUE_", "ETIQUETTE_ISSUE"))
v = [o for o in bpy.data.objects if o.type == "MESH" and moi(o)]; print("retires", len(v)); [bpy.data.objects.remove(o) for o in v]; bpy.data.orphans_purge(do_recursive=False)
for f, garde in ((A[1], lambda n: not n.startswith(("AXE_", "CABLE_", "COMMANDES"))), (A[2], lambda n: n.startswith(("ISSUE_", "ETIQUETTE_ISSUE")))):
    with bpy.data.libraries.load(f, link=False) as (s, d): d.objects = [n for n in s.objects if garde(n)]
    k = 0
    for o in list(d.objects):
        if o is None: continue
        if o.type != "MESH": bpy.data.objects.remove(o); continue
        if base(o.name) != o.name:                                                # nom deja pris : on le dit, une piece en double fausserait tout
            print("DOUBLE", o.name)
        bpy.context.scene.collection.objects.link(o); k += 1
    print("ajoutes", k, f[-50:])
bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=A[3], compress=True); print("ecrit", len(bpy.data.objects))
