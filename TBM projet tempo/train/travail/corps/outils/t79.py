# -*- coding: utf-8 -*-
"""Boite gauche du 960 : points de w61.jpg (ydy4d3) ramenes dans T ; memes points lus sur le rendu du modele pour connaitre le decalage."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo, Vue
n = "ydy4d3"; c = (2.4, 15.7, 0); V = Vue(n, 1.0); a, b = V.px(np.array([c, (c[0], c[1] + 1, c[2])])); u = np.hypot(*(a - b)); r = 1.9 * u; x0, y0 = int(a[0] - r), int(a[1] - r); P = Photo(n); C, d = P.rayon(*a)
print("camera", np.round(C, 0), "direction", np.round(d, 2), "elevation %.0f deg" % np.degrees(np.arcsin(d[1])))
q = lambda X, Y, x: P.sur(x0 + X * 2 * r / 966, y0 + Y * 2 * r / 966, "X", x)
def T(t, L, *xs):
    print(t)
    for p in L: print("  ", p, *["X %.2f : Y %.2f Z %.2f" % (x, *q(*p, x)[1:]) for x in xs])
T("photo : bord haut du flanc plat (bas de la bande sombre)", ((270, 270), (325, 250), (450, 270), (600, 320), (690, 370)), 2.6)
T("photo : haut de la bande sombre", ((319, 160), (450, 170), (600, 215), (720, 270), (780, 310)), 2.1, 2.3)
T("photo : arete arriere", ((690, 370), (660, 480), (620, 620), (605, 680), (590, 745), (575, 800)), 2.6)
T("photo : trait sombre arriere", ((750, 440), (725, 600), (690, 710)), 2.4)
T("photo : bord bas", ((100, 690), (400, 760), (700, 860)), 2.6)
T("photo : siege de vis", ((0, 415), (110, 415), (230, 415)), 2.5)
T("modele : bord haut, coin, arete, coin bas, bord bas", ((290, 205), (630, 315), (690, 394), (615, 644), (440, 784), (100, 710), (700, 845)), 2.6)
T("modele : vis", ((110, 434),), 2.5)
