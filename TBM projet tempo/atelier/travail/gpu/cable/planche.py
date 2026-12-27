# -*- coding: utf-8 -*-
"""assemble plusieurs rendus : python planche.py sortie.png colonnes largeur img1 img2 ..."""
import sys
from PIL import Image, ImageDraw
S, c, l = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = []
for f in sys.argv[4:]: i = Image.open(f).convert("RGB"); i = i.resize((l, round(i.height * l / i.width)), Image.LANCZOS); ImageDraw.Draw(i).text((8, 6), f.replace("\\", "/").split("/")[-1][:-4], fill=(255, 255, 60)); I.append(i)
R = [I[k:k + c] for k in range(0, len(I), c)]; H = [max(i.height for i in r) for r in R]; P = Image.new("RGB", (c * l, sum(H))); y = 0
for r, h in zip(R, H):
    for k, i in enumerate(r): P.paste(i, (k * l, y))
    y += h
P.save(S); print(S, P.size)
