import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[sys.argv.index("--") + 1]); import numpy as np
import pieces_fus_porte_cabine as Q
np.set_printoptions(suppress=True, linewidth=200, precision=3)
b = lambda s, e, d: Q.bord(s, e, d)[0]; I = np.linalg.inv; P = lambda M, q: (I(M) @ np.append(q, 1))[:3]
for n, s in (("AV", Q.S_GA), ("AR", Q.S_GR)):
    A, B = Q.MV.CABLES["CABLE_CAB_" + n]; M = b(s, -1.0, -1.62); print("goujon", n, "s %.2f" % s, "y a", M[:3, 3], "bout du cable dans son repere", P(M, B), "cadre", P(M, A))
for n, (p, d, c) in Q.MV.PENES.items():
    s = Q.lieu(p[1], n[-2:].lower()); M = b(s, 0, 0); print(n, "s %.2f" % s, "(x le long, y = d, z = e)", P(M, p), "direction", I(M)[:3, :3] @ np.array(d), "E_MUR %.2f D_MUR %.2f E_DOS %.2f" % tuple(float(Q._sur(v, s)) for v in (Q.E_MUR, Q.D_MUR, Q.E_DOS)))
for n, (A, B) in Q.MV.VERINS.items():
    c = n[-2:].lower(); s = Q.lieu(B[1], c); M = b(s, 0, 0); print(n, "cote porte s %.2f" % s, P(M, B), "E_MUR %.2f D_MUR %.2f" % tuple(float(Q._sur(v, s)) for v in (Q.E_MUR, Q.D_MUR))); s = Q.lieu(A[1], c); M = b(s, 0, 0); print("    cote cadre", P(M, A))
for y in (-14, -12, -10, -6, -2, 0, 1.5, 3, 5, 7.5, 9, 10.5, 12, 15, 20, 25):
    print("y %5.1f" % y, " av: s %.2f E_MUR %.2f D_MUR %.2f E_GARNI %.2f | ar: s %.2f E_MUR %.2f D_MUR %.2f E_DOS %.2f E_GARNI %.2f a_bosse %.2f a_bord %.2f" % (Q.lieu(y, "av"), *(float(Q._sur(v, Q.lieu(y, "av"))) for v in (Q.E_MUR, Q.D_MUR, Q.E_GARNI)), Q.lieu(y, "ar"), *(float(Q._sur(v, Q.lieu(y, "ar"))) for v in (Q.E_MUR, Q.D_MUR, Q.E_DOS, Q.E_GARNI)), float(Q._a_ar(y)), Q.a_bord(y, "ar")))
print("LT", Q.LT, "n", len(Q.L))
