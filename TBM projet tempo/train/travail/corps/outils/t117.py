# -*- coding: utf-8 -*-
"""Arete gauche entre le fut et la paroi arriere (R) portee sur le cylindre r 1,82 ; lignes de la poche droite sur R et A a profondeur supposee."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from t71 import brut
np.set_printoptions(precision=2, suppress=True); S.CAMS = S.charge("sym"); coteK = lambda y: 21.95 + (y - 21.79) * .94
q = "R:2.9,26.6,.4:1500:90"; n = np.array([.745, -.667])
print("arete gauche sur le fut")
for p in ((420,60), (400,100), (370,170), (335,250), (300,340), (270,420), (245,490), (225,545), (213,600), (207,660), (207,720), (230,755)):
    for r in (1.82, 1.86):
        P = S.cyl("R", brut(q, *p), r); print("  ", p, "r", r, "X %.2f Y %.2f (K %.2f) Z %.2f" % (P[0], P[1], coteK(P[1]), P[2]), "angle depuis -Z %.0f" % np.degrees(np.arctan2(P[0], -P[2])), "d %.3f" % (P[[0, 2]] @ n), end=" |")
    print()
q = "R:2.9,26.6,.4:1500:90"
print("gauche, limite sombre / clair, Z suppose 0 et .4")
for p in ((430,150), (430,300), (430,450), (412,560), (430,640), (450,700), (600,300), (600,450), (600,560)): print("  ", p, [("X %.2f Y %.2f" % tuple(S.sur("R", brut(q, *p), "Z", z)[:2])) for z in (0, .4)])
q = "R:-2.9,26.6,.4:1500:90"
print("droite R : crete horizontale, coins de la face, haut de la face, facette")
for p in ((440,480), (520,485), (590,480), (410,440), (330,440), (440,690), (590,690), (410,740), (520,745), (590,750), (350,750), (430,800), (530,875), (590,860)): print("  ", p, [("X %.2f Y %.2f" % tuple(S.sur("R", brut(q, *p), "Z", z)[:2])) for z in (0, .7)])
