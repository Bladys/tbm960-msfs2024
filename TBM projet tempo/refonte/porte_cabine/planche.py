# -*- coding: utf-8 -*-
"""Assemble des rendus. python planche.py <sortie.jpg> <colonnes> <largeur> image image ...   (noms sans dossier ni .png : cherches dans images/)"""
import sys, os
from PIL import Image, ImageDraw
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images") + "/"; s, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = []
for n in sys.argv[4:]:
    p = n if os.path.exists(n) else d + n + ".png"
    if not os.path.exists(p): print("absente", n); continue
    im = Image.open(p).convert("RGB"); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((6, 4), os.path.basename(n), fill=(255, 60, 60)); I.append(im)
L = [I[i:i + c] for i in range(0, len(I), c)]; S = Image.new("RGB", (c * (w + 6), sum(max(x.height for x in r) + 6 for r in L)), (40, 40, 40)); y = 0
for r in L:
    for k, x in enumerate(r): S.paste(x, (k * (w + 6), y))
    y += max(x.height for x in r) + 6
S.save(s if os.sep in s or "/" in s else d + s, quality=90); print(s, S.size)
