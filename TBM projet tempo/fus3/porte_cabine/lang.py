import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/src")
import numpy as np
import pieces_fus_karman as Q
print("EP", Q.EP)
a = np.array([-213, -216.8, -218.1, -219.7, -221.0, -222.2, -223.2, -224.2, -225.2, Q.A_FIN_FIXE]); K0, W1, W3, s3 = Q.section_mur(a)
for i, v in enumerate(a):
    s = np.linspace(0, s3[i], 60); B = Q.nappe(np.full(60, float(Q.t_bas(np.array([v]))[0])), s); x = np.linspace(K0[i, 0] + .05, W1[i, 0], 12); ym = np.interp(x, [K0[i, 0], W1[i, 0]], [K0[i, 1], W1[i, 1]]); yb = np.interp(x, B[:, 0], B[:, 1]); g = ym - yb
    porte = Q.Y_BAS_PORTE(v); pl = Q.PLAQUE_D(np.array([v]))[0]
    print("a %.1f K0 (%.2f,%.2f) W1 (%.2f,%.2f) W3 (%.2f,%.2f) ; mur au-dessus du dessous : %s ; porte y %.2f, plaque (%.2f,%.2f)" % (v, *K0[i, :2], *W1[i, :2], *W3[i, :2], np.round(g[[0, 3, 6, 9, 11]], 2), porte, *pl))
