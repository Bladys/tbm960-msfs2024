# -*- coding: utf-8 -*-
"""Agrandissement gradue d'une image de la video : graduations en pixels de l'image d'origine."""
import sys
from PIL import Image, ImageDraw, ImageFont
C = "H:/TBM 980/TBM 960/TBM projet tempo/compartiment/"; O = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"
def gradue(f, b, k, nom, pas=20):
    im = Image.open(f if ":" in f else C + f).convert("RGB").crop(b); im = im.resize((int(im.width * k), int(im.height * k)), Image.BICUBIC); d = ImageDraw.Draw(im); F = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 13)
    for x in range((b[0] // pas + 1) * pas, b[2], pas):
        X = (x - b[0]) * k; d.line((X, 0, X, 9 if x % 100 else im.height), fill=(255, 255, 0) if x % 100 else (255, 255, 0, 80), width=1); d.text((X + 2, 0), str(x), fill=(255, 255, 0), font=F)
    for y in range((b[1] // pas + 1) * pas, b[3], pas):
        Y = (y - b[1]) * k; d.line((0, Y, 9 if y % 100 else im.width, Y), fill=(255, 255, 0), width=1); d.text((0, Y + 1), str(y), fill=(255, 255, 0), font=F)
    im.save(O + nom); print(nom, im.size)
if __name__ == "__main__":
    a = sys.argv; gradue(a[1], tuple(int(v) for v in a[2].split(",")), float(a[3]), a[4], int(a[5]) if len(a) > 5 else 20)
