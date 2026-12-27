import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/src")
import numpy as np
np.set_printoptions(precision=2, suppress=True)
import pieces_fus_karman as Q
a = np.array([-199.5, -206, -213, -218, -220, -221.5, -223, -224, -225, -226, -227, -228, -229, -230, -231.0]); K0, W1, W3, s3 = Q.section_mur(a); y = Q.Y_BAS_PORTE(a); t = Q.t_bas(a); L = Q.longueurs(t)[:, 5]; tot = Q.nappe(t, Q.s_de_arc(t, np.full(len(a), 0.0) + L * 1.0)) if False else None
for i in range(len(a)): print("a %.1f  bas porte %.2f  K0 %s  W1 %s  W3 %s" % (a[i], y[i], K0[i, :2].round(2), W1[i, :2].round(2), W3[i, :2].round(2)))
