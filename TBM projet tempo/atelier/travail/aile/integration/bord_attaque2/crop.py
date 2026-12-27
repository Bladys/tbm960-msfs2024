# -*- coding: utf-8 -*-
"""crop.py image x0 y0 x1 y1 largeur sortie  [x0 y0 x1 y1 largeur sortie ...] : recadre et agrandit"""
import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
im = Image.open(sys.argv[1]).convert("RGB"); print(im.size); A = sys.argv[2:]
for i in range(0, len(A), 6):
    x0, y0, x1, y1, w = (float(v) for v in A[i:i + 5]); w = int(w); c = im.crop((int(x0), int(y0), int(x1), int(y1))); h = int(w * (y1 - y0) / (x1 - x0)); c.resize((w, h), Image.LANCZOS).save(A[i + 5], quality=93); print(A[i + 5], (w, h))
