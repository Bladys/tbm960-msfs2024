# -*- coding: utf-8 -*-
"""Bague claire derriere la tole : alesage noir, profondeur"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from mes import *
from scipy.optimize import least_squares
def P(o, k, L): return np.array([[o[0] + u / k, o[1] + v / k] for u, v in L])
B = {("A", 1): P((1880, 1960), 4.5, [(690,240),(750,195),(820,155),(900,138),(980,145),(1060,175),(1130,225),(1185,290),(1215,370),(1225,450),(1215,540)]),
 ("A", -1): P((3900, 1980), 4.5, [(760,350),(700,285),(640,235),(560,190),(480,178),(400,195),(320,230),(250,290),(200,370),(182,450),(180,540)]),
 ("D", 1): P((1690, 2060), 6, [(395,370),(450,310),(520,265),(600,238),(680,235),(760,262),(830,310),(890,380),(925,440),(940,540)]),
 ("E", 1): P((1960, 2060), 3.2, [(185,385),(230,330),(280,285),(340,250),(420,230),(500,232),(570,255)])}
def res(q, brut=False, incl=None):
    h, cx, cy, r = q[:4]; o = []
    for (im, c), uv in B.items():
        X = sur(im, uv, "bas", h); s = (X[:, 1] - 6.83) * np.hypot(1, .4537); e = np.hypot(X[:, 0] * c - cx, s - cy) - r; o.append(e * 25.4)
    return o if brut else np.concatenate(o)
s = least_squares(res, [-.2, 12.55, .8, .9]); h, cx, cy, r = s.x; print("alesage : %.1f mm derriere la tole, centre x %.2f, y (ramene a la tole) %.2f, diametre %.1f mm" % (-h * 25.4, cx, 6.83 + cy / np.hypot(1, .4537), 2 * r * 25.4)); print({k: e.round(1).tolist() for k, e in zip(B, res(s.x, True))})
