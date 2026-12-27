# -*- coding: utf-8 -*-
"""Place des pieces du plafond : camera calee sur le panneau superieur, les ecrans et le bandeau (image video a 1604 s), puis rayons coupes par le plafond."""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
def P(x, d): return np.array([(q[0] / d[2] + d[0], q[1] / d[2] + d[1]) for q in x])
def plein(z): return np.array([480.983 + .5 * z[:, 0], -.125 + .5 * z[:, 1]]).T   # Z_1604 -> image entiere 1146 x 644
pan = (310, 240, 3.2); bas = (310, 440, 3.6); zz = (120, 20, 2.3)
S = np.sin(np.radians(36.8)); C = np.cos(np.radians(36.8))
def tole(arc, s):   # mm
    # arc -> x (parabole double)
    k = np.hypot(.00883, .01798) * 2; xs = np.linspace(-13, 13, 5201); L = np.cumsum(np.r_[0, np.sqrt(1 + (k * .5 * (xs[1:] + xs[:-1])) ** 2) * np.diff(xs)]); L -= np.interp(0, xs, L); x = np.interp(arc / 25.4, L, xs); s = s / 25.4
    return np.array([x, 30.209 - .00883 * x * x + s * S, -130.913 - .01798 * x * x - s * C])
C3, C2 = [], []
def a(p3, q, d): C3.append(p3); C2.append(plein(P([q], d))[0])
for (arc, s), q in {(260.7, 32.6): (85, 201), (67.7, 51.1): (578, 92), (53.1, 51.1): (619, 86), (-86.8, 34.5): (1000, 88), (-129.1, 34.8): (1115, 83), (-144.7, 34.9): (1159, 81), (-204.4, 35.7): (1324, 86)}.items(): a(tole(arc, s), q, pan)
for p3, q in [((14.28, 18.80, -114.45), (150, 338)), ((13.08, 18.80, -114.45), (218, 336)), ((9.28 + 70 / 25.4, 19.37 + 30.1 / 25.4, -114.1), (290, 235)), ((9.28 - 70 / 25.4, 19.37 + 30.1 / 25.4, -114.1), (607, 226)), ((9.28 - 70 / 25.4, 19.37 - 30.1 / 25.4, -114.3), (607, 368)), ((9.28 + 70 / 25.4, 19.37 - 30.1 / 25.4, -114.3), (290, 378)),
              ((-.57 + 5.32, 19.04 + .85, -114.0), (722, 262)), ((-.57 + 5.32, 19.04 - .85, -114.1), (722, 355)), ((5.57, 20.06, -113.89), (667, 251)), ((.08, 20.36, -113.86), (1015, 220)), ((-.01, 22.66, -119.30), (978, 65)), ((2.13, 22.31, -119.29), (832, 90)), ((-2.16, 22.29, -119.34), (1121, 78)),
              ((5.13, 13.72 + 82 / 25.4, -112.8), (703, 437)), ((12.82 - 130.5 / 25.4, 13.74 + 82 / 25.4, -112.8), (563, 445)), ((6.95, 15.35, -112.97), (597, 536)), ((6.95, 13.97, -113.12), (597, 612))]: a(np.array(p3), q, bas)
C3 = np.array(C3); C2 = np.array(C2)
def proj(v, X):
    f, w, c = v[0], v[1:4], v[4:7]; Y = Ro.from_rotvec(w).apply(X - c); r2 = (Y[:, 0] ** 2 + Y[:, 1] ** 2) / Y[:, 2] ** 2; k = 1 + v[7] * r2
    return np.stack([573 + f * k * Y[:, 0] / Y[:, 2], 322 + f * k * Y[:, 1] / Y[:, 2]], 1)
# camera : x image = droite (-x H), y image = bas (-y H), z = avant (a H)
def base(v):
    R0 = np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1.]]); return Ro.from_matrix(R0)
W = np.r_[np.full(7, 1.), np.full(len(C3) - 7, 1.)]
def res(v, k1=False):
    u = v.copy(); 
    if not k1: u[7] = 0
    R = Ro.from_rotvec(v[1:4]) * base(v); u[1:4] = R.as_rotvec()
    return np.r_[((proj(u, C3) - C2) * W[:, None]).ravel(), v[7] * 5]
def cale(k1):
    best = None
    for f in (500, 700, 900, 1200):
        for z in (-190, -210, -230):
            r = least_squares(res, [f, 0, 0, 0, -3, 22, z, 0], x_scale=[100, .1, .1, .1, 5, 5, 20, .1], loss="soft_l1", args=(k1,))
            if best is None or r.cost < best.cost: best = r
    return best
def rayon(v, q):
    R = Ro.from_rotvec(v[1:4]) * base(v); d = np.array([(q[0] - 573) / v[0], (q[1] - 322) / v[0], 1.0]); return v[4:7], R.inv().apply(d)
if __name__ == "__main__":
    for k1 in (False, True):
        r = cale(k1); v = r.x; e = res(v, k1)[:-1].reshape(-1, 2); print("k1", k1, "f %.0f" % v[0], "camera", v[4:7].round(1), "k", v[7].round(3), "rms px %.2f" % np.sqrt((e ** 2).mean()), "max", np.abs(e).max().round(2))
        print(np.abs(e).max(1).round(2))
    r = cale(False); v = r.x
    pts = {"aerateur G": (596, 496), "aerateur D": (1325, 431), "aer G bord g": (505, 503), "aer G bord d": (687, 485), "aer D g": (1225, 430), "aer D d": (1426, 430), "fente 1": (803, 437), "fente 2": (838, 473), "oxygene avant": (1095, 463), "oxygene arriere": (1077, 431), "molette": (871, 352), "HP centre": (822, 286), "HP g": (612, 302), "HP d": (1028, 266), "HP avant": (735, 326), "HP arr": (905, 246),
           "projecteur G": (333, 358), "proj G g": (230, 357), "proj G d": (432, 355), "projecteur D": (1343, 257), "proj D g": (1238, 233), "proj D d": (1442, 243), "plafonnier G": (162, 181), "plaf G g": (30, 192), "plaf G d": (293, 170), "plafonnier D": (1205, 53), "plaf D g": (1055, 50), "plaf D d": (1355, 55)}
    for n, q in pts.items():
        o, d = rayon(v, plein(P([q], zz))[0])
        L = []
        for y in (31.8, 32.3, 32.8):
            t = (y - o[1]) / d[1]; p = o + d * t; L.append((round(p[0], 2), round(p[2], 1)))
        print("%-16s" % n, L)
