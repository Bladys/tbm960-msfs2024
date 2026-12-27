# -*- coding: utf-8 -*-
"""Pixels ou une piece fabriquee par la source devrait se voir mais n'existe pas dans le jeu ; et pixels de faces vues de dos. Les deux portes ouvertes."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle, scene
G = pickle.load(open(TR + "sources.pkl", "rb")); A = pickle.load(open(TR + "absents.pkl", "rb"))["absent"]
S = ensemble(3.33, 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); ns = len(S); Q0 = [n for n in G if A[n].any() and not n.startswith(("TIRANT", "TIGE", "FERRURE_TIRANT", "GRILLE"))]
for n in Q0: S.append(dict(module="ABSENT", noeud=n, mat="", V=G[n]["tri"][A[n]] * IN, UV=np.zeros((A[n].sum(), 3, 2)), im=None, fac=np.array([1, .1, .9, 1.]), dec=False, trou=False, deux=True))
tot = {}; dos = {}; surf = {}; deb = np.cumsum([0] + [len(s["V"]) for s in S]); tri = np.concatenate([s["V"] for s in S]); N = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-20; pc = np.concatenate([np.full(len(s["V"]), k) for k, s in enumerate(S)]); deux = np.array([s["deux"] for s in S]); vus = np.zeros(len(tri), np.int32); K_ = []
for c in (1, -1):
    for az in (-60, -35, -12, 12, 35, 60):
        for el, d in ((-8, 60), (12, 48), (35, 60)):
            a, e = np.radians(az), np.radians(el); s0 = 52 - 6 * np.sin(a); v = V(c * 9, 2.5, s0); o = v + np.array([c * np.cos(a) * np.cos(e), np.sin(e), np.sin(a) * np.cos(e)]) * d * IN; K_.append((c, az, el, o, v))
for i, (c, az, el, o, v) in enumerate(K_):
    X = scene.lance(tri, regarde(o, v, .52), 900, 680, "m%d" % i); t = X[..., 0].astype(int); ok = t >= 0; p = pc[t[ok]]; np.add.at(vus, t[ok], 1); g = np.bincount(p, minlength=len(S))
    for k in np.nonzero(g)[0]:
        if k >= ns: tot.setdefault(S[k]["noeud"], []).append((int(g[k]), (c, az, el)))
    u, w = X[..., 1][ok], X[..., 2][ok]; T0 = tri[t[ok]]; q = T0[:, 0] * (1 - u - w)[:, None] + T0[:, 1] * u[:, None] + T0[:, 2] * w[:, None] - o; der = ((N[t[ok]] * q).sum(1) > 0) & ~deux[p]; g = np.bincount(p[der], minlength=len(S))
    for k in np.nonzero(g)[0]: dos.setdefault((S[k]["module"], S[k]["noeud"], S[k]["mat"]), []).append((int(g[k]), (c, az, el)))
np.save(TR + "vus36.npy", vus)
print("== absent mais visible (pixels cumules sur %d vues de 612 000 pixels)" % len(K_))
for n, l in sorted(tot.items(), key=lambda e: -sum(x[0] for x in e[1])): print("%-24s %7d pixels ; pire vue %s" % (n, sum(x[0] for x in l), max(l)))
print("== faces vues de dos (trou dans le jeu)")
for n, l in sorted(dos.items(), key=lambda e: -sum(x[0] for x in e[1]))[:25]: print("%-60s %7d pixels ; pire vue %s" % (n, sum(x[0] for x in l), max(l)))
