# -*- coding: utf-8 -*-
import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, cotes_aile as G
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(suppress=True, precision=2, linewidth=200); bpy.ops.wm.open_mainfile(filepath=A[0])
def lit(n):
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
for n, l in (("AILE_DOUBLURE_HAUTE", (199.0, 201.2)), ("AILE_EXTRADOS", (199.5, 200.4))):
    c = lit(n); s = (c[:, 0] > l[0]) & (c[:, 0] < l[1]) & (c[:, 1] > -5); q = c[s]; Q = G.RAIL_E.sht(q); o = np.argsort(q[:, 2]); print(n); print("   x y a | s h t"); print(np.c_[q, Q][o])
