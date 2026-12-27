# jeu entre les biellettes du compensateur et le dessous du compensateur : hauteur (mm) des points de la biellette sous la face basse, dans le repere du compensateur au repos
import sys; sys.path[:0] = [sys.argv[1]]
import numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
D = np.load(sys.argv[2]); E = [str(e) for e in D["etats"]]
for nom in ("TAB_BIELLETTE_1", "TAB_BIELLETTE_2"):
    for j in range(len(E)):
        m, t = D[nom + "|m"][j], D["TAB_CORPS|m"][j]; P = D[nom + "|v"] @ m[:3, :3].T + m[:3, 3]; q = np.linalg.solve(t, np.c_[P, np.ones(len(P))].T).T[:, :3]; f = q[:, 2] < G.TAB_B(q[:, 0]) - .115; q = q[f]; av = q[:, 2] > G.TAB_B(q[:, 0]) - .235; h = (G.y_bas(q[:, 0], q[:, 2]) - q[:, 1]) * 25.4
        h = np.where(av, h + (q[:, 2] - G.TAB_B(q[:, 0]) + .235) / .12 * .135 * 25.4, h); s = K.applique(q) if hasattr(K, "applique") else q; i = int(h.argmin()); B = K.BOULONS[int(nom[-1]) - 1]; print(nom, "%-22s jeu mini %.2f mm a (x %.2f, a %.2f), a %.2f in devant le boulon" % (E[j], h[i], q[i, 0], q[i, 2], q[i, 2] - B[2]))
