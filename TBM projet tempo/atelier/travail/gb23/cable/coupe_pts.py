"""sommets d'une piece dans une boite (mm) : coupe_pts.py -- fichier.blend NOM x0,x1,h0,h1,a0,a1 [NOM boite ...]"""
import sys
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente
import bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for n, b in zip(A[1::2], A[2::2]):
    o = bpy.data.objects[n]; c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); P = c.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1] * 1000; B = np.array(list(map(float, b.split(",")))).reshape(3, 2); k = ((P > B[:, 0]) & (P < B[:, 1])).all(1); Q = sorted({tuple(np.round(p, 1).tolist()) for p in P[k]}, key=lambda t: (t[1], t[0], t[2])); print(n, b, len(Q)); print("   ", Q[:60])
