# -*- coding: utf-8 -*-
"""Hauteur du dessus de la boite sur les photos du 960 : contour du flanc trace pour trois hauteurs, recale sur le boulon bas du phare."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from trace import Vue, K
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ref/"; L = []
def flanc(yt, X=2.6): return [(X, 14.44, 1.16), (X, yt - .08, 1.16), (X, yt, 1.08), (X, yt, -.60), (X - .1, yt - .08, -.72), (X - .13, 15.2, -.74)]
for nom, c, r, dy in (("7b222a", (1.6, 16.4, 1.0), 260, 0), ("6prd11", (2.3, 15.8, 1.0), 260, 0), ("ydy4d3", (2.6, 16.0, .3), 60, 0), ("gar_haut", (2.0, 16.0, 1.0), 75, 0)):
    V = Vue(nom, 900 / (2 * r)); q = V.px(np.array([c]))[0]; b = [int(q[0] - 450), int(q[1] - 450), int(q[0] + 450), int(q[1] + 450)]; L.append(V.im.crop(b))
    for yt, coul in ((16.42, (0, 255, 60)), (16.65, (255, 220, 0)), (16.88, (255, 40, 40))): V.ligne(flanc(yt), coul, 2)
    for y in (16.40, 17.92):
        for x in (-.45, .45): V.cercle_x(x, y, 2.6, .16, (0, 180, 255))
    V.cercle(14.44, 2.47, (0, 255, 255), -60, 100); L.append(V.im.crop(b))
w = Image.new("RGB", (4 * 906, 2 * 906))
for i, im in enumerate(L): w.paste(im, ((i // 2) * 906, (i % 2) * 906))
w.save(D + "w36.jpg", quality=91); print(w.size)
