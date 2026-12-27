import sys, os, itertools
sys.argv = [sys.argv[0], sys.argv[1], "x", "02"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from superpose import *
def rayon(c, uv):
    c = np.asarray(c, float); uv = np.atleast_2d(np.asarray(uv, float)); X = (uv[:, 0] - c[7]) / c[6]; Y = (uv[:, 1] - c[8]) / c[6]; x, y = X.copy(), Y.copy()
    for _ in range(30): r2 = x * x + y * y; g = 1 + c[9] * r2 + c[10] * r2 * r2; x, y = X / g, Y / g
    d = np.stack([x, y, np.ones(len(x))], 1) @ (Rot.from_rotvec(c[3:6]).as_matrix() @ S0); return c[:3], (d / np.linalg.norm(d, axis=1)[:, None])[0]
O = {"R2": {"02": ((970.6, 715.2), (1005.8, 715.2)), "07": ((245.8, 249.4), (285.9, 249.2)), "06": ((382.5, 184.3), (401.7, 188.9))},
     "R3": {"02": ((1241, 711), (1289.6, 711)), "07": ((500.7, 248.9), (541.0, 248.9)), "06": ((526.7, 219.6), (554.9, 226.5)), "04": ((783.8, 314.6), (811.6, 330.4))},
     "R4": {"02": ((1640, 705), (1716, 703.7)), "07": ((766.8, 250), (810.6, 249.7)), "06": ((751.9, 276.8), (800, 288.5))}}
ech = {"02": 2.8, "07": 1., "06": 1., "04": 1.}
def inter(L):
    A, b = np.zeros((3, 3)), np.zeros(3)
    for o, d in L: M = np.eye(3) - np.outer(d, d); A += M; b += M @ o
    p = np.linalg.solve(A, b); return p, [float(np.linalg.norm((np.eye(3) - np.outer(d, d)) @ (p - o))) for o, d in L]
def prof(p, nom):
    """profondeur sous la peau (d < 0 vers la cabine) du point p : cherche d tel que S.flanc(y, a, c, d) donne |x|"""
    c = F.cote(nom); D = np.linspace(-6, 1, 57); q = np.asarray(S.flanc(np.full(57, p[1]), np.full(57, p[2]), c, D)); return float(np.interp(abs(p[0]), np.abs(q[:, 0]), D))
for w, ob in O.items():
    for e, lib in ((0, "avant"), (1, "arriere")):
        for noms in [tuple(ob)] + [q for q in itertools.combinations([n for n in ob if n != "02"], 2)]:
            p, r = inter([rayon(PHO[n][1], np.array(ob[n][e]) * ech[n]) for n in noms]); print(w, lib, noms, p.round(2), "ecarts", np.round(r, 2), "d %.2f" % prof(p, w))
    k, C = bord(w); P = k.point(C, -2.2); print("   modele : bas de la vitre teintee a d -2.2 :", P[P[:, 1].argmin()].round(2), " d -1.1 :", (lambda q: q[q[:, 1].argmin()].round(2))(k.point(C, -1.1)))
