# -*- coding: utf-8 -*-
"""Second controle des bouts libres : distance du bord de chaque bout au capot, au fuselage et au train (portes fermees), que le premier calcul ne voyait pas."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
from scipy.spatial import cKDTree
G = pickle.load(open(TR + "sources.pkl", "rb")); S = ensemble(0, 0, ("CAPOT", "FUSELAGE", "TRAIN")); T_ = np.concatenate([s["V"] for s in S]) / IN; q = np.concatenate([[s["module"] + "/" + s["noeud"]] * len(s["V"]) for s in S]); c = T_.mean(1); s_ = -3.85 - c[:, 2]; m = (s_ > 0) & (s_ < 80) & (np.abs(c[:, 0]) < 30); T_, q = T_[m], q[m]
a, b, d = T_[:, 0], T_[:, 1], T_[:, 2]; ar = .5 * np.linalg.norm(np.cross(b - a, d - a), axis=1); n = np.clip(np.ceil(ar / .15 ** 2), 1, 3000).astype(int); k = np.repeat(np.arange(len(T_)), n); r = np.random.default_rng(0); u, v = r.random(len(k)), r.random(len(k)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; P = a[k] + u[:, None] * (b - a)[k] + v[:, None] * (d - a)[k]; K = cKDTree(P); print(len(P), "points du capot, du fuselage et du train")
voulus = (162, 163, 184, 187, 190, 193, 194, 195, 196, 211, 212, 82, 94, 39, 95, 37, 210, 97, 201, 199, 200, 145, 147, 152, 138, 139, 179, 104, 105, 220, 221, 169, 161, 6)
for nom in G:
    for t in G[nom]["tubes"]:
        if t["no"] not in voulus: continue
        R = float(np.max(t["r"])) if np.ndim(t["r"]) else float(t["r"]); L = []
        for e in (0, -1):
            p = np.asarray(t["P"][e], float); h, i = K.query(p); L.append("(%.1f, %.1f, s %.1f) a %.2f in du bord de %s" % (p[0], p[1], -3.85 - p[2], max(0, h - R), q[k[i]]))
        print("n%-3d %-20s r %.2f  debut %s | fin %s" % (t["no"], nom, R, *L))
