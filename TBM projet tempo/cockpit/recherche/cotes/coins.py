# -*- coding: utf-8 -*-
"""coins.py sortie facteur demi "img:x,y:nom" ... : planche de petites loupes avec regle en pixels"""
import sys
from PIL import Image, ImageDraw, ImageFont
out, k, h = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = sys.argv[4:]; f = ImageFont.load_default(12); T = []
for s in L:
    n, xy, nom = s.split(":"); x, y = map(float, xy.split(",")); im = Image.open("pim/img%s_0.png" % n).convert("RGB"); x0, y0 = int(x) - h, int(y) - h
    c = im.crop((x0, y0, x0 + 2 * h, y0 + 2 * h)).resize((2 * h * k, 2 * h * k), Image.BICUBIC); o = Image.new("RGB", (c.width + 26, c.height + 30), "white"); o.paste(c, (26, 30)); d = ImageDraw.Draw(o); d.text((26, 0), "%s %s" % (n, nom), fill="red", font=f)
    for i in range(0, 2 * h, 1):
        u = 26 + i * k; g = (x0 + i) % 5 == 0; d.line((u, 30 - (8 if g else 3), u, 30), fill="black"); v = 30 + i * k; g2 = (y0 + i) % 5 == 0; d.line((26 - (8 if g2 else 3), v, 26, v), fill="black")
        if g: d.text((u - 8, 11), str(x0 + i), fill="black", font=f)
        if g2: d.text((0, v - 7), str(y0 + i), fill="black", font=f)
    T.append(o)
W = max(1, 1560 // (T[0].width + 6)); H = (len(T) + W - 1) // W; S = Image.new("RGB", (W * (T[0].width + 6), H * (T[0].height + 6)), (255, 255, 200))
for i, t in enumerate(T): S.paste(t, ((i % W) * (t.width + 6), (i // W) * (t.height + 6)))
S.save(out); print(S.size)
