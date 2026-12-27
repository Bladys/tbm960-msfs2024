# -*- coding: utf-8 -*-
"""Planche avant / apres lisible par tous : une ligne par vue, le vrai avion, l'ancien modele, le nouveau.
python planche.py <sortie.jpg> <titre> <largeur d'une image> "<legende>;<image 1>;<image 2>;<image 3>[;x0,y0,x1,y1 en part de l'image]" ...      titres des colonnes : COLONNES="a|b|c" """
import sys, os
from PIL import Image, ImageDraw, ImageFont
S, TITRE, L = sys.argv[1], sys.argv[2], int(sys.argv[3]); LIG = [a.split(";") for a in sys.argv[4:]]; COL = os.environ.get("COLONNES", "Le vrai TBM 960 (vidéo)|Avant (version 0.7.0)|Après (refonte)").split("|")
P = lambda n, g=False: ImageFont.truetype(r"C:\Windows\Fonts\%s" % ("arialbd.ttf" if g else "arial.ttf"), n); M = 14; h0 = int(L * .085); R = []
for l in LIG:
    n = len(COL); ims = [Image.open(f).convert("RGB") for f in l[1:1 + n]]; c = [float(x) for x in l[1 + n].split(",")] if len(l) > 1 + n else (0, 0, 1, 1); ims = [i.crop((int(c[0] * i.width), int(c[1] * i.height), int(c[2] * i.width), int(c[3] * i.height))) for i in ims]; h = int(L * ims[0].height / ims[0].width); R.append((l[0], [i.resize((L, h), Image.LANCZOS) for i in ims], h))
W = Image.new("RGB", (len(COL) * (L + M) + M, int(h0 * 2.5) + sum(h + h0 + M for _, _, h in R)), (250, 250, 248)); d = ImageDraw.Draw(W); d.text((M, int(h0 * .25)), TITRE, font=P(int(h0 * .72), True), fill=(20, 20, 20)); y = int(h0 * 1.3)
for i, c in enumerate(COL): d.text((M + i * (L + M) + L / 2, y + h0 * .45), c, font=P(int(h0 * .52), True), fill=(30, 60, 120), anchor="mm")
y += h0
for t, ims, h in R:
    d.text((M, y + h0 * .5), t, font=P(int(h0 * .46)), fill=(60, 60, 60), anchor="lm"); y += h0
    for i, im in enumerate(ims): W.paste(im, (M + i * (L + M), y))
    y += h + M
W.save(S, quality=90); print(S, W.size)
