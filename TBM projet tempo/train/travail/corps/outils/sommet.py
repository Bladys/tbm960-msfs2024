# -*- coding: utf-8 -*-
"""Ce que les autres modules posent sur le dessus du fut : blend, y0, y1."""
import bpy, sys, os
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src"))
import cotes_train as K, fonte as fd
from geo import IN
bpy.ops.wm.open_mainfile(filepath=A[0]); y0, y1 = float(A[1]), float(A[2]); J = np.linalg.inv(np.diag([IN, IN, IN, 1.0]) @ fd.VERS_BLENDER @ K.T2H)
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith("CORPS_"): continue
    n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; t = v @ J[:3, :3].T + J[:3, 3]
    m = (t[:, 1] > y0) & (t[:, 1] < y1) & (abs(t[:, 0]) < 4.2) & (abs(t[:, 2]) < 3.4)
    if m.sum() > 2:
        q = t[m]; r = np.hypot(q[:, 0], q[:, 2]); print("SOMMET %-26s n %5d  x %5.2f..%5.2f  y %5.2f..%5.2f  z %5.2f..%5.2f  r %4.2f..%4.2f" % (o.name, m.sum(), q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(), q[:, 2].min(), q[:, 2].max(), r.min(), r.max()))
