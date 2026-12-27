# -*- coding: utf-8 -*-
"""planche.py sortie colonnes largeur image1 image2 ... : planche contact avec les noms"""
import sys, os
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
o, n, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); F = sys.argv[4:]; T = []
for f in F:
    im = Image.open(f).convert("RGB"); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((6, 4), os.path.basename(f), fill=(255, 60, 60)); T.append(im)
L = [T[i:i + n] for i in range(0, len(T), n)]; H = [max(i.height for i in l) for l in L]; P = Image.new("RGB", (n * (w + 6), sum(H) + 6 * len(H)), (30, 30, 30)); y = 0
for l, h in zip(L, H):
    for k, i in enumerate(l): P.paste(i, (k * (w + 6), y))
    y += h + 6
P.save(o, quality=90); print(o, P.size)
