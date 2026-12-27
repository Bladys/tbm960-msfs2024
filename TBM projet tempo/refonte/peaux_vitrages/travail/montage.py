# -*- coding: utf-8 -*-
"""Planche avant / apres : une ligne par vue. python montage.py <dossier images> <sortie.jpg> <nom=libelle;nom=libelle...> [large=900] [avant=avant_] [apres=apres_] [col=1]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
D, sortie, vues = sys.argv[1:4]; O = dict(a.split("=") for a in sys.argv[4:]); w = int(O.get("large", 900)); col = int(O.get("col", 1)); L = []
f = lambda t: ImageFont.truetype("arialbd.ttf", t)
for v in vues.split(";"):
    n, _, lib = v.partition("="); I = [Image.open(os.path.join(D, O.get(k, k + "_") + n + ".png")).convert("RGB") for k in ("avant", "apres")]; h = int(w * I[0].height / I[0].width); o = Image.new("RGB", (2 * w + 6, h + 34), (24, 24, 26)); d = ImageDraw.Draw(o); d.text((10, 6), lib or n, fill=(240, 240, 240), font=f(20))
    for i, im in enumerate(I): o.paste(im.resize((w, h), Image.LANCZOS), (i * (w + 6), 34)); d.text((i * (w + 6) + 10, 40), ("AVANT", "APRES")[i], fill=(255, 210, 0), font=f(22), stroke_width=2, stroke_fill=(0, 0, 0))
    L.append(o)
C = [L[i::col] for i in range(col)]; H = max(sum(o.height + 6 for o in c) for c in C); S = Image.new("RGB", (col * (2 * w + 12), H), (24, 24, 26))
for i, c in enumerate(C):
    y = 0
    for o in c: S.paste(o, (i * (2 * w + 12), y)); y += o.height + 6
S.save(sortie, quality=88); print(sortie, S.size, os.path.getsize(sortie) // 1024, "Ko")
