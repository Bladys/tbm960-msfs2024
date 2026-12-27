# -*- coding: utf-8 -*-
"""Vraie image a gauche, modele a droite, meme rectangle de la meme image de la video.   python cote_bc.py <sortie.jpg> <dossier des rendus r_v...png> 934@x0:y0:x1:y1@nom ... [haut=700] [clair=.6 : eclaircit les deux de la meme facon] [autre=<second dossier de rendus>]
Vraies images : reference seulement, jamais copiees dans une texture."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); H = int(O.get("haut", 700)); g = float(O.get("clair", 1)); L = []; f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 20)
eclaire = lambda im: Image.fromarray((255 * (np.asarray(im.convert("RGB")) / 255.0) ** g).astype("uint8"))
for q in A[2:]:
    a = q.split("@"); ph = Image.open(T + "outils/video_moteur/v%s.png" % a[0]).convert("RGB")
    if len(a) > 1: ph = ph.crop(tuple(int(x) for x in a[1].split(":")))
    R = [("vrai 960, video " + a[0], ph)] + [(nom, Image.open(os.path.join(d, "r_v%s.png" % "_".join([a[0]] + a[2:])))) for nom, d in ([("avant", O["autre"])] if "autre" in O else []) + [("modele", A[1])]]
    L.append([(n, eclaire(i.resize((round(i.width * H / i.height), H), Image.LANCZOS))) for n, i in R])
W = max(sum(i.width + 10 for _, i in l) for l in L); S = Image.new("RGB", (W, (H + 30) * len(L)), "white"); d = ImageDraw.Draw(S)
for k, l in enumerate(L):
    x = 0
    for n, i in l: S.paste(i, (x, k * (H + 30) + 28)); d.text((x + 6, k * (H + 30) + 2), n, fill="black", font=f); x += i.width + 10
if S.width > 2400: S = S.resize((2400, round(S.height * 2400 / S.width)), Image.LANCZOS)
S.save(A[0], quality=92); print(A[0], S.size)
