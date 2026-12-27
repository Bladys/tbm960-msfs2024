# -*- coding: utf-8 -*-
"""zoom gradue d'une photo : zoom.py image sortie x0 y0 x1 y1 facteur pas [courbes.json]"""
import sys, json
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
im = Image.open(sys.argv[1]).convert("RGB"); x0, y0, x1, y1, f, pas = map(float, sys.argv[3:9]); c = im.crop((int(x0), int(y0), int(x1), int(y1))).resize((int((x1 - x0) * f), int((y1 - y0) * f)), Image.BICUBIC); d = ImageDraw.Draw(c)
x = (x0 // pas + 1) * pas
while x < x1: d.line([((x - x0) * f, 0), ((x - x0) * f, 8)], fill="red"); d.text(((x - x0) * f + 2, 8), "%g" % x, fill="red"); x += pas
y = (y0 // pas + 1) * pas
while y < y1: d.line([(0, (y - y0) * f), (8, (y - y0) * f)], fill="red"); d.text((10, (y - y0) * f - 6), "%g" % y, fill="red"); y += pas
if len(sys.argv) > 9:
    for L, col in json.load(open(sys.argv[9])): d.line([((x - x0) * f, (y - y0) * f) for x, y in L], fill=col, width=1)
c.save(sys.argv[2])
