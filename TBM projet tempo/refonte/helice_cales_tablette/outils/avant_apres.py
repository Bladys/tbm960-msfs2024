# -*- coding: utf-8 -*-
"""Planche avant / apres : python avant_apres.py <dossier images> <sortie.jpg> <largeur d'une vignette> nom1:titre1 nom2:titre2 ...      (avant_<nom>.png a gauche, apres_<nom>.png a droite)"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
D, S, L = sys.argv[1], sys.argv[2], int(sys.argv[3]); P = [a.split(":", 1) for a in sys.argv[4:]]; fo = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 24); R = []
for n, t in P:
    p = [Image.open(os.path.join(D, "%s_%s.png" % (k, n))).convert("RGB") for k in ("avant", "apres")]; h = [round(i.height * L / i.width) for i in p]; H = max(h); im = Image.new("RGB", (2 * L + 12, H + 40), (24, 24, 26)); d = ImageDraw.Draw(im)
    for k, (i, a, hh) in enumerate(zip(p, ("avant", "après"), h)): im.paste(i.resize((L, hh), Image.LANCZOS), (k * (L + 12), 40)); d.text((k * (L + 12) + 10, 4), "%s : %s" % (a, t), font=fo, fill=(235, 235, 235))
    R.append(im)
W = max(i.width for i in R); o = Image.new("RGB", (W, sum(i.height + 10 for i in R)), (24, 24, 26)); y = 0
for i in R: o.paste(i, (0, y)); y += i.height + 10
o.save(S, quality=88); print(S, o.size)
