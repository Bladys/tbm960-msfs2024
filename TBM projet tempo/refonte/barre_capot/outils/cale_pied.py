# -*- coding: utf-8 -*-
"""Position de la tige verte et du cable, par moindres carres sur les images calees (lignes d'axe relevees a la main dans les decoupes b<n>.jpg)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/barre_capot/outils")
import numpy as np, projette as p
from scipy.optimize import least_squares
DEC = {"865d": ((1000, 430), 2.5), "874": ((1400, 60), 2.8), "877": ((1180, 60), 2.7), "873": ((1200, 60), 2.7), "854": ((1250, 380), 2.8), "846": ((1150, 520), 3.5)}
px = lambda n, L: np.array(L, float) / DEC[n][1] + np.array(DEC[n][0])


def dist(Q, L):
    """distance de chaque point L a la polyligne Q, en pixels."""
    a, b = Q[:-1], Q[1:]; d = b - a; t = np.clip(((L[:, None] - a) * d).sum(2) / np.maximum((d * d).sum(1), 1e-9), 0, 1); return np.linalg.norm(a + d * t[..., None] - L[:, None], axis=2).min(1)


# ---- bout vertical (sous le tube) : droite entre y 9,9 et 9,3
M = {"865d": [(820, 690), (808, 780), (795, 870)], "874": [(806, 540), (805, 650)], "877": [(905, 510), (895, 640)], "873": [(808, 640), (802, 760)], "854": [(682, 450), (680, 510)]}
def pied(v):
    P = np.array([[v[0], 10.0, v[1]], [v[2], 9.2, v[3]]]); r = []
    for n, L in M.items(): r += list(dist(p.projette(n, P)[0], px(n, L)) / p.echelle(n, P[0]))
    return r
s = least_squares(pied, [20.72, 66.3, 20.72, 66.3]); print("bout du dessous : (x, s) a y 10,0 :", s.x[:2].round(3), " a y 9,2 :", s.x[2:].round(3), "| ecart moyen %.3f in, max %.3f" % (np.mean(np.abs(s.fun)), np.max(np.abs(s.fun))))
# ---- axe de la barre au pied et coude : barre droite (point a y 13, point a y 10,9), coude vers le tube
B = {"865d": [(438, 0), (441, 120), (445, 260)], "874": [(487, 10), (500, 120), (515, 270)], "877": [(565, 10), (578, 130), (592, 270)], "873": [(497, 20), (520, 180), (540, 340)], "854": [(418, 40), (452, 170), (478, 270)]}
def barre(v):
    P = np.array([[v[0], 13.2, v[1]], [v[2], 10.9, v[3]]]); r = []
    for n, L in B.items(): r += list(dist(p.projette(n, P)[0], px(n, L)) / p.echelle(n, P[0]))
    return r
s = least_squares(barre, [20.7, 64.8, 20.6, 65.1]); print("axe de la barre : (x, s) a y 13,2 :", s.x[:2].round(3), " a y 10,9 :", s.x[2:].round(3), "| ecart moyen %.3f in, max %.3f" % (np.mean(np.abs(s.fun)), np.max(np.abs(s.fun))))
o = np.array([22.15, 35.256, 61.71])
def barre2(v):
    P = np.array([o + (np.array([v[0], 10.9, v[1]]) - o) * t for t in (.85, 1.0)]); r = []
    for n, L in B.items(): r += list(dist(p.projette(n, P)[0], px(n, L)) / p.echelle(n, P[0]))
    return r
s = least_squares(barre2, [20.6, 65.1]); print("  la meme, tenue par le pivot de la porte : (x, s) a y 10,9 :", s.x.round(3), "| ecart moyen %.3f in, max %.3f" % (np.mean(np.abs(s.fun)), np.max(np.abs(s.fun))))
# ---- gros tube : bords haut et bas, bouche


def point(L, v0):
    f = lambda v: np.concatenate([(p.projette(n, [v])[0][0] - px(n, [q])[0]) / p.echelle(n, v) for n, q in L.items()])
    s = least_squares(f, v0); return s.x, np.abs(s.fun).max()


print("---- epingle")
for nom, L in dict(anneau_oeil={"865d": (575, 828), "877": (700, 690), "873": (622, 768)}, grand_anneau={"865d": (515, 835), "873": (612, 772), "854": (585, 600)}, queue_haute={"865d": (975, 905), "874": (928, 657), "877": (1028, 640), "873": (922, 775)},
                   queue_basse={"865d": (925, 965), "874": (878, 695), "877": (990, 670), "873": (878, 812)}, manchon={"865d": (640, 815), "874": (680, 622), "877": (765, 625), "873": (685, 720), "854": (598, 545)}, bout={"865d": (793, 893), "874": (805, 690), "877": (892, 690), "873": (802, 797)}).items():
    v, e = point(L, [20.7, 9.4, 66.0]); print("  %-14s (%.2f, %.2f, s %.2f)   ecart max %.3f in" % (nom, *v, e))
print("---- languette et manchon du haut")
lev = {"865d": ((1110, 250), 4.0), "874": ((1480, 0), 6.0), "877": ((1300, 0), 5.0)}
def px2(n, q): return np.array(q, float) / lev[n][1] + np.array(lev[n][0])
def point2(L, v0):
    f = lambda v: np.concatenate([(p.projette(n, [v])[0][0] - q) / p.echelle(n, v) for n, q in L.items()]); s = least_squares(f, v0); return s.x, np.abs(s.fun).max()
for nom, L in dict(rivet_languette={"865d": px2("865d", (392, 715)), "874": px2("874", (660, 560)), "877": px2("877", (555, 430)), "873": px("873", [(560, 157)])[0], "854": px("854", [(483, 117)])[0]},
                   bas_languette={"865d": px2("865d", (375, 868)), "874": px2("874", (660, 705)), "877": px2("877", (568, 562)), "873": px("873", [(560, 222)])[0], "854": px("854", [(490, 168)])[0]},
                   haut_languette={"865d": px2("865d", (470, 340)), "874": px2("874", (660, 215)), "877": px2("877", (605, 105)), "873": px("873", [(578, 18)])[0]},
                   manchon_haut={"865d": px2("865d", (590, 425)), "874": px2("874", (755, 260)), "877": px2("877", (690, 110))},
                   petit_rivet={"865d": px2("865d", (260, 1040)), "874": px2("874", (565, 885)), "877": px2("877", (460, 725)), "873": px("873", [(512, 298)])[0], "854": px("854", [(455, 243)])[0]},
                   bout_du_tube={"865d": px2("865d", (255, 1150)), "874": px2("874", (625, 985)), "877": px2("877", (505, 825)), "873": px("873", [(545, 352)])[0], "854": px("854", [(478, 275)])[0]}).items():
    v, e = point2(L, [20.7, 12, 65.0]); print("  %-16s (%.2f, %.2f, s %.2f)   ecart max %.3f in" % (nom, *v, e))
print("---- cable")
C = {"865d": np.r_[[px2("865d", q) for q in [(650, 440), (760, 520), (860, 580), (960, 650), (1060, 740), (1150, 830), (1230, 940), (1290, 1060)]], px("865d", [(1085, 215), (1100, 300), (1108, 400), (1092, 480), (1060, 570), (1000, 650), (930, 715), (860, 755), (780, 795), (690, 812)])],
     "874": np.r_[[px2("874", q) for q in [(820, 260), (900, 270), (980, 310), (1060, 370), (1130, 450), (1190, 550), (1230, 660), (1260, 770), (1275, 900)]], px("874", [(820, 230), (818, 320), (800, 410), (770, 500), (735, 570), (700, 620)])],
     "877": np.r_[[px2("877", q) for q in [(780, 85), (900, 70), (1020, 90), (1120, 140), (1200, 230), (1250, 330), (1280, 430), (1285, 540)]], px("877", [(1015, 180), (990, 290), (950, 380), (900, 470), (850, 550), (790, 615)])],
     "873": px("873", [(700, 50), (760, 110), (810, 190), (840, 280), (852, 380), (845, 480), (820, 560), (780, 630), (735, 695)]), "854": px("854", [(570, 0), (600, 40), (625, 100), (640, 180), (648, 260), (643, 350), (630, 430), (612, 520)])}
from scipy.interpolate import CubicSpline
def courbe(v): K = v.reshape(-1, 3); return CubicSpline(np.linspace(0, 1, len(K)), K)(np.linspace(0, 1, 60))
K0 = np.array([(20.75, 12.35, 65.35), (21.0, 12.35, 65.9), (21.3, 11.9, 66.35), (21.55, 11.2, 66.6), (21.55, 10.5, 66.6), (21.35, 9.9, 66.3), (21.05, 9.5, 65.9)])
def f(v):
    X = courbe(v); r = [dist(p.projette(n, X)[0], L) / p.echelle(n, (21, 10.5, 66)) for n, L in C.items()]; K = v.reshape(-1, 3); return np.concatenate(r + [.12 * np.diff(K, 2, axis=0).ravel() * .5, .3 * (K[0] - HAUT), .3 * (K[-1] - BAS)])
HAUT = point2(dict([("865d", px2("865d", (650, 440))), ("874", px2("874", (820, 262))), ("877", px2("877", (752, 100)))]), [20.7, 12, 65.0])[0]; BAS = point({"865d": (690, 812), "874": (705, 615), "877": (790, 615), "873": (735, 695)}, [20.7, 9.5, 65.6])[0]; print("  haut", HAUT.round(2), " bas", BAS.round(2))
s = least_squares(f, K0.ravel()); K = s.x.reshape(-1, 3); X = courbe(s.x)
for n, L in C.items(): e = dist(p.projette(n, X)[0], L) / p.echelle(n, (21, 10.5, 66)); print("  image %s : ecart moyen %.3f in, max %.3f" % (n, e.mean(), e.max()))
print("  points du cable (x, y, s) :", [tuple(float(x) for x in q) for q in K.round(2)])
