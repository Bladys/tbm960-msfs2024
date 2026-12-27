# -*- coding: utf-8 -*-
"""Planche avant / apres de la zone sieges, et cote a cote avec la photo cible du joueur.
python avant_apres.py [prefixe des images d'apres]     -> avant_apres.jpg et cible_et_nous.jpg"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None; ICI = os.path.dirname(os.path.abspath(__file__)); I = os.path.join(ICI, "images"); P = sys.argv[1] if len(sys.argv) > 1 else "apres"; T = os.path.dirname(os.path.dirname(ICI)); L, H = 900, 658
try: F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 24)
except OSError: F = ImageFont.load_default()
V = [("cible", "Même cadrage que la photo cible"), ("coin", "Coin avant de l'assise, à 40 cm"), ("assis", "Passager arrière assis, vers l'avant"), ("allee", "Debout dans l'allée, vers les sièges arrière"), ("dos", "Arrière des dossiers, vu du poste"), ("porte", "Joueur debout à la porte ouverte")]


def case(o, f, x, y, titre):
    if os.path.exists(f): im = Image.open(f).convert("RGB"); k = max(L / im.width, H / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); a, b = (im.width - L) // 2, (im.height - H) // 2; o.paste(im.crop((a, b, a + L, b + H)), (x, y))
    d = ImageDraw.Draw(o); w = d.textlength(titre, font=F); d.rectangle((x, y, x + w + 20, y + 36), fill=(15, 15, 18)); d.text((x + 10, y + 1), titre, fill=(245, 225, 120), font=F)


W = [(n, t) for n, t in V if os.path.exists(os.path.join(I, "%s_%s.png" % (P, n)))]; O = Image.new("RGB", (2 * L + 10, len(W) * (H + 10)), "white")
for i, (n, t) in enumerate(W): case(O, os.path.join(I, "avant_%s.png" % n), 0, i * (H + 10), "AVANT (0.7.0) : " + t); case(O, os.path.join(I, "%s_%s.png" % (P, n)), L + 10, i * (H + 10), "APRÈS : " + t)
O.save(os.path.join(ICI, "avant_apres.jpg"), quality=90); print("avant_apres.jpg", O.size, [n for n, _ in W])
O = Image.new("RGB", (2 * L + 10, H), "white"); case(O, os.path.join(T, "pause_2412", "retour_2512", "cible_10_qualite_des_sieges.png"), 0, 0, "La photo du joueur (la qualité voulue)"); case(O, os.path.join(I, "%s_cible.png" % P), L + 10, 0, "Notre siège intermédiaire, même cadrage"); O.save(os.path.join(ICI, "cible_et_nous.jpg"), quality=92); print("cible_et_nous.jpg")
