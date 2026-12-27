# -*- coding: utf-8 -*-
"""sortie/planche.jpg : images du proprietaire a gauche, notre avion a droite, memes cadrages et meme echelle (longueur ou envergure). Nos vues : travail/pl_<nom>.png (vues_planche.py)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import avion as A
Image.MAX_IMAGE_PIXELS = None
D = A.RAC + "/archive/Raystudio-TBM960-Black-Edition/"; V = D + "01_Vues_4K/"; CW, TETE, LEG, JEU = 1500, 120, 46, 20
G, DR, AV, AR, DE = V + "01_Gauche.png", V + "02_Droite.png", V + "03_Avant.png", V + "04_Arriere.png", V + "05_Dessus.png"
K, KF, KD = 3640 / 446.6, 3580 / 505., 3235 / 505.                                           # pixels par pouce : flancs, avant et arriere, dessus
LIG = [("3q", "Trois quarts avant gauche", D + "03_Sources/Livree_reference.png", (0, 0, 1765)),
       ("gauche", "Flanc gauche", G, (101, 399, 3640)), ("droite", "Flanc droit", DR, (101, 395, 3640)),
       ("avant", "Avant", AV, (62, 441, 3736)), ("arriere", "Arriere", AR, (53, 440, 3736)), ("dessus", "Dessus", DE, (220, 17, 3395)),
       ("nez_g", "Capot, cote gauche", G, (201, 1102, 150 * K)), ("nez_d", "Capot, cote droit", DR, (3641 - 150 * K, 1098, 150 * K)),
       ("derive_g", "Derive, cote gauche", G, (2508, 404, 170 * K)), ("derive_d", "Derive, cote droit", DR, (1334 - 170 * K, 400, 170 * K)),
       ("helice", "Helice", AV, (1468, 774, 1067)), ("ailette", "Ailette gauche", AV, (3430, 975, 420))]
TITRES = {"Arriere": "Arrière", "Capot, cote gauche": "Capot, côté gauche", "Capot, cote droit": "Capot, côté droit", "Derive, cote gauche": "Dérive, côté gauche", "Derive, cote droit": "Dérive, côté droit", "Helice": "Hélice"}


def police(t, gras=False): return ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if gras else "segoeui.ttf"), t)


def reference(f, u0, v0, larg, w, h):
    """decoupe a la meme echelle ; hors de l'image : couleur du fond de l'image"""
    i = Image.open(f).convert("RGB"); hh = larg * h / w; b = (round(u0), round(v0), round(u0 + larg), round(v0 + hh)); fond = tuple(int(x) for x in np.median(np.asarray(i.crop((0, 0, 60, 60))).reshape(-1, 3), 0)); o = Image.new("RGB", (b[2] - b[0], b[3] - b[1]), fond); c = (max(b[0], 0), max(b[1], 0), min(b[2], i.size[0]), min(b[3], i.size[1])); o.paste(i.crop(c), (c[0] - b[0], c[1] - b[1])); return o.resize((w, h), Image.LANCZOS)


def main():
    P = []
    for nom, t, f, (u, v, l) in LIG:
        n = A.TRAVAIL + "/pl_%s.png" % nom
        if not os.path.exists(n): print("absente :", nom); continue
        b = Image.open(n).convert("RGB"); P.append((TITRES.get(t, t), reference(f, u, v, l, *b.size), b))
    H = TETE + sum(p[2].size[1] + LEG + JEU for p in P); o = Image.new("RGB", (2 * CW + JEU * 3, H), (32, 33, 36)); d = ImageDraw.Draw(o); d.text((JEU, 22), "Livrée Raystudio N530VX", font=police(44, True), fill=(255, 255, 255)); d.text((JEU, 78), "Images de référence du propriétaire", font=police(26), fill=(200, 203, 208)); d.text((CW + 2 * JEU, 78), "Notre TBM 960, textures de la livrée", font=police(26), fill=(200, 203, 208)); y = TETE
    for t, a, b in P: d.text((JEU, y + 4), t, font=police(28, True), fill=(235, 70, 88)); o.paste(a, (JEU, y + LEG)); o.paste(b, (CW + 2 * JEU, y + LEG)); y += b.size[1] + LEG + JEU
    s = A.RAC + "/sortie/planche.jpg"; o.save(s, quality=90, subsampling=0, optimize=True); print(o.size, "%.1f Mo" % (os.path.getsize(s) / 1e6), len(P), "lignes")


if __name__ == "__main__": main()
