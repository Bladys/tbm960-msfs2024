# -*- coding: utf-8 -*-
"""Met cote a cote un rendu et un extrait de photo, pour comparer (usage interne, jamais montre). cote_a_cote.py sortie.png image[:x0,y0,x1,y1] ..."""
import sys; from PIL import Image
sorties = []; h = 700
for a in sys.argv[2:]:
    f, _, r = a.replace("H:/", "H|/").partition(":"); im = Image.open(f.replace("H|/", "H:/")).convert("RGB")
    if r: im = im.crop([int(v) for v in r.split(",")])
    sorties.append(im.resize((round(im.width * h / im.height), h), Image.LANCZOS))
W = Image.new("RGB", (sum(i.width for i in sorties) + 8 * (len(sorties) - 1), h), (120, 30, 30)); x = 0
for i in sorties: W.paste(i, (x, 0)); x += i.width + 8
if W.width > 2000: W = W.resize((2000, round(h * 2000 / W.width)), Image.LANCZOS)
W.save(sys.argv[1]); print(W.size)
