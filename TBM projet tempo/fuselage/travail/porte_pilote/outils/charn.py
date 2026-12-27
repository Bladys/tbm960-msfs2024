# -*- coding: utf-8 -*-
from relief_test import *
from relief_test import _n
import trous_fus_porte_pilote as TR
np.set_printoptions(precision=3, suppress=True)
def rep(n):
    c = TR.centre(n); t = TR.AXE; q = K.de_points(c[None])[0]; nn = K.normale(np.array([q]))[0]; nn = _n(nn - (nn @ t) * t); p = np.cross(t, nn); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = p, t, nn, c; return M
if __name__ == "__main__":
    for n in TR.CHARNIERES:
        M = rep(n); print(n, "c", M[:3, 3], "p", M[:3, 0], "t", M[:3, 1], "n", M[:3, 2]); inv = np.linalg.inv(M)
        for tt in (-.56, 0, .56):
            L = []
            for p in (-1.3, -.86, -.4, 0, .4, .8, 1.2, 1.5, 1.8, 2.4):
                P = (M @ [p, tt, 0, 1])[:3]; q = K.de_points(P[None]); X_ = K.point(q)[0]; N = K.normale(q)[0]
                # intersection de la droite P + s n avec la peau
                s = 0
                for _ in range(8): q = K.de_points((P + s * M[:3, 2])[None]); X_ = K.point(q)[0]; N = K.normale(q)[0]; s += ((X_ - (P + s * M[:3, 2])) @ N) / (M[:3, 2] @ N)
                L.append(s)
            print("  t %5.2f  z peau" % tt, np.array(L))
        # fente : contour du trou et du panneau en (p, t)
        for nom, d in (("trou", .035), ("contour", 0), ("panneau", -.035), ("e-.3", -.3), ("e-.95", -.95)):
            P = K.point(au(np.arange(100, 119.4, .1), d)[0]); q = (inv @ np.c_[P, np.ones(len(P))].T).T[:, :3]; print("  %-8s p a t -.5 0 .5 :" % nom, [round(float(np.interp(v, q[::-1, 1], q[::-1, 0])), 3) for v in (-.5, 0, .5)])
