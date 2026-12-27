# -*- coding: utf-8 -*-
"""boîtes des objets d'un .blend en mm dans (x, h, a) : bl mesure.py <blend> [DEBUT,DEBUT]"""
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); N = A[1].split(",") if len(A) > 1 else [""]
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or not any(o.name.startswith(n) for n in N): continue
    c = np.empty(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); w = np.array(o.matrix_world); c = (c @ w[:3, :3].T + w[:3, 3]) * 1000; h = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1); a, b = h.min(0), h.max(0)
    print("%-28s x %7.1f %7.1f  h %6.1f %6.1f  a %7.1f %7.1f  %s" % (o.name, a[0], b[0], a[1], b[1], a[2], b[2], o.get("os", "")))
