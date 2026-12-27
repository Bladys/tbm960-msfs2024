# -*- coding: utf-8 -*-
"""profondeur des details de la face interieure : rayon de t980 (camera calee dans le repere ferme) coupe par le plan a = cte de la figure officielle"""
from triang import *
from scipy.spatial.transform import Rotation as RR
p = np.load(T0 + "outils/faisceau.npy")[:9]
def ray(uv):
    uv = np.atleast_2d(np.asarray(uv, float)); d = np.stack([(uv[:, 0] - p[7]) / p[6], (uv[:, 1] - p[8]) / p[6], np.ones(len(uv))], 1) @ RR.from_rotvec(p[:3]).as_matrix(); return p[3:6], d
fig = lambda am, hm: (-114.2 - 39.37 * am, 28.8 - 39.37 * hm)
def e1(X, Y): return (20 + X / 2.9, 10 + Y / 2.9)
def e2(X, Y): return (40 + X / 2.9, 540 + Y / 2.9)
if __name__ == "__main__":
    print("camera", p[3:6].round(1), "f", p[6].round(0))
    L = [("bouche air", e2(1540, 470), fig(.113, .607)), ("bouton", e2(1290, 470), fig(.2625, .583)), ("voyant bas", e2(840, 742), fig(.546, .605)), ("poignee bas", e2(1050, 645), fig(.46, .578)),
         ("couture 1", e2(860, 985), fig(.672, .648)), ("couture 2", e2(1150, 770), fig(.50, .618)), ("couture sommet", e2(1330, 635), fig(.39, .601)), ("couture creux", e2(1520, 680), fig(.23, .645)), ("couture av", e2(1700, 590), fig(.09, .62)),
         ("limite 1", e2(500, 370), fig(.75, .461)), ("limite 2", e2(850, 262), fig(.535, .461)), ("limite 3", e2(1640, 300), fig(.05, .547)),
         ("maintien haut", e1(1110, 845), fig(.375, .19)), ("maintien bas", e1(1185, 1015), fig(.29, .252)), ("voyant ar", e1(482, 527), fig(.78, .111)), ("voyant av", e1(1475, 1255), fig(.063, .346)), ("voyant ob", e1(1020, 480), fig(.408, .10)),
         ("bas av", (605.5, 1112), fig(.278, 1.0)), ("coin ob bas vitre", e1(1390, 1480), fig(.07, .395)), ("coin vitre ar haut", e1(590, 405), fig(.70, .066)), ("coin vitre av haut", e1(845, 430), fig(.49, .087)), ("coin vitre ar bas", e1(510, 1535), fig(.70, .345))]
    for n, uv, (a, y) in L:
        o, d = ray(uv); t = (a - o[2]) / d[0][2]; X = o + t * d[0]; t2 = (y - o[1]) / d[0][1]; print("%-20s fig a %8.2f y %6.2f | coupe a : x %6.2f y %6.2f prof %5.2f" % (n, a, y, X[0], X[1], prof(X)[0]))
    # bord avant de la face interieure (inconnu en a) : y donne par la figure ? on donne x,y pour plusieurs a
    for n, uv in (("bord av haut", e1(1230, 300)), ("bord av", e1(1290, 560)), ("bord av", e1(1400, 850)), ("bord av", e1(1560, 1200)), ("bord av", e1(1605, 1430)), ("bord av", e2(1640, 300)), ("bord av", e2(1660, 560))):
        o, d = ray(uv); print(n, " ".join("a %.0f:(%.2f %.2f %.2f)" % (a, *(o + (a - o[2]) / d[0][2] * d[0])[:2], prof(o + (a - o[2]) / d[0][2] * d[0])[0]) for a in (-134, -130, -126, -122, -118, -116)))
