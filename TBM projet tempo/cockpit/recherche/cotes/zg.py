# -*- coding: utf-8 -*-
"""zoom.py image x0 y0 x1 y1 facteur sortie [pas] : agrandit un morceau et pose une regle en pixels d'origine"""
import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np; G = float(sys.argv[9]) if len(sys.argv) > 9 else .6; im = Image.open(sys.argv[1]).convert("RGB"); x0, y0, x1, y1 = map(int, sys.argv[2:6]); k = float(sys.argv[6]); pas = int(sys.argv[8]) if len(sys.argv) > 8 else 10
c = im.crop((x0, y0, x1, y1)).resize((int((x1 - x0) * k), int((y1 - y0) * k)), Image.LANCZOS); q = np.asarray(c).astype(float); lo, hi = np.percentile(q, 1), np.percentile(q, 99.5); c = Image.fromarray((np.clip((q - lo) / (hi - lo + 1), 0, 1) ** G * 255).astype(np.uint8))
m = 28; o = Image.new("RGB", (c.width + m, c.height + m), "white"); o.paste(c, (m, m)); d = ImageDraw.Draw(o); f = ImageFont.load_default(11)
for x in range((x0 + pas - 1) // pas * pas, x1, pas):
    u = m + (x + .0 - x0) * k; g = (x // pas) % 5 == 0; d.line((u, m - (10 if g else 5), u, m), fill="black")
    if g: d.text((u - 9, 2), str(x), fill="black", font=f); d.line((u, m, u, o.height), fill=(255, 0, 255), width=1) if len(sys.argv) > 10 else None
for y in range((y0 + pas - 1) // pas * pas, y1, pas):
    v = m + (y + .0 - y0) * k; g = (y // pas) % 5 == 0; d.line((m - (10 if g else 5), v, m, v), fill="black")
    if g: d.text((1, v - 6), str(y), fill="black", font=f); d.line((m, v, o.width, v), fill=(255, 0, 255), width=1) if len(sys.argv) > 10 else None
o.save(sys.argv[7]); print(o.size)
