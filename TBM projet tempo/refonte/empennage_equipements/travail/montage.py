# -*- coding: utf-8 -*-
"""planche avant / après / vrai avion.  montage.py <dossier images> <sortie.jpg> <prefixe avant> <prefixe après> vue[:photo] vue[:photo] ...   (photo : chemin d'une image déjà cadrée, facultatif)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
D, S, A, B = sys.argv[1:5]; V = [v.split("::") for v in sys.argv[5:]]; L, H, T = 760, 507, 30; F = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 20)


def cadre(f):
    c = Image.new("RGB", (L, H), (30, 32, 36))
    if f and os.path.exists(f):
        i = Image.open(f).convert("RGB"); r = min(L / i.width, H / i.height); i = i.resize((max(1, round(i.width * r)), max(1, round(i.height * r))), Image.LANCZOS); c.paste(i, ((L - i.width) // 2, (H - i.height) // 2))
    return c


photos = any(len(v) > 1 for v in V); n = 3 if photos else 2; P = Image.new("RGB", (n * L + (n + 1) * 8, T + len(V) * (H + T + 8)), (236, 236, 232)); d = ImageDraw.Draw(P)
for i, t in enumerate(("Avant", "Après", "Vrai avion")[:n]): d.text((8 + i * (L + 8) + 4, 4), t, font=F, fill=(20, 20, 22))
for k, v in enumerate(V):
    y = T + k * (H + T + 8)
    for i, f in enumerate([os.path.join(D, "%s_%s.png" % (A, v[0])), os.path.join(D, "%s_%s.png" % (B, v[0])), v[1] if len(v) > 1 else None][:n]): P.paste(cadre(f), (8 + i * (L + 8), y))
    d.text((12, y + H + 3), v[2] if len(v) > 2 else v[0].replace("_", " "), font=F, fill=(20, 20, 22))
P.save(S, quality=86); print(P.size, os.path.getsize(S))
