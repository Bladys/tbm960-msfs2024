# -*- coding: utf-8 -*-
from jambage import *
MI = np.linalg.inv(MO)
def pf(P): return c3.p330(F.applique(MI, np.atleast_2d(P)))       # point FIXE -> image ml_pil (porte ouverte de 121,8)
# MO amene le repere porte ferme -> ouvert ; la camera est dans le repere ferme de la porte : point fixe P vu comme MO^-1 P
for s in (100, 102, 104, 106, 108, 110, 112, 114, 116, 118):
    q, w, t = au(s); P0 = K.point(q)[0]; Pd = K.point(q, -1.0)[0]; Pe = K.point(q - w, 0.0)[0]; r = pf(np.array([P0, Pd, Pe])); print("s %5.1f  y %6.2f  px %s   d/d(prof 1 in) %s   d/d(e -1 in) %s" % (s, P0[1], r[0].round(0), (r[1] - r[0]).round(0), (r[2] - r[0]).round(0)))
