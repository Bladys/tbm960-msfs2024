# -*- coding: utf-8 -*-
"""ce qui dépasse de l'ourlet incliné du bac gauche, et des deux bouts"""
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("CAB_ALT"): continue
    q = np.empty(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); w = np.array(o.matrix_world); q = q @ w[:3, :3].T + w[:3, 3]; q = np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1) * 1000
    b = 649 + (q[:, 0] - 182) * (596 - 649) / (297 - 182); k = (q[:, 1] > b + .05) & (q[:, 0] > 182) & (q[:, 0] < 297); e = 1.5
    hors = k & ((q[:, 0] > 297 - 11) | (q[:, 2] > 64.4 - 11) | (q[:, 0] < 182 + 11) | (q[:, 2] < -280 + 11))
    print("%-22s x %.1f %.1f h %.1f %.1f a %.1f %.1f ; points au-dessus de l'ourlet même : %d" % (o.name, q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(), q[:, 2].min(), q[:, 2].max(), hors.sum()), [tuple(np.round(z, 1)) for z in q[hors][:8]])
