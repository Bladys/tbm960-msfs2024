# -*- coding: utf-8 -*-
import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, cotes_aile as G
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(suppress=True, precision=3, linewidth=200); bpy.ops.wm.open_mainfile(filepath=A[0])
def lit(n):
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; return c
for n in ("AILE_EXTRADOS", "AILE_DOUBLURE_HAUTE", "AILE_NERVURE_BOUT_VOLET", "AILE_PAROI_E"):
    if n not in bpy.data.objects: print("absent", n); continue
    c = lit(n); s = (c[:, 0] > 198.0) & (c[:, 0] < 211) & (c[:, 2] < -166.0) & (c[:, 2] > -168.5) & (c[:, 1] > -1.2); q = c[s]; q = q[np.lexsort((q[:, 2], q[:, 0]))]; print(n, len(q)); print(np.c_[q, [q_[2] - float(G.AILERON_H(q_[0])) for q_ in q], [q_[1] - float(G.y_haut(q_[0], q_[2])) for q_ in q]])
