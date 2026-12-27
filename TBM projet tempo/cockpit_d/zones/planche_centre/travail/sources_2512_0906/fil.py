# -*- coding: utf-8 -*-
"""fil.py nom [zoom u0 u1 v0 v1] : fil de fer d'une forme basse vue de face (mm locaux)."""
import sys
sys.dont_write_bytecode = True
import essai as ES, construit as CN, numpy as np
from PIL import Image, ImageDraw
CN.HAUTES = False; CN.construit(); a = sys.argv[1:]
o = next(q for q in ES.OBJ if q.name == a[0]); p = o.piece; b = list(map(float, a[1:5])) if len(a) > 4 else [p.v[:, 0].min() - 3, p.v[:, 0].max() + 3, p.v[:, 1].min() - 3, p.v[:, 1].max() + 3]
k = min(1800 / (b[1] - b[0]), 1100 / (b[3] - b[2])); W, H = int((b[1] - b[0]) * k), int((b[3] - b[2]) * k); im = Image.new("RGB", (W, H), (24, 26, 30)); d = ImageDraw.Draw(im); X = lambda q: ((q[0] - b[0]) * k, H - (q[1] - b[2]) * k)
for f, m in zip(p.f, p.m): c = {"fond_joint": (90, 60, 60), "noir_mat": (90, 60, 60), "dalle_eteinte": (60, 60, 110)}.get(m, (150, 200, 150) if len(f) == 4 else (210, 180, 90)); q = [X(p.v[i]) for i in f]; d.line(q + q[:1], fill=c, width=1)
im.save(ES.ICI + "../travail/images/fil_%s.png" % a[0]); print(W, H, len(p.f), "faces", sum(len(f) == 4 for f in p.f), "quadrangles")
