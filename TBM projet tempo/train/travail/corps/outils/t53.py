# -*- coding: utf-8 -*-
"""Bas de la nervure et du support du phare sur la photo de face du 960 : quadrillage en pouces dans le plan Z = 2,92."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from trace import Vue
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ref/"
V = Vue("7b222a", 5.0); q = V.px(np.array([(0, 16.75, 2.92)]))[0]; r = 420; b = [int(q[0] - r), int(q[1] - r), int(q[0] + r), int(q[1] + r)]; im0 = V.im.crop(b).copy()
for y in np.arange(15.6, 18.0, .2): V.ligne([(-.6, y, 2.92), (.9, y, 2.92)], (0, 200, 255), 1, "%.1f" % y)
for x in np.arange(-.4, .81, .2): V.ligne([(x, 15.5, 2.92), (x, 18, 2.92)], (0, 255, 60), 1, "%.1f" % x)
w = Image.new("RGB", (1806, 900))
for i, im in enumerate((im0, V.im.crop(b))): w.paste(im.resize((900, 900), Image.LANCZOS), (i * 906, 0))
w.save(R + "w32.jpg", quality=92); print(w.size)
