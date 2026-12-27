# -*- coding: utf-8 -*-
"""Contours (rainures sombres) des appareils dans D et E, au demi-pixel"""
import json, numpy as np
from droites import *
from mire import planche, centre
C = {}
def r(nom, n, coins, w=5, mode="creux", marge=.12):
    c, e, p = rect(n, coins, w, mode, marge); C.setdefault(nom, {})[n] = c.round(2).tolist(); d = np.linalg.norm(np.roll(c, -1, 0) - c, axis=1); print(nom, n, c.round(1).tolist(), "cotes px", d.round(1))
r("GDU_M", "D", [(2151.6, 1562.6), (2861.1, 1562.6), (2861.1, 2048.9), (2151.6, 2048.9)])
r("GDU_L", "D", [(1434, 1561), (2142, 1561), (2142, 2046), (1434, 2046)])
r("GDU_R", "D", [(2873, 1564), (3579, 1564), (3579, 2050), (2873, 2050)])
r("GMC", "D", [(2232, 1449), (2850, 1449), (2850, 1546), (2232, 1546)], 4)
r("MD", "D", [(1807, 1409), (2126.8, 1409), (2126.8, 1548.2), (1807, 1548.2)], 4)
r("GTC1", "D", [(2255.9, 2069.7), (2684, 2069.7), (2684, 2337), (2247, 2337)], 5)
json.dump(C, open("contours.json", "w"), indent=0)
planche([("D", np.array(p), k + str(i)) for k, d in C.items() for i, p in enumerate(d["D"])], "z/ctl_c.png")
