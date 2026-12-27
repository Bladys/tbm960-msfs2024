# -*- coding: utf-8 -*-
"""Longerons : silhouettes gauche et droite du fut sur la fonderie (F, R) et sur les photos du 960, ramenees a X pour un Z donne."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, rayons as Ry
from t71 import brut
qF, qR = "F:1.9,18.2,.6:900:-90", "R:1.9,18.2,-.6:900:90"
print("F gauche (px, X et Y pour Z = -.1, .37)")
for a in ((635, 0), (610, 130), (580, 230), (555, 330), (535, 430), (510, 530), (490, 600), (480, 640), (483, 750), (490, 840), (520, 880), (560, 900), (575, 950)): print("  ", a, *[np.round(Ry.sur_z("F", *brut(qF, *a), z), 2)[:2] for z in (-.1, .37)])
print("R gauche (px, X et Y pour Z = -.1, -.24, .3)")
for a in ((855, 30), (800, 230), (680, 235), (660, 270), (600, 340), (560, 420), (540, 480), (520, 540), (490, 650), (445, 820), (400, 990)): print("  ", a, *[np.round(Ry.sur_z("R", *brut(qR, *a), z), 2)[:2] for z in (-.1, -.24, .3)])
