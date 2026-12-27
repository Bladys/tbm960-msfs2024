# -*- coding: utf-8 -*-
"""Triangles de la barre mobile effaces a l'export, tube par tube et finition par finition : source (porte ouverte) contre jeu (porte ouverte)."""
import sys, pickle, json, struct, numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
g = pickle.load(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/sources.pkl", "rb"))
from scene import charge
for c in "GD":
    W = np.concatenate([s["V"] for s in charge(["CAPOT"], dict(CAPOT={"CAPOT_PORTE_G": 0.0, "CAPOT_PORTE_D": 0.0})) if s["noeud"] == "TIGE_%s_MESH" % c]) / .0254; s = g["TIGE_" + c]; T = np.asarray(s["tri"], float)
    K = cKDTree(W.mean(1)); d, _ = K.query(T.mean(1)); ok = d < .02; t = np.asarray(s["tid"]); fin = np.array(s["fin"]); print("TIGE_" + c, "source", len(T), "retrouves", int(ok.sum()), "jeu", len(W))
    a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2
    for k in np.unique(t):
        for f in np.unique(fin[t == k]): m = (t == k) & (fin == f); print("  tube %4d %-16s source %4d, dans le jeu %4d ; surface gardee %3.0f %%" % (k, f, m.sum(), (m & ok).sum(), 100 * a[m & ok].sum() / a[m].sum()))
    m = (t == (226 if c == "G" else 230)); y = T[m].mean(1); print("  crochet, troncons :", [(round(float(q0), 1), round(float(q1), 1), "%d/%d" % ((ok[m] & (y[:, 1] >= q0) & (y[:, 1] < q1)).sum(), ((y[:, 1] >= q0) & (y[:, 1] < q1)).sum())) for q0, q1 in zip(np.arange(-4.6, -1.8, .3), np.arange(-4.3, -1.5, .3))])
