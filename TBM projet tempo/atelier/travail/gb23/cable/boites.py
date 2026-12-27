"""Boites englobantes (mm : x, h, a) des pieces dont le nom commence par ...  boites.py -- fichier.blend NOM [NOM...] ; ou  pres=x,h,a,r : pieces ayant un sommet a moins de r mm d'un point"""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente
import bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for o in sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name):
    c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); P = c.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1] * 1000
    for q in A[1:]:
        if q.startswith("pres="):
            x, h, a, r = map(float, q[5:].split(",")); d = np.linalg.norm(P - [x, h, a], axis=1)
            if len(d) and d.min() < r: print("%-28s %.0f mm du point %s" % (o.name, d.min(), q[5:]), np.round(P.min(0)).tolist(), np.round(P.max(0)).tolist())
        elif o.name.startswith(q): print("%-28s x %.1f %.1f  h %.1f %.1f  a %.1f %.1f" % (o.name, P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max()))
