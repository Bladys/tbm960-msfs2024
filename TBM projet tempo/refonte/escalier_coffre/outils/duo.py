# -*- coding: utf-8 -*-
"""planche de comparaison : python duo.py sortie.jpg largeur image image ... (deux par ligne)"""
import sys
from PIL import Image
I = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/escalier_coffre/images/"; S, L = sys.argv[1], int(sys.argv[2]); P = []
for f in sys.argv[3:]:
    c = None
    if "@" in f: f, c = f.split("@")
    im = Image.open(f if ":" in f else I + f).convert("RGB")
    if c: x0, y0, x1, y1 = (float(v) for v in c.split(",")); im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
    im = im.resize((L, round(im.height * L / im.width)), Image.LANCZOS); P.append(im)
H = [max(p.height for p in P[i:i + 2]) for i in range(0, len(P), 2)]; pl = Image.new("RGB", (2 * L + 8, sum(H) + 8 * (len(H) - 1)), (255, 0, 255)); y = 0
for i, h in enumerate(H):
    for k, p in enumerate(P[2 * i:2 * i + 2]): pl.paste(p, (k * (L + 8), y))
    y += h + 8
pl.save(I + S, quality=91); print(pl.size)
