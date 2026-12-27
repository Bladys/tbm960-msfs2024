# -*- coding: utf-8 -*-
"""Bord arriere du support de phare et des autres pieces proches de l'embase de la nervure, par tranches de Y : bord_support.py -- tout.blend"""
import bpy, sys, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import cotes_train as K
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); I = np.linalg.inv(K.T2H)
for o in bpy.data.objects:
    if o.type != "MESH" or not (o.name.startswith("PHARE") or o.name.startswith("BAS_INDEX") or o.name.startswith("BAS_COL")): continue
    B = np.array(o.matrix_world); me = o.data; c = np.array([v.co for v in me.vertices]) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; p = c @ I[:3, :3].T + I[:3, 3]
    # echantillonne les aretes pour ne pas manquer les longues faces
    E = np.array([e.vertices for e in me.edges]); t = np.linspace(0, 1, 21)[:, None, None]; q = (p[E[:, 0]][None] * (1 - t) + p[E[:, 1]][None] * t).reshape(-1, 3)
    m = (q[:, 1] > 15.4) & (q[:, 1] < 19.0) & (q[:, 2] > 1.3) & (np.abs(q[:, 0]) < 1.3)
    if not m.any(): continue
    print(o.name)
    for x0, x1 in ((-1.3, -.3), (-.3, .22), (.22, .5), (.5, 1.3)):
        s = m & (q[:, 0] >= x0) & (q[:, 0] < x1)
        if not s.any(): continue
        print("   X %.2f..%.2f :" % (x0, x1), "  ".join("Y%.1f Z%.2f" % (y, q[s & (np.abs(q[:, 1] - y) < .1)][:, 2].min()) for y in np.arange(15.4, 19.0, .2) if (s & (np.abs(q[:, 1] - y) < .1)).any()))
