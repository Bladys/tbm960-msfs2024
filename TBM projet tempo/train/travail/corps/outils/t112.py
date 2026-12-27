# -*- coding: utf-8 -*-
"""Bossages des boulons d'arret, vus de dessus (Y suppose = axe du boulon 27,6) et vus de cote (A, B)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from t71 import brut, image
from PIL import Image
np.set_printoptions(precision=2, suppress=True); S.CAMS = S.charge("sym")
def l(q, P, y=27.6): return " ".join("(%.2f,%.2f)" % tuple(S.sur(q[0], brut(q, *p), "Y", y)[[0, 2]]) for p in P)
a, b, c, d = "T:3.8,27.6,2.7:560:0", "T:3.8,27.6,.8:560:0", "T:-3.8,27.6,2.8:560:0", "T:-3.8,27.6,.8:560:0"
print("gauche avant : base", l(a, [(290,430),(780,490),(820,490)]), "bout", l(a, [(290,620),(750,650),(500,665)]))
print("gauche arriere : base", l(b, [(860,595),(250,430)]), "epaule", l(b, [(800,480),(240,410)]), "bague", l(b, [(250,370),(660,440),(450,430)]), "bout", l(b, [(300,345),(640,385)]))
print("droite avant : fut", l(c, [(100,570),(900,640)]), "rondelle", l(c, [(290,640),(750,660),(500,695)]))
print("droite arriere : fut", l(d, [(50,465),(180,475)]), "bague", l(d, [(220,440),(790,490)]), "ecrou", l(d, [(330,410),(690,425),(500,400),(500,450)]))
L = [("A:-3.8,27.5,2.4:620:90", 1.0), ("B:3.8,27.5,2.4:620:-90", .8), ("A:-3.8,27.5,1.0:620:90", 1.4), ("B:3.8,27.5,1.0:620:-90", 1.6)]
w = Image.new("RGB", (2000, 2000))
for i, (q, g) in enumerate(L): w.paste(image(q, 1000, g), (1000 * (i % 2), 1000 * (i // 2)))
w.save(S.REF + "w139.jpg", quality=93)
