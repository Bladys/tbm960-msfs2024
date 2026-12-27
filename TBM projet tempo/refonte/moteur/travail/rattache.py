# -*- coding: utf-8 -*-
"""Chaque triangle du jeu (MOTEUR, niveau 0) est rattache a la piece source dont il vient, et au tube s'il y en a un."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
from scipy.spatial import cKDTree
from bouts_outils import nuage
G = pickle.load(open(TR + "sources.pkl", "rb")); NOM = list(G); q = [G[n]["tri"] for n in NOM]; tri = np.concatenate(q); pc = np.concatenate([np.full(len(a), i) for i, a in enumerate(q)]); tid = np.concatenate([G[n]["tid"] for n in NOM]); fin = np.array(sum([list(G[n]["fin"]) for n in NOM], []), object)
N = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-20; X, k = nuage(tri, .12); T_ = cKDTree(X); print(len(X), "points", flush=True)
S = charge(["MOTEUR"], {}); R = {}
for s in S:
    V_ = s["V"] / IN; n = np.cross(V_[:, 1] - V_[:, 0], V_[:, 2] - V_[:, 0]); a = np.linalg.norm(n, axis=1); n /= a[:, None] + 1e-20; w = np.array([[.34, .33, .33], [.6, .2, .2], [.2, .6, .2], [.2, .2, .6]]); P = np.einsum("jk,pkc->pjc", w, V_); m = np.full(len(V_), 9.); best = np.full(len(V_), -1)
    for j in range(4):
        d, i = T_.query(P[:, j], 16, distance_upper_bound=.5, workers=2); ok = np.isfinite(d); c = k[np.where(ok, i, 0)]; pl = np.abs(np.einsum("pjc,pjc->pj", P[:, j][:, None] - tri[c][:, :, 0], N[c])); al = np.abs(np.einsum("pjc,pc->pj", N[c], n)); co = np.where(ok, pl * 12 + (1 - al) * 1.5 + d * .35, 99.); b = co.argmin(1); v = co[np.arange(len(co)), b]; g = v < m; m[g] = v[g]; best[g] = c[np.arange(len(co)), b][g]
    best[m > .45] = -1; R.setdefault(s["noeud"], []).append(dict(mat=s["mat"], src=best, aire=a / 2, pc=np.where(best >= 0, pc[best], -1), tid=np.where(best >= 0, tid[best], -1))); print("%-26s %6d triangles, sans origine %5d (%.0f %% de l'aire)" % (s["noeud"], len(V_), (best < 0).sum(), 100 * a[best < 0].sum() / a.sum()), flush=True)
pickle.dump(dict(nom=NOM, r=R), open(TR + "rattache.pkl", "wb"))
