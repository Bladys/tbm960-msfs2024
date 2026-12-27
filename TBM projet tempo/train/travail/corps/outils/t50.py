# -*- coding: utf-8 -*-
"""Le second bossage est-il le flanc gauche de la nervure ? Projette l'arete avant et le pied du flanc sur la photo officielle."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageEnhance
from trace import Vue, Photo
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ref/"
V = Vue("gar_haut", 6.0); q = V.px(np.array([(.1, 17.4, 2.4)]))[0]; im0 = V.im.copy(); P = Photo("gar_haut"); C, _ = P.rayon(10, 10); print("camera T", C.round(2))
for x, z, c in ((-.21, 2.92, (255, 60, 60)), (.21, 2.92, (255, 60, 60)), (.21, 1.95, (0, 255, 60)), (-.21, 1.95, (0, 200, 255))): V.ligne([(x, 16.2, z), (x, 18.75, z)], c, 1)
for y in (18.05, 16.40): V.cercle_x(.21, y, 2.70, .135, (255, 255, 0))
r = 700; b = [int(q[0] - r), int(q[1] - r), int(q[0] + r), int(q[1] + r)]; w = Image.new("RGB", (1806, 900))
for i, im in enumerate((im0.crop(b), V.im.crop(b))): w.paste(ImageEnhance.Contrast(im.resize((900, 900), Image.LANCZOS)).enhance(1.4), (i * 906, 0))
w.save(R + "w26.jpg", quality=92)
