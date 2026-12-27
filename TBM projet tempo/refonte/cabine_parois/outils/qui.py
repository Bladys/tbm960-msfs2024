# -*- coding: utf-8 -*-
"""Quelles pieces ont des sommets dans une boite ?  bl qui.py "x0,x1;y0,y1;a0,a1" fichier.blend [fichier.blend ...]"""
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; B = [sorted(float(v) for v in q.split(",")) for q in A[0].split(";")]
for f in A[1:]:
    bpy.ops.wm.open_mainfile(filepath=f); bpy.context.view_layer.update(); print("QUI", f)
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        if o.type != "MESH": continue
        W = np.array(o.matrix_world); v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = (v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]) / .0254; H = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
        lo, hi = (H.min(0), H.max(0)) if len(H) else (np.zeros(3), np.zeros(3)); m = np.all([(H[:, i] >= B[i][0]) & (H[:, i] <= B[i][1]) for i in range(3)], axis=0)
        if m.any() or (len(H) and all(lo[i] <= B[i][1] and hi[i] >= B[i][0] for i in range(3)) and len(H) < 200): print("QUI   %-34s %-16s %4d sommets dans la boite ; %s" % (o.name, o.get("module"), m.sum(), np.round(H[m][:6], 2).tolist()))
