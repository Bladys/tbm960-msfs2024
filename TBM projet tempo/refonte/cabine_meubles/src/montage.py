# -*- coding: utf-8 -*-
"""Planche d'images cote a cote : montage.py <sortie.jpg> largeur=900 colonnes=2 titre="..." image1.png "legende 1" image2.png "legende 2" ...      une legende « - » laisse l'image sans texte"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
A = sys.argv[1:]; O = dict(x.split("=", 1) for x in A if x.split("=", 1)[0] in ("largeur", "colonnes", "titre", "cadre")); A = [x for x in A if x.split("=", 1)[0] not in O]; S, L = A[0], A[1:]
w, n = int(O.get("largeur", 900)), int(O.get("colonnes", 2)); f = lambda t: ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", t); C = []
for p, t in zip(L[::2], L[1::2]):
    im = Image.open(p).convert("RGB")
    if "cadre" in O: x0, y0, x1, y1 = (float(v) for v in O["cadre"].split(",")); im = im.crop((round(x0 * im.width), round(y0 * im.height), round(x1 * im.width), round(y1 * im.height)))
    h = round(im.height * w / im.width); c = Image.new("RGB", (w, h + 34), (24, 25, 27)); c.paste(im.resize((w, h), Image.LANCZOS), (0, 34)); ImageDraw.Draw(c).text((10, 6), "" if t == "-" else t, font=f(17), fill=(236, 236, 232)); C.append(c)
R = [C[i:i + n] for i in range(0, len(C), n)]; e = 44 if O.get("titre") else 0; H = e + sum(max(c.height for c in r) + 8 for r in R); P = Image.new("RGB", (n * w + (n - 1) * 8, H), (12, 12, 13)); y = e
if e: ImageDraw.Draw(P).text((12, 8), O["titre"], font=f(22), fill=(255, 255, 255))
for r in R:
    for i, c in enumerate(r): P.paste(c, (i * (w + 8), y))
    y += max(c.height for c in r) + 8
P.save(S, quality=88); print(S, P.size, os.path.getsize(S))
