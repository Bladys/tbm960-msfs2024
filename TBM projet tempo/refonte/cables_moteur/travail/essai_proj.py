import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cables_moteur/travail")
from proj import *
V = lambda x, y, s: [x, y, -3.85 - s]
for v in ("877", "906"): print(v, "bouche", png(v, [V(13.45, -4.45, 40.75)])[0].round(), "arceau bas", png(v, [V(12, -6, 37.6)])[0].round(), "arceau haut", png(v, [V(12, -2.5, 37.6)])[0].round(), "capteur", png(v, [V(16.98, -3.93, 45.4)])[0].round(), "bras inf 40", png(v, [V(12.7, -2.16, 40)])[0].round())
# 877 : recadrage x .03-.22, y .72-.92 sur 900 px de large ; 906 : x .28-.55, y .62-.90
a = lambda x, y: (1900 * (.03 + .19 * x / 900), 1549 * .72 + (1549 * .20) * y / (1549 * .20 * 900 / (1900 * .19)))
b = lambda x, y: (1900 * (.28 + .27 * x / 900), 1548 * .62 + (1548 * .28) * y / (1548 * .28 * 900 / (1900 * .27)))
for n, p, q in (("bouche centre", (585, 135), (1235 - 904, 245 - 20)), ("collier noir", (470, 95), (1140 - 904, 215 - 20)), ("cable haut gauche", (395, 40), (1065 - 904, 165 - 20)), ("capteur bout", (715, 160), (1440 - 904, 275 - 20)), ("fil 1", (770, 130), (1475 - 904, 240 - 20)), ("fil 2", (822, 40), (1520 - 904, 140 - 20)), ("tube vert ruban", (620, 370), (1290 - 904, 455 - 20)), ("tube vert bout haut", (540, 300), (1235 - 904, 395 - 20))):
    u, w = a(*p), b(*q); X, e = deux("877", *u, "906", *w); print("%-20s x %.2f y %.2f s %.2f  ecart %.2f" % (n, *X, e), " 877", np.round(u), " 906", np.round(w))
