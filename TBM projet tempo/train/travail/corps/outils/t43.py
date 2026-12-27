# -*- coding: utf-8 -*-
"""Place du second bossage de la nervure sur les vues de face : contour projete, et gros plan nu a cote."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from trace import Vue
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ref/"
P = np.array([(.66, 17.85, 2.3)]); L = []
for n, e, m in (("7b222a", 3.0, 150), ("28kemb", 3.0, 150)):
    V = Vue(n, e); q = V.px(P)[0]; im0 = V.im.copy()
    for s in (-1, 1):
        x = .66 + s * .13; V.ligne([(x, 17.14, 2.5), (x, 18.56, 2.5)]); V.ligne([(x, 17.14, 1.9), (x, 18.56, 1.9)], (0, 160, 255))
    for x in (-.21, .21): V.ligne([(x, 16.2, 2.92), (x, 18.75, 2.92)], (255, 60, 60))
    for y in (17.92, 16.40): V.ligne([(-.6, y, 2.6), (.6, y, 2.6)], (255, 255, 0))
    r = m * e; b = [int(q[0] - r), int(q[1] - r), int(q[0] + r), int(q[1] + r)]; b = [max(0, b[0]), max(0, b[1]), min(im0.width, b[2]), min(im0.height, b[3])]; L += [im0.crop(b), V.im.crop(b)]; print(n, q / e, b)
H = [im.resize((900, int(im.height * 900 / im.width)), Image.LANCZOS) for im in L]; w = Image.new("RGB", (1806, H[0].height + H[2].height + 6))
for i, im in enumerate(H): w.paste(im, ((i % 2) * 906, (i // 2) * (H[0].height + 6)))
w.save(R + "w23.jpg", quality=92); print(w.size)
