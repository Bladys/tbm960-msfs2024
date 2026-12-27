# -*- coding: utf-8 -*-
"""Pieces dont l'image glisse apres allegement (mm sur la surface) : python qui_glisse.py <module> <niveau>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, essai_niveaux as EN
g = EN.geo(); m, q = sys.argv[1], int(sys.argv[2]); r = np.load(EN.D + "/niv_TBM960_%s_%d.npz" % (m, q)); X = r["P"][r["T"]]; a = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) / 2 * 1e4; Q = g.Q[r["source"]]; gl = r["glisse"]; L = []
for k in np.unique(Q):
    i = Q == k; o = np.argsort(gl[i]); c = np.cumsum(a[i][o]) / a[i].sum(); L.append((float(a[i][gl[i] > 5].sum()), g.pieces[k]["nom"], g.pieces[k]["atlas"], int(i.sum()), a[i].sum(), gl[i][o][np.searchsorted(c, .5)], gl[i][o][min(np.searchsorted(c, .95), len(o) - 1)], gl[i].max()))
print("cm2 qui glissent de plus de 5 mm : %.0f sur %.0f" % (sum(x[0] for x in L), a.sum()))
for x in sorted(L, reverse=True)[:int(sys.argv[3]) if len(sys.argv) > 3 else 25]: print("%7.0f cm2 %-38s %s %6d tri %8.0f cm2 ; 50%% %.2f, 95%% %.1f, maxi %.0f mm" % x)
