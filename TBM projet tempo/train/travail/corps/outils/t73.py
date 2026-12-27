# -*- coding: utf-8 -*-
"""Silhouettes de la jupe : rayon autour de l'axe du point de tangence, sur la photo, et celui du modele au meme rayon image."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, rayons as Ry
from t71 import brut
qA, qB, qF, qR = "A:-1.5,15.2,-1.8:760:90", "B:1.5,15.2,-1.8:760:-90", "F:-1.9,16.2,.8:760:-90", "R:-1.9,16.0,-.6:760:90"
def sil(t, q, L):
    print(t)
    for a in L:
        C, d = Ry.rayon(q[0], *brut(q, *a)); dh = np.array([d[0], d[2]]); Ch = np.array([C[0], C[2]]); s = -(Ch @ dh) / (dh @ dh); p = C + s * d; print("   px %-12s r %.2f  Y %.2f  theta %.0f   pente du rayon dY/dl %.2f" % (a, np.hypot(p[0], p[2]), p[1], np.degrees(np.arctan2(p[0], p[2])), d[1] / np.hypot(d[0], d[2])))
print("cameras (T)", {k: np.round(Ry.CAMS[k][1], 1).tolist() for k in Ry.CAMS})
sil("A arriere", qA, [(255, 120), (258, 200), (275, 270), (300, 310), (307, 400), (307, 480), (312, 560), (322, 610), (345, 665), (400, 735), (500, 795), (650, 855), (800, 885), (950, 902)])
sil("B arriere", qB, [(790, 120), (785, 260), (760, 300), (757, 400), (757, 500), (750, 580), (720, 640), (650, 700), (500, 780), (300, 832), (100, 855)])
sil("F flanc droit", qF, [(640, 0), (590, 80), (545, 150), (520, 250), (500, 320), (480, 400), (460, 470), (430, 520), (400, 560), (350, 620), (300, 670), (265, 730), (235, 780), (200, 850), (170, 980)])
sil("R flanc droit", qR, [(430, 0), (400, 80), (385, 180), (390, 260), (400, 320), (415, 380), (425, 430), (422, 500), (410, 560), (390, 620), (370, 690), (350, 760), (342, 820), (340, 880), (345, 990)])
