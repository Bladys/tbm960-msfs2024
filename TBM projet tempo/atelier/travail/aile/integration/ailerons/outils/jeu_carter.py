# jeu (mm) entre le carter et les deux biellettes du compensateur, dans le repere de chaque biellette : <FD> <npz>
import sys; sys.path[:0] = [sys.argv[1]]
import numpy as np, mouv_aile_gauchissement as K
D = np.load(sys.argv[2]); E = [str(e) for e in D["etats"]]
g = np.array([(i / 24, j / 24) for i in range(25) for j in range(25 - i)]); B = np.c_[1 - g.sum(1), g]
prof = lambda z: np.interp(z, [.0, .46, .56, .561, .919, .92, 1.01, 1.03, 1.59, 1.61, 1.70, 1.72, 1.95, 3.85], [.2, .2, .2, .072, .072, .167, .167, .19, .19, .167, .167, .1, .112, .112])
for n in ("AILERON_CARTER", "AILERON_CARTER_SEMELLE", "AILERON_CARTER_VIS"):
    for i in (0, 1):
        for j in range(len(E)):
            W = D["TAB_BIELLETTE_%d|m" % (i + 1)][j] @ K._repere_tige(K.BOULONS[i], K.GUIDES[i], K.DIR_TAB); v = D[n + "|v"]; P = np.linalg.solve(W, D[n + "|m"][j] @ np.c_[v, np.ones(len(v))].T).T[:, :3][D[n + "|t"]]
            q = np.einsum("bk,tkc->tbc", B, P).reshape(-1, 3); q = q[(q[:, 2] > .0) & (q[:, 2] < 3.85)]; d = (np.hypot(q[:, 0], q[:, 1]) - prof(q[:, 2])) * 25.4; k = int(d.argmin()); print("%-24s tige %d %-22s jeu mini %6.2f mm a z %.2f" % (n, i + 1, E[j], d[k], q[k, 2]))
