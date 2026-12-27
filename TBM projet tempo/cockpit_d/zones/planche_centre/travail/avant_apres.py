# -*- coding: utf-8 -*-
"""avant_apres.py : range les images du dernier passage dans sortie/images et fabrique les paires avant (24/12) / apres (25/12)."""
import os, sys, shutil
from PIL import Image, ImageDraw, ImageFont
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/"; A = Z + "travail/livraison_2325/images/planche_centre_%s.png"; B = Z + "travail/images/%s_f.png"; S = Z + "sortie/images/"
F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 26); PAIRES = {"gmc": "plaque d'immatriculation en plexiglas", "hs": "anneau clair du bouton HOMESAFE", "log": "logement de la tablette : coins plus ronds, plancher nervuré", "photoN": "même vue que la photo 04a", "oeil": "vue du pilote", "md": "instrument de secours"}
noms = sys.argv[1:] or list(PAIRES)
for n in noms:
    if not os.path.exists(B % n): print("manque", B % n); continue
    a, b = Image.open(A % n).convert("RGB"), Image.open(B % n).convert("RGB")
    if n in ("gmc", "hs", "log", "photoN"):
        W = Image.new("RGB", (a.width, a.height + b.height + 100), (24, 26, 30)); d = ImageDraw.Draw(W); d.text((16, 7), "Avant, 24/12 : " + PAIRES[n], font=F, fill=(230, 230, 230)); W.paste(a, (0, 48)); d.text((16, 57 + a.height), "Après, 25/12 : " + PAIRES[n], font=F, fill=(230, 230, 230)); W.paste(b, (0, 100 + a.height)); W.save(S + "avant_apres_%s.jpg" % n, quality=90)
    t = S + "planche_centre_%s.png" % n; shutil.copyfile(B % n, t + ".neuf"); os.replace(t + ".neuf", t); print("range", n, a.size, b.size)
