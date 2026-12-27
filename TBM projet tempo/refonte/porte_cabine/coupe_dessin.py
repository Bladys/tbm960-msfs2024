# -*- coding: utf-8 -*-
"""python coupe_dessin.py coupe.json image.png x0,x1,v0,v1 [largeur]"""
import sys, json, numpy as np
from PIL import Image, ImageDraw
S = json.load(open(sys.argv[1])); x0, x1, v0, v1 = map(float, sys.argv[3].split(",")); L = int(sys.argv[4]) if len(sys.argv) > 4 else 1000; ech = L / (x1 - x0); HH = int((v1 - v0) * ech); C = [(200, 0, 0), (0, 90, 200), (0, 140, 0), (200, 120, 0), (130, 0, 160), (0, 150, 150), (90, 90, 90), (230, 60, 160), (120, 80, 20), (0, 0, 0)]
n = len(S); col = min(n, 3); im = Image.new("RGB", (L * col, HH * ((n + col - 1) // col)), (255, 255, 255)); D = ImageDraw.Draw(im)
for j, (coupe, R) in enumerate(S.items()):
    ox, oy = L * (j % col), HH * (j // col); X = lambda p: (ox + (p[0] - x0) * ech, oy + HH - (p[1] - v0) * ech); dans = lambda p: x0 <= p[0] <= x1 and v0 <= p[1] <= v1
    for g in np.arange(np.ceil(x0 * 2) / 2, x1, .5): D.line([X((g, v0)), X((g, v1))], fill=(230, 230, 230) if g % 1 else (195, 195, 195)); D.text((X((g, v1))[0] + 2, oy + 2), "%g" % g, fill=(120, 120, 120))
    for g in np.arange(np.ceil(v0 * 2) / 2, v1, .5): D.line([X((x0, g)), X((x1, g))], fill=(230, 230, 230) if g % 1 else (195, 195, 195)); D.text((ox + 2, X((x0, g))[1] - 11), "%g" % g, fill=(120, 120, 120))
    for i, (nom, Q) in enumerate(R.items()):
        for p, q in Q:
            if dans(p) or dans(q): D.line([X(p), X(q)], fill=C[i % len(C)], width=2)
        D.text((ox + L - 190, oy + 16 + 13 * i), nom, fill=C[i % len(C)])
    D.text((ox + L // 2, oy + 16), coupe, fill=(255, 0, 0)); D.rectangle([ox, oy, ox + L - 1, oy + HH - 1], outline=(0, 0, 0))
im.save(sys.argv[2]); print(sys.argv[2], im.size)
