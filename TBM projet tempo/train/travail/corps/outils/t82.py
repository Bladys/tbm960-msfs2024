# -*- coding: utf-8 -*-
"""Patte du bras a galet, boite gauche et bande droite de la fonderie : lecture de w72.jpg et w73.jpg."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, rayons as Ry
from t71 import brut
qA, qR, qB, qC = "A:-.43,17.2,-2.4:1100:90", "R:0,17.4,-2.9:1100:90", "B:2.5,15.4,.1:900:-90", "A:-2.4,15.6,.6:1100:90"
def T(t, v, q, L, ax, *vals):
    print(t)
    for n, a in L: print("  %-22s" % n, a, "  ".join("%s%.2f: %s" % (ax, z, np.round(getattr(Ry, "sur_" + ax)(v, *brut(q, *a), z), 2)[[i for i in range(3) if i != "xyz".index(ax)]]) for z in vals))
T("A patte (Y, Z)", "A", qA, [("trou haut", (463, 316)), ("trou bas", (469, 718)), ("bas", (469, 808)), ("arr", (385, 450)), ("av", (558, 450)), ("haut", (480, 190)), ("coin haut arr", (400, 230)), ("coin haut arr", (430, 200)), ("coin bas arr", (400, 770)), ("coin bas av", (540, 780)), ("bord patin", (592, 300)), ("bord patin haut", (590, 180)), ("bord patin bas", (590, 700)), ("fut arr", (645, 40))], "x", -.43, 0)
T("A silhouette haut", "A", qA, [("s", p) for p in ((645, 80), (640, 110), (560, 140), (450, 155), (400, 190), (375, 240), (370, 300))], "x", 0, .3)
T("R patte (X, Y)", "R", qR, [("bas g", (445, 250)), ("bas d", (680, 290)), ("haut g", (295, 780)), ("haut d", (540, 800)), ("bout haut", (400, 960)), ("patin g", (400, 350)), ("patin g", (265, 800))], "z", -2.92, -2.2)
T("B boite (Y, Z)", "B", qB, [("av haut", (242, 190)), ("coin", (300, 80)), ("haut", (440, 45)), ("haut", (600, 40)), ("coin arr", (740, 130)), ("arr", (748, 300)), ("arr bas", (748, 600)), ("coin bas", (640, 700)), ("bas", (590, 790)), ("av bas", (242, 640)), ("bord bas", (400, 760)), ("bord bas", (900, 780))], "x", 2.6)
T("A bande droite (Y, Z)", "A", qC, [("arr", (305, 100)), ("arr", (310, 300)), ("arr", (325, 500)), ("arr", (340, 700)), ("arr", (350, 825)), ("av", (440, 100)), ("av", (450, 300)), ("av", (470, 450)), ("av", (495, 560)), ("av", (500, 700)), ("av", (505, 795))], "x", -2.05, -2.5)
T("A talon droit : aretes", "A", qC, [("bas du dessus", p) for p in ((510, 565), (700, 555), (980, 560))] + [("haut du dessus", p) for p in ((510, 545), (650, 480), (830, 425))] + [("trou vis", (910, 665))], "x", -2.4, -2.0)
