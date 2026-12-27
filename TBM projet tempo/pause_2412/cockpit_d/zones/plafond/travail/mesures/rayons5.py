# -*- coding: utf-8 -*-
import numpy as np
from scipy.optimize import least_squares
import faisceau as F, faisceau5 as G
from pieces_plafond import B
p = np.load("faisceau5.npy"); c, Y0, K, As, X = G.depaq(p)
def H(v, q):
    def r(u): P = np.array([u[0], G.voute(u[0], u[1], Y0, K, As), u[1]]); return (F.proj(v, c[v], P[None])[0] - q) / 1
    best = None
    for x0, a0 in ((0, -140), (5, -150), (-5, -140), (-6, -160), (6, -140)):
        s = least_squares(r, [x0, a0], x_scale=[1, 1], max_nfev=200)
        if best is None or s.cost < best.cost: best = s
    return best.x, best.cost
def montre(titre, v, Q):
    P = [H(v, q) for q in Q]; A = np.array([a for a, _ in P]); d = 25.4 * np.linalg.norm(np.roll(A, -1, 0) - A, axis=1); print("%-26s" % titre, v, " ".join("(%.2f %.2f)" % tuple(a) for a in A), " cotes mm", d.round(0), "" if max(k for _, k in P) < 1 else "!! " + str([round(k, 1) for _, k in P]))
k1, k3 = F.k1, F.k3; qa, qb, qm = G.qa, G.qb, G.qm; za = G.k12a(620, 90, 4, 0, 740); zh = G.k12a(560, 0, 4, 500, 740); z3 = G.k12a(85, 0, 3.4, 0, 1513)
montre("noir avant", "421", [k1(1050, 610), k1(1140, 575), k1(1280, 665), k1(1205, 690)]); montre("noir arriere", "421", [k1(460, 875), k1(540, 838), k1(695, 912), k1(630, 935)])
montre("noir avant", "300", [k3(765, 1310), k3(825, 1292), k3(915, 1352), k3(860, 1370)]); montre("noir arriere", "300", [k3(385, 1465), k3(435, 1443), k3(525, 1495), k3(490, 1512)])
montre("noir (coin vu)", "12a", [k3 and G.k12a(0, 290, 5, 0, 0)(410, 330), G.k12a(0, 290, 5, 0, 0)(245, 500)])
montre("molette cadre", "12a", [qm(105, 1275), qm(200, 1420), qm(545, 1030), qm(470, 860)]); montre("molette creux", "12a", [qm(175, 1220), qm(230, 1340), qm(460, 1060), qm(405, 960)]); montre("etiquette", "12a", [qm(75, 1085), qm(135, 1185), qm(380, 890), qm(325, 785)])
montre("projecteur D", "12a", [za(300, 800), za(380, 1040), za(110, 1100 + 260), za(80, 1240)]); montre("projecteur D contour", "12a", [(695, 105), (716, 160), (690, 200), (650, 247), (637, 230), (640, 195), (655, 165), (680, 122)])
montre("trous HP", "12a", [zh(560, 757), zh(885, 780), zh(755, 1030), zh(635, 1000), zh(550, 805)]); montre("HP pas (rangee)", "12a", [zh(550, 805), zh(578, 812), zh(607, 830), zh(632, 838), zh(657, 850)]); montre("HP pas (colonne)", "12a", [zh(560, 757), zh(550, 805), zh(570, 870), zh(590, 935), zh(635, 1000)])
montre("aerateur D", "12b", [(747.3, 80.8), (793.5, 127), (909.8, 28.8)]); montre("joint plafond", "12a", [(640, 380), (555, 520), (495, 645)]); montre("joint plafond", "12b", [(1130, 5), (1000, 110), (880, 250), (830, 360)])
b = lambda k, q: tuple(__import__("faisceau").z(k, q)); montre("HP (V0XP)", "V0XP", [tuple(np.array([480.983, -.125]) + .5 * (np.array([120, 20]) + np.array(q) / 2.3)) for q in ((612, 302), (735, 326), (1028, 266), (905, 246))])
montre("proj G contour", "V0XP", [b("pg", q) for q in ((80, 495), (570, 392), (680, 490), (480, 565), (260, 592))]); montre("proj D contour", "V0XP", [b("pd", q) for q in ((830, 410), (1445, 440), (1445, 555), (1200, 572), (1000, 550), (870, 490))])
montre("aerateur G", "V0XP", [b("ag", q) for q in ((40, 1120), (400, 992), (665, 1025), (270, 1170))]); montre("aerateur D", "V0XP", [b("ad", q) for q in ((825, 1025), (1130, 980), (1440, 1040), (1120, 1100))]); montre("plafonnier G", "V0XP", [b("lg", q) for q in ((45, 1420), (400, 1290), (670, 1330), (250, 1470))]); montre("plafonnier D", "V0XP", [b("ld", q) for q in ((818, 1365), (1130, 1285), (1440, 1380), (1130, 1450))])
