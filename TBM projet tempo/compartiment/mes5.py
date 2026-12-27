from mesure import *
def plan_y(im, P, y0):
    R = []
    for p in P:
        o, d = rayon(im, ecran(im, p)[0]); t = (y0 - o[1]) / d[1]; X = o + t * d; R.append((round(float(X[0]), 1), round(float(SM(-3.85 - X[2])), 1)))
    return R
def plan_x(im, P, x0):
    R = []
    for p in P:
        o, d = rayon(im, ecran(im, p)[0]); t = (x0 - o[0]) / d[0]; X = o + t * d; R.append((round(float(X[1]), 1), round(float(SM(-3.85 - X[2])), 1)))
    return R
LOIN = {"873": [(660,820),(735,770),(850,725),(950,703),(1050,712),(1150,745),(1300,770),(1450,775)], "877": [(585,955),(660,935),(800,925),(900,925),(1000,935),(1150,940),(1300,955),(1440,985)], "874": [(853,850),(905,820),(1000,808),(1150,800),(1300,808),(1450,822),(1600,845),(1660,855)], "876": [(782,945),(850,915),(950,908),(1060,905),(1200,915),(1350,925),(1530,940)]}
for y0 in (1.3, 1.6, 1.9):
    print("plan y =", y0)
    for im, P in LOIN.items(): print("  ", im, plan_y(im, P, y0))
# bas visible de la face exterieure et bord du joint arriere, sur le plan x = 22.8
print("face ext x=22.8 : 877 coin bas", plan_x("877", [(565, 1545), (770, 1200), (755, 1500), (1590, 1080), (1560, 1549), (1445, 1010), (1600, 1010)], 22.8)); print("  874", plan_x("874", [(845, 1310), (1670, 970), (1660, 1370)], 22.8)); print("  876", plan_x("876", [(790, 1510), (1530, 1040), (1510, 1590), (1000, 1420)], 22.8)); print("  906", plan_x("906", [(1355, 1500), (1890, 1520), (1645, 1395), (1645, 1090)], 22.8))
# alternateur : disques arriere ; poulie doree ; tambour de l'embrayage du compresseur
def cercle_xy(C, c0, r0, s0=None, w=.02):
    U = {im: ecran(im, P) for im, P in C.items()}; t = np.linspace(0, 2 * np.pi, 121)
    def f(p, det=False):
        S = vraie(np.c_[p[0] + p[3] * np.cos(t), p[1] + p[3] * np.sin(t), np.full(121, p[2])]); r = []; E = {}
        for im, u in U.items(): e = np.asarray(ecart(u, pj(Q[nom(im)], S, nom(im)))); e = np.linalg.norm(e.reshape(-1, 2), axis=1) if e.size == 2 * len(u) else e; E[im] = round(float(np.sqrt((e ** 2).mean())), 1); r.append(e)
        return E if det else np.concatenate(r + [(p[:3] - c0) * w * 5, [(p[3] - r0) * w * 10]])
    s = least_squares(f, np.r_[c0, r0], loss="soft_l1", f_scale=2); return np.round(s.x, 2), f(s.x, True)
print("alternateur : bague grise arriere", cercle_xy({"873": [(1040,420),(1045,470),(1055,520)], "865g": [(1500,700),(1525,650),(1560,620)], "877": [(1150,900),(1050,900),(1110,920)]}, (13.1, 4.8, 58.0), 3.0))
print("poulie clim (tambour noir) face avant", cercle_xy({"865d": [(935,470),(930,420),(940,360),(960,310),(985,280),(1020,265)], "873": [(1465,165),(1480,130),(1510,100),(1550,80),(1600,75)], "865g": [(1800,470),(1795,420),(1810,360),(1830,315),(1860,285)]}, (7.2, 10.5, 60.8), 2.6, w=.2))
print("poulie clim face arriere (disque)", cercle_xy({"865d": [(1045,470),(1040,400),(1055,330),(1090,285),(1130,272)]}, (7.2, 10.5, 62.6), 2.4, w=.4))
print("corps clim (nez alu)", cercle_xy({"865d": [(820,470),(815,400),(835,330),(870,290)], "865g": [(1685,470),(1690,400),(1720,340)]}, (7.2, 10.5, 58.5), 2.1, w=.3))
# plenum : arete avant de la virole et arete arriere
PL = {"865g": [(810,410),(860,340),(930,280),(1020,220),(1100,190),(1170,180)], "873": [(745,250),(790,190),(850,140),(930,105),(1000,92),(1060,95)], "906": [(1040,250),(1090,190),(1160,130),(1240,90),(1320,70)]}
print("plenum, arete de la virole", cercle_xy(PL, (0, 0, 47.4), 11.6, w=.4))
PA_ = {"865g": [(1160,370),(1230,300),(1300,250),(1380,218)], "873": [(1010,185),(1050,140),(1080,115)], "906": [(1450,150),(1500,110),(1560,85)]}
print("plenum, paroi arriere", cercle_xy(PA_, (0, 0, 53.2), 11.5, w=.4))
JO = {"873": [(300,1)]}
