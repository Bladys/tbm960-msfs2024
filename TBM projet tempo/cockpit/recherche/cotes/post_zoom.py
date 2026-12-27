# -*- coding: utf-8 -*-
"""Agrandissements gradues pour lire les places d'apres modification"""
import json
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
def crop(src, x0, y0, x1, y1, k, out, pas=20):
    im = Image.open(src).convert("RGB").crop((x0, y0, x1, y1)).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS); d = ImageDraw.Draw(im)
    for x in range((x0 // pas + 1) * pas, x1, pas): X = (x - x0) * k; d.line([(X, 0), (X, im.height)], fill=(255, 255, 0) if x % 100 == 0 else (90, 130, 90), width=1); d.text((X + 2, 1), str(x), font=F, fill=(255, 255, 0))
    for y in range((y0 // pas + 1) * pas, y1, pas): Y = (y - y0) * k; d.line([(0, Y), (im.width, Y)], fill=(255, 255, 0) if y % 100 == 0 else (90, 130, 90), width=1); d.text((2, Y + 1), str(y), font=F, fill=(0, 255, 255))
    im.save(out); print(out, im.size)
V = "../photos/brouillon/vid/V0XP_2616s.png"
print(Image.open(V).size, Image.open("pim/img640_0.png").size)
crop(V, 60, 90, 330, 400, 4, "z/post_v1.png"); crop(V, 60, 380, 460, 644, 3, "z/post_v2.png"); crop(V, 320, 60, 830, 440, 2, "z/post_v3.png")
d = json.load(open("../../faits/faits_commandes.json", encoding="utf-8"))
for e in d["elements"]:
    if e["code"] in ("DIS-038", "DIS-039", "DIS-040", "DIS-048", "DIS-049", "DIS-050", "DIS-058", "DIS-059", "DIS-068"): print(e["code"], e["gravure"], e["panneau"], e["position_relative"])
