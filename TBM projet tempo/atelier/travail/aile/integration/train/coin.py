import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile"]
import chemin, file_attente, bpy, numpy as np, cotes_aile as G, tolerie as T
np.set_printoptions(suppress=True, precision=3, linewidth=200)
bpy.ops.wm.open_mainfile(filepath=W + "travail/aile/integration/train/ens1.blend"); o = bpy.data.objects["JAMBE_FUT"]; V = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]) / .0254; V = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1); F = [tuple(p.vertices) for p in o.data.polygons]
P = []
for f in F:
    a, b, c = V[list(f)]
    if max(a[0], b[0], c[0]) < 77 or min(a[1], b[1], c[1]) > -18.4 or max(a[2], b[2], c[2]) < -151 or min(a[2], b[2], c[2]) > -145.5: continue
    for i in range(13):
        for j in range(13 - i): P.append(a + (b - a) * i / 12 + (c - a) * j / 12)
P = np.array(P); y = G.y_bas(P[:, 0], P[:, 2]) if hasattr(G, "y_bas") else G.peau(P[:, 0], P[:, 2], "b", 0)[:, 1]; h = P[:, 1] - y; k = (h < .24) & (h > -.3); Q, h = P[k], h[k]; print("points du fut a la hauteur de l'anneau", len(Q), Q.min(0), Q.max(0))
O = np.array(G.OUVERTURE_TRAIN, float); d = T.distance(Q[:, [0, 2]], O); d = np.where(T.dedans(Q[:, [0, 2]], O), d, -d); i = d.argmin(); print("jeu au bord polygonal : mini %.3f en %s hauteur %.2f" % (d[i], Q[i], h[i]))
P_ = O; e0, e1 = P_ - np.roll(P_, 1, 0), np.roll(P_, -1, 0) - P_; l0, l1 = np.linalg.norm(e0, axis=1), np.linalg.norm(e1, axis=1); t = np.tan(np.arccos(np.clip((e0 * e1).sum(1) / l0 / l1, -1, 1)) / 2); r = np.where(P_[:, 0] > 52, np.minimum(2.0, .42 * np.minimum(l0, l1) / np.maximum(t, 1e-3)) + G.JEU_PORTE, 0)
A = T.arrondi(P_, r.tolist(), .7); d2 = T.distance(Q[:, [0, 2]], A); d2 = np.where(T.dedans(Q[:, [0, 2]], A), d2, -d2); i = d2.argmin(); print("jeu au contour arrondi : mini %.3f en %s hauteur %.2f ; anneau a .05" % (d2[i], Q[i], h[i]))
for z in (0, .05, .1, .15, .2): m = h < z; print("  hauteur <", z, "jeu mini poly %.3f arrondi %.3f" % (d[m].min() if m.any() else 9, d2[m].min() if m.any() else 9))
m = O[:, 0] > 70; print("coins de l'ouverture"); print(np.c_[O, r][m])
print("porte"); print(np.array(G.PORTE_JAMBE)[np.array(G.PORTE_JAMBE)[:, 0] > 70])
