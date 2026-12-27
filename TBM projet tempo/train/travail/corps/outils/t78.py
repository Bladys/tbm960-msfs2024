# -*- coding: utf-8 -*-
"""Bossage de la valve et patte du bras sur la fonderie : lecture de w49.jpg et w50.jpg."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, rayons as Ry
from t71 import brut
qR, qA, qB = "R:-.3,15.5,-2.4:800:90", "A:-.8,15.9,-2.2:560:90", "B:.8,15.9,-2.2:560:-90"
def cyl(v, q, R):
    C, d = Ry.rayon(v, *q); A = d[0] ** 2 + d[2] ** 2; B = 2 * (C[0] * d[0] + C[2] * d[2]); c = C[0] ** 2 + C[2] ** 2 - R * R; D = B * B - 4 * A * c
    return None if D < 0 else C + (-B - np.sqrt(D)) / 2 / A * d
print("R, plan Z = -2.54 (face du bossage) puis -2.93 (dos de la patte)")
for n, a in (("bossage droite haut", (690, 690)), ("bossage droite", (650, 500)), ("bossage gauche", (440, 480)), ("bossage gauche", (450, 600)), ("bossage gauche haut", (370, 650)), ("valve axe bas", (600, 570)), ("valve gauche", (528, 480)), ("valve droite", (665, 480)), ("coude haut", (610, 380)), ("bille", (655, 310)), ("patte bas gauche", (375, 645)), ("patte bas droite", (700, 690)), ("patte gauche", (270, 1000)), ("patte droite", (620, 1000)), ("bord de jupe", (400, 100)), ("bord de jupe", (900, 190))):
    print("  %-20s" % n, *[np.round(Ry.sur_z("R", *brut(qR, *a), z), 2)[:2] for z in (-2.54, -2.93)])
print("A, plan X = -.4 puis cylindre 2.4")
for n, a in (("bas patte arr", (350, 420)), ("bas patte", (440, 430)), ("bas patte av", (510, 440)), ("ligne", (560, 465)), ("ligne bout", (620, 490)), ("conge bossage", (560, 540)), ("conge bossage", (540, 590)), ("conge bossage", (500, 640)), ("bossage arr", (355, 500)), ("bossage bas", (365, 660)), ("chanfrein", (420, 740)), ("valve embase", (300, 550)), ("valve embase haut", (300, 430)), ("valve embase bas", (300, 665)), ("coude haut", (150, 465)), ("coude arr", (65, 560)), ("coude bas", (120, 700)), ("bout", (150, 790)), ("trou", (350, 235))):
    p = cyl("A", brut(qA, *a), 2.4); print("  %-20s" % n, np.round(Ry.sur_x("A", *brut(qA, *a), -.4), 2)[1:], np.round(Ry.sur_x("A", *brut(qA, *a), 0), 2)[1:], None if p is None else np.round(p, 2))
print("B, plan X = +.4 puis cylindre 2.4")
for n, a in (("bas patte", (640, 410)), ("bas patte av", (460, 420)), ("tache claire", (430, 390)), ("tache claire", (380, 560)), ("tache claire", (420, 700)), ("bossage arr", (655, 500)), ("bossage bas", (670, 640)), ("chanfrein", (625, 700)), ("valve haut", (730, 430)), ("valve bas", (730, 650)), ("valve arr", (768, 550)), ("coude arr", (965, 560)), ("bout", (880, 800))):
    p = cyl("B", brut(qB, *a), 2.4); print("  %-20s" % n, np.round(Ry.sur_x("B", *brut(qB, *a), .4), 2)[1:], np.round(Ry.sur_x("B", *brut(qB, *a), 0), 2)[1:], None if p is None else np.round(p, 2))
