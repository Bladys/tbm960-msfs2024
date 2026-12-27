# -*- coding: utf-8 -*-
"""Silhouettes des flancs sur la vue F de la fonderie (planche w80) : X lu a Z 0 et Z .3."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, rayons as Ry
from t71 import brut
q = "F:-.4,21.9,1.5:1500:-90"; e = 1000 / 662.0
for n, L in (("gauche", ((610, 190), (600, 230), (588, 280), (578, 330), (565, 385), (540, 480), (515, 565), (490, 655))), ("droite", ((225, 20), (222, 60), (215, 110), (190, 158), (110, 145), (42, 420), (105, 440), (108, 480), (110, 520), (100, 580), (80, 655)))):
    for x, y in L: print(n, (x, y), *["Z%.1f %s" % (z, np.round(np.asarray(Ry.sur_z("F", *brut(q, x * e, y * e), z)), 2)[:2]) for z in (0.0, .5, 1.5, 2.5)])
