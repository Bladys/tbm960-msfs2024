import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[sys.argv.index("--") + 1]); import numpy as np
import pieces_fus_porte_cabine as Q
np.set_printoptions(suppress=True, linewidth=220, precision=2)
xs = Q.x_peau; nx = Q.n_x
print("bosse : x_bosse / peau-1.3 / X_ESC")
for a in (-222, -224, -226, -229, -232, -235, -237):
    print(a, " ".join("y%5.1f %.2f/%.2f/%.2f |" % (y, float(Q.x_bosse(y, a)), float(xs(y, a) - 1.3 / nx(y, a)), float(Q.x_tab(a))) for y in (-13, -10, -6, -2, 1, 2, 3, 4, 6, 8)))
print("niche : X_ESC+.02 / peau-1.3 / peau")
for a in (-200.5, -203, -206, -209, -212, -215, -217.5, -219.5):
    print(a, "S1", (Q.b0(a)[0] + Q.L_BANDE * Q.T_B), " ".join("y%5.1f %.2f/%.2f/%.2f |" % (y, float(Q.X_ESC(y, np.clip(a, -219.6, -200.4))) + .02, float(xs(y, a) - 1.3 / nx(y, a)), float(xs(y, a))) for y in (-14, -12, -10, -6, 0, 5, 8.5)))
for a in (-221, -224, -227, -230, -233, -236, -238):
    pj, pb = np.array([np.interp(a, Q._AJ, Q._XJ), Q._y_pli(a)]), np.array([np.interp(a, Q._AJ, Q._XB), Q.Y_BAS]); b = Q.b0(a)[0]; f = lambda p: (round(float((p - b) @ Q.T_B), 2), round(float((p - b) @ Q.N_B), 2)); print("jupe a", a, "pli", pj, "uw", f(pj), "bas", pb, "uw", f(pb))
print("montant", [(y, round(float(np.interp(y, *Q._MONTANT)), 2)) for y in (-14, -13, -12, -10, -8, -5, 0, 4, 8)], "crete", [(y, round(float(Q.x_crete(y)), 2)) for y in (-14, -12, -10, -8, -5, 0, 4, 8)])
