# -*- coding: utf-8 -*-
import pickle, numpy as np, sys
TR = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"
G = pickle.load(open(TR + "sources.pkl", "rb")); f = lambda p: "(%6.2f,%6.2f, s%6.2f)" % (p[0], p[1], -3.85 - p[2]); k = 0
for n, g in G.items():
    for t in g["tubes"]:
        k += 1; P = t["P"]; L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); q = t["qui"]; w = " < ".join("%s:%d" % (a, b) for a, b, c in q[:2]); print("%3d %-20s %-34s %s -> %s L %5.1f r %.3f..%.3f cotes %2d pts %3d %-15s %s" % (k, n, w, f(P[0]), f(P[-1]), L, t["r"].min(), t["r"].max(), t["n"], len(P), t["fin"], "" if t["bouts"] else "sans bouchons"))
