# normales du joint du karman : combien de faces regardent vers la peau (dedans)
import sys, os
import bpy, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, os.environ["FDW"]); import cotes_aile as G
for f in a:
    bpy.ops.wm.open_mainfile(filepath=f)
    for nom in ("AILE_JOINT_KARMAN",):
        o = bpy.data.objects[nom]; me = o.data; IN = .0254; n = []
        for p in me.polygons:
            c = o.matrix_world @ p.center; w = o.matrix_world.to_3x3() @ p.normal; X = np.array([c.x, c.z, -c.y]) / IN; N = np.array([w.x, w.z, -w.y]); h = X[1] - G.y_haut(max(X[0], 29.63), min(X[2], G.a_ba(max(X[0], 29.63)) - 1e-3)); b = X[1] - G.y_bas(max(X[0], 29.63), min(X[2], G.a_ba(max(X[0], 29.63)) - 1e-3)); s = 1 if abs(h) < abs(b) else -1; n.append((X[2], X[1], N[1] * s, N[2]))
        n = np.array(n); print(os.path.basename(f), nom, len(n), "faces ; vers l'extérieur :", int((n[:, 2] > 0).sum()), "vers l'intérieur :", int((n[:, 2] < 0).sum()), "exemples dos", n[n[:, 2] < 0][:4].round(2).tolist())
