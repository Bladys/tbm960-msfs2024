# -*- coding: utf-8 -*-
"""planche avant / apres, lisible par quelqu'un qui n'est pas du metier. usage : python avant_apres.py <dossier avant> <dossier apres> <sortie.jpg> nom[:x0,y0,x1,y1]=titre ...      (cadre en fraction de l'image, facultatif)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
AV, AP, S = sys.argv[1:4]; L = []; W = 900
f = lambda t, g=False: ImageFont.truetype("C:/Windows/Fonts/%s.ttf" % ("segoeuib" if g else "segoeui"), t)
for a in sys.argv[4:]:
    n, t = a.split("=", 1); n, _, c = n.partition(":"); c = [float(v) for v in c.split(",")] if c else (0, 0, 1, 1); I = []
    for d in (AV, AP):
        i = Image.open(os.path.join(d, n + ".png")).convert("RGB"); i = i.crop((int(c[0] * i.width), int(c[1] * i.height), int(c[2] * i.width), int(c[3] * i.height))); I.append(i.resize((W, int(W * i.height / i.width)), Image.LANCZOS))
    L.append((t, I))
H = 90 + sum(56 + max(i.height for i in I) for _, I in L); P = Image.new("RGB", (2 * W + 60, H), (248, 248, 246)); D = ImageDraw.Draw(P); D.text((20, 22), "AVANT (version 0.7.0)", font=f(34, 1), fill=(150, 40, 30)); D.text((W + 40, 22), "APRÈS (refonte des ailes)", font=f(34, 1), fill=(20, 100, 50)); y = 84
for t, I in L:
    D.text((20, y + 6), t, font=f(27), fill=(30, 30, 30)); y += 50
    for k, i in enumerate(I): P.paste(i, (20 + k * (W + 20), y))
    y += max(i.height for i in I) + 6
P.save(S, quality=88); print(S, P.size)
