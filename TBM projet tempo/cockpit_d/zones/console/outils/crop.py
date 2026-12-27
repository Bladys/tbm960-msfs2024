# -*- coding: utf-8 -*-
"""crop.py photo x0 y0 x1 y1 k sortie [gamma] : recadrage avec quadrillage repere en pixels de la photo"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
C = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/cotes/"; FIC = {"D": "dash.jpg", "E": "eb656.jpg", "A": "ao7.jpg", "B": "ao8.jpg", "F": "eb653.jpg"}
n, x0, y0, x1, y1, k, out = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6]), sys.argv[7]; g = float(sys.argv[8]) if len(sys.argv) > 8 else 1.
im = Image.open(C + FIC[n] if n in FIC else n).convert("RGB").crop((x0, y0, x1, y1)); im = im.resize((int((x1 - x0) * k), int((y1 - y0) * k)), Image.LANCZOS)
if g != 1: im = Image.fromarray((255 * (np.asarray(im) / 255.) ** (1 / g)).astype(np.uint8))
d = ImageDraw.Draw(im); f = ImageFont.load_default(13); pas = next(p for p in (10, 20, 50, 100, 200, 250, 500) if p * k > 70)
for x in range((x0 // pas + 1) * pas, x1, pas): u = (x - x0) * k; d.line((u, 0, u, 8), fill="yellow"); d.text((u + 2, 0), str(x), fill="yellow", font=f); [d.line((u - 3, (y - y0) * k, u + 3, (y - y0) * k), fill="yellow") for y in range((y0 // pas + 1) * pas, y1, pas)]
for y in range((y0 // pas + 1) * pas, y1, pas): v = (y - y0) * k; d.line((0, v, 8, v), fill="yellow"); d.text((10, v - 7), str(y), fill="yellow", font=f); [d.line(((x - x0) * k, v - 3, (x - x0) * k, v + 3), fill="yellow") for x in range((x0 // pas + 1) * pas, x1, pas)]
im.save(out, quality=92); print(out, im.size)
