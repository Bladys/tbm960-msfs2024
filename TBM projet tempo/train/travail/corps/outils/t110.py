# -*- coding: utf-8 -*-
"""Lumiere de la poche : image lissee, contraste etire et courbes d'egale clarte. t110.py sortie.jpg "vue:x,y,z:largeur:rot:bas:haut" ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from t71 import case, D
def ima(q):
    *b, lo, hi = q.split(":"); q0 = ":".join(b); k, V, x0, y0, l, rot = case(q0); im = V.im.crop((x0, y0, x0 + l, y0 + l)).convert("L").filter(ImageFilter.GaussianBlur(7)).rotate(rot, expand=True).resize((1000, 1000), Image.LANCZOS)
    a = np.clip((np.asarray(im).astype(float) - float(lo)) / (float(hi) - float(lo)), 0, 1); n = np.floor(a * 14); e = (np.abs(np.diff(n, axis=0, prepend=n[:1])) + np.abs(np.diff(n, axis=1, prepend=n[:, :1]))) > 0
    rgb = np.stack([a * 255] * 3, 2); rgb[e] = (60, 90, 255); w = Image.fromarray(rgb.astype(np.uint8)); d = ImageDraw.Draw(w)
    for g in range(100, 1000, 100): d.line([(g, 0), (g, 8)], fill=(255, 0, 0)); d.line([(0, g), (8, g)], fill=(255, 0, 0)); d.text((g + 2, 0), str(g), fill=(255, 0, 0)); d.text((10, g - 6), str(g), fill=(255, 0, 0))
    d.text((20, 20), q, fill=(255, 0, 0)); return w
L = [ima(q) for q in sys.argv[2:]]; w = Image.new("RGB", (1000 * len(L), 1000))
for i, a in enumerate(L): w.paste(a, (1000 * i, 0))
w.save(D + sys.argv[1], quality=93); print(w.size)
