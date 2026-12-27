# -*- coding: utf-8 -*-
"""Triangulation des butees sur deux photos de face."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo
A, B = Photo("6prd11"), Photo("7b222a")
for n, V in (("6prd11", A), ("7b222a", B)): print(n, "oeil", V.rayon(500, 400)[0].round(2))
PTS = {"D F1 haut": ((836.5, 144.5), (829.5, 687)), "D F1 bas": ((836, 240), (829.5, 770)), "D S1 haut": ((851.5, 143), (843, 688)), "D S1 bas": ((849, 238), (842, 767)), "D E1 haut": ((879.5, 148.5), (866.5, 690)), "D E1 bas": ((881, 243), (867.5, 770)),
       "D R1 haut": ((806, 167), (803, 706)), "D R1 bas": ((806.5, 262.5), (803, 789.5)), "D arr bas": ((833, 268), (827, 794)), "D trou": ((817, 207.5), (812, 741)), "D vis": ((926, 224), (907.5, 755)),
       "G F1 haut": ((246, 155), (315, 697)), "G F1 bas": ((245, 250), (314.5, 779)), "G S1 haut": ((232, 155), (303, 696)), "G S1 bas": ((231.5, 249), (302, 777)), "G E1 haut": ((206, 160.5), (280.5, 701)), "G E1 bas": ((203.5, 255), (279, 783)),
       "G R1 haut": ((283, 175), (348, 714)), "G R1 bas": ((281.5, 270.5), (347, 798)), "G arr bas": ((258, 278), (327, 802)), "G trou": ((268, 217), (335.5, 749))}
for n, (a, b) in PTS.items():
    C1, d1 = A.rayon(*a); C2, d2 = B.rayon(*b); M = np.stack([d1, -d2], 1); s = np.linalg.lstsq(M, C2 - C1, rcond=None)[0]; p, q = C1 + s[0] * d1, C2 + s[1] * d2
    print("%-10s stereo %s ecart %.3f | a Z 2.85 : %s %s" % (n, ((p + q) / 2).round(3), np.linalg.norm(p - q), A.sur(*a, "Z", 2.85).round(3), B.sur(*b, "Z", 2.85).round(3)))
