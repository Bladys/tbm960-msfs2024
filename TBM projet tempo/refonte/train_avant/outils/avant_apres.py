# -*- coding: utf-8 -*-
"""Planche avant / apres, lisible par quelqu'un qui n'a pas suivi le travail.  python avant_apres.py <sortie.jpg> [prefixe avant] [prefixe apres]
Meme camera des deux cotes. Une ligne par piece : a gauche le modele installe (0.7.0), a droite le nouveau."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
I = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/train_avant/images/"; sortie = sys.argv[1]; pa, pb = (sys.argv[2:] + ["avant_", "apres_"])[:2]
L = [("joueur_g", "Le train vu debout, à 1,5 m"), ("jante_g_pres", "La jante, à 30 cm"), ("phare", "Le phare, à 30 cm"), ("collier_g", "Le tableau de pression du pneu, à 30 cm"), ("galet", "Le bras à galet, à 30 cm"), ("trappe_dedans", "L'intérieur d'une trappe"), ("puits_ar", "Le logement, vu d'en dessous"), ("ferme_pres", "Les trappes fermées, vues d'en dessous")]
L = [q for q in L if os.path.exists(I + pa + q[0] + ".png") and os.path.exists(I + pb + q[0] + ".png")]; H, M, T = 620, 14, 44
def police(t):
    for f in ("segoeui.ttf", "arial.ttf"):
        try: return ImageFont.truetype(f, t)
        except OSError: pass
    return ImageFont.load_default()
def image(f): i = Image.open(f).convert("RGB"); return i.resize((round(i.width * H / i.height), H), Image.LANCZOS)
R = [(t, image(I + pa + n + ".png"), image(I + pb + n + ".png")) for n, t in L]; W = max(a.width + b.width for _, a, b in R) + 3 * M; im = Image.new("RGB", (W, 70 + len(R) * (H + T + M)), (246, 246, 244)); d = ImageDraw.Draw(im); y = 70
c = W // 2; d.text((c // 2, 20), "AVANT (version 0.7.0)", fill=(60, 60, 60), font=police(30), anchor="ma"); d.text((c + c // 2, 20), "APRÈS", fill=(20, 90, 50), font=police(30), anchor="ma")
for t, a, b in R:
    d.text((M, y + 6), t, fill=(30, 30, 30), font=police(26)); y += T; im.paste(a, (c - M // 2 - a.width, y)); im.paste(b, (c + M // 2, y)); y += H + M
im.save(sortie, quality=90); print(sortie, im.size, [n for n, _ in L])
