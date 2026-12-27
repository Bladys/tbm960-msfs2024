# -*- coding: utf-8 -*-
"""Tablette du dessus des bras : aretes avant et arriere sur la vue de dessus."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from t71 import brut
np.set_printoptions(precision=2, suppress=True); S.CAMS = S.charge("sym"); t = "T:-2.9,28.3,1.7:1300:0"
def l(q, P, y): return " ".join("(%.2f,%.2f)" % tuple(S.sur("T", brut(q, *p), "Y", y)[[0, 2]]) for p in P)
for y in (28.45, 28.6):
    print("Y", y, "droite, arete avant", l(t, [(0,600),(250,615),(500,632),(600,642),(700,665),(800,685),(990,705)], y)); print("   arete arriere", l(t, [(0,460),(200,465),(450,465),(560,450),(650,412),(700,350),(720,250),(740,180),(775,100)], y)); print("   diagonale", l(t, [(200,420),(300,330),(430,210),(650,0)], y))
print("diagonale au fond, Y 26.5", l(t, [(430,210),(500,145),(650,0)], 26.5))
