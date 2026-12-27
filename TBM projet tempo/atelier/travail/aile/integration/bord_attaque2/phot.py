# -*- coding: utf-8 -*-
"""phot.py : cameras calees (critique + premiere passe) ; projection d'un point H, et point de la photo -> peau (dessus 'h', dessous 'b')"""
import sys, json, os; sys.dont_write_bytecode = True
B = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"
sys.path[:0] = [B + "/aile", B + "/commun"]
import numpy as np, cotes_aile as G
from scipy.optimize import least_squares
C = json.load(open(B + "/travail/aile/integration/bord_attaque/cams.json")); C.update(json.load(open(B + "/travail/aile/integration/critique/cams_crit.json")))
_y = lambda f, x, a: float(np.ravel((G.y_haut if f == "h" else G.y_bas)(np.array([float(x)]), np.array([float(a)])))[0])
P3 = lambda x, a, f="b", d=0.: np.array([x, _y(f, x, a) + d, a], float)
def proj(n, P):
    c = C[n]; q = (np.atleast_2d(np.asarray(P, float)) - np.array(c["pos"])) @ np.array(c["R"]).T; u, v = q[:, 0] / q[:, 2], q[:, 1] / q[:, 2]; k = 1 + c.get("k1", 0) * (u * u + v * v); return np.stack([c["cx"] + c["f"] * u * k, c["cy"] + c["f"] * v * k], 1)
def inv(n, p, f="h", x0=180., a0=-160., d=0., miroir=False):
    s = -1 if miroir else 1; g = lambda q: (proj(n, P3(q[0], q[1], f, d) * np.array([s, 1, 1]))[0] - np.asarray(p, float)); r = least_squares(g, [x0, a0], x_scale=[1, 1]); return r.x, float(np.abs(r.fun).max())
def ech(n, x, a, f="h"): p = P3(x, a, f); q = proj(n, [p, p + [1, 0, 0], p + [0, 0, 1]]); return np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[0])
