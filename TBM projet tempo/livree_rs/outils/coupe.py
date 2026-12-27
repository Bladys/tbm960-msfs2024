# -*- coding: utf-8 -*-
# coupe.py entree sortie x0,y0,x1,y1 largeur
import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
im = Image.open(sys.argv[1]); b = [int(float(v)) for v in sys.argv[3].split(",")]; c = im.crop(b); L = int(sys.argv[4]) if len(sys.argv) > 4 else c.size[0]
if c.mode == "RGBA":
    f = Image.new("RGBA", c.size, (90, 140, 90, 255)); f.alpha_composite(c); c = f
c.convert("RGB").resize((L, max(1, round(L * c.size[1] / c.size[0]))), Image.LANCZOS).save(sys.argv[2], quality=93); print(im.size, c.size)
