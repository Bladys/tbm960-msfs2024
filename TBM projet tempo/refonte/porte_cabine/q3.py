import sys, os
sys.dont_write_bytecode = True
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SF = os.path.join(R, "avion", "src", "fuselage")
for p in (os.path.dirname(SF), SF): sys.path.insert(0, p)
import pieces_fus_porte_cabine as M
np.set_printoptions(precision=3, suppress=True, linewidth=200)
print("CB", M.CB.shape, "LT", M.LT, "A_BAS", M.A_BAS, "s bas", M.lieu(-203, "ba"), M.lieu(-233, "ba"))
for a in (-198.5, -201, -204, -207.7, -212, -217, -221.7, -227, -232.8, -235, -236.5):
    b = M.b0(a)[0]; S = [(b[0] + u * M.T_B[0], b[1] + u * M.T_B[1], a) for u in (0, .4, 1.5, 2.95)]; s, e, d = M._sed(S); print(a, "b0", b, "s", s, "e", e, "d", d)
i = [np.argmin(abs(M.L[:-1] - v)) for v in np.linspace(0, M.LT, 40, endpoint=False)]
for k in i: print("s %.1f  P0 %s  E_MUR %.2f D_MUR %.2f E_DOS %.2f E_GARNI %.2f PLACE %.2f fd %.2f W %s N %s" % (M.L[k], M.P0[k], M.E_MUR[k], M.D_MUR[k], M.E_DOS[k], M.E_GARNI[k], M.PLACE[k], M._fd[k], M.W[k], M.N0[k]))
print("escalier", [(y, a, round(float(M.X_ESC(y, a)), 2), round(float(M.x_peau(y, a)), 2), round(float(M.n_x(y, a)), 3)) for y in (-16, -14, -11, -6, 0, 5, 8) for a in (-201, -210, -219)])
