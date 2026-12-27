# -*- coding: utf-8 -*-
"""Bride du haut : coin droit descendant (F), avant du bras gauche (T), bas de la face avant."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from t71 import brut
np.set_printoptions(precision=2, suppress=True); q = "F:2.0,28.2,2.6:1400:-90"; t = "T:2.0,28.8,2.0:1500:0"; b = "B:2.2,28.0,2.6:1400:-90"
S.CAMS = S.charge("sym")
print("coin droit de la bride, F, a Z suppose", [(p, z, S.sur("F", brut(q, *p), "Z", z)) for p, z in (((680, 440), 2.75), ((684, 480), 2.7), ((684, 520), 2.6), ((670, 560), 2.8), ((640, 640), 2.8), ((660, 645), 2.8))])
print("silhouette haute du bras a droite de la bride (F)", [S.sur("F", brut(q, *p), "Z", 1.82) for p in ((690, 520), (800, 555), (980, 600))])
print("bras vu de dessus (T) : bord avant", [S.sur("T", brut(t, *p), "Y", 27.48) for p in ((790, 600), (900, 608), (980, 615), (740, 610))], "bord arriere", [S.sur("T", brut(t, *p), "Y", 27.48) for p in ((995, 320), (900, 340), (840, 360))])
print("siege du boulon d'arret T", [S.sur("T", brut(t, *p), "Y", 27.6) for p in ((770, 610), (990, 610), (780, 690), (985, 690))])
print("arete haut du bras (T)", [S.sur("T", brut(t, *p), "Y", 28.48) for p in ((800, 510), (900, 520), (990, 528))])
print("fin de la lumiere (F) : pli entre face avant de la bride et bras", [S.sur("F", brut(q, *p), "Z", 2.8) for p in ((200, 560), (400, 620), (600, 680), (100, 470))])
print("encre", [S.sur("F", brut(q, *p), "Z", 2.0) for p in ((365, 850), (585, 895))])
print("vue B : pli du bas de la bride", [S.sur("B", brut(b, *p), "X", 2.0) for p in ((120, 40), (130, 130), (125, 420), (200, 510))])
