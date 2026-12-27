import sys, os, numpy as np
sys.dont_write_bytecode = True
SF = os.environ.get("SF_") or sys.argv[sys.argv.index("--") + 1]
sys.path.insert(0, SF); sys.path.insert(0, os.path.dirname(SF))
import pieces_fus_porte_cabine as P
print("n", len(P.C), "LT", round(P.LT, 2))
for i in range(0, len(P.C)):
    print("%3d s %6.2f y %6.2f a %7.2f x %6.2f | fd %.3f place %.2f eMUR %.2f dMUR %.2f eDOS %.2f eGAR %.2f recul %.2f" % (i, P.L[i], P.Y[i], P.A[i], P.X[i], P._fd[i], P.PLACE[i], P.E_MUR[i], P.D_MUR[i], P.E_DOS[i], P.E_GARNI[i], P._recul()[i]))
