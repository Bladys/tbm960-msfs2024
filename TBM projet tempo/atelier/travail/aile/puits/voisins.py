# -*- coding: utf-8 -*-
"""pieces voisines dans une boite (repere H, pouces) : voisins.py -- fichier.blend x0 x1 y0 y1 a0 a1 [groupe]"""
import sys, numpy as np, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); b = np.array(list(map(float, A[1:7]))).reshape(3, 2)
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o: continue
    m = np.array(o.matrix_world); v = np.array([q.co[:] for q in o.data.vertices]) @ m[:3, :3].T + m[:3, 3]; p = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) / .0254; k = ((p >= b[:, 0]) & (p <= b[:, 1])).all(1)
    if k.any():
        q = p[k]; print("%-28s %-12s %5d pts  x %.2f..%.2f  y %.2f..%.2f  a %.2f..%.2f" % (o.name, o["os"], k.sum(), *[f(q[:, i]) for i in range(3) for f in (np.min, np.max)]))
        if len(A) > 7 and A[7] in o.name:
            for y in np.arange(b[1, 0], b[1, 1], .35): s = p[k & (np.abs(p[:, 1] - y) < .18)]; print("      y %.2f : %s" % (y, "" if not len(s) else "x %.2f..%.2f a %.2f..%.2f" % (s[:, 0].min(), s[:, 0].max(), s[:, 2].min(), s[:, 2].max())))
