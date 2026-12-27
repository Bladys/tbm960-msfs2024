"""planche.py : assemble des images deja faites (aucun rendu, donc aucune place prise dans la file partagee)"""
import os
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
D = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/exterieur/"; W = D + "travail/"; T = "H:/TBM 980/TBM 960/TBM projet tempo/"; REF = T + "pause_2412/retour_2512/"
FO = lambda n, gras=True: ImageFont.truetype("C:/Windows/Fonts/%s.ttf" % ("arialbd" if gras else "arial"), n)
def ouvre(f, c=None):
    i = f if not isinstance(f, str) else Image.open(f); i = i.convert("RGB"); return i.crop(c) if c else i
def titre(i, t, n=20):
    i = i.copy(); d = ImageDraw.Draw(i); f = FO(n); b = d.textbbox((8, 5), t, font=f); d.rectangle((0, 0, b[2] + 8, b[3] + 6), fill=(0, 0, 0)); d.text((8, 5), t, font=f, fill=(255, 255, 255)); return i
def planche(lignes, sortie, large=1860, entete=None, ecart=6):
    """lignes : liste de lignes ; une ligne : liste de (image, titre). Chaque ligne est mise a la meme hauteur et a la largeur demandee."""
    L = []
    for l in lignes:
        I = [(ouvre(*x[0]) if isinstance(x[0], tuple) else ouvre(x[0]), x[1]) for x in l]; r = sum(i.size[0] / i.size[1] for i, _ in I); h = (large - ecart * (len(I) - 1)) / r; o = Image.new("RGB", (large, round(h)), "white"); x = 0
        for i, t in I:
            w = round(i.size[0] / i.size[1] * h); i = i.resize((w, round(h)), Image.LANCZOS); o.paste(titre(i, t) if t else i, (round(x), 0)); x += w + ecart
        L.append(o)
    e = 0
    if entete:
        d = ImageDraw.Draw(Image.new("RGB", (1, 1))); f = FO(22); g = FO(19, False); lig = entete.split("\n"); e = 14 + 28 * len(lig)
    H = e + sum(o.size[1] for o in L) + ecart * (len(L) - 1); P = Image.new("RGB", (large, H), "white"); y = e
    if entete:
        d = ImageDraw.Draw(P)
        for k, t in enumerate(lig): d.text((8, 7 + 28 * k), t, font=f if k == 0 else g, fill=(20, 20, 20))
    for o in L: P.paste(o, (0, y)); y += o.size[1] + ecart
    P.save(sortie); return P.size
