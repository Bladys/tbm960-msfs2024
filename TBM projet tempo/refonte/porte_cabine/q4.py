import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[sys.argv.index("--") + 1]); import numpy as np
import pieces_fus_porte_cabine as Q
np.set_printoptions(suppress=True, linewidth=200, precision=2)
print("points", len(Q.C), "LT", Q.LT)
for i in range(len(Q.C)):
    if (Q.L[i] > 76 and Q.L[i] < 104) or (36 < Q.L[i] < 46): print("s %6.2f  y %6.2f a %7.2f x %6.2f  f_ba %.2f  E_MUR %.2f D_MUR %.2f E_DOS %.2f" % (Q.L[i], Q.Y[i], Q.A[i], Q.X[i], Q.f_ba[i], Q.E_MUR[i], Q.D_MUR[i], Q.E_DOS[i]))
for a in (-233, -235, -236.5, -238):
    b = Q.b0(a)[0]
    for u in (0, 1, 2, 2.95): p = b + u * Q.T_B; yf, af, d = Q._pied(np.array([p[0]]), np.array([p[1]]), np.array([float(a)])); print("bande a %.1f u %.2f  x %.2f y %.2f  d %.2f e %.2f  arc %.2f" % (a, u, *p, d[0], Q._bil(yf, af, Q._ET)[0], float(Q.y_arc(p[0], a))))
