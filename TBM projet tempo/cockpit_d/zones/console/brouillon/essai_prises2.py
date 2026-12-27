import sys, time, io, contextlib; sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/brouillon", "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils"]
import numpy as np, prises as Q
with contextlib.redirect_stdout(io.StringIO()): import regle_prises as E
from heurts import *
O = Q.ORI; o1 = O["CON_001"]; P = Q.P
LEV = [((-50, 142, -49), (27, 188, -25)), ((-20, 138, -71), (27, 181, -36))]; AD = ((-27, 181, -25), (-4, 189, -10)); TG = ((26, 154, -37), (35.5, 172, -18))
print("arrondi au demi-millimetre"); E.resume(E.eval_(LEV, TG, AD))
# volant de profondeur : partie visible
v, t, _ = P["CON_006"]; T = np.concatenate([w[q] for w, q, _ in P.values()]); al = np.random.default_rng(2); tc = v[t]; ar = np.linalg.norm(np.cross(tc[:, 1] - tc[:, 0], tc[:, 2] - tc[:, 0]), axis=1); j = al.choice(len(tc), 3000, p=ar / ar.sum()); r = al.random((3000, 2)); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r); X = tc[j, 0] + r[:, :1] * (tc[j, 1] - tc[j, 0]) + r[:, 1:] * (tc[j, 2] - tc[j, 0]); vu = np.zeros(3000, bool)
for on, o in Q.yeux(np.array([88.6, 80., -2990.])).items():
    d = X - o; l = np.linalg.norm(d, axis=1); d /= l[:, None]
    for s in range(0, 3000, 100): vu[s:s + 100] |= Q.perce(T, o, d[s:s + 100]).min(1) > l[s:s + 100] - .6
print("volant, partie visible (mm, H) :", X[vu].min(0).round(1).tolist(), X[vu].max(0).round(1).tolist(), int(vu.sum()), "points")
