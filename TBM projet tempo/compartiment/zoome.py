import sys
from PIL import Image, ImageDraw
# zoome.py image x0 y0 x1 y1 sortie [taille]
f, x0, y0, x1, y1, out = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6]; T = int(sys.argv[7]) if len(sys.argv) > 7 else 1600
im = Image.open(f).convert("RGB"); k = T / max(x1 - x0, y1 - y0); w, h = int((x1 - x0) * k), int((y1 - y0) * k)
a = im.transform((w, h), Image.EXTENT, (x0, y0, x1, y1), Image.BICUBIC); d = ImageDraw.Draw(a)
pas = next(p for p in (5, 10, 20, 25, 50, 100) if p * k >= 60)
import math
x = math.ceil(x0 / pas) * pas
while x < x1: X = (x - x0) * k; d.line([(X, 0), (X, 12)], fill=(255, 255, 0)); d.text((X + 2, 0), str(int(x)), fill=(255, 255, 0)); x += pas
y = math.ceil(y0 / pas) * pas
while y < y1: Y = (y - y0) * k; d.line([(0, Y), (12, Y)], fill=(255, 255, 0)); d.text((14, Y - 5), str(int(y)), fill=(255, 255, 0)); y += pas
a.save(out); print(a.size, "k", round(k, 3))
