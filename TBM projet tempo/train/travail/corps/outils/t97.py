# -*- coding: utf-8 -*-
"""Goussets : comme t94, pour chaque jeu de cameras, avec en plus les silhouettes de la vue arriere R (A x R, B x R)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S, t94 as T
from t71 import brut
np.set_printoptions(precision=2, suppress=True); RG, RD = "R:3.0,25.4,.4:1150:90", "R:-3.0,25.4,.4:1150:90"
SRG = [brut(RG, *p) for p in ((335, 60), (328, 200), (340, 260), (400, 360), (500, 530), (600, 690), (680, 790), (800, 880), (1000, 930))]; SRD = [brut(RD, *p) for p in ((812, 100), (800, 200), (780, 270), (745, 340), (680, 392), (500, 490), (250, 612), (200, 610), (130, 590), (0, 548))]
for nom in ("tourillons_a_K", "sym", "sym_libre"):
    S.CAMS = S.charge(nom); print("==", nom)
    for t, v, q, L, SF, P9, s in (("droite avant", "A", T.A, T.AV_A, T.SFD, T.P9G, -1), ("droite arriere", "A", T.A, T.AR_A, T.SFD, T.P9G, -1), ("droite avant x R", "A", T.A, T.AV_A, SRD, T.P9G, -1), ("droite arriere x R", "A", T.A, T.AR_A, SRD, T.P9G, -1), ("gauche avant", "B", T.B, T.AV_B, T.SFG, T.P9D, 1), ("gauche arriere", "B", T.B, T.AR_B, T.SFG, T.P9D, 1), ("gauche avant x R", "B", T.B, T.AV_B, SRG, T.P9D, 1), ("gauche arriere x R", "B", T.B, T.AR_B, SRG, T.P9D, 1)):
        o = []
        for p in L:
            R = S.coupe(v, brut(q, *p), "R" if "x R" in t else "F", SF, ("X", s * 1.6), ("X", s * 5.2)); o += ["%s(%.0f)" % (np.round(r, 2).tolist(), S.ecart(P9, S.proj("P", r)[0])[0]) for r in R]
        print("  %-20s" % t, " ".join(o))
