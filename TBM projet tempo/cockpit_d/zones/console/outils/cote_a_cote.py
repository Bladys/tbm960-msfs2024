# -*- coding: utf-8 -*-
"""cote_a_cote.py nom... : photo redressee | rendu | contours du rendu sur la photo"""
import sys, numpy as np
from PIL import Image, ImageFilter
for n in sys.argv[1:]:
    a = Image.open("../brouillon/ph_%s.jpg" % n).convert("RGB"); b = Image.open("../brouillon/rd_%s.png" % n).convert("RGB").resize(a.size, Image.LANCZOS); g = np.asarray(b.convert("L").filter(ImageFilter.GaussianBlur(1.2)), float); e = np.hypot(np.gradient(g, axis=0), np.gradient(g, axis=1)); c = np.asarray(a, float).copy(); m = e > max(5., np.percentile(e, 93)); c[m] = (0, 255, 90); w = Image.fromarray(np.concatenate([np.asarray(a), np.asarray(b), c.astype(np.uint8)], 1)); k = 2560 / w.width; w = w.resize((2560, int(w.height * k)), Image.LANCZOS) if k < 1 else w; w.save("../brouillon/cc_%s.jpg" % n, quality=90); print(n, w.size)
