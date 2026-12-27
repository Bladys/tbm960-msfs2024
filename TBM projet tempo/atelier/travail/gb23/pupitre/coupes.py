# coupe dessinée du passage caisson / arceaux : blender --background --python coupes.py -- <blend> <CO> <FD> <png>
import sys
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path[:0] = [A[1], A[2]]
import chemin, file_attente, bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=A[0]); L = []
XC = float(A[4]) if len(A) > 4 else 81.0
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or o.name.startswith("ETIQUETTE_"): continue
    c = np.array([o.matrix_world @ v.co for v in o.data.vertices]); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) * 1000; o.data.calc_loop_triangles()
    for q in o.data.loop_triangles:
        T = c[list(q.vertices)]; d = T[:, 0] - XC; P = []
        if d.min() > 0 or d.max() < 0: continue
        for i in range(3):
            j = (i + 1) % 3
            if (d[i] > 0) != (d[j] > 0): t = d[i] / (d[i] - d[j]); P.append(T[i] + t * (T[j] - T[i]))
        if len(P) == 2: L.append((o.name, *[float(v) for v in (P[0][2], P[0][1], P[1][2], P[1][1])]))
import json; json.dump(L, open(A[3], "w")); print("COUPE", len(L), "segments à x", XC)
