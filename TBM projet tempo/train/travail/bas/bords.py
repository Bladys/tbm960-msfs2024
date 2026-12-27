# bords.py <blend> : sommets des compas autour des chambrages, en (X, rayon, angle)
import sys, numpy as np, bpy
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); import cotes_train as K, pieces_train_bas as B
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); H2T = np.linalg.inv(np.array(K.T2H))
for n, y, z, r0, r1 in (("BAS_COMPAS_HAUT", B.YH, B.ZH, .38, .60), ("BAS_COMPAS_BAS", B.YB, B.ZB, .33, .52)):
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); M = np.array(o.matrix_world); c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; v = np.unique(np.round(c @ H2T[:3, :3].T + H2T[:3, 3], 4), axis=0)
    r = np.hypot(v[:, 1] - y, v[:, 2] - z); a = np.degrees(np.arctan2(v[:, 1] - y, v[:, 2] - z))
    for s in (1, -1):
        k = (r > r0) & (r < r1) & (v[:, 0] * s > 1.70); i = np.argsort(a[k]); print("BORD", n, "gauche" if s > 0 else "droite", k.sum()); print("  ".join("%+4.0f:%.3f/%.3f" % (p, q, t) for p, q, t in zip(a[k][i], r[k][i], np.abs(v[k][:, 0])[i])))
