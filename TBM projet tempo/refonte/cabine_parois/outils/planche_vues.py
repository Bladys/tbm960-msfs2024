# -*- coding: utf-8 -*-
"""Planche de comparaison : python planche_vues.py <sortie.jpg> <prefixe avant> <prefixe apres> <vues separees par des virgules> [largeur d'une vignette]
Une ligne par vue : depart | maintenant | vraie photo au meme cadrage quand elle existe. La derniere ligne montre la photo cible du joueur."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
Z = "H:/TBM 980/TBM 960/TBM projet tempo/"; I = Z + "refonte/cabine_parois/images/"; PH = Z + "cockpit_d/cabine/images/"
VRAI = {"photo02": "02_fhahf_paroi_droite.jpg", "photo04": "04_n960mr_vers_avant.jpg", "photo05": "05_n960mr_vers_arriere.jpg", "photo07": "07_n960mr_table_face.jpg", "photo01": "01_fhahf_vers_avant.jpg"}
s, a, b, vues = sys.argv[1:5]; L = int(sys.argv[5]) if len(sys.argv) > 5 else 900; F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 26); lignes = []
for v in vues.split(","):
    c = []
    for nom, f in (("avant (0.7.0)" if a == "avant" else a, I + a + "_" + v + ".png"), ("apres" if b != a else b, I + b + "_" + v + ".png"), ("vraie photo", PH + VRAI[v] if v in VRAI else "")):
        if f and os.path.exists(f):
            im = Image.open(f).convert("RGB"); im = im.resize((L, round(im.height * L / im.width)), Image.LANCZOS); d = ImageDraw.Draw(im); t = nom + ", " + v; w = d.textlength(t, font=F); d.rectangle((0, 0, w + 20, 40), fill=(0, 0, 0)); d.text((10, 3), t, font=F, fill=(255, 255, 255)); c.append(im)
    if c: h = max(i.height for i in c); R = Image.new("RGB", (3 * L + 20, h), (24, 24, 24)); [R.paste(i, (k * (L + 10), 0)) for k, i in enumerate(c)]; lignes.append(R)
if "cible" in sys.argv[6:]: im = Image.open(Z + "pause_2412/retour_2512/cible_10_qualite_des_sieges.png").convert("RGB"); im = im.resize((L, round(im.height * L / im.width)), Image.LANCZOS); lignes.append(im)
P = Image.new("RGB", (max(i.width for i in lignes), sum(i.height + 10 for i in lignes)), (24, 24, 24)); y = 0
for i in lignes: P.paste(i, (0, y)); y += i.height + 10
P.save(s, quality=88); print("planche", s, P.size)
