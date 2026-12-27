# -*- coding: utf-8 -*-
"""Embase de la nervure du phare sur la fonderie : contour lu sur w62.jpg (F, B) et w63.jpg (A, F haut)."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, rayons as Ry
from t71 import brut
qF, qB, qA, qG = "F:-.2,16.6,2.6:900:-90", "B:.2,16.6,2.6:900:-90", "A:-.2,16.6,2.6:900:90", "F:-.2,18.2,2.6:900:-90"
def T(t, v, q, L, ax, *vals):
    print(t)
    for n, a in L: print("  %-26s" % n, a, "  ".join("%s%.2f: %s" % (ax, z, np.round(getattr(Ry, "sur_" + ax)(v, *brut(q, *a), z), 2)) for z in vals))
T("F : aretes de la nervure (Z 2.95-3.03)", "F", qF, [("droite haut", (620, 0)), ("droite bas", (478, 600)), ("gauche haut", (740, 0)), ("gauche bas", (600, 600))], "z", 2.95, 3.03)
T("F : trait clair exterieur", "F", qF, [("haut", (830, 0)), ("milieu", (760, 250)), ("bas", (715, 450)), ("bas", (690, 560)), ("bas", (672, 640))], "z", 2.2, 2.35, 2.5)
T("F : bas de l'embase", "F", qF, [("eclat droit", (285, 685)), ("eclat droit bas", (320, 718)), ("eclat", (390, 690)), ("eclat noir", (400, 605)), ("blanc", (440, 700)), ("blanc", (500, 705)), ("blanc", (580, 690)), ("eclat gauche", (640, 705)), ("eclat gauche", (672, 640))], "z", 2.35, 2.5)
T("F : ombre du cote droit", "F", qF, [("haut", (430, 0)), ("milieu", (380, 300)), ("bas", (330, 600))], "z", 2.0, 2.2)
T("F haut : coin haut", "F", qG, [("pointe droite", (522, 370)), ("crete ombre", (430, 450)), ("creux", (465, 340)), ("trait gauche haut", (640, 395)), ("trait ext haut", (700, 430)), ("ombre haut", (560, 330)), ("ombre droite", (720, 380))], "z", 2.2, 2.6, 2.95)
T("B : contour (X=.17)", "B", qB, [("coin haut av", (383, 65)), ("coin haut", (450, 35)), ("coin haut arr", (540, 40)), ("face av", (380, 200)), ("face av", (382, 470)), ("bas", (400, 590)), ("bas", (440, 625)), ("bas", (500, 640)), ("bas arr", (525, 672)), ("joint embase", (548, 300)), ("joint embase", (562, 560)), ("bord embase", (570, 300)), ("bord embase", (585, 560)), ("bord embase haut", (565, 100))], "x", .17, .47)
T("B : profil avant de l'embase", "B", qB, [("p", (535, 690)), ("p", (532, 750)), ("p", (528, 800)), ("p", (500, 880)), ("p", (490, 940)), ("eclat noir haut", (610, 650)), ("eclat noir bas", (615, 775))], "x", 0, .2, .45)
T("A : contour (X=-.22)", "A", qA, [("joint embase", (412, 100)), ("joint embase", (415, 400)), ("joint embase", (430, 600)), ("joint embase", (455, 680)), ("bord ext", (380, 200)), ("bord ext", (385, 500)), ("bord ext", (400, 650)), ("pointe", (465, 700)), ("p", (455, 760)), ("p", (455, 820)), ("p", (490, 870)), ("p", (500, 950))], "x", -.22, -.47)
