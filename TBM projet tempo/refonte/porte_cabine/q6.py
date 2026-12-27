import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[sys.argv.index("--") + 1]); import numpy as np
import pieces_fus_porte_cabine as Q
np.set_printoptions(suppress=True, linewidth=200, precision=2)
p = Q.crochets(); V = np.asarray(p.v)
for k, a in enumerate(Q.A_CR):
    M, h = Q.rep_gache(a); H, q = Q.rep_crochet(a); I = np.linalg.inv(M); n = len(V) // 3; W = V[k * n:(k + 1) * n] @ I[:3, :3].T + I[:3, 3]; e = H[:3, 0] @ M[:3, 0], H[:3, 0] @ M[:3, 1]
    print("crochet", a, "h %.2f" % h, "axe X du crochet dans le repere de la gache", np.round(e, 2), "pivot", np.round((I @ np.append(Q.piv_crochet(a), 1))[:3], 2))
    for x0 in np.arange(-2.2, 2.4, .3):
        m = (W[:, 0] > x0) & (W[:, 0] <= x0 + .3)
        if m.any(): print("   x %.1f..%.1f  y min %.2f max %.2f  (dessus d'embase %.2f)" % (x0, x0 + .3, W[m, 1].min(), W[m, 1].max(), -h + .12))
