# -*- coding: utf-8 -*-
"""coupe et agrandit une partie d'une photo : loupe.py photo sortie x0 y0 x1 y1 [taille] [contraste]   (coordonnees en pixels de la photo ; sans coordonnees : photo entiere reduite)"""
import sys
from PIL import Image, ImageOps, ImageEnhance
Image.MAX_IMAGE_PIXELS = None
a = sys.argv[1:]; i = Image.open(a[0]).convert("RGB"); print(i.size)
t = 1500; c = 1.0
if len(a) >= 6:
    i = i.crop(tuple(int(float(v)) for v in a[2:6])); t = int(a[6]) if len(a) > 6 else t; c = float(a[7]) if len(a) > 7 else c
elif len(a) > 2: t = int(a[2])
k = t / max(i.size); i = i.resize((max(1, round(i.width * k)), max(1, round(i.height * k))), Image.LANCZOS)
if c > 1: i = ImageOps.autocontrast(i, cutoff=.5); i = ImageEnhance.Contrast(i).enhance(c)
i.save(a[1], quality=92)
