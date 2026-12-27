# -*- coding: utf-8 -*-
"""Peau du nez et bas de la porte cabine : nous a gauche (photo de la personne), le TBM 930 a droite (photo de la personne)."""
from PIL import Image, ImageDraw, ImageFont
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; I = T + "pause_2412/retour_2512/"; P = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", n)
a, b = Image.open(I + "user_1.png").convert("RGB"), Image.open(I + "930_1_profil_gauche.png").convert("RGB"); print(a.size, b.size)
R = [("Peau du nez et du capot", (290, 400, 700, 600), (220, 440, 630, 640))]
w, h = 594, 290; o = Image.new("RGB", (2 * w + 12, len(R) * (h + 34)), "white"); d = ImageDraw.Draw(o)
for k, (nom, r, s) in enumerate(R):
    y = k * (h + 34)
    for i, (im, c, t) in enumerate(((a, r, "nous, dans le jeu"), (b, s, "TBM 930, dans le jeu"))):
        d.text((i * (w + 12) + 4, y + 4), "%s : %s" % (nom, t), font=P(18), fill="black"); o.paste(im.crop(c).resize((w, h), Image.LANCZOS), (i * (w + 12), y + 34))
o.save(T + "refonte/budget/nous_930_peau.png"); print(o.size)
