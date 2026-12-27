# -*- coding: utf-8 -*-
"""Sommets des pieces voisines pres de la nervure et de la jupe, dans le repere T : voisins_nervure.py -- tout.blend"""
import bpy, sys, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import cotes_train as K
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); I = np.linalg.inv(K.T2H)
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_") or o.name.startswith("CORPS_"): continue
    B = np.array(o.matrix_world); c = np.array([v.co for v in o.data.vertices]) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; p = c @ I[:3, :3].T + I[:3, 3]; r = np.hypot(p[:, 0], p[:, 2])
    m = (p[:, 1] > 15.3) & (p[:, 1] < 19.0) & (p[:, 2] > 1.5) & (np.abs(p[:, 0]) < 1.2)
    if m.any(): q = p[m]; print("NERVURE %-26s %-10s X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f" % (o.name, o.get("os"), *np.stack([q.min(0), q.max(0)], 1).ravel()))
    m = (p[:, 1] > 14.2) & (p[:, 1] < 16.6) & (r < 3.4)
    if m.any(): q = p[m]; print("JUPE    %-26s %-10s Y %.2f..%.2f r %.2f..%.2f  X %.2f..%.2f Z %.2f..%.2f" % (o.name, o.get("os"), q[:, 1].min(), q[:, 1].max(), r[m].min(), r[m].max(), q[:, 0].min(), q[:, 0].max(), q[:, 2].min(), q[:, 2].max()))
