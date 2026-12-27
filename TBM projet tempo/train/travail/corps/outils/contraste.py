# -*- coding: utf-8 -*-
"""Agrandissement a contraste local pousse : contraste.py sortie.jpg "vue:x,y,z:largeur:rot[:lo:hi]" ... ; lo-hi = plage de gris etalee sur toute l'echelle."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from t71 import case
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/ref/"
L = []
for q in sys.argv[2:]:
    p = q.split(":"); k, V, x0, y0, l, rot = case(":".join(p[:4])); im = V.im.crop((x0, y0, x0 + l, y0 + l)).rotate(rot, expand=True).resize((1000, 1000), Image.LANCZOS); g = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(2))).astype(float)
    lo, hi = (float(p[4]), float(p[5])) if len(p) > 5 else (np.percentile(g, 40), np.percentile(g, 99)); e = np.clip((g - lo) / (hi - lo), 0, 1); im2 = Image.fromarray((e * 255).astype(np.uint8)).convert("RGB")
    for w in (im, im2):
        d = ImageDraw.Draw(w)
        for t in range(100, 1000, 100): d.line([(t, 0), (t, 8)], fill=(255, 0, 0)); d.line([(0, t), (8, t)], fill=(255, 0, 0)); d.text((t + 2, 0), str(t), fill=(255, 0, 0)); d.text((10, t - 6), str(t), fill=(255, 0, 0))
    print(q, "plage %.0f-%.0f" % (lo, hi)); L += [im, im2]
w = Image.new("RGB", (2010, 1005 * (len(L) // 2)))
for i, im in enumerate(L): w.paste(im, ((i % 2) * 1005, (i // 2) * 1005))
w.save(D + sys.argv[1], quality=92)
