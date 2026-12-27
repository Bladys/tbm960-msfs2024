# -*- coding: utf-8 -*-
"""quad.py image x0 y0 x1 y1 facteur sortie [pas] [gamma] [gain] : morceau agrandi avec quadrillage en pixels d'origine"""
import sys, numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
a = sys.argv; i = Image.open(a[1]).convert("RGB"); b = [int(v) for v in a[2:6]]; k = float(a[6]); pas = int(a[8]) if len(a) > 8 else 50; g = float(a[9]) if len(a) > 9 else 1; f = float(a[10]) if len(a) > 10 else 1
c = i.crop(b).resize((int((b[2]-b[0])*k), int((b[3]-b[1])*k)), Image.LANCZOS)
if g != 1 or f != 1: c = Image.fromarray((np.clip((np.asarray(c, float) / 255) ** g * f, 0, 1) * 255).astype("uint8"))
d = ImageDraw.Draw(c)
for x in range((b[0] // pas + 1) * pas, b[2], pas): X = (x - b[0]) * k; d.line([(X, 0), (X, c.height)], fill=(255, 0, 255) if x % (2 * pas) == 0 else (120, 0, 120), width=1); d.text((X + 2, 2), str(x), fill=(255, 255, 0))
for y in range((b[1] // pas + 1) * pas, b[3], pas): Y = (y - b[1]) * k; d.line([(0, Y), (c.width, Y)], fill=(255, 0, 255) if y % (2 * pas) == 0 else (120, 0, 120), width=1); d.text((2, Y + 2), str(y), fill=(255, 255, 0))
c.save(a[7], quality=93); print(a[7], c.size)
