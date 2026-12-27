# -*- coding: utf-8 -*-
from jambage import *
print("porte : effet de la profondeur et de e sur ml_pil")
for s in (98, 100, 102, 104, 106, 108, 110, 112, 114, 116, 118, 0.5):
    q, w, t = au(s); P0 = K.point(q - .5 * w, -.4)[0]; Pd = K.point(q - .5 * w, -1.4)[0]; Pe = K.point(q - 1.5 * w, -.4)[0]; r = c3.p330(np.array([P0, Pd, Pe])); print("s %5.1f  y %6.2f  px %s   d/d(prof 1 in) %s   d/d(e -1 in) %s" % (s, P0[1], r[0].round(0), (r[1] - r[0]).round(0), (r[2] - r[0]).round(0)))
import cam980 as c9
print("t980 : bord arriere")
for s in (20, 28, 36, 44, 50, 56, 62, 68):
    q, w, t = au(s); P0 = K.point(q - .5 * w, -.4)[0]; Pd = K.point(q - .5 * w, -1.4)[0]; Pe = K.point(q - 1.5 * w, -.4)[0]; r = c9.p980(np.array([P0, Pd, Pe])); print("s %5.1f  y %6.2f  px %s   d/d(prof 1 in) %s   d/d(e -1 in) %s" % (s, P0[1], r[0].round(0), (r[1] - r[0]).round(0), (r[2] - r[0]).round(0)))
