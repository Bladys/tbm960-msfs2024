# -*- coding: utf-8 -*-
"""Axe et diametre du tube de colonne : silhouettes lues sur E (volant droit) et A (les deux)"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from mes import *
from scipy.optimize import least_squares
def P(o, k, L): return np.array([[o[0] + u / k, o[1] + v / k] for u, v in L])
T = [("E", -1, "haut", P((3680, 2230), 3.8, [(430,265),(530,268),(700,262),(900,250),(1060,243),(1130,243)])),
     ("E", -1, "bas", P((3680, 2230), 3.8, [(580,733),(700,731),(800,727),(900,722),(1000,715),(1100,706)])),
     ("A", 1, "g", P((1880, 1960), 4.5, [(640,325),(560,420),(450,520),(350,615),(250,700)])),
     ("A", -1, "d", P((3900, 1980), 4.5, [(640,290),(720,350),(810,430),(900,520),(1000,630),(1090,745)])),
     ("A", -1, "g", P((3900, 1980), 4.5, [(350,740),(385,785),(440,870)]))]
def dist(o, d, p, v): n = np.cross(d, v); return np.abs(((p - o) * n).sum(1)) / np.linalg.norm(n, axis=1)
def res(q, brut=False):
    x0, y0, tb, r = q; out = []
    for im, c, nom, uv in T:
        o, d = rH(im, uv); v = np.array([0, tb, -1.]); v /= np.linalg.norm(v); e = dist(o, d, np.array([c * x0, y0, -117.]), v) - r; out.append(e * 25.4)
    if brut: return out
    return np.concatenate(out)
for nom, L in (("tout", None), ("E seul", "E"), ("A seul", "A")):
    T0 = list(T); T[:] = [t for t in T0 if L is None or t[0] == L]
    f = (lambda q: np.r_[res(q), (q[0] - 12.55) / .02]) ; s = least_squares(f, [12.55, 8.0, .1, .9]); x0, y0, tb, r = s.x
    print("%-7s axe x %.2f ; y %.2f a a -117 ; pente %.2f deg (monte vers le pilote) ; diametre %.1f mm ; y au trou (a -114,25) %.2f ; y au moyeu (a -119,2) %.2f" % (nom, x0, y0, np.degrees(np.arctan(tb)), 2 * r * 25.4, y0 - tb * 2.75, y0 + tb * 2.2)); print("   ecarts mm", [(t[0], t[2], e.round(1).tolist()) for t, e in zip(T, res(s.x, True))]); T[:] = T0
