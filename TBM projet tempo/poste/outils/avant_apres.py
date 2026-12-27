# -*- coding: utf-8 -*-
"""Fuselage d'origine contre fuselage allege + poste dans la position dessinee, meme niveau, memes cameras : pixels qui changent. python avant_apres.py"""
import numpy as np
from PIL import Image
import vue as V, etats as E
PO = np.array([12.6, 22.3, -142.5]); C = np.array([0, 18, -125.])
DEP = {0: [("oeil", PO, V.direction(PO, -5.4, -6.7), .62), ("pylone", (9, 24, -140), (0, 3, -118), .5), ("plafond", (3, 22, -141), (0, 31, -131), .5)], 1: [("dehors 4 m", (90, 40, 10), C, .16), ("dehors 4 m cote", (165, 30, -125), C, .16)], 2: [("dehors 12 m", (260, 60, 260), C, .05)], 3: [("dehors 35 m", (700, 150, 1000), C, .02)]}
LAM = ("POSTE_ALLUMAGE_AUTO", "POSTE_ALLUMAGE_ON", "POSTE_FUEL_SEL_AUTO", "POSTE_FUEL_SEL_MAN", "POSTE_GND_FEATHER_ON")
for q, L in DEP.items():
    A = V.Poste(); A.ajoute("TBM960_FUSELAGE", q); B = E.poste(dict(E.DESSIN), niv=q, sans=LAM)
    for nom, o, vise, g in L:
        a = V.rend(A, o, vise, g, 1200, 800, "aa")[0].astype(int); b = V.rend(B, o, vise, g, 1200, 800, "ab")[0].astype(int); d = np.abs(a - b).max(2); n = (d > 24).sum(); print("niveau %d %-16s : %6d pixels sur 960000 changent (%.3f %%), ecart moyen %.3f" % (q, nom, n, n / 9600, d.mean()), flush=True)
        I = Image.new("RGB", (3600, 800)); I.paste(Image.fromarray(a.astype(np.uint8)), (0, 0)); I.paste(Image.fromarray(b.astype(np.uint8)), (1200, 0)); I.paste(Image.fromarray(np.clip(d * 4, 0, 255).astype(np.uint8)), (2400, 0)); I.resize((1800, 400)).save(V.IMG + "/s%d_%s.jpg" % (q, nom.replace(" ", "_")), quality=88)
