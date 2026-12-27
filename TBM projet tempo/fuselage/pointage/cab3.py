import sys, numpy as np
sys.path[:0] = [".", "../src"]
import surface_fuselage as S
from calque import calque, proj, rayon
from cab import rot, H
from scipy.optimize import least_squares
K = 1700 / 640
def px(L): return np.array(L, float) / K + [2040, 640]
AV = px([(182,690),(190,640),(205,590),(225,530),(262,450),(310,385),(370,325),(430,280)]); BAS = px([(600,245),(700,262),(800,282),(900,302),(1000,322),(1100,343),(1200,362),(1300,383)])
aav = lambda y: np.interp(y, [-16, -7, 10, 24, 32], [-195.5, -195.9, -196.2, -196.8, -197.2])          # bord avant ferme (releve)
ybas = lambda a: np.interp(a, [-240, -196], [-17.6, -16.7])
y1 = np.linspace(31.5, -9, 60); FA = np.array([S.flanc(y, float(aav(y)), 1, 0) for y in y1]); a2 = np.linspace(-199.5, -236, 60); FB = np.array([S.flanc(float(ybas(a)), a, 1, 0) for a in a2])
def dist(P, Q):                                                       # ecart signe d'un point a une polyligne, en pixels
    d = []
    for p in P:
        s, e = Q[:-1], Q[1:]; v = e - s; t = np.clip(((p - s) * v).sum(1) / (v * v).sum(1), 0, 1); w = p - (s + v * t[:, None]); i = np.argmin((w * w).sum(1)); n = np.array([-v[i, 1], v[i, 0]]) / np.linalg.norm(v[i]); d.append(w[i] @ n)
    return np.array(d)
def axe(v): return np.array([12.9 + v[1], 32.9 + v[2], -196.0]), np.array([12.2 + v[1] + v[3], 31.4 + v[2] + v[4], -240.0])
def res(v, w=1):
    A, B = axe(v); return np.r_[dist(AV, proj("fhahf651", rot(FA, A, B, -v[0]))), dist(BAS, proj("fhahf651", rot(FB, A, B, -v[0]))), v[1] / .15, v[2] / .15, v[3] / .15, v[4] / .15]
r = least_squares(res, [104, 0, 0, 0, 0], x_scale=[1, .3, .3, .3, .3]); print("phi %.1f  decalages x %.2f y %.2f  pente x %.2f y %.2f" % tuple(r.x)); print("residus px", np.round(r.fun[:-4], 1))
for d in (-3, 0, 3):
    ybas = lambda a, d=d: np.interp(a, [-240, -196], [-17.6 + d, -16.7 + d]); FB = np.array([S.flanc(float(ybas(a)), a, 1, 0) for a in a2]); q = least_squares(res, [104, 0, 0, 0, 0], x_scale=[1, .3, .3, .3, .3]); print("bas a %+d po : phi %.1f " % (d, q.x[0]), np.round(q.x[1:], 2), "cout %.0f" % q.cost, np.round(q.fun[:-4], 1))
ybas = lambda a: np.interp(a, [-240, -196], [-17.6, -16.7]); FB = np.array([S.flanc(float(ybas(a)), a, 1, 0) for a in a2]); A, B = axe(r.x)
calque("fhahf651", [(rot(FA, A, B, -r.x[0]), "#ff0000"), (rot(FB, A, B, -r.x[0]), "#ff0000"), (np.array([A, B]), "#ff00ff")], (2040, 640, 580, 640), "vues/cab3.jpg", taille=1700, gamma=1.2, ep=2)
