# -*- coding: utf-8 -*-
"""Planche avant / apres lisible par un non-specialiste : python avant_apres.py <prefixe apres> <sortie.jpg>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images") + "/"; pre = sys.argv[1]; W = 900; F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 26); FT = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 34)
V = [("user1", "La porte ouverte, vue par le joueur"), ("930_8", "Le dedans de la porte, vu d'en dessous"), ("930_9", "Le bas de la porte : bande grise, crochets, coins"), ("coin_ar", "Le coin arrière bas"), ("coin_av", "Le coin avant bas"), ("crochet", "Un crochet, à 30 cm"), ("chant_ar", "Le bord arrière et ses ferrures, à 30 cm"), ("pointe2", "Le dessous de la pointe portée par la porte"), ("levier", "Le levier intérieur"), ("gache", "Une gâche du seuil"), ("niche", "Le renfoncement de l'escalier et sa sangle"), ("poche", "La poche de l'accoudoir")]
L = []
for v, t in V:
    a, b = (Image.open(d + q + v + ".png").convert("RGB") for q in ("avant_", pre)); h = 640; I = []
    for im in (a, b): k = min(W / im.width, h / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); c = Image.new("RGB", (W, h), (28, 28, 30)); c.paste(im, ((W - im.width) // 2, (h - im.height) // 2)); I.append(c)
    r = Image.new("RGB", (2 * W + 10, h + 46), (28, 28, 30)); ImageDraw.Draw(r).text((12, 5), t, font=F, fill=(235, 235, 235)); r.paste(I[0], (0, 46)); r.paste(I[1], (W + 10, 46)); L.append(r)
S = Image.new("RGB", (2 * W + 10, 60 + sum(r.height + 8 for r in L)), (28, 28, 30)); D = ImageDraw.Draw(S); D.text((12, 8), "AVANT", font=FT, fill=(255, 150, 120)); D.text((W + 22, 8), "APRÈS", font=FT, fill=(140, 230, 150)); y = 60
for r in L: S.paste(r, (0, y)); y += r.height + 8
S.save(sys.argv[2], quality=88); print(S.size)
