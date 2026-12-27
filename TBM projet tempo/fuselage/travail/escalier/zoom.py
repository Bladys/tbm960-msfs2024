# -*- coding: utf-8 -*-
"""agrandit un morceau de photo avec une regle dans les pixels d'origine : zoom.py image x0 y0 x1 y1 echelle sortie [ox oy k]  (ox, oy, k : pixel image -> pixel photo d'origine = ox + px / k)"""
import sys
from PIL import Image, ImageDraw
a = sys.argv; im = Image.open(a[1]).convert("RGB"); x0, y0, x1, y1 = (float(v) for v in a[2:6]); e = float(a[6]); ox, oy, k = (float(v) for v in a[8:11]) if len(a) > 10 else (0, 0, 1)
# x0.. en pixels d'origine
c = im.crop((int((x0 - ox) * k), int((y0 - oy) * k), int((x1 - ox) * k), int((y1 - oy) * k))); c = c.resize((int(c.width * e), int(c.height * e)), Image.LANCZOS); d = ImageDraw.Draw(c)
pas = 50 if (x1 - x0) > 300 else 20 if (x1 - x0) > 120 else 10
import math
v = math.ceil(x0 / pas) * pas
while v < x1: X = (v - x0) * k * e; d.line([(X, 0), (X, 9)], fill=(255, 0, 255), width=1); d.text((X + 2, 0), "%d" % v, fill=(255, 0, 255)); v += pas
v = math.ceil(y0 / pas) * pas
while v < y1: Y = (v - y0) * k * e; d.line([(0, Y), (9, Y)], fill=(255, 0, 255), width=1); d.text((2, Y + 1), "%d" % v, fill=(255, 0, 255)); v += pas
c.save(a[7], quality=92); print(c.size)
