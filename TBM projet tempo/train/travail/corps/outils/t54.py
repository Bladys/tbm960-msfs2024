# -*- coding: utf-8 -*-
"""Les deux boulons du support du phare, cote droit, sur la photo du 960 : quadrillage dans le plan Z = 2,6 ; et les reperes lus au meme endroit."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from trace import Vue, Photo
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ref/"
V = Vue("7b222a", 4.0); q = V.px(np.array([(-.1, 17.2, 2.6)]))[0]; r = 560; b = [int(q[0] - r), int(q[1] - r), int(q[0] + r), int(q[1] + r)]; im0 = V.im.crop(b).copy()
for y in np.arange(15.8, 18.81, .2): V.ligne([(-1.0, y, 2.6), (.4, y, 2.6)], (0, 200, 255), 1, "%.1f" % y)
for x in np.arange(-.6, .41, .2): V.ligne([(x, 15.5, 2.6), (x, 18.9, 2.6)], (0, 255, 60), 1, "%.1f" % x)
w = Image.new("RGB", (1806, 900))
for i, im in enumerate((im0, V.im.crop(b))): w.paste(im.resize((900, 900), Image.LANCZOS), (i * 906, 0))
w.save(R + "w33.jpg", quality=92); P = Photo("7b222a"); C, d = P.rayon(500, 500); print("camera T", C.round(1), "px par pouce", np.linalg.norm(V.px([(0, 17, 2.6)]) - V.px([(0, 18, 2.6)])) / 4)
