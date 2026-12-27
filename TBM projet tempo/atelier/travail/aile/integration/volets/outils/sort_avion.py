# -*- coding: utf-8 -*-
"""sort_avion.py -- avion.blend sortie.npz : triangles du karman gauche en repere H"""
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; D = {}
bpy.ops.wm.open_mainfile(filepath=A[0])
for o in bpy.data.objects:
    if o.type != "MESH" or "KARMAN" not in o.name: continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); D[o.name] = c[t]; print(o.name, len(t), [m.name for m in me.materials])
np.savez(A[1], **D)
