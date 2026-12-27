# -*- coding: utf-8 -*-
"""bl loquet_bl.py : triangulation du loquet avant (porte gauche ouverte) sur 934 et 854, recalee sur le coin avant du bas de la porte ; lue dans le repere de la porte fermee : (station, hauteur au-dessus du bord libre, profondeur sous la peau interieure)."""
import sys, os
R_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(R_, "barre_capot", "outils"), os.path.join(R_, "avion", "src")]
import numpy as np
exec(open(os.path.join(R_, "barre_capot", "outils", "projette.py"), encoding="utf-8").read().split('if __name__')[0].replace("from PIL import Image, ImageDraw", ""))
import pieces_capot as P
def ouvre(X, a=86.0): X = np.atleast_2d(X); return np.atleast_2d(P.tourne_porte(X, 1, a))
def vers_s(X): return np.c_[X[:, 0], X[:, 1], P.A_S - X[:, 2]]
s0 = P.sj(P.yd(32), 1); coin = P.ny(s0, P.yd(s0), 1, 0); D = {}
for n, uv in (("934", (260, 430)), ("854", (112, 90))): D[n] = projette(n, vers_s(ouvre(coin)))[0][0] - np.array(uv); print("coin avant, modele moins photo", n, D[n].round(1))
M = P._ici(s0, P.yd(s0), 1, P.EP)
def res(v, n, uv): return projette(n, vers_s(ouvre((M @ np.array([*v, 1]))[:3])))[0][0] - D[n] - np.array(uv)
def gauss(f, v):
    v = np.array(v, float)
    for _ in range(40):
        r = f(v); J = np.stack([(f(v + d) - r) / 1e-3 for d in np.eye(len(v)) * 1e-3], 1); v = v - np.linalg.lstsq(J, r, rcond=None)[0]
    return v, f(v)
z9 = lambda x, y: (290 + x / 6, 320 + y / 6); z8 = lambda x, y: (95 + x / 6, (y - 800) / 6)
PTS = {"pene, bout, coin libre": (z9(195, 660), z8(665, 1310)), "pene, bout, coin charniere": (z9(240, 715), z8(765, 1370)), "pene, racine libre": (z9(430, 480), z8(790, 1000)), "pene, racine charniere": (z9(530, 510), z8(950, 1010)), "platine, bord libre avant": (z9(440, 460), z8(770, 890)), "ecrou du coin": (z9(150, 580), z8(545, 1150))}
for k, (a, b) in PTS.items():
    v, r = gauss(lambda v: np.r_[res(v, "934", a), res(v, "854", b)], (0, 2.0, .6)); print("  %-28s derriere le joint %.2f   au-dessus du bord %.2f   profondeur %.2f    reste %s" % (k, *v, np.round(r, 1)))
print("coin : s0 = %.2f ; joint avant a 2,35 in du bord : %.2f, a 0,8 : %.2f" % (s0, P.sj(P.yd(32) + 2.35, 1), P.sj(P.yd(32) + .8, 1)))
for k, a, z in (("second ecrou", z9(745, 100), .15), ("segment clair 1, avant", z9(440, 440), .65), ("segment clair 1, arriere", z9(575, 385), .65), ("segment clair 2, avant", z9(600, 335), .65), ("segment clair 2, arriere", z9(735, 255), .65), ("gaine rose, avant", z9(850, 150), .60), ("gaine rose, arriere", (300 + 200, 305), .60), ("point clair du bord 1", (277 + 200, 268), .1), ("point clair du bord 2", (350 + 200, 210), .1), ("tache du bord", z9(345, 300), .1)):
    v, r = gauss(lambda v: res((v[0], v[1], z), "934", a), (4, 2.0)); print("  %-26s profondeur %.2f : derriere le joint %.2f (s %.2f)   au-dessus du bord %.2f" % (k, z, v[0], s0 + v[0], v[1]))
