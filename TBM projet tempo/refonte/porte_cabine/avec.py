# -*- coding: utf-8 -*-
"""Ajoute a un essai les pieces fixes des autres modules (cadres, plancher, cabine, sieges...) pour controler les passages de la porte.  bl avec.py <essai.blend> <dossier des modules> <sortie.blend> [ote=porte_cabine,karman,escalier]"""
import sys, os, glob, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A[3:]); bpy.ops.wm.open_mainfile(filepath=A[0]); sauf = O.get("ote", "porte_cabine,karman,escalier").split(","); n = 0; noms = {o.name for o in bpy.data.objects}; modules = {o.get("module") for o in bpy.data.objects if o.type == "MESH"}
for f in sorted(glob.glob(os.path.join(A[1], "mod_*.blend"))):
    m = os.path.basename(f)[4:-6]
    if m in sauf or m in modules: continue
    with bpy.data.libraries.load(f, link=False) as (a, b): b.objects = [x for x in a.objects if x not in noms]
    for o in b.objects:
        if o is None or o.type != "MESH": continue
        c = np.empty(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3) / .0254
        if not len(c) or c[:, 0].max() < 8 or -c[:, 1].min() < -262 or -c[:, 1].max() > -170 or c[:, 2].max() < -24: bpy.data.objects.remove(o); continue      # loin de la porte
        bpy.context.scene.collection.objects.link(o); o["module"] = o.get("module", m); n += 1
bpy.ops.wm.save_as_mainfile(filepath=A[2], compress=False); print("pieces ajoutees", n, sorted(o.name for o in bpy.data.objects if o.type == "MESH" and o.name not in noms))
