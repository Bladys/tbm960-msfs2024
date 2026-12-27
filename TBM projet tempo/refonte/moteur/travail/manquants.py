# -*- coding: utf-8 -*-
"""Triangles fabriques par les sources et absents du fichier affiche par le jeu (niveau 0) ; puis combien de pixels ils occuperaient, portes ouvertes."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle, time
from scipy.spatial import cKDTree
G = pickle.load(open(TR + "sources.pkl", "rb"))
def nuage(tri, pas, graine=0):
    e = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2; n = np.maximum(1, np.ceil(e / pas ** 2)).astype(int); k = np.repeat(np.arange(len(tri)), n); r = np.random.default_rng(graine).random((len(k), 2)); s = np.sqrt(r[:, 0]); w = np.c_[1 - s, s * (1 - r[:, 1]), s * r[:, 1]]; return np.einsum("pk,pkc->pc", w, tri[k]), k, e
S = charge(["MOTEUR", "CAPOT"], {}); S = [s for s in S if not s["noeud"].startswith("MOTEUR_PUITS")]
tri = np.concatenate([s["V"] for s in S]) / IN; N = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-20
P, k, _ = nuage(tri, .14); t = cKDTree(P); print("jeu :", len(tri), "triangles,", len(P), "points", flush=True); M = {}; O = {}
for n, g in G.items():
    q = g["tri"]; m = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-20; X, kk, e = nuage(q, .3, 1); d, i = t.query(X, 12, distance_upper_bound=.35, workers=2); ok = np.isfinite(d); j = np.where(ok, i, 0); c = k[j]; pl = np.abs(np.einsum("pjc,pjc->pj", X[:, None] - tri[c][:, :, 0], N[c])); s = np.einsum("pjc,pc->pj", N[c], m[kk]); bon = (ok & (pl < .02) & (np.abs(s) > .93)); la = bon.any(1); env = (bon & (s < 0)).any(1) & ~(bon & (s > 0)).any(1)
    f = np.bincount(kk, la, len(q)) / np.maximum(np.bincount(kk, minlength=len(q)), 1); M[n] = f < .34; O[n] = np.bincount(kk, env, len(q)) > 0; print("%-24s aire %7.0f in2 absente %5.1f %%  retournee %4.1f %%  ; triangles %6d absents %6d" % (n, e.sum(), 100 * e[M[n]].sum() / e.sum(), 100 * e[O[n] & ~M[n]].sum() / e.sum(), len(q), M[n].sum()), flush=True)
pickle.dump(dict(absent=M, inverse=O), open(TR + "absents.pkl", "wb"))
