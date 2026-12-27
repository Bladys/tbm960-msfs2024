# -*- coding: utf-8 -*-
"""Contours des deux oreilles de l'axe chrome sur la fonderie, lus sur w69.jpg et w70.jpg."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, rayons as Ry
from t71 import brut
qA, qB, qR, qF = "A:-2.9,21.7,1.6:1250:90", "B:1.25,21.9,1.8:1000:-90", "R:-1.8,21.5,0:1700:90", "F:-1.2,21.5,2.2:1500:-90"
def T(t, v, q, L, ax, *vals):
    print(t)
    for n, a in L: print("  %-22s" % n, a, "  ".join("%s%.2f: %s" % (ax, z, np.round(getattr(Ry, "sur_" + ax)(v, *brut(q, *a), z), 2)[[i for i in range(3) if i != "xyz".index(ax)]]) for z in vals))
T("A grande oreille : contour (Y, Z)", "A", qA, [("haut", p) for p in ((410, 155), (600, 165), (700, 175), (760, 195), (820, 235), (880, 300), (920, 360), (940, 430), (938, 500), (925, 560), (895, 620), (850, 665), (800, 700), (740, 725), (640, 742), (520, 755), (430, 765))], "x", -2.9, -2.8)
T("A trou", "A", qA, [("gauche", (522, 462)), ("droite", (825, 462)), ("haut", (675, 310)), ("bas", (675, 615)), ("rondelle g", (458, 480)), ("rondelle d", (880, 480)), ("rondelle h", (660, 235)), ("rondelle b", (660, 700))], "x", -2.9)
T("A arete verticale", "A", qA, [("haut", (405, 160)), ("milieu", (412, 450)), ("bas", (430, 760))], "x", -2.9)
T("A raccords (plan X -2.2, -1.9)", "A", qA, [("bas", p) for p in ((300, 772), (240, 790), (190, 830), (165, 880), (160, 1000))] + [("haut", p) for p in ((280, 148), (200, 105), (150, 50), (120, 0))], "x", -2.4, -1.9)
T("B petite oreille : contour (Y, Z)", "B", qB, [("c", p) for p in ((565, 0), (565, 100), (550, 160), (510, 205), (420, 250), (400, 270), (300, 285), (230, 325), (180, 380), (155, 450), (152, 500), (155, 560), (180, 630), (215, 680), (260, 705), (330, 730), (420, 750), (490, 765), (530, 800), (560, 850), (568, 920), (570, 1000))], "x", 1.24, 0)
T("B trou", "B", qB, [("gauche", (212, 515)), ("droite", (448, 515)), ("haut", (338, 390)), ("bas", (338, 638))], "x", 1.24)
T("F grande oreille (X, Y)", "F", qF, [("coin haut ext", (320, 185)), ("coin haut int", (515, 250)), ("arete int bas", (420, 610)), ("coin bas ext", (215, 580)), ("conge bas", (290, 625)), ("conge bas", (310, 680)), ("ext milieu", (260, 380)), ("ouverture g haut", (508, 338)), ("ouverture g droite", (552, 440)), ("ouverture g bas", (455, 545)), ("ouverture d haut", (832, 452)), ("ouverture d gauche", (758, 510)), ("ouverture d bas", (790, 605)), ("bosse haut", (650, 440)), ("bosse", (560, 460))], "z", 3.5, 2.9, 2.2)
T("F : fleche ext", "F", qF, [("fut g bas", (280, 1000)), ("fut g", (305, 800))], "z", 0.0)
T("R grande oreille (X, Y)", "R", qR, [("coin bas", (445, 372)), ("raccord bas", (500, 350)), ("raccord bas", (530, 290)), ("raccord bas", (550, 230)), ("raccord bas", (575, 150)), ("coin haut", (358, 705)), ("raccord haut", (388, 745)), ("raccord haut", (390, 800)), ("raccord haut", (365, 880)), ("ext milieu", (402, 540)), ("arete arr haut", (365, 640)), ("arete arr", (420, 690)), ("arete arr", (500, 370))], "z", 1.2, 0.0)
