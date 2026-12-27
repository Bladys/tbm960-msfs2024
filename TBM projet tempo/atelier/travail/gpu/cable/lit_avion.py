# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente, bpy, numpy as np, pickle
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/references/avion.blend")
R = {}
for o in bpy.data.objects:
    if o.type != "MESH": continue
    me = o.data; c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; H = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
    me.calc_loop_triangles(); t = np.zeros(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); R[o.name] = (H, t.reshape(-1, 3), [m.name for m in me.materials if m])
pickle.dump(R, open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/cable/avion.pkl", "wb"))
for n in sorted(R): H, t, m = R[n]; print("%-46s %6d tri  lo %s hi %s  %s" % (n, len(t), np.round(H.min(0), 1), np.round(H.max(0), 1), m[:2]))
