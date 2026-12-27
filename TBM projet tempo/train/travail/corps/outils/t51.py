# -*- coding: utf-8 -*-
"""Pied de la nervure vu de gauche (B) et de droite (A) sur la fonderie demontee, avec des lignes de Z constant."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageEnhance
from tracef import VueF
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ref/"; L = []
for k, s, rot in (("B", 1, 90), ("A", -1, -90)):
    V = VueF(k, 5.0); c = (s * .2, 17.5, 2.2); l = 1100; L.append(ImageEnhance.Brightness(V.coupe(c, l, l).rotate(rot, expand=True)).enhance(1.9).resize((900, 900), Image.LANCZOS))
    for z, col in ((2.92, (255, 0, 0)), (2.3, (0, 255, 60)), (1.85, (0, 200, 255))): V.ligne([(s * .19, 16.23, z), (s * .19, 18.77, z)], col, 2)
    for y in (18.05, 16.40): V.cercle_x(s * .19, y, 2.70, .135, (255, 255, 0))
    L.append(ImageEnhance.Brightness(V.coupe(c, l, l).rotate(rot, expand=True)).enhance(1.9).resize((900, 900), Image.LANCZOS))
w = Image.new("RGB", (1806, 1806))
for i, im in enumerate(L): w.paste(im, ((i % 2) * 906, (i // 2) * 906))
w.save(R + "w30.jpg", quality=92); print(w.size)
