# pli.py : normales du haut de la poche, la ou le reflet se froisse
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
for o in bpy.data.objects:
    if not o.name.startswith("PUITS_POCHE"): continue
    me = o.data; M = np.array(o.matrix_world); V = np.array([v.co[:] for v in me.vertices]) @ M[:3, :3].T + M[:3, 3]; H = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1) / IN
    print(o.name, len(me.vertices), len(me.polygons), "x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f" % tuple(np.stack([H.min(0), H.max(0)], 1).ravel()))
    P = np.array([1.05, -.86, -3.80]) / IN; F = np.array([1.12, -.40, -4.04]) / IN - P; F /= np.linalg.norm(F); R = np.cross(F, (0, 1., 0)); R /= np.linalg.norm(R); U = np.cross(R, F); d = H - P; z = d @ F; t = .60; x = (d @ R) / z / t; y = (d @ U) / z / t; px = np.c_[(1 + x / .78 * .78) / 2 * 1400, (1 - y / .78) / 2 * 1092]
    k = 18 * .78 / t; px = np.c_[700 + (d @ R) / z * k / 36 * 1400, 546 - (d @ U) / z * k / 36 * 1400]
    s = np.nonzero((z > 0) & (px[:, 0] > 820) & (px[:, 0] < 1060) & (px[:, 1] > -30) & (px[:, 1] < 200))[0]
    for i in s[np.argsort(px[s, 1])][:60]: print("   v%d px (%.0f,%.0f) H (%.2f, %.2f, %.2f) n (%.2f, %.2f, %.2f)" % (i, *px[i], *H[i], *(np.array(me.vertices[i].normal) @ M[:3, :3].T)[[0, 2, 1]]))
