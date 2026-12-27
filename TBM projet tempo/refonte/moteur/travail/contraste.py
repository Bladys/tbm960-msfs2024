# -*- coding: utf-8 -*-
"""Agrandissement gradue + contraste local (soustraction du flou) pour lire les bords blanc sur blanc."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import numpy as np
C = "H:/TBM 980/TBM 960/TBM projet tempo/compartiment/"; O = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"
def f(im, b, k, nom, pas=20, r=14, g=3.0):
    q = Image.open(C + im).convert("RGB").crop(b); a = np.asarray(q, float); m = np.asarray(q.filter(ImageFilter.GaussianBlur(r)), float); a = np.clip(128 + (a - m) * g + (m - 128) * .35, 0, 255).astype(np.uint8)
    q = Image.fromarray(a).resize((int(q.width * k), int(q.height * k)), Image.BICUBIC); d = ImageDraw.Draw(q); F = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 13)
    for x in range((b[0] // pas + 1) * pas, b[2], pas):
        X = (x - b[0]) * k; d.line((X, 0, X, 9 if x % 100 else q.height), fill=(255, 255, 0), width=1); d.text((X + 2, 0), str(x), fill=(255, 255, 0), font=F)
    for y in range((b[1] // pas + 1) * pas, b[3], pas):
        Y = (y - b[1]) * k; d.line((0, Y, 9 if y % 100 else q.width, Y), fill=(255, 255, 0), width=1); d.text((0, Y + 1), str(y), fill=(255, 255, 0), font=F)
    q.save(O + nom); print(nom, q.size)
f("zz865d.png", (1080, 460, 1500, 840), 2.8, "k865.png")
f("zz877.png", (1330, 0, 1740, 340), 2.8, "k877.png")
f("zz874.png", (1500, 60, 1880, 420), 3.0, "k874.png")
f("zz876.png", (1400, 180, 1780, 520), 3.0, "k876.png")
