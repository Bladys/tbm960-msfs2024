# -*- coding: utf-8 -*-
from relief_test import *
np.set_printoptions(precision=1, suppress=True)
for z in ("ho", "dh"):
    print(z)
    for s in (16, 24, 32, 40, 46, 52, 58, 64, 70, 74, 80, 84, 88, 94, 98, 102):
        q, w, t = au(s); P = np.r_[K.point(q, 0), K.point(q - w, 0), K.point(q, -1.0), K.point(q + .5 * t, 0)]; r = projz(z, P); tg = _nn(r[3] - r[0]) if False else (r[3] - r[0]) / np.linalg.norm(r[3] - r[0]); no = np.array([tg[1], -tg[0]]); print("s %5.1f y %6.2f  px %s  perp par pouce : e -1 -> %6.1f   d -1 -> %6.1f   long %5.1f" % (s, K.point(q)[0][1], r[0], (r[1] - r[0]) @ no, (r[2] - r[0]) @ no, 2 * np.linalg.norm(r[3] - r[0])))
