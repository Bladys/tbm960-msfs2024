import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/src")
import numpy as np
np.set_printoptions(precision=2, suppress=True)
import pieces_fus_karman as Q
a = np.array([-199.5, -206, -213, -218, -220, -221, -222, -223, -224, -225, -226, -227, -228, -229, -230, -231.0]); t = Q.t_bas(a); L = Q.longueurs(t)[:, 5]; s3 = Q.s_levre(a, .0); W3 = Q.nappe(t, s3); P0 = Q.nappe(t, 0*a); PL = Q.nappe(t, 0*a + 5)
for i in range(len(a)): print("a %.1f  bas porte %.2f  L %.2f levre %.2f  W3 %s  peau %s  pli %s  flanc bas porte x %.2f" % (a[i], Q.Y_BAS_PORTE(a[i]), L[i], Q.LEVRE(a[i]), W3[i].round(2), P0[i].round(2), PL[i].round(2), Q.S.flanc(np.array([Q.Y_BAS_PORTE(a[i])]), np.array([a[i]]), 1, .03)[0, 0]))
