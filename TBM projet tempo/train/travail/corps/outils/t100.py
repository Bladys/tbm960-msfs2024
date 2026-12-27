# -*- coding: utf-8 -*-
"""Tete, cameras 'sym' : encre, pastille oblongue, boulons d'arret, nervure sous la tete, plaques du dos ; ramene en hauteur a la cote K par Yk = 21.95 + (Y-21.79)*.94."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from t71 import brut
S.CAMS = S.charge("sym"); np.set_printoptions(precision=2, suppress=True); yk = lambda y: 21.95 + (y - 21.79) * .94 if y > 21.79 else y + .16 * max(0, (y - 18.0) / 3.79)
def plan(v, m, p, n): C, d = S.rayon(v, m); p, n = np.array(p, float), np.array(n, float); return C + d * ((p - C) @ n) / (d @ n)
def dit(n, P): print("  %-26s" % n, P, " Yk %.2f" % yk(P[1]))
FG, F2, R1, R2 = "F:3.0,25.6,.6:1050:-90", "F:0,27.4,2.6:1500:-90", "R:0,25.6,0.5:2300:90", "R:0,25.6,0.5:2300:90"
print("encre sur la peau avant"); [dit(n, plan("F", brut(FG, *p), (0, 24.87, .41), (0, -.894, 1))) for n, p in (("debut", (380, 215)), ("fin", (665, 280)), ("milieu", (520, 250)), ("haut 1er", (395, 205)), ("bas 1er", (388, 235)))]
print("oblong, cylindre des bras r 1.05 (approx Z 2.8)"); [dit(n, S.sur("F", brut(F2, *p), "Z", 2.80)) for n, p in (("bout g", (130, 335)), ("bout d", (430, 425)), ("bord haut", (270, 318)), ("bord bas", (290, 415)))]
print("plaque haute au dos (Z -1.84)"); [dit(n, S.cyl("R", brut(R1, *p), 1.84)) for n, p in (("coin 1", (310, 430)), ("coin 2", (658, 540)), ("coin 3", (600, 755)), ("coin 4", (250, 640)), ("tole 1", (305, 445)), ("tole 2", (655, 545)), ("tole 3", (595, 740)), ("tole 4", (255, 640)))]
print("plaque basse : bord le plus haut"); [dit(n, S.cyl("R", brut(R1, *p), 1.84)) for n, p in (("coin 1", (430, 92)), ("coin 2", (738, 178)))]
print("boulons d'arret"); [dit(n, S.sur(v, brut(q, *p), "Z", z)) for n, v, q, p, z in (("arriere gauche", "R", R1, (850, 850), .72), ("arriere droit", "R", R1, (50, 600), .72))]
print("languette derriere la tete"); [dit(n, S.cyl("R", brut(R1, *p), 2.12)) for n, p in (("bas", (345, 850)), ("bord 1", (305, 910)), ("bord 2", (398, 910)))]
