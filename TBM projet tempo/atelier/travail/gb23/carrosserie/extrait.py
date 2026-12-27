# -*- coding: utf-8 -*-
"""sommets et triangles (mm, repère x h a) des objets dont le nom commence par un des débuts donnés : bl extrait.py <blend> <sortie.npz> MOT_,PUP_"""
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); D = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not any(o.name.startswith(n) for n in A[2].split(",")): continue
    me = o.data; c = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); w = np.array(o.matrix_world); c = (c @ w[:3, :3].T + w[:3, 3]) * 1000; me.calc_loop_triangles(); t = np.empty(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); D[o.name] = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1)[t.reshape(-1, 3)]
np.savez(A[1], **D); print("extrait", len(D))
