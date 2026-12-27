# -*- coding: utf-8 -*-
"""Pli entre le fut et la jupe : contraste pousse sur la photo de face du 960 et sur la fonderie demontee, avec des cercles de Y constant."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from trace import Vue
from tracef import VueF
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ref/"
def pousse(im, a, b): A = np.asarray(im).astype(float); return Image.fromarray((np.clip((A - a) / (b - a), 0, 1) * 255).astype(np.uint8))
V = Vue("7b222a", 3.0); q = V.px(np.array([(-1.0, 16.7, 1.6)]))[0]; r = 420; b = [int(q[0] - r), int(q[1] - r), int(q[0] + r), int(q[1] + r)]; L = [pousse(V.im.crop(b), 190, 255)]
for y, ra in ((17.6, 1.84), (17.6 + .15, 1.84), (15.65 + .15, 2.35)): V.cercle(y, ra, (255, 0, 0), -90, 0)
L.append(pousse(V.im.crop(b), 190, 255)); F = VueF("F", 4.0); c = (.4, 16.9, 2.0); l = 1300; L.append(pousse(F.coupe(c, l, l), 60, 250).rotate(-90, expand=True))
for y, ra in ((17.6, 1.84), (15.65, 2.35)): F.cercle(y, ra, (255, 0, 0), -80, 80)
L.append(pousse(F.coupe(c, l, l), 60, 250).rotate(-90, expand=True)); w = Image.new("RGB", (1806, 1806))
for i, im in enumerate(L): w.paste(im.resize((900, 900), Image.LANCZOS), ((i % 2) * 906, (i // 2) * 906))
w.save(R + "w34.jpg", quality=92); print(w.size)
