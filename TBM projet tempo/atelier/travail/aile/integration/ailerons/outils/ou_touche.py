import sys; sys.path[:0] = [sys.argv[1]]
import numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
D = np.load(sys.argv[2]); E = [str(e) for e in D["etats"]]
for i in (0, 1):
    for t in (-14, 0, 14):
        M = K.pose_tige(i, t) @ K._repere_tige(K.BOULONS[i], K.GUIDES[i], K.DIR_TAB)
        for z in (2.4, 2.6, 2.8, 2.88, 3.0, 3.2, 3.4, 3.6):
            for y in (-.112, .112):
                p = (M @ [0, y, z, 1])[:3]; tt = (-174.92 - p[2]) / 2.39
                print("tige %d tab %+d z %.2f y %+.3f : x %.3f y %.3f a %.3f ; sous la peau %.2f mm ; t goutte %.2f" % (i + 1, t, z, y, p[0], p[1], p[2], (float(G.y_bas(p[0], p[2])) - p[1]) * 25.4, tt))
v = D["AILERON_CARTER|v"]; print("carter: a", v[:, 2].min(), v[:, 2].max(), "x", v[:, 0].min(), v[:, 0].max())
# sections du carter : profondeur sous la peau
n = 9; k = 16
for a in np.unique(v[:, 2].round(2))[::-1][:60]:
    s = v[abs(v[:, 2] - a) < .012]; print("a %.2f n %d x %.3f..%.3f prof %.2f..%.2f mm" % (a, len(s), s[:, 0].min(), s[:, 0].max(), *[f((G.y_bas(s[:, 0], s[:, 2]) - s[:, 1]) * 25.4) for f in (np.min, np.max)]))
