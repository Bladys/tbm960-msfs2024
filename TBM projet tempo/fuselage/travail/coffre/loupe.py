# agrandit un cadre de photo avec une grille graduee en pixels d'origine : loupe.py photo x0 y0 x1 y1 k sortie [pas]
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
f, x0, y0, x1, y1, k, out = sys.argv[1], *map(float, sys.argv[2:7]), sys.argv[7]; pas = float(sys.argv[8]) if len(sys.argv) > 8 else 10; cl = float(sys.argv[9]) if len(sys.argv) > 9 else 1.0
im = Image.open(f).convert("RGB").crop((int(x0), int(y0), int(x1), int(y1))); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); im = ImageEnhance.Brightness(im).enhance(cl); d = ImageDraw.Draw(im); po = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
import math
v = math.ceil(x0 / pas) * pas
while v < x1:
    X = (v - int(x0)) * k; d.line([(X, 0), (X, im.height)], fill=(0, 220, 220), width=1); d.text((X + 2, 1), "%g" % v, fill=(255, 255, 0), font=po); v += pas
v = math.ceil(y0 / pas) * pas
while v < y1:
    Y = (v - int(y0)) * k; d.line([(0, Y), (im.width, Y)], fill=(0, 220, 220), width=1); d.text((1, Y + 1), "%g" % v, fill=(255, 255, 0), font=po); v += pas
im.save(out, quality=90); print(out, im.size)
