# -*- coding: utf-8 -*-
"""Reunit plusieurs fichiers dans un seul, pour les controles d'ensemble : modules du train, moteur et capot.
blender --background --python joindre.py -- <sortie.blend> <a.blend> <b.blend> ...
Les pieces venues du moteur et du capot (sans propriete module) recoivent os = "FIXE" et module = "capot" ou "moteur" : voir_train.py et collisions_train.py les traitent alors comme des pieces fixes."""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
A = sys.argv[sys.argv.index("--") + 1:]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for f in A[1:]:
    with bpy.data.libraries.load(f, link=False) as (src, dst): dst.objects = src.objects
    n = 0
    for o in dst.objects:
        if o is None or o.type != "MESH": continue
        bpy.context.scene.collection.objects.link(o); n += 1
        if "module" not in o:
            o["module"] = "capot" if o.get("groupe") == "CAPOT" else "moteur"; o["os"] = "FIXE"
    print(f, n, "objets")
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=A[0], compress=True); print("enregistre", A[0])
