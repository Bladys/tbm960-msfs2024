# -*- coding: utf-8 -*-
"""Flanc droit de la fonderie : points de w41.jpg (vue A) ramenes dans T."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, rayons as Ry
from t58 import cyl
c, l, k = (-2.4, 15.9, -.5), 1700, 1700 / 1000.0
p = np.array(Ry.proj("A", c)) * 4; x0, y0 = int(p[0] - l / 2), int(p[1] - l / 2)
def brut(X, Y): X, Y = X * k, Y * k; return (x0 + l - Y) / 4, (y0 + X) / 4
print("silhouette arriere, plan X = 0 (Y, Z)")
for n, X, Y in (("nervure haut", 95, 20), ("nervure bas", 100, 330), ("fut sous nervure", 160, 400), ("fut", 165, 455), ("ressaut", 185, 485), ("bourrelet", 185, 600), ("arrondi", 205, 650), ("bas", 230, 680), ("bas", 300, 712)): print("  %-18s Y %.2f  Z %.2f" % (n, *Ry.sur_x("A", *brut(X, Y), 0)[1:]))
for x in (-1.90, -2.2, -2.5):
    print("plat du longeron, plan X =", x)
    for n, X, Y in (("arr haut", 562, 60), ("arr", 570, 300), ("arr", 578, 480), ("arr", 582, 560), ("arr", 592, 650), ("arr bas", 600, 745), ("av haut", 645, 60), ("av", 655, 300), ("av", 660, 440), ("av", 680, 540), ("epaule", 700, 590), ("av", 690, 650), ("av bas", 712, 735)): print("  %-9s Y %.2f  Z %.2f" % (n, *Ry.sur_x("A", *brut(X, Y), x)[1:]))
print("bourrelet avant, cylindre r 2.5 puis 2.9")
for R in (2.3, 2.5, 2.7):
    for n, X, Y in (("crete", 710, 573), ("crete", 800, 560), ("crete", 900, 535), ("crete", 990, 522), ("bord bas", 800, 722), ("bord bas", 960, 685), ("creux", 760, 520), ("creux", 880, 480)):
        q = cyl("A", brut(X, Y), R); print("  r %.1f %-9s" % (R, n), None if q is None else np.round(q, 2))
