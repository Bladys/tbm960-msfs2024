# -*- coding: utf-8 -*-
"""Boite de la jupe sur la vue de cote ydy4d3 : contraste pousse, bords avant et arriere, dessus, et les memes traits que sur la fonderie."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageFilter
from trace import Vue, K, TR
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/ref/"
print("vues :", ", ".join(json.load(open(TR + "/vues.json")).keys()))
V = Vue("ydy4d3", 12.0); q = V.px(np.array([(2.6, 15.9, .4)]))[0]; r = 480; b = [int(q[0] - r), int(q[1] - r), int(q[0] + r), int(q[1] + r)]
def pousse(im):
    A = np.asarray(im.filter(ImageFilter.GaussianBlur(5))).astype(float); lo, hi = np.percentile(A, 2, axis=(0, 1)), np.percentile(A, 98, axis=(0, 1)); return Image.fromarray((np.clip((A - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8))
a = pousse(V.im.crop(b)); V.im = Image.new("RGB", V.im.size, (0, 0, 0)); from PIL import ImageDraw; V.d = ImageDraw.Draw(V.im)
X = 2.58
for z, c in ((.90, (255, 40, 40)), (1.03, (255, 220, 0)), (1.16, (0, 255, 60)), (-.72, (0, 255, 60)), (-.60, (255, 220, 0))): V.ligne([(X, 14.44, z), (X, 16.42, z)], c, 2)
for y, c in ((16.42, (0, 255, 60)), (16.52, (255, 220, 0)), (16.62, (255, 40, 40)), (15.21, (0, 200, 255)), (14.44, (0, 255, 255))): V.ligne([(X, y, 1.16), (X, y, -.72)], c, 2)
V.cercle(14.44, 2.45, (0, 255, 255), 0, 360); m = V.im.crop(b); s = a.copy(); s.paste(m, mask=Image.fromarray(((np.asarray(m).max(2) > 0) * 255).astype(np.uint8)))
w = Image.new("RGB", (2 * 966, 960)); w.paste(a, (0, 0)); w.paste(s, (966, 0)); w.save(D + "w37.jpg", quality=92); print(w.size)
