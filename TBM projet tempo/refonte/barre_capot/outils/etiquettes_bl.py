# -*- coding: utf-8 -*-
"""bl etiquettes_bl.py : place des deux etiquettes du dedans de la porte gauche, lue sur 877 et 854 (porte ouverte, camera calee) : chaque coin est cherche sur la face interieure, en (station, x porte fermee)."""
import sys, os
R_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(R_, "barre_capot", "outils"), os.path.join(R_, "avion", "src")]
import numpy as np
exec(open(os.path.join(R_, "barre_capot", "outils", "projette.py"), encoding="utf-8").read().split('if __name__')[0].replace("from PIL import Image, ImageDraw", ""))
import pieces_capot as P
def ouvre(X, a=86.0): X = np.atleast_2d(X); return np.atleast_2d(P.tourne_porte(X, 1, a))
def vers_s(X): return np.c_[X[:, 0], X[:, 1], P.A_S - X[:, 2]]
def lieu(s, x): return P.pt(s, P.abscisse(s, x=x), 1, P.EP)
def res(v, n, uv): return projette(n, vers_s(ouvre(lieu(*v))))[0][0] - np.array(uv)
def gauss(f, v):
    v = np.array(v, float)
    for _ in range(40):
        r = f(v); J = np.stack([(f(v + d) - r) / 1e-3 for d in np.eye(len(v)) * 1e-3], 1); v = v - np.linalg.lstsq(J, r, rcond=None)[0]
    return v, f(v)
e = lambda x, y: (730 + x / 6, 120 + y / 6); g = lambda x, y: (1270 + (x - 1150) / 6.754, y / 6.75); w = lambda x, y: (1170 + x / 6.35, 400 + y / 6.353)
# repere de charniere sur chaque image : les noeuds (fentes claires) doivent tomber sur NOEUDS_FIXES
for n, F in (("877", [(948 + 1300 - 1300, 0)]),): pass
PTS = {"huiles, haut avant": (e(75, 355), None), "huiles, haut arriere": (e(890, 120), None), "huiles, bas arriere": (e(980, 755), w(988, 350)), "huiles, bas avant": (e(170, 965), w(240, 645)),
       "capacite, haut": (g(1580, 140), None), "capacite, bas": (g(1600, 960), None), "capacite, flanc avant": (g(1298, 440), None), "capacite, flanc arriere": (g(1790, 350), None)}
for k, (a, b) in PTS.items():
    t = [("877", a)] + ([("854", b)] if b else [])
    for n, uv in t:
        v, r = gauss(lambda v: res(v, n, uv), (47.0 if "huiles" in k else 58.0, 5.9)); q = lieu(*v); print("%-26s %s : s %.2f  x %.2f  y %.2f   abscisse %.2f   reste %s" % (k, n, v[0], v[1], q[1], P.abscisse(v[0], x=v[1]), r.round(2)))
for n in ("877", "854"):
    A = [vers_s(ouvre(P.sur_axe(s, 1)[None]))[0] for s in P.NOEUDS_FIXES]; print(n, "axe aux noeuds", [tuple(int(t) for t in projette(n, a)[0][0]) for a in A][8:28])
