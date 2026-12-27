# guignol, carter et peau vus dans le repere de chaque tige (Z du boulon vers le verin, X le long du boulon, Y) ; et jeu avec le carter
import sys; sys.path[:0] = [sys.argv[1]]
import numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
D = np.load(sys.argv[2]); E = [str(e) for e in D["etats"]]
for i in (0, 1):
    M = K._repere_tige(K.BOULONS[i], K.GUIDES[i], K.DIR_TAB); nom = "TAB_BIELLETTE_%d" % (i + 1)
    v = np.linalg.solve(M, np.c_[D[nom + "|v"], np.ones(len(D[nom + "|v"]))].T).T[:, :3]; print(nom, "oreilles : x", np.unique(v[(v[:, 2] < .3), 0].round(3)))
    for j, e in enumerate(E):
        W = D[nom + "|m"][j] @ M; g = D["TAB_GUIGNOL|m"][j]; q = np.linalg.solve(W, g @ np.c_[D["TAB_GUIGNOL|v"], np.ones(len(D["TAB_GUIGNOL|v"]))].T).T[:, :3]
        r = np.hypot(q[:, 1], q[:, 2]); f = (np.abs(q[:, 0]) < .3) & (r < .8); print("  %-22s" % e, "guignol : sommets a moins de .8 in du boulon (x, y, z)", [tuple(t) for t in q[f].round(3).tolist()][:12])
