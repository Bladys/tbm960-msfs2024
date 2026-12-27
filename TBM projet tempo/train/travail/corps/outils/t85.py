# -*- coding: utf-8 -*-
"""Agrandissement tres contraste d'une zone claire d'une photo du 960 : t85.py sortie.jpg "vue:x,y,z:demi-largeur:bas:haut" ... (niveaux bas/haut etales en 0-255) ; a droite le rendu."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from trace import Vue
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/"; L = []
for q in sys.argv[2:]:
    n, c, demi, lo, hi = q.split(":")[:5]; c = [float(v) for v in c.split(",")]; V = Vue(n, 1.0); a, b = V.px(np.array([c, (c[0], c[1] + 1, c[2])])); u = np.hypot(*(a - b)); r = float(demi) * u
    k = [int(a[0] - r), int(a[1] - r), int(a[0] + r), int(a[1] + r)]; im = V.im.crop(k).resize((900, 900), Image.LANCZOS); R = Image.open(D + "vues/r_%s.png" % n).convert("RGB"); f = R.width / V.im.width; ren = R.crop([int(x * f) for x in k]).resize((900, 900), Image.LANCZOS)
    A = np.asarray(im.convert("L")).astype(float); im = Image.fromarray((np.clip((A - float(lo)) / (float(hi) - float(lo)), 0, 1) * 255).astype(np.uint8)).convert("RGB")
    B = np.asarray(ren.convert("L")).astype(float); m = B > 0; p, s = np.percentile(B[m], 2), np.percentile(B[m], 98); ren = Image.fromarray((np.clip((B - p) / (s - p), 0, 1) * 255).astype(np.uint8)).convert("RGB")
    for w in (im, ren):
        d = ImageDraw.Draw(w); d.text((6, 6), "%s %.0f px/in" % (n, 900 / (2 * float(demi))), fill=(255, 0, 0))
    L.append((im, ren))
w = Image.new("RGB", (1806, len(L) * 906))
for i, (x, y) in enumerate(L): w.paste(x, (0, i * 906)); w.paste(y, (906, i * 906))
w.save(D + "ref/" + sys.argv[1], quality=92); print(w.size)
