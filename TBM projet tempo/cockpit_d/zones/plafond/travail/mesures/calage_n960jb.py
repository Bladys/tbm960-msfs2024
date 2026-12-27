# -*- coding: utf-8 -*-
"""Second avis : N960JB a 124 s (place pilote, regard en haut a droite). Camera calee sur le panneau superieur seul."""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
from calage_plafond import tole
pts = {(67.7, 51.1): (188, 118), (53.1, 51.1): (237, 135), (18.5, 32.6): (322, 213), (-13.7, 32.6): (398, 234), (-129.1, 34.8): (598, 273), (-144.7, 34.9): (620, 277), (80.8, 59.4): (160, 82), (80.8, 0): (122, 246), (-53.0, 59.4): (478, 200), (-53.0, 0): (466, 312)}
C3 = np.array([tole(*k) for k in pts]); C2 = np.array(list(pts.values()), float)
def cam(v): return Ro.from_rotvec(v[1:4]) * Ro.from_matrix(np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1.]]))
def proj(v, X):
    Y = cam(v).apply(X - v[4:7]); return np.stack([575.5 + v[0] * Y[:, 0] / Y[:, 2], 323.5 + v[0] * Y[:, 1] / Y[:, 2]], 1)
def res(v, f0, wf): return np.r_[(proj(v, C3) - C2).ravel(), (v[0] - f0) / wf]
for f0, wf in ((900, 1e6), (800, 5), (900, 5), (1000, 5), (1200, 5)):
    best = None
    for y0 in (22, 25, 28):
        for x0 in (6, 11):
            r = least_squares(res, [f0, .6, .4, .2, x0, y0, -140, ][:7], x_scale=[100, .1, .1, .1, 3, 3, 3], args=(f0, wf), loss="soft_l1", max_nfev=400)
            if best is None or r.cost < best.cost: best = r
    v = best.x; e = proj(v, C3) - C2; print("f0", f0, "f %.0f" % v[0], "cam", v[4:7].round(1), "rms %.2f" % np.sqrt((e ** 2).mean()))
    for n, q in {"oxygene": (556, 72), "ox bas": (548, 112), "ox haut": (575, 10), "aerateur": (828, 62), "aer g": (748, 58), "aer d": (910, 60), "aer bas": (815, 128)}.items():
        d = cam(v).inv().apply([(q[0] - 575.5) / v[0], (q[1] - 323.5) / v[0], 1]); print("   %-9s" % n, [tuple(np.round((v[4:7] + d * (y - v[5]) / d[1])[[0, 2]], 2)) for y in (31.8, 32.3)])
