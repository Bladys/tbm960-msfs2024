# -*- coding: utf-8 -*-
"""dessine les coupes de section.py : dessine.py entree.json sortie.png colonnes largeur"""
import sys, json, colorsys
from PIL import Image, ImageDraw, ImageFont
d = json.load(open(sys.argv[1])); nc = int(sys.argv[3]); W = int(sys.argv[4]); (u0, u1), (v0, v1) = d["u"], d["v"]; k = W / (u1 - u0); H = int((v1 - v0) * k); n = len(d["S"]); R = (n + nc - 1) // nc; im = Image.new("RGB", (nc * (W + 6), R * (H + 6)), "white"); dr = ImageDraw.Draw(im); noms = sorted({l["nom"] for s in d["S"] for l in s["L"]})
F = ImageFont.load_default(); MOI = [q for q in noms if q.startswith(("PORTE_", "PUITS_"))]; AUT = [q for q in noms if q not in MOI]
C = {q: tuple(int(255 * c) for c in colorsys.hsv_to_rgb(i / max(1, len(MOI)) * .8, 1, .85)) for i, q in enumerate(MOI)}; C.update({q: tuple(int(255 * c) for c in colorsys.hsv_to_rgb(.55 + .4 * i / max(1, len(AUT)), .35 + .3 * (i % 2), .45 + .15 * (i % 3))) for i, q in enumerate(AUT)})
for i, s in enumerate(d["S"]):
    ox, oy = (i % nc) * (W + 6), (i // nc) * (H + 6); T = Image.new("RGB", (W, H), "white"); t = ImageDraw.Draw(T); f = lambda p: ((p[0] - u0) * k, (v1 - p[1]) * k)
    for g in range(int(u0), int(u1) + 1): t.line([f((g, v0)), f((g, v1))], fill=(225, 225, 225)); t.text(f((g, v0 + 12 / k)), str(g), fill=(120, 120, 120), font=F)
    for g in range(int(v0), int(v1) + 1): t.line([f((u0, g)), f((u1, g))], fill=(225, 225, 225)); t.text((2, f((0, g))[1]), str(g), fill=(120, 120, 120), font=F)
    y = 14
    for l in s["L"]:
        for a, b in l["seg"]: t.line([f(a), f(b)], fill=C[l["nom"]], width=2)
        t.text((W - 170, y), l["nom"], fill=C[l["nom"]], font=F); y += 11
    t.text((4, 2), "%s  %s=%.2f" % (s["etat"], d["axe"], s["val"]), fill=(0, 0, 0), font=F); im.paste(T, (ox, oy))
im.save(sys.argv[2]); print(im.size)
