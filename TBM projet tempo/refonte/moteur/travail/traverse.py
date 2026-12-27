# -*- coding: utf-8 -*-
"""Tuyaux qui traversent une autre piece : surface etrangere a moins de 0,6 rayon de l'axe, loin des bouts."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
from scipy.spatial import cKDTree
from bouts_outils import nuage
G = pickle.load(open(TR + "sources.pkl", "rb")); NOM = [n for n in G if not n.startswith(("TIGE", "TIRANT", "FERRURE_TIRANT", "CROCHET"))]; q = [G[n]["tri"] for n in NOM]; tri = np.concatenate(q); pc = np.concatenate([np.full(len(a), i) for i, a in enumerate(q)]); tid = np.concatenate([G[n]["tid"] for n in NOM]); fin = np.array(sum([list(G[n]["fin"]) for n in NOM], []), object)
X, k = nuage(tri, .06); T_ = cKDTree(X); R = {}
qui = {t["no"]: "%s:%d" % tuple(t["qui"][0][:2]) for n in NOM for t in G[n]["tubes"]}
for a, n in enumerate(NOM):
    for t in G[n]["tubes"]:
        P = t["P"]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = l[-1]; m = max(1.2 * t["r"].max() + .35, .5)
        if L < 2 * m + .4: continue
        d = np.arange(m, L - m, .08); A = np.stack([np.interp(d, l, P[:, i]) for i in range(3)], 1); r = np.interp(d, l, t["r"])
        for p_, r_, d_ in zip(A, r, d):
            j = np.array(T_.query_ball_point(p_, .6 * r_), int)
            if not len(j): continue
            j = j[tid[k[j]] != t["no"]]
            for c in np.unique(np.c_[pc[k[j]], tid[k[j]]], axis=0) if len(j) else []:
                e = np.linalg.norm(X[j][(pc[k[j]] == c[0]) & (tid[k[j]] == c[1])] - p_, axis=1).min(); w = R.setdefault((n, t["no"], NOM[c[0]], int(c[1])), [9, None, 0, r_]); w[2] += .08
                if e < w[0]: w[0], w[1] = e, p_
L = sorted(R.items(), key=lambda e: (e[0][0], e[0][1]))
print(len(L), "traversees")
for (n, no, m, tn), w in L: print("%-20s n%3d %-26s r %.2f | dans %-20s %-28s passe a %.2f de l'axe sur %.1f in  en (%.2f, %.2f, s %.2f)" % (n, no, qui[no], w[3], m, "n%d %s" % (tn, qui.get(tn, "")) if tn >= 0 else "", w[0], w[2], w[1][0], w[1][1], -3.85 - w[1][2]))
