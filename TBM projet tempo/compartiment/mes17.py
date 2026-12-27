import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from mesure import *
np.set_printoptions(precision=2, suppress=True, linewidth=170)
def coupe(im, P, axe, val):
    O = []
    for u in ecran(im, P):
        c, d = rayon(im, u); T = np.linspace(1, 260, 5200); X = c + T[:, None] * d; X[:, 2] = SM(-3.85 - X[:, 2]); f = X[:, axe] - val; i = np.where(f[:-1] * f[1:] <= 0)[0]
        O.append((X[i[0]] if len(i) else np.full(3, np.nan)).round(2).tolist())
    return O
def montre(titre, im, D, axe, vals):
    print("==", titre, "(%s)" % im)
    for n, P in D.items():
        for v in vals: print("  %-16s %s=%.1f " % (n, "xys"[axe], v), [tuple(q[i] for i in range(3) if i != axe) for q in coupe(im, P, axe, v)])
montre("vanne noire du fond", "865d", dict(etiquette=[(1490, 960), (1590, 960), (1590, 1045), (1490, 1040)], corps=[(1465, 930), (1605, 930), (1470, 1090), (1595, 1100)], raccord=[(1500, 870), (1530, 870), (1500, 915), (1535, 915)], bas=[(1480, 1080), (1580, 1085)]), 0, (15.0, 18.0))
montre("ferrure verte du fond", "865d", dict(bord=[(1680, 960), (1610, 1060), (1590, 1140), (1690, 1140)]), 0, (17.0, 20.0))
montre("raccord annele", "877", dict(corps=[(1240, 860), (1350, 865), (1410, 870)], haut=[(1350, 830), (1395, 832)], bas=[(1350, 925), (1395, 935)], tube=[(1240, 890), (1300, 880), (1345, 880)], beige=[(1295, 790), (1355, 780), (1300, 850), (1370, 850)]), 0, (6.0, 9.0, 12.0))
montre("gaines rouges et manchon", "865d", dict(manchon=[(1485, 380), (1600, 390), (1700, 395), (1780, 398)], arche_haute=[(1790, 360), (1660, 348), (1520, 160), (1440, 165), (1370, 190), (1320, 250), (1310, 290)], arche_2=[(1760, 205), (1640, 195), (1510, 220), (1400, 290), (1335, 370), (1310, 460)], arche_3=[(1735, 265), (1600, 250), (1480, 290), (1400, 330)], sortie_bas=[(1310, 480), (1320, 520)], coude=[(1420, 420), (1470, 480), (1560, 500), (1640, 490), (1700, 450)]), 0, (13.0, 16.0, 18.5))
montre("tresse verte apres le noeud", "865d", dict(t=[(1290, 490), (1262, 440), (1300, 370), (1400, 290), (1480, 245), (1540, 240)]), 0, (16.0, 18.5))
montre("miroir, boitier dore", "865d", dict(miroir=[(1080, 120), (1190, 105), (1140, 240), (1100, 200)], boitier=[(985, 290), (1025, 212), (1220, 235), (1195, 300)]), 0, (0.0, 2.0))
montre("connecteur blanc et bornes", "877", dict(manchon=[(758, 530), (780, 650)], borne=[(785, 660), (790, 700)], rouge=[(840, 905), (905, 900)], noir=[(745, 845), (790, 915), (835, 870)]), 0, (14.0, 16.0))
montre("bornes av alternateur", "865d", dict(manchon=[(240, 555), (268, 685)], borne=[(255, 740), (300, 770), (400, 800)], tirant=[(310, 765), (420, 800)]), 0, (14.0, 16.0))
montre("faisceau du bas (906)", "906", dict(gros_blanc=[(690, 1000), (820, 1120), (960, 1215), (1060, 1290)], tresse1=[(560, 1050), (700, 1130), (850, 1210), (1000, 1290)], tresse2=[(1010, 1390), (1080, 1440), (1150, 1500)], blanc2=[(1050, 1290), (1090, 1330)], bague=[(700, 1060), (740, 1110)], rouge=[(1200, 1340), (1230, 1390)], gris=[(1000, 1440), (1060, 1500)]), 0, (13.0, 16.0))
