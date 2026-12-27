# -*- coding: utf-8 -*-
"""Panneau superieur : bords haut et bas triangules D x F, surface bombee, puis place de chaque commande lue dans D"""
from plans import *
from levre import epi
from scipy.optimize import least_squares
f = lambda c, L: [lu(c, u, v)[1] for u, v in L]
DH = f("n1", [(105, 62), (300, 53), (700, 50), (1100, 53), (1500, 55)]) + f("n2", [(600, 58), (1100, 62), (1450, 66)]) + f("n3", [(600, 62), (1000, 68), (1300, 72), (1440, 76)])
DB = f("n1", [(240, 533), (600, 526), (1000, 520), (1500, 515)]) + f("n2", [(600, 587), (1100, 590), (1500, 592)]) + f("n3", [(600, 510), (1000, 512), (1330, 516)])
FH = f("n4", [(135, 221), (390, 180), (570, 158), (850, 150), (1140, 163), (1335, 188)]); FB = f("n4", [(138, 299), (390, 273), (565, 265), (850, 260), (1140, 265), (1350, 284)])
def bords(D, F):
    o = []
    for q in D:
        for P, s in epi(CAMS["D"], q, CAMS["F"], F, 12, 40, 80): o.append(np.r_[H(P)[0], s])
    return np.array(o)
BH, BB = bords(DH, FH), bords(DB, FB)
X = {k: H(v)[0] for k, v in w["pts"].items() if k.startswith("pl_")}
if __name__ == "__main__":
    print("bord haut\n", BH.round(2)); print("bord bas\n", BB.round(2))
# surface : y = yb - ky x^2 + s sin(p) ; a = ab - ka x^2 - s cos(p) ; s le long de la tole vers l'arriere ; plus petite courbure en s ignoree
def surf(v, x, s): return np.stack([x, v[0] - v[2] * x * x + s * np.sin(v[4]), v[1] - v[3] * x * x - s * np.cos(v[4])], -1)
lib = [k for k in X if k[-1] not in "bh" or k in ("pl_stby",)]; lib = [k for k in X if not k.startswith("pl_s") or k in ("pl_shift", "pl_stby")]
sb = [k for k in X if k.startswith("pl_s") and k.endswith("b") and k not in lib]; sh = [k for k in X if k.startswith("pl_s") and k.endswith("h") and k not in lib]
def res(v):
    r = []; sL, sH, sB = v[5], v[6], v[7]
    for k in sb: r.append((surf(v, X[k][0], 0.) - X[k])[1:] / [.12, .2])
    for k in sh: r.append((surf(v, X[k][0], sL) - X[k])[1:] / [.12, .2])
    for p in BH: r.append((surf(v, p[0], sH) - p[:3])[1:] / [.12, .2])
    for p in BB: r.append((surf(v, p[0], sB) - p[:3])[1:] / [.12, .2])
    for i, k in enumerate(lib): r.append((surf(v, X[k][0], v[8 + i]) - X[k])[1:] / [.12, .2])
    return np.concatenate(r)
q = least_squares(res, np.r_[30.15, -131.0, .008, .018, np.radians(35), 2.4, 2.6, -.25, [1.4] * len(lib)]); V = q.x
def sur_surface(crop, u, v, h=0.):
    """rayon lu dans D coupe avec la surface decalee de h vers le pilote (vers le bas)"""
    im, p = lu(crop, u, v); c = CAMS[im]; o = H(c[:3])[0]; d = H(c[:3] + rayon(c, [p])[0])[0] - o
    n = np.array([-np.cos(V[4]), -np.sin(V[4])])     # normale (y,a) vers le bas et l'arriere
    def g(z): x, s, k = z; e = o + k * d; b = surf(V, x, s); return np.array([b[0] - e[0], b[1] + h * n[0] - e[1], b[2] + h * n[1] - e[2]])
    z = least_squares(g, [o[0] + 20 * d[0], 1.2, 23]).x; return z[0], z[1], surf(V, z[0], z[1])
if __name__ == "__main__":
    J = q.jac; sd = np.sqrt(np.diag(np.linalg.pinv(J.T @ J)) * max(1, 2 * q.cost / (len(q.fun) - len(V)))); print("surface : yb %.3f ab %.3f ky %.5f ka %.5f pente %.1f deg ; sep haut s %.3f, bord haut s %.3f, bord bas s %.3f ; cout %.1f / %d" % (*V[:4], np.degrees(V[4]), *V[5:8], q.cost, len(q.fun))); print("  +/-", sd[:8].round(4), "pente +/- %.1f deg" % np.degrees(sd[4]))
    n = np.array([np.cos(V[4]), np.sin(V[4])]); print("  fleche normale a x=12 : %.2f in ; rayon ~ %.1f in" % (144 * (V[2] * n[0] + V[3] * n[1]), 1 / (2 * (V[2] * n[0] + V[3] * n[1])))); print("  recul le long de la tole a x=12 : %.2f in" % (144 * (V[3] * np.cos(V[4]) - V[2] * np.sin(V[4]))))
