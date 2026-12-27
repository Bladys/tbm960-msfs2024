import sys, os
R_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(R_, "barre_capot", "outils"), os.path.join(R_, "avion", "src")]
import numpy as np
exec(open(os.path.join(R_, "barre_capot", "outils", "projette.py"), encoding="utf-8").read().split('if __name__')[0].replace("from PIL import Image, ImageDraw", ""))
import pieces_capot as P
def ouvre(X, a=86.0): X = np.atleast_2d(X); return np.atleast_2d(P.tourne_porte(X, 1, a))
def vers_s(X): return np.c_[X[:, 0], X[:, 1], P.A_S - X[:, 2]]
def gauss(f, v):
    v = np.array(v, float)
    for _ in range(40):
        r = f(v); J = np.stack([(f(v + d) - r) / 1e-3 for d in np.eye(len(v)) * 1e-3], 1); v = v - np.linalg.lstsq(J, r, rcond=None)[0]
    return v, f(v)
s0 = P.sj(P.yd(32), 1); coin = P.ny(s0, P.yd(s0), 1, 0); D = projette("934", vers_s(ouvre(coin)))[0][0] - np.array((260, 430)); print("D coin", D.round(1))
z = lambda x, y: (230 + x / 2.25, 120 + y / 2.25)
# coin relu sur ce zoom
D2 = projette("934", vers_s(ouvre(coin)))[0][0] - np.array(z(65, 700)); print("D coin relu", D2.round(1))
def lieu(s, k, d):                    # station, hauteur au-dessus du bord libre le long de la peau, profondeur depuis la peau interieure
    M = P._ici(s, P.yd(s) + k, 1, P.EP); return (M @ np.array([0, 0, d, 1]))[:3]
for nom, uv, d in (("tete A", z(970, 28), .25), ("tete B", z(1020, 15), .25), ("bout du bec", z(1020, 145), 1.85), ("coude du bec", z(1045, 95), 1.3), ("patin avant", z(805, 295), .9), ("patin arriere", z(885, 240), .9), ("agrafe", z(915, 225), 1.1), ("gaine avant", z(470, 510), .6), ("gaine arriere", z(600, 420), .6), ("rivet 1", z(565, 325), .1), ("rivet 2", z(720, 205), .1)):
    for lab, dd in (("sans", 0 * D2), ("coin", D2)):
        v, r = gauss(lambda v: projette("934", vers_s(ouvre(lieu(v[0], v[1], d))))[0][0] - dd - np.array(uv), (46.0, 2.0)); print("%-14s prof %.2f  %-5s s %.2f  au-dessus du bord %.2f  reste %s" % (nom, d, lab, v[0], v[1], r.round(1)))
print("modele : tetes", [np.round((P._ici(50.3, P.yd(50.3) + .95, 1, P.EP) @ np.array([x, y, .2, 1]))[:3], 2).tolist() for x, y in ((-.21, -.225), (.21, .225))])
from math import cos, sin, pi
M = P._ici(59.42, -.30, 1, P.EP)
for nom, r, d in (("sommet", 0, .46), ("bord", 1.0, .035)):
    X = np.array([(M @ np.array([r * cos(a), r * sin(a), d, 1]))[:3] for a in np.linspace(0, 2 * pi, 8, endpoint=False)]); print("coupelle", nom, np.round(projette("934", vers_s(ouvre(X)))[0] - D2, 0).tolist())
