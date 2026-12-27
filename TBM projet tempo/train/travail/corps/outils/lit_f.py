# -*- coding: utf-8 -*-
"""Pixel d'une decoupe contr2.py -> point du repere T dans un plan z=cste (ou x=cste, y=cste) : lit_f.py vue:cx,cy,cz:largeur:rot  x|y|z=val  px,py ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from tracef import VueF
k, c, l, rot = sys.argv[1].split(":"); c = np.array([float(v) for v in c.split(",")]); l = float(l); rot = float(rot); ax, val = sys.argv[2].split("="); a = "xyz".index(ax); val = float(val); V = VueF(k, 4.0); q0 = V.px([c])[0]
for s in sys.argv[3:]:
    u, v = (float(t) for t in s.split(",")); d = np.array([u - 480, v - 480]) * l / 960; t = np.radians(rot); d = np.array([d[0] * np.cos(t) - d[1] * np.sin(t), d[0] * np.sin(t) + d[1] * np.cos(t)]); w = q0 + d
    P = c.copy(); P[a] = val; i = [j for j in range(3) if j != a]
    for _ in range(12):
        f = V.px([P])[0] - w; J = np.stack([(V.px([P + np.eye(3)[j] * .01])[0] - V.px([P])[0]) / .01 for j in i], 1); P[i] -= np.linalg.solve(J, f)
    Yk = 21.95 + (P[1] - 21.79) * .94; print("LU", s, "reel", np.round(P, 3), "Yk %.3f" % Yk)
