# -*- coding: utf-8 -*-
"""Bouts qui ne touchent que d'autres tubes finissant au meme endroit : ils ont l'air tenus mais pendent ensemble dans le vide."""
import pickle, numpy as np
from scipy.spatial import cKDTree
TR = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"
G = pickle.load(open(TR + "sources.pkl", "rb")); N = {t["no"]: (n, t) for n in G for t in G[n]["tubes"]}
exec(open(TR + "tresses_depart.py", encoding="utf-8").read().split("def pts")[1].join(["def pts", ""]).split("for no in")[0])
X, ID, PC = [], [], []; NOM = list(G)
for i, n in enumerate(NOM):
    if n.startswith(("TIGE", "TIRANT")): continue
    x, w = pts(G[n]["tri"], .10); X.append(x); ID.append(np.asarray(G[n]["tid"])[w]); PC.append(np.full(len(x), i))
X, ID, PC = np.concatenate(X), np.concatenate(ID), np.concatenate(PC); A = cKDTree(X); print(len(X), "points")
B = {n: (t["P"][0], t["P"][-1]) for n, (_, t) in N.items()}
for n, (p, t) in sorted(N.items()):
    if n > 225: continue
    for i in (0, 1):
        q = B[n][i]; r = float(t["r"][0 if i == 0 else -1]); j = np.array(A.query_ball_point(q, r + .12)); j = j[ID[j] != n] if len(j) else j
        if not len(j): continue
        solides = {NOM[k] for k in np.unique(PC[j][ID[j] < 0])}; tubes = [int(k) for k in np.unique(ID[j]) if k >= 0]; bons = [k for k in tubes if min(np.linalg.norm(B[k][0] - q), np.linalg.norm(B[k][1] - q)) > 1.0]
        if not solides and not bons: print("n%d %s %s (%.2f ; %.2f ; s %.2f) ne touche que des bouts : %s" % (n, p, "debut" if i == 0 else "fin", q[0], q[1], -3.85 - q[2], tubes))
