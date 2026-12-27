# -*- coding: utf-8 -*-
"""planche-contact : planche.py sortie colonnes largeur image1 image2 ...   (nom sous chaque image)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
s, nc, l = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = sys.argv[4:]; V = []
f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)
for p in L:
    i = Image.open(p).convert("RGB"); i.thumbnail((l, l)); V.append((os.path.basename(p), i))
h = max(i.height for _, i in V) + 24; n = len(V); nl = (n + nc - 1) // nc
P = Image.new("RGB", (nc * (l + 6), nl * h), (30, 30, 30)); d = ImageDraw.Draw(P)
for k, (t, i) in enumerate(V): x, y = (k % nc) * (l + 6), (k // nc) * h; P.paste(i, (x, y + 22)); d.text((x + 3, y + 2), t[:int(l / 8.5)], font=f, fill=(255, 220, 120))
P.save(s, quality=90); print(P.size)
