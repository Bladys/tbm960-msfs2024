# -*- coding: utf-8 -*-
"""clarte de la couronne de la roue avant par rapport a la fourche blanche, chez nous et sur le film du 960 de 2025 (lumiere lineaire)"""
from PIL import Image, ImageDraw
import numpy as np
A = Image.open("cmp_roue_avant.jpg").convert("RGB"); a = np.asarray(A) / 255.; lin = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); Y = lin @ np.array([.2126, .7152, .0722]); d = ImageDraw.Draw(A)
def m(n, L, coul):
    v = np.concatenate([Y[y0:y1, x0:x1].ravel() for x0, y0, x1, y1 in L]); [d.rectangle(b, outline=coul, width=3) for b in L]; print("%-26s mediane %.3f (10 %% %.3f, 90 %% %.3f)" % (n, np.median(v), *np.percentile(v, (10, 90)))); return np.median(v)
f = m("nous, fourche", [(628, 300, 668, 380)], (255, 0, 0)); c = m("nous, couronne", [(444, 520, 462, 570), (672, 520, 694, 580), (500, 620, 525, 636)], (0, 255, 0)); k = m("nous, creux", [(484, 505, 494, 545)], (0, 255, 255)); print("couronne / fourche %.2f, creux / fourche %.2f" % (c / f, k / f))
f = m("960, fourche", [(1690, 200, 1770, 330)], (255, 0, 0)); c = m("960, couronne", [(1408, 420, 1450, 520), (1838, 470, 1880, 560), (1560, 690, 1700, 715)], (0, 255, 0)); k = m("960, creux", [(1500, 460, 1525, 520), (1760, 470, 1780, 500)], (0, 255, 255)); print("couronne / fourche %.2f, creux / fourche %.2f" % (c / f, k / f)); A.save("travail/jante_av_zones.jpg", quality=88)
