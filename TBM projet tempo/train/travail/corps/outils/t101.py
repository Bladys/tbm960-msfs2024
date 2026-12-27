# -*- coding: utf-8 -*-
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from t91 import vers_photo
S.CAMS = S.charge("sym"); np.set_printoptions(precision=2, suppress=True); z = "7b222a:-.3,17.2,2.6:1.4"
for n, L in (("bas", ((530, 665), (545, 680), (528, 690), (560, 662), (515, 650))), ("haut", ((530, 90), (548, 95), (555, 100), (537, 115), (562, 102), (520, 75)))):
    print(n, [S.sur("P", vers_photo(z, *p), "Z", 2.92) for p in L])
print("bord gauche de la nervure", [S.sur("P", vers_photo(z, 528, y), "Z", 2.92) for y in (200, 500, 800)], "joint support", [S.sur("P", vers_photo(z, 688, y), "Z", 2.92) for y in (200, 500, 800)])
print("rondelles, centre a Z 2.60", [S.sur("P", vers_photo(z, 520, y), "Z", 2.60) for y in (157, 735)], "filets, X des bouts", [S.sur("P", vers_photo(z, x, y), "Z", 2.60) for x, y in ((390, 150), (385, 735), (440, 150), (505, 150))])
print("bas de la nervure : taches et fin des ombres", [S.sur("P", vers_photo(z, x, y), "Z", 2.45) for x, y in ((460, 960), (690, 878), (710, 965))])
