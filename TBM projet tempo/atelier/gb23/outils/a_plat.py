# -*- coding: utf-8 -*-
"""Fichier texturé « à plat » pour les images : le modèle fini (étape « finit » de chaine.sh) avec ses vraies matières et textures, sans squelette, sans animation et sans parent.
voir.py pose lui-même chaque pièce dans l'état demandé ; sur le fichier fini, le squelette du câble et les images clés de visibilité agiraient une seconde fois (câble envoyé vers l'avant, voyants toujours éteints).
    blender --background --python a_plat.py -- <projet>/TBM960_GROUPE_PARC.blend <sortie.blend>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "commun"))
import chemin, file_attente, bpy
F, S = sys.argv[sys.argv.index("--") + 1:][:2]; bpy.ops.wm.open_mainfile(filepath=F); bpy.context.scene.frame_set(0); bpy.context.view_layer.update(); L = [o for o in bpy.data.objects if o.type == "MESH" and "os" in o]; W = {o.name: o.matrix_world.copy() for o in L}
for o in L: o.animation_data_clear(); o.modifiers.clear(); o.parent = None; o.matrix_world = W[o.name]; o.vertex_groups.clear(); o.hide_viewport = o.hide_render = False
for o in [o for o in bpy.data.objects if o not in L]: bpy.data.objects.remove(o)
pire = max(max(abs(x) for r in (o.matrix_world.to_3x3()) for x in r) - 1 for o in L); bpy.ops.file.make_paths_absolute(); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=S, compress=True); print("A PLAT", len(L), "pièces ->", S, "%.1e" % pire)
