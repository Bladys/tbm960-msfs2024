# -*- coding: utf-8 -*-
"""Met cote a cote une photo calee et les rendus du meme point de vue.   python cote.py <sortie.jpg> <photo calee, par exemple ho_cabine, ou chemin d'une image> <rendu.png> [autre rendu ou image...] [cadre=x0,y0,x1,y1 en fractions] [haut=900]
Une photo calee s'ouvre par son nom court (T/fuselage/vues_fus/<nom>.jpg) ; image de la video du moteur : v854, v877, v874... (refonte/outils/video_moteur). Photos : reference de forme et de matiere seulement, jamais recopiees dans une texture."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); H = int(O.get("haut", 900)); L = []
for a in A[1:]:
    v = os.path.join(T, "refonte", "outils", "video_moteur", a + ".png"); p = a if os.path.exists(a) else v if os.path.exists(v) else os.path.join(T, "fuselage", "vues_fus", a + ".jpg"); im = Image.open(p).convert("RGB")
    if "cadre" in O: x0, y0, x1, y1 = (float(v) for v in O["cadre"].split(",")); im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
    L.append((os.path.basename(p), im.resize((max(1, round(im.width * H / im.height)), H), Image.LANCZOS)))
S = Image.new("RGB", (sum(i.width for _, i in L) + 12 * (len(L) - 1), H + 30), "white"); x = 0; d = ImageDraw.Draw(S); f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 20)
for n, i in L: S.paste(i, (x, 30)); d.text((x + 6, 2), n, fill="black", font=f); x += i.width + 12
if S.width > 2600: S = S.resize((2600, round(S.height * 2600 / S.width)), Image.LANCZOS)
S.save(A[0], quality=92); print(A[0], S.size)
