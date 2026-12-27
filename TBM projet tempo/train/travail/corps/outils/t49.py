# -*- coding: utf-8 -*-
"""Section de la nervure : reperes cales et lignes d'essai sur la vue de face de la fonderie."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageEnhance
from tracef import VueF
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ref/"
V = VueF("F", 5.0); c = (.1, 17.5, 2.6); l = 1150; im0 = V.coupe(c, l, l).copy()
for n, x, z, coul in (("D", -.162, 2.94, (255, 0, 0)), ("G", .182, 2.90, (255, 200, 0))): V.ligne([(x, 16.23, z), (x, 18.77, z)], coul, 2)
for x, z, coul in ((-.162, 1.9, (0, 200, 255)), (.182, 1.9, (0, 255, 60))): V.ligne([(x, 16.23, z), (x, 18.77, z)], coul, 2)
im1 = V.coupe(c, l, l); w = Image.new("RGB", (1806, 900))
for i, im in enumerate((im0, im1)): w.paste(ImageEnhance.Contrast(im.rotate(-90, expand=True).resize((900, 900), Image.LANCZOS)).enhance(1.2), (i * 906, 0))
w.save(R + "w29.jpg", quality=92); print(w.size)
