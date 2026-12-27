from mesure import *
def droite3d(L, s0, s1, X0):
    """droite de l'espace dont la projection passe par deux points lus sur l'axe dans chaque image ; rend ses points aux stations s0 et s1"""
    U = {im: ecran(im, p) for im, p in L.items()}; X0 = np.array(X0, float)
    def f(p, det=False):
        A, B = np.array([p[0], p[1], s0]), np.array([p[2], p[3], s1]); r = []; E = {}
        for im, u in U.items():
            q = pj(Q[nom(im)], vraie(np.vstack([A - (B - A) * .3, B + (B - A) * .3])), nom(im)); d = q[1] - q[0]; n = np.array([-d[1], d[0]]) / np.linalg.norm(d); e = (u - q[0]) @ n; r.append(e); E[im] = round(float(np.abs(e).max()), 1)
        return E if det else np.concatenate(r)
    s = least_squares(f, X0, loss="soft_l1", f_scale=2.5); p = s.x; return (p[0], p[1], s0), (p[2], p[3], s1), f(p, True)
def montre(n, r): print("%-14s %s -> %s  %s" % (n, *[tuple(round(float(x), 2) for x in q) for q in r[:2]], r[2]))
N = droite3d({"877": [(1440, 183), (1715, 147)], "865d": [(1250, 592), (1738, 688)], "873": [(1430, 228), (1662, 241)], "874": [(1610, 186), (1815, 187)]}, 65.6, 70.0, (21.1, 10.6, 21.6, 11.0)); montre("noeud", N)
H = droite3d({"877": [(520, 560), (1400, 278)], "865d": [(100, 497), (1120, 625)], "865g": [(520, 412), (1800, 602)], "873": [(700, 290), (1400, 277)], "874": [(760, 403), (1600, 262)], "906": [(1050, 305), (1880, 120)]}, 45.0, 65.0, (13.3, 7.8, 19.9, 9.95)); montre("bras haut", H)
B = droite3d({"877": [(660, 850), (1000, 630), (1300, 500), (1600, 300)], "865d": [(70, 925), (330, 880), (720, 845), (1200, 795)], "865g": [(960, 925), (1300, 880), (1700, 825)], "873": [(1000, 528), (1500, 380)], "906": [(710, 960), (900, 875), (1360, 690)], "874": [(970, 730), (1300, 520), (1700, 330)]}, 40.0, 66.0, (12.6, -3.0, 20.4, 9.35)); montre("bras bas", B)
def cercle3d(L, X0, fixe={}):
    """cercle dans un plan s = constante : centre (x, y), station s, rayon R ; L : {image: points lus sur son bord}"""
    U = {im: ecran(im, p) for im, p in L.items()}; cles = ("x", "y", "s", "R"); lib = [k for k in cles if k not in fixe]; t = np.linspace(0, 2 * np.pi, 181)
    def f(p, det=False):
        d = dict(fixe); d.update(zip(lib, p)); C = np.c_[d["x"] + d["R"] * np.sin(t), d["y"] + d["R"] * np.cos(t), np.full(len(t), d["s"])]; S = vraie(C); r = []; E = {}
        for im, u in U.items():
            q = pj(Q[nom(im)], S, nom(im)); a, b = q[:-1], q[1:]; ab = b - a; k = np.clip(((u[:, None] - a) * ab).sum(2) / (ab ** 2).sum(1), 0, 1); D_ = np.linalg.norm(u[:, None] - (a + k[..., None] * ab), axis=2); r.append(D_.min(1)); E[im] = round(float(np.sqrt((D_.min(1) ** 2).mean())), 1)
        return E if det else np.concatenate(r)
    s = least_squares(f, [X0[k] for k in lib], loss="soft_l1", f_scale=2.0); d = dict(fixe); d.update(zip(lib, s.x)); return {k: round(float(v), 2) for k, v in d.items()}, f(s.x, True)
AV = {"865g": [(1290, 572), (1240, 585), (1200, 620), (1165, 670), (1142, 730), (1131, 790), (1136, 840)], "865d": [(425, 568), (380, 585), (345, 612), (310, 655), (285, 710), (270, 775), (272, 840)], "873": [(1035, 330), (985, 348), (950, 388), (930, 435), (923, 480), (930, 518)], "874": [(1190, 425), (1145, 438), (1112, 480), (1097, 525)], "877": [(925, 565), (860, 580), (820, 615), (802, 650)], "906": [(1660, 250), (1570, 290), (1520, 350), (1505, 395)]}
A = cercle3d(AV, dict(x=13.5, y=5.0, s=55.0, R=2.7)); print("alternateur, bord avant", A)
for R in (2.5, 2.7, 2.9): print("   R impose", R, cercle3d(AV, dict(x=13.5, y=5.0, s=55.0), dict(R=R)))
DI = {"865g": [(1600, 590), (1545, 625), (1505, 680), (1480, 740)], "865d": [(735, 595), (690, 625), (650, 670), (625, 720)], "877": [(1050, 770), (1045, 840), (1065, 890), (1100, 925)]}
print("disque noir", cercle3d(DI, dict(x=13.5, y=5.0, s=60.0, R=3.0)))
PO = {"865d": [(1010, 270), (965, 300), (940, 350), (927, 410), (927, 465)], "865g": [(1895, 280), (1850, 310), (1815, 360), (1795, 420), (1790, 465)], "873": [(1560, 78), (1510, 95), (1482, 130), (1470, 165)]}
print("compresseur, poulie avant", cercle3d(PO, dict(x=7.3, y=10.4, s=61.0, R=2.4))); print("   R 2.42", cercle3d(PO, dict(x=7.3, y=10.4, s=61.0), dict(R=2.42)))
dd = lambda n, X, L: print("diam %-12s" % n, " ".join("%s:%.2f" % (im, diametre(im, a, b, X)) for im, a, b in L))
dd("arceau", (6.22, 12.45, 36.59), [("874", (672, 184), (694, 233)), ("906", (750, 76), (768, 131)), ("865g", (668, 88), (685, 165))])
dd("noeud", N[0], [("877", (1445, 127), (1452, 238)), ("865d", (1275, 510), (1245, 690)), ("873", (1435, 168), (1437, 288))])
dd("bras haut", (17.4, 9.0, 57.1), [("877", (868, 402), (905, 490)), ("865d", (425, 465), (405, 580)), ("873", (985, 235), (985, 318))])
dd("bras bas", (17.4, 5.0, 57.1), [("865d", (355, 830), (372, 950)), ("877", (985, 610), (1030, 632))])
dd("bras bas 61", (18.8, 6.9, 61.3), [("877", (1150, 530), (1185, 612)), ("865d", (770, 790), (790, 920))])
