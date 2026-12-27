# -*- coding: utf-8 -*-
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo
A = Photo("7b222a")
for z in (1.6, 1.2, .9): print("dessus de boite a Z", z, [tuple(A.sur(u, v, "Z", z)[:2].round(2)) for u, v in ((885, 592), (915, 593), (930, 594), (942, 602))])
for z in (1.2, .3, -.72): print("flanc de boite a Z", z, [tuple(A.sur(u, v, "Z", z)[:2].round(2)) for u, v in ((942, 620), (944, 700), (947, 800), (948, 880))])
print("trou de vis (Z 2.0) ", [tuple(A.sur(u, v, "Z", 2.0)[:2].round(2)) for u, v in ((905, 728), (906, 755), (910, 783))])
print("trou du flanc de butee : haut, bas, gauche, droite", [(r, *A.sur(u, v, "Z", 2.38).round(2)) for r, u, v in (("h", 814, 728), ("b", 810, 756), ("g", 806, 745), ("d", 820, 736))])
print("raccord fut / boite", [tuple(A.sur(u, v, "Z", .5)[:2].round(2)) for u, v in ((868, 560), (874, 575), (880, 590))])
print("haut du dessous du coin", [tuple(A.sur(u, v, "Y", 14.63).round(2)) for u, v in ((863, 782), (902, 788), (922, 860), (933, 895))])
B = Photo("6prd11")
print("6prd11 epaule de la corne gauche, Z 2.3", [tuple(B.sur(u, v, "Z", 2.3)[:2].round(2)) for u, v in ((902, 146), (924, 160), (943, 169), (945, 194))])
print("6prd11 epaule de la corne droite, Z 2.3", [tuple(B.sur(u, v, "Z", 2.3)[:2].round(2)) for u, v in ((205, 152), (185, 156), (172, 170), (168, 185), (166, 210))])
