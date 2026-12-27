# -*- coding: utf-8 -*-
"""Planche des niveaux de détail : à chaque seuil, le niveau qui part et celui qui arrive, à la taille qu'ils ont alors sur un écran de 1440 lignes, puis agrandis à la même hauteur.
    python planche_niveaux.py <dossier des images n0..n4> <fichier .xml du modèle>"""
import sys, os, re
from PIL import Image, ImageDraw
D, X = sys.argv[1:3]; S = [float(a) for a in re.findall(r'minSize="([\d.]+)"', open(X, encoding="utf-8").read())]; H = 440
for v in ("PHOTO", "FOURNI_AR"):
    I = [Image.open(os.path.join(D, "n%d" % k, v + ".png")).convert("RGB") for k in range(5) if os.path.exists(os.path.join(D, "n%d" % k, v + ".png"))]; plein = .80 * I[0].height; R = []      # le groupe occupe environ 80 % de la hauteur de ces images
    for q in range(1, len(I)):
        px = S[q - 1] / 100 * 1440; k = min(1.0, px / plein); r = []
        for a in (I[q - 1], I[q]): p = a.resize((max(1, round(a.width * k)), max(1, round(a.height * k))), Image.LANCZOS); r.append(p.resize((round(a.width * H / a.height), H), Image.BICUBIC))
        g = Image.new("RGB", (r[0].width * 2 + 6, H + 20), "white"); ImageDraw.Draw(g).text((6, 4), "seuil %g %% : %.0f pixels de haut ; a gauche niveau %d, a droite niveau %d" % (S[q - 1], px, q - 1, q), fill=(0, 0, 0)); g.paste(r[0], (0, 20)); g.paste(r[1], (r[0].width + 6, 20)); R.append(g)
    o = Image.new("RGB", (R[0].width * 2 + 10, (H + 26) * ((len(R) + 1) // 2)), "white")
    for i, g in enumerate(R): o.paste(g, ((i % 2) * (g.width + 10), (i // 2) * (H + 26)))
    o.save(os.path.join(D, "niveaux_%s.png" % v)); print("ecrit", os.path.join(D, "niveaux_%s.png" % v), o.size)
    o = Image.new("RGB", (I[0].width // 2 * len(I), I[0].height // 2), "white"); [o.paste(a.resize((a.width // 2, a.height // 2), Image.LANCZOS), (i * (a.width // 2), 0)) for i, a in enumerate(I)]; o.save(os.path.join(D, "niveaux_%s_pres.png" % v))
