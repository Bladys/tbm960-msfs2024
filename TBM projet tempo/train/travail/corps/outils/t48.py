# -*- coding: utf-8 -*-
"""Bas de la fonderie demontee vu de face et de gauche, redresse (axe de la jambe vertical)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageEnhance
from tracef import VueF
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ref/"; L = []
for k, c, l, a in (("F", (.3, 17.6, 2.4), 1500, -90), ("B", (1.0, 17.6, 1.6), 1500, -90)):
    V = VueF(k, 3.0); im = V.coupe(c, l, l); L.append(im.copy())
    for x in (.53, .79): V.ligne([(x, 17.14, 2.5), (x, 18.56, 2.5)], (0, 255, 60), 2)
    for x in (-.21, .21): V.ligne([(x, 16.2, 2.92), (x, 18.75, 2.92)], (255, 60, 60), 2)
    L.append(V.coupe(c, l, l))
    q = V.px([(0, 15, 2), (0, 20, 2)]); print(k, q)
w = Image.new("RGB", (1806, 1806))
for i, im in enumerate(L):
    im = im.rotate(-90 if i < 2 else 90, expand=True); w.paste(ImageEnhance.Contrast(im.resize((900, 900), Image.LANCZOS)).enhance(1.2), ((i % 2) * 906, (i // 2) * 906))
w.save(R + "w28.jpg", quality=92); print(w.size)
