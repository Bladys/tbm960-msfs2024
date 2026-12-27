# -*- coding: utf-8 -*-
"""Planche contact : une vignette par commande et par position. python planche.py <groupe> ..."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
import vue as V, etats as E, commandes as K
PO = np.array([12.6, 22.3, -142.5])
P = {"plafond": [("TEST", 11.6), ("EXT", 9), ("INT", 5.2), ("ELEC", .5), ("MOTEUR", -4.4), ("AP", -8.5)]}


def vignette(D, oeil, vise, g, L, H, titre):
    I = Image.fromarray(V.rend(D, oeil, vise, g, L, H, "pl")[0]); d = ImageDraw.Draw(I); d.rectangle((0, 0, L, 17), fill=(0, 0, 0)); d.text((4, 2), titre, fill=(255, 255, 255), font=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 12)); return I


def planche(V_, col, fichier, L=420, H=300):
    I = Image.new("RGB", (col * L, -(-len(V_) // col) * H))
    for i, (etat, oeil, vise, g, titre) in enumerate(V_): I.paste(vignette(E.poste(**{k: v for k, v in etat.items() if k != "sans"}, sans=etat.get("sans", CACHE)), oeil, vise, g, L, H, titre), (i % col * L, i // col * H))
    I.save(V.IMG + "/" + fichier, quality=90); print(fichier, I.size)


LAMPES = ("POSTE_ALLUMAGE_AUTO", "POSTE_ALLUMAGE_ON", "POSTE_FUEL_SEL_AUTO", "POSTE_FUEL_SEL_MAN", "POSTE_GND_FEATHER_ON"); CACHE = LAMPES
