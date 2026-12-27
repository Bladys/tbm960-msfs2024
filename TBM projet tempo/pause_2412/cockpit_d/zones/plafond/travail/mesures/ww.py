# -*- coding: utf-8 -*-
"""Bandeau vu sur l'autre avion (ww_bandeau) : camera projective libre calee sur les noms, filets et tetes, puis lecture de la garde."""
import numpy as np
from scipy.optimize import least_squares
U = {"AP": -51.6, "FL": -24.6, "AI": 2.4, "RU": 29.4}
# (u, v, n, x, y) ; None = inconnue libre
P3 = [(-51.6, -9.8, 0, 450, 283), (-24.6, -9.8, 0, 645, 283), (2.4, -9.8, 0, 850, 283), (29.4, -9.8, 0, 1075, 283), (-51.6, 3.3, 10.6, 352, 166), (-24.6, 3.3, 10.6, 545, 162), (2.4, 3.3, 10.6, 755, 161), (29.4, 3.3, 10.6, 972, 157), (56.4, 3.3, 10.6, 1222, 152), (42.5, 16.0, 0, 1194, 14), (42.5, -15.6, 0, 1204, 335)]
L = [(None, 16.2, 0, 300, 42), (None, 16.2, 0, 700, 27), (None, 16.2, 0, 1100, 13), (None, -15.8, 0, 100, 341), (None, -15.8, 0, 500, 341), (None, -15.8, 0, 900, 343)]
def pj(p, X): M = np.r_[p, 1.0].reshape(3, 4); q = np.c_[X, np.ones(len(X))] @ M.T; return q[:, :2] / q[:, 2:]
def res(v):
    p = v[:11]; ul = v[11:]; X = np.array([a[:3] for a in P3], float); r = [(pj(p, X) - np.array([a[3:] for a in P3])).ravel()]; X = np.array([(u, a[1], 0) for u, a in zip(ul, L)]); r.append((pj(p, X) - np.array([a[3:] for a in L])).ravel()); return np.concatenate(r)
x0 = np.r_[8, 0, -9, 850, 0, -9, -1, 200, 0, 0, 0, -70, -20, 30, -100, -45, 8]; s = least_squares(res, x0, x_scale=np.r_[1, 1, 1, 100, 1, 1, 1, 100, .001, .001, .001, np.ones(6) * 10], loss="soft_l1", f_scale=3); p = s.x[:11]; print("cout %.1f" % s.cost, "ecarts", np.round(res(s.x)[:22].reshape(-1, 2), 1).tolist(), "u des filets", s.x[11:].round(1))
def inv(x, y, n):
    f = lambda q: (pj(p, np.array([[q[0], q[1], n]]))[0] - (x, y)); return least_squares(f, [-70, 0]).x.round(1).tolist()
for k, (x, y) in dict(NORM=(80, 270), TIE=(195, 283), EMER=(318, 265), sep1=(355, 200), sep1_bas=(357, 330), gauche_haut=(37, 207), gauche_bas=(50, 338), point_g=(114, 243), point_d=(271, 238), emer_g=(290, 283), emer_d=(347, 250), BUS1=(745, 58), bandeau_bas=(500, 92), garde_face_bas_d=(140, 200), garde_face_haut_d=(140, 60), garde_cote_bas_d=(220, 193), garde_cote_haut_d=(215, 68), coupe=(35, 205), point_blanc=(262, 48), trait=(305, 130)).items(): print("  %-18s n0 %s  n6 %s  n12 %s n19 %s" % (k, inv(x, y, 0), inv(x, y, 6), inv(x, y, 12), inv(x, y, 19)))
print("--- plaque vue sur ww (attendu v = -18.65 - d cos, n = -d sin, d = 114.5 - v plaque)")
import math
a = math.radians(37.0 - 5.45); W2 = lambda x, y: (x * 1696 / 1493 - 60, y * 1696 / 1493 - 680)
for k, (x, y), vp in (("coin haut gauche filet", (150, 978), 104.8), ("PFD 1", (460, 1035), 97.7), ("COM 1", (590, 1037), 97.7), ("ADC 1", (852, 1045), 97.7), ("filet haut a 700", (700, 985), 104.8), ("bas ESS1", (296, 1115), 78.9), ("bas ESS2", (425, 1260), 53.4)):
    d = 114.5 - vp; n = -d * math.sin(a); r = inv(*W2(x, y), n); print("  %-24s u %.1f v %.1f (attendu %.1f)" % (k, r[0], r[1], -18.65 - d * math.cos(a)))
