# -*- coding: utf-8 -*-
"""Distance de quelques bouts de durite a la peau du capot (module CAPOT) et au fuselage : la durite touche-t-elle la paroi ?"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import scene
from scipy.spatial import cKDTree
S = ensemble(0, 0, ("CAPOT", "FUSELAGE", "MOTEUR")); K = {}
for s in S: K.setdefault(s["noeud"], []).append(s["V"])
K = {n: np.concatenate(v) / IN for n, v in K.items()}
def nuage(t, pas=.12):
    a, b, c = t[:, 0], t[:, 1], t[:, 2]; ar = .5 * np.linalg.norm(np.cross(b - a, c - a), axis=1); n = np.maximum(1, np.minimum(np.ceil(ar / pas ** 2).astype(int), 400)); k = np.repeat(np.arange(len(t)), n); r = np.random.default_rng(0); u, v = r.random(len(k)), r.random(len(k)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; return a[k] + u[:, None] * (b - a)[k] + v[:, None] * (c - a)[k]
for nom, q in (("n161 grosse durite, bride avant", (16.82, -13.0, 27.2)), ("n162 bague avant", (16.55, -7.80, 37.1)), ("n162 bout arriere", (16.2, -4.95, 55.0)), ("n162 port libre du caisson", (18.25, -4.45, 55.5)), ("n160 bout avant", None)):
    if q is None: continue
    q = np.array([q[0], q[1], -3.85 - q[2]]); L = []
    for n, t in K.items():
        c = t.mean(1); d = np.linalg.norm(c - q, axis=1); m = d < 14
        if m.any():
            P = nuage(t[m]); i = np.linalg.norm(P - q, axis=1).argmin(); L.append((float(np.linalg.norm(P[i] - q)), n, tuple(np.round([P[i][0], P[i][1], -3.85 - P[i][2]], 2))))
    print(nom, [(round(a, 2), b, tuple(float(z) for z in c)) for a, b, c in sorted(L)[:5]])
