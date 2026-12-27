# -*- coding: utf-8 -*-
"""Voit-on le jour entre les deux semelles d'une pedale ? Rayons depuis plusieurs yeux, palonnier et frein dans toutes leurs positions ; et contact entre les deux pieces. Essai a sec."""
import pickle, numpy as np, math, sys
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from cotes import *
V_ = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/"; Q = pickle.load(open(V_ + "travail/sec.pkl", "rb"))
def H(k): v, F, M = Q[k][:3]; M = np.asarray(M, float); v = np.asarray(v, float) @ M[:3, :3].T + M[:3, 3]; return v * 25.4, np.array([(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)])
rot = lambda a, d: (lambda K, t: np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K)(np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]), math.radians(d))
def touche(o, d, A, B, C):
    """distance du premier triangle touche par chaque rayon (inf sinon)"""
    e1, e2 = B - A, C - A; T = np.full(len(d), np.inf)
    for i in range(len(A)):
        p = np.cross(d, e2[i]); det = p @ e1[i]; ok = np.abs(det) > 1e-9; inv = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o - A[i]; u = (p @ s) * inv; q = np.cross(s, e1[i]); v = (d @ q) * inv; t = (e2[i] @ q) * inv; h = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0); T = np.where(h & (t < T), t, T)
    return T
va, ta = H(("BAS", "PAL_001")); vb, tb = H(("BAS", "PAL_002")); x0 = PX + PDX; p = np.array([x0, *PIVOT]) * 25.4; q = np.array([x0, PY, PA]) * 25.4; mal = 0
LX = float(sys.argv[1]) if len(sys.argv) > 1 else 46.0; yeux = dict(pilote=(11.4, 25.2, -135), haut=(11.4, 28, -132), penche=(11.4, 16, -126), copilote=(-11.4, 25.2, -135), bas=(12, 4, -130))
for pd in (-16, 0, 16):
    Z = rot(np.array([-1., 0, 0]), pd)
    for fr in (0, 5, 10, 15):
        W = rot(np.array([1., 0, 0]), fr); a = (va - p) @ Z.T + p; b = ((vb - q) @ W.T + q - p) @ Z.T + p; g = np.stack(np.meshgrid(np.linspace(-LX, LX, 13), np.linspace(8, 40, 65)), -1).reshape(-1, 2); X = np.c_[x0 * 25.4 + g[:, 0], np.zeros(len(g)), np.zeros(len(g))]; c = np.c_[np.zeros(len(g)), g[:, 1], np.full(len(g), 3.0)]; X[:, 1:] = ((c + q - p) @ Z.T + p)[:, 1:]; L = []
        for n, y in yeux.items(): o = np.array(y) * 25.4; d = X - o; d /= np.linalg.norm(d, axis=1)[:, None]; V, T = np.vstack([a, b]), np.vstack([ta, tb + len(a)]); t = touche(o, d, V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]); L.append("%s %d" % (n, np.isinf(t).sum())); mal += np.isinf(t).sum()
        print("palonnier %+d frein %2d : rayons qui passent au travers :" % (pd, fr), " ; ".join(L))
print("total", mal)
