# -*- coding: utf-8 -*-
"""Bossage a gauche de la nervure sur la fonderie demontee : vue de face et vue de gauche."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageEnhance
from tracef import VueF
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ref/"; L = []
for k, c, l in (("F", (.3, 17.5, 2.6), 520), ("B", (.6, 17.5, 2.2), 620)):
    V = VueF(k, 4.0); L.append(V.coupe(c, l, l).copy())
    for x in (.53, .79): V.ligne([(x, 17.14, 2.5), (x, 18.56, 2.5)], (0, 255, 60), 1)
    for x in (-.21, .21): V.ligne([(x, 16.2, 2.92), (x, 18.75, 2.92)], (255, 60, 60), 1)
    for y in (17.92, 16.40): V.ligne([(-.6, y, 2.6), (.6, y, 2.6)], (255, 255, 0), 1)
    L.append(V.coupe(c, l, l))
w = Image.new("RGB", (1806, 1806))
for i, im in enumerate(L): w.paste(ImageEnhance.Contrast(im.resize((900, 900), Image.LANCZOS)).enhance(1.25), ((i % 2) * 906, (i // 2) * 906))
w.save(R + "w28.jpg", quality=92); print(w.size)
