# -*- coding: utf-8 -*-
"""Plan du dessous de la jupe, d'apres 6prd11 : points de la photo ramenes sur un plan Y = constante."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo
A = Photo("6prd11"); C, _ = A.rayon(500, 300); print("oeil", C.round(2))
P = {"coin av droit(-X)": [(175, 268), (200, 263), (230, 261)], "bord flanc -X": [(175, 330), (177, 400)], "fond -X": [(165, 403), (182, 418), (200, 436), (215, 455)],
     "coin av gauche(+X)": [(865, 254), (890, 256), (920, 261)], "bord flanc +X": [(932, 300), (945, 345), (957, 390)], "fond +X": [(958, 402), (945, 420), (930, 440), (917, 455)],
     "bouche": [(330, 292), (300, 300), (260, 317), (230, 335), (205, 358), (195, 380), (194, 395), (198, 415), (207, 440), (810, 292), (840, 302), (870, 318), (900, 340), (920, 362), (932, 385), (934, 400), (930, 420)]}
for y in (14.40, 14.50, 14.63, 14.75):
    print("Y", y)
    for n, L in P.items():
        Q = [A.sur(u, v, "Y", y) for u, v in L]; print("   %-20s" % n, " ".join("(%.2f,%.2f)" % (q[0], q[2]) for q in Q))
    B = np.array([A.sur(u, v, "Y", y)[[0, 2]] for u, v in P["bouche"]]); M = np.c_[2 * B, np.ones(len(B))]; s = np.linalg.lstsq(M, (B ** 2).sum(1), rcond=None)[0]; r = np.sqrt(s[2] + s[0] ** 2 + s[1] ** 2); print("   cercle de la bouche : centre (%.3f, %.3f) r %.3f, ecart type %.3f" % (s[0], s[1], r, np.std(np.hypot(*(B - s[:2]).T) - r)))
