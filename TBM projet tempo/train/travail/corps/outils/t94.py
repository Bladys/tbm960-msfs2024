# -*- coding: utf-8 -*-
"""Goussets : bord avant et bord arriere de leur dessous, par A x F et B x F, verifies sur R et sur la face du 960."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from t71 import brut
from t91 import vers_photo
np.set_printoptions(precision=2, suppress=True); FG, FD, A, B, zz = "F:3.0,25.6,.6:1050:-90", "F:-3.0,25.6,.6:1050:-90", "A:-2.6,25.4,.8:1150:90", "B:2.6,25.4,.8:1150:-90", "28kemb:0,25.0,1.0:4.6"
SFG = [brut(FG, *p) for p in ((1000, 350), (900, 355), (820, 395), (700, 465), (560, 545), (420, 615), (300, 665), (220, 720), (180, 780), (150, 870), (120, 1000))]
SFD = [brut(FD, *p) for p in ((0, 110), (100, 140), (200, 190), (240, 230), (300, 322), (400, 470), (500, 630), (560, 720), (605, 800), (630, 870), (635, 950), (620, 1000))]
AV_A = [(880, 75), (800, 165), (720, 265), (640, 355), (500, 508), (400, 618), (350, 685), (333, 740), (335, 850)]; AR_A = [(752, 100), (740, 130), (600, 288), (440, 462), (300, 640), (230, 722), (200, 790), (190, 870)]
AV_B = [(30, 48), (130, 145), (270, 285), (450, 468), (600, 610), (680, 690)]; AR_B = [(640, 640), (700, 690), (780, 760), (815, 820), (828, 900)]
P9G = [vers_photo(zz, *p) for p in ((0, 300), (60, 380), (120, 432), (180, 490), (222, 545))]; P9D = [vers_photo(zz, *p) for p in ((1000, 240), (950, 330), (900, 410), (850, 480), (812, 535))]
def tout(nom, v, q, L, SF, P9, s):
    print(nom)
    for p in L:
        m = brut(q, *p); R = S.coupe(v, m, "F", SF, ("X", s * 1.6), ("X", s * 5.0))
        for r in R: print("   ", p, "->", r, " ecart sur le 960 : %.0f px" % S.ecart(P9, S.proj("P", r)[0])[0])
if __name__ == "__main__":
    tout("droite, bord avant (A x F)", "A", A, AV_A, SFD, P9G, -1); tout("droite, bord arriere (A x F)", "A", A, AR_A, SFD, P9G, -1); tout("gauche, bord avant (B x F)", "B", B, AV_B, SFG, P9D, 1); tout("gauche, bord arriere (B x F)", "B", B, AR_B, SFG, P9D, 1)
    print("silhouette du 960 a Z donne"); 
    for n, L in (("droite", P9G), ("gauche", P9D)): print("  ", n, [[np.round(S.sur("P", m, "Z", z), 2).tolist() for z in (-.3, .3, 1.0)] for m in L])
    print("bague creme haute (r 1.86)", {n: S.cyl("P", vers_photo("28kemb:0,25.2,1.9:2.2", *p), 1.86) for n, p in (("haut milieu", (500, 677)), ("bas milieu", (480, 768)), ("haut g", (100, 765)), ("haut d", (900, 760)))})
