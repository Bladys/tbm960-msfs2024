# -*- coding: utf-8 -*-
"""recadre.py sortie.jpg large colonnes image:x0,y0,x1,y1 [image:...]   (fractions 0-1 ; sans cadre = image entiere) : planche de details, agrandis au besoin"""
import sys, os
from PIL import Image, ImageDraw
s, L, C = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); V = []
for a in sys.argv[4:]:
    n, _, c = a.partition("::"); i = Image.open(n).convert("RGB"); w, h = i.size
    if c: x = [float(t) for t in c.split(",")]; i = i.crop((int(x[0] * w), int(x[1] * h), int(x[2] * w), int(x[3] * h)))
    i = i.resize((L, max(1, round(L * i.size[1] / i.size[0]))), Image.LANCZOS); V.append((os.path.basename(n) + (" " + c if c else ""), i))
R = [V[k:k + C] for k in range(0, len(V), C)]; H = [max(i.size[1] for _, i in r) + 18 for r in R]; P = Image.new("RGB", ((L + 6) * C, sum(H)), (24, 24, 24)); d = ImageDraw.Draw(P); y = 0
for r, h in zip(R, H):
    for k, (n, i) in enumerate(r): P.paste(i, (k * (L + 6), y + 18)); d.text((k * (L + 6) + 3, y + 3), n, fill=(255, 255, 255))
    y += h
P.save(s, quality=92); print(P.size)
