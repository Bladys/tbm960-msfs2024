# -*- coding: utf-8 -*-
"""profil de la face avant des limons : polyligne (u, v) commune aux deux limons, largeurs par moitie, ajustee sur les bords releves sur N2PD"""
import numpy as np, calage as C
from scipy.optimize import least_squares
q = np.load("calage.npy"); G, w, c, ph, pd = C.decode(q); R = C.rx("z", c[5]) @ C.rx("x", c[4]) @ C.rx("y", c[3])
def px(P): X = (np.asarray(P, float) - c[:3]) @ R.T; return np.stack([1920 + c[6] * X[..., 0] / X[..., 2], 2880 + c[6] * X[..., 1] / X[..., 2]], -1)
AVE = [(1190.7, 3969), (1157.6, 4080.5), (1148.9, 4115.4), (1096.6, 4233.9), (1060, 4315.8), (983.7, 4491.7), (926.2, 4627.6), (873.9, 4760)]
AVI = [(1244.7, 3915), (1227.3, 3993.4), (1201.2, 4080.5), (1185.5, 4118.8), (1134.9, 4233.9), (1082.7, 4360.4), (1065.7, 4395.9)]
ARE = [(1888.4, 4012), (1865.6, 4138.7), (1833, 4276.3), (1798.6, 4420), (1787.8, 4472.2), (1748.3, 4598.4), (1712.5, 4681.2), (1673, 4801.7), (1637.2, 4941)]
ARI = [(1843.8, 4003), (1833, 4077.2), (1818.5, 4146), (1787.7, 4283.5), (1753.3, 4420), (1744.5, 4461), (1722.7, 4545.7), (1686.1, 4636), (1663.5, 4700), (1620.2, 4824.3), (1590.1, 4925.9)]
VV = np.array([-.1, -1.0, -2.0, -3.2, -5., -7., -8.8, -11., -13., -15.5])     # hauteurs des sommets ; u libres
def dist(pt, L):
    A, B = L[:-1], L[1:]; d = B - A; t = np.clip(((pt - A) * d).sum(1) / (d * d).sum(1), 0, 1); e = pt - A - t[:, None] * d; i = np.argmin(np.hypot(*e.T)); s = d[i] / np.hypot(*d[i]); return e[i][0] * s[1] - e[i][1] * s[0]
def courbe(u, W_): return px(np.stack([u, VV, np.full(len(VV), -W_)] if np.isscalar(W_) else [u, VV, -W_], 1))
n = len(VV)
def larg(a, b): return np.where(VV > -8., a, b)
def res(p, plein=False):
    u = p[:n]; wo1, wo2, wi1, wi2 = p[n:n + 4]; e = []
    for O, W_ in ((AVE, -larg(wo1, wo2)), (AVI, -larg(wi1, wi2)), (ARE, larg(wo1, wo2)), (ARI, larg(wi1, wi2))): L = courbe(u, W_); e.append([dist(np.array(o), L) for o in O])
    if plein: return e
    d2 = np.diff(np.diff(u) / np.diff(VV)); return np.concatenate([np.concatenate(e) / 1.5, d2 / .25, [(wo1 - 8.0) / .3, (wo2 - 8.0) / .3, (wi1 - 6.8) / .3, (wi2 - 6.8) / .3]])
u0 = np.interp(-VV, [0, 3, 15.5], [4, 5.6, 16]); r = least_squares(res, np.concatenate([u0, [8, 8, 6.8, 6.8]]), loss="soft_l1"); p = r.x
print("cout", r.cost); print("sommets", [(round(float(a), 2), round(float(b), 2)) for a, b in zip(p[:n], VV)]); print("largeurs ext haut %.2f bas %.2f ; int haut %.2f bas %.2f" % tuple(p[n:n + 4]))
s = np.degrees(np.arctan2(-np.diff(VV), np.diff(p[:n]))); print("pentes", np.round(s, 1))
for nm, e in zip("AVE AVI ARE ARI".split(), res(p, True)): print(nm, np.round(e, 1))
