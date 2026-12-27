# -*- coding: utf-8 -*-
"""bl crochet_central_bl.py : triangulation du crochet central de la porte gauche ouverte (images 934 et 846), lue dans le repere de la porte fermee : (vers l'arriere, vers la charniere, vers l'interieur) depuis le point s 50,3 du bord libre."""
import sys, os
R_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(R_, "barre_capot", "outils"), os.path.join(R_, "avion", "src")]
import numpy as np
exec(open(os.path.join(R_, "barre_capot", "outils", "projette.py"), encoding="utf-8").read().split('if __name__')[0].replace("from PIL import Image, ImageDraw", ""))
import pieces_capot as P
A_S = -3.85
def ouvre(X, a=86.0): X = np.atleast_2d(X); return np.atleast_2d(P.tourne_porte(X, 1, a))
def vers_s(X): return np.c_[X[:, 0], X[:, 1], A_S - X[:, 2]]
# le coin avant du bas et le bord libre, porte ouverte : ou tombent-ils ?
for a in (84, 86, 88):
    X = [P.ny(s, P.yd(s), 1, 0) for s in (33.2, 40, 45, 50.3)]
    for n in ("934", "846"): print("ouverture", a, n, np.round(projette(n, vers_s(ouvre(np.array(X), a)))[0], 0).tolist())
M = P._ici(50.3, P.yd(50.3), 1, P.EP); q = {"tete A": ((663, 132.4), (329.2, 202)), "tete B": ((682.6, 127), (359.2, 188.3)), "coude": ((688, 160), (373.3, 223.3)), "bout": ((680, 184), (368.3, 256.7)), "ergot": ((670, 166), (364.2, 238.3)), "racine gauche": ((660, 141), (330, 214)), "racine droite": ((685, 134), (356, 199))}
from mathutils import Matrix
def res(v, n, uv, a):
    X = (M @ np.array([*v, 1]))[:3]; return projette(n, vers_s(ouvre(X, a)))[0][0] - np.array(uv)
def gauss(f, v):
    v = np.array(v, float)
    for _ in range(30):
        r = f(v); J = np.stack([(f(v + d) - r) / 1e-3 for d in np.eye(len(v)) * 1e-3], 1); v = v - np.linalg.lstsq(J, r, rcond=None)[0]
    return v, f(v)
# a 846 s le pilote tient encore la porte : ouverture inconnue. Les deux tetes sont posees sur la face interieure (hauteur z0) : lues sur 934, elles donnent l'ouverture a 846 s et un petit recalage local ; coude et bout sont ensuite triangules
for z0 in (0.1, .35, .6):
    T_ = {}
    for k in ("tete A", "tete B"): v, r = gauss(lambda v: res((v[0], v[1], z0), "934", q[k][0], 86.0), (0, 1)); T_[k] = np.array([v[0], v[1], z0])
    best = min(((np.abs(np.concatenate([res(T_[k], "846", q[k][1], a) - np.mean([res(T_[h], "846", q[h][1], a) for h in T_], 0) for k in T_])).max(), np.linalg.norm(np.mean([res(T_[h], "846", q[h][1], a) for h in T_], 0)), a) for a in np.arange(55, 80, .25)), key=lambda e: e[1])
    a = best[2]; d = np.mean([res(T_[h], "846", q[h][1], a) for h in T_], 0); print("tetes a %.2f in : A %s B %s | ouverture a 846 s %.1f deg, recalage %s px, reste %.1f px" % (z0, T_["tete A"].round(2), T_["tete B"].round(2), a, d.round(1), best[0]))
    for k in ("coude", "bout", "ergot", "racine gauche", "racine droite"):
        v, r = gauss(lambda v: np.r_[res(v, "934", q[k][0], 86.0), res(v, "846", q[k][1], a) - d], (.4, 2.0, 1.0)); print("    %-6s arriere %.2f  vers la charniere %.2f  interieur %.2f   reste (px) %s" % (k, *v, np.round(r, 1)))
for nom, u in {"anneau noir": (639, 220), "patin bout avant": (600, 242), "patin bout arriere": (622, 228), "gaine rose avant": (0, 0)}.items():
    if u == (0, 0): continue
    for z in (0.6, 1.25): v, r = gauss(lambda v: res((v[0], v[1], z), "934", u, 86.0), (0, 1)); print("  %-18s a %.2f in de la peau interieure : arriere %.2f (s %.2f), vers la charniere %.2f" % (nom, z, v[0], 50.3 + v[0], v[1]))
