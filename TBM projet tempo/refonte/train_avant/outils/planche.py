# -*- coding: utf-8 -*-
"""Assemble des images en une planche pour les regarder d'un coup.  planche.py sortie.jpg colonnes largeur image1[@x0,y0,x1,y1] image2 ..."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
out, nc, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = []
for a in sys.argv[4:]:
    f, _, r = a.partition("@")
    if not os.path.exists(f): print("absente :", f); continue
    im = Image.open(f).convert("RGB")
    if r: x = [float(v) for v in r.split(",")]; W, H = im.size; x = [int(x[0] * W), int(x[1] * H), int(x[2] * W), int(x[3] * H)] if max(x) <= 1 else [int(v) for v in x]; im = im.crop(x)
    im = im.resize((w, max(1, round(im.height * w / im.width))), Image.LANCZOS); d = ImageDraw.Draw(im); t = os.path.splitext(os.path.basename(f))[0]; fo = ImageFont.truetype("arial.ttf", 18); b = d.textbbox((0, 0), t, font=fo); d.rectangle((0, 0, b[2] + 8, b[3] + 6), fill=(0, 0, 0)); d.text((4, 2), t, fill=(255, 255, 0), font=fo); L.append(im)
rangs = [L[i:i + nc] for i in range(0, len(L), nc)]; H = [max(i.height for i in r) for r in rangs]; P = Image.new("RGB", (nc * w + (nc - 1) * 4, sum(H) + 4 * (len(H) - 1)), (90, 0, 90)); y = 0
for r, h in zip(rangs, H):
    for k, i in enumerate(r): P.paste(i, (k * (w + 4), y))
    y += h + 4
P.save(out, quality=88); print(out, P.size)
