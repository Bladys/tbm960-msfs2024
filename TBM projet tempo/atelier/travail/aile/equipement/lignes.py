# -*- coding: utf-8 -*-
"""Lignes de l'oreille relevées sur quatre photos calées (pixels des photos), et leur place sur le cylindre du collier, en coordonnées locales du radar."""
from multi import *
H_ = lambda L: [(3180 + x / 2.4, 1150 + y / 2.4) for x, y in L]; E_ = lambda L: [corrige((1560 + x / 4.5, 1150 + y / 4.5)) for x, y in L]; N_ = lambda L: [(2740 + x / 5.8, 1920 + y / 5.8) for x, y in L]; A_ = lambda L: [(3240 + x / 7.0, 660 + y / 7.0) for x, y in L]
BORD = dict(hegm=H_([(580,1330),(590,1270),(610,1150),(635,1045),(660,950),(700,830),(730,750),(760,680),(795,610),(830,545),(865,487),(900,430),(940,370),(985,310)]),
            eb554=E_([(262,360),(290,325),(320,293),(350,264),(385,235),(420,211),(460,190),(505,170)]),
            n694=N_([(1365,710),(1375,680),(1385,640),(1397,585),(1410,530),(1430,480),(1450,430),(1475,392),(1500,362)]),
            a980=A_([(648,712),(620,665),(580,610),(530,555),(480,510),(430,478),(395,455)]))
ARRIERE = dict(hegm=H_([(990,303),(850,330),(660,365),(600,378)]), n694=N_([(1500,362),(1440,372),(1365,390)]), a980=A_([(395,455),(455,419),(515,383)]))
PLI = dict(n694=N_([(1350,700),(1352,640),(1357,550),(1362,450),(1365,390)]), a980=A_([(660,680),(640,625),(600,550),(560,470),(515,383)]), eb554=E_([(280,270),(320,235),(360,210),(400,190),(440,170)]))
FINE = dict(n694=N_([(1290,500),(1300,430),(1308,375)]), a980=A_([(680,585),(640,510),(600,440),(555,362)]))
BAS = dict(hegm=H_([(345,1410),(440,1402),(530,1395)]))
def cyl(k, p, R):
    """intersection la plus proche du rayon avec le cylindre d'axe UR"""
    d = rayon(CA[k], p)[0]; o = CA[k]["pos"] - ORK.get(k, OR); m = -1 if k == "a980" else 1; D = np.array([d @ EX, d @ EY, d @ UR]); O = np.array([o @ EX, o @ EY, o @ UR]); a = D[0] ** 2 + D[1] ** 2; b = O[0] * D[0] + O[1] * D[1]; c_ = O[0] ** 2 + O[1] ** 2 - R * R; q = b * b - a * c_
    if q < 0: return np.full(3, np.nan)
    L = O + (-b - math.sqrt(q)) / a * D; return L * np.array([m, 1, 1])
if __name__ == "__main__":
    for nom, S in (("PLI", PLI), ("LIGNE FINE", FINE)):
        for R in (5.95, 6.10):
            print(nom, "sur le cylindre R", R)
            for k, L in S.items(): print("  ", k, " ".join("(%.2f %.2f %.2f)" % tuple(cyl(k, p, R)) for p in L))
    c0 = proj(CA["a980"], GLO(np.array([[-5.95 * math.sin(math.radians(f)), 5.95 * math.cos(math.radians(f)), -.5] for f in (40, 60, 70, 80, 90)]))); print("anneau cote emplanture sur a980 (affiche x7)", ((c0 - [3240, 660]) * 7).round(0).tolist())
    c0 = proj(CA["n694"], GLO(np.array([[5.95 * math.sin(math.radians(f)), 5.95 * math.cos(math.radians(f)), -.5] for f in (0, 20, 40, 60, 80, 90, 110)]))); print("anneau sur n694 (affiche x5.8)", ((c0 - [2740, 1920]) * 5.8).round(0).tolist())
