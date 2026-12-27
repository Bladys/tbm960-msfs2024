from pts25 import *
import time
t0 = time.time(); M = Q.sur_cadre(Q.s_y(1.64, False), -2.62); print("normale bague", M[:3, 2].round(4), "origine habillage", M[:3, 3].round(3), "cordon", Q.MV.CORDON[0])
R = Q.REL(np.array([[20.0, 20, -130.0]])); print("relief", round(time.time() - t0, 1), "s", R[:, 0].round(2))
# controle de la paroi : valeur le long des normales du contour
S = np.arange(0, Q.TV0, 1.0); W0 = Q.T._dehors(Q.CV0)
for d in (-.8, -1.0, -1.38, -2.0, -2.6, -3.3):
    o = []
    for s in S:
        i = int(np.abs(Q.LV0[:-1] - s).argmin()); w = np.arange(-2.6, 2.7, .02); q = Q.CV0[i] + w[:, None] * W0[i]; p = Q.paroi(Q.REL(K.point(q, d))); k = np.nonzero((p[:-1] > 0) & (p[1:] <= 0))[0]; o.append("%5.2f" % (w[k[0]] if len(k) else 9))
    print("d %.2f : " % d + " ".join(o))
