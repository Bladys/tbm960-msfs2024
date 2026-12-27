# -*- coding: utf-8 -*-
"""Nervure sur la photo officielle (sans phare) : gros plan nu, puis avec la nervure K et le second bossage de la fiche."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageEnhance
from trace import Vue
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ref/"
V = Vue("gar_haut", 6.0); q = V.px(np.array([(.1, 17.4, 2.4)]))[0]; im0 = V.im.copy()
for x in (-.21, .21): V.ligne([(x, 16.2, 2.92), (x, 18.75, 2.92)], (255, 60, 60), 1)
for x in (.53, .79): V.ligne([(x, 17.14, 2.5), (x, 18.56, 2.5)], (0, 255, 60), 1)
for y in (17.92, 16.40): V.ligne([(-.6, y, 2.6), (.6, y, 2.6)], (255, 255, 0), 1)
r = 700; b = [int(q[0] - r), int(q[1] - r), int(q[0] + r), int(q[1] + r)]; L = [im0.crop(b), V.im.crop(b)]; w = Image.new("RGB", (1806, 900))
for i, im in enumerate(L): w.paste(ImageEnhance.Contrast(im.resize((900, 900), Image.LANCZOS)).enhance(1.4), (i * 906, 0))
w.save(R + "w26.jpg", quality=92); print(q, V.im.size, w.size)
