# -*- coding: utf-8 -*-
"""Recadrages des photos calees. usage : crop.py nom image x0 y0 x1 y1 [zoom] ; grille graduee en pixels de l'image d'origine"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
R = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/cotes/"
I = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/images/"
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/crops/"
FIC = dict(D=R + "dash.jpg", E=R + "eb656.jpg", A=R + "ao7.jpg", B=R + "ao8.jpg", C=R + "ao6.jpg", F=R + "eb653.jpg", G=R + "eb655.jpg", N=I + "08a_volant_droit_de_face.png", V=I + "08b_volant_gauche_de_face.png", K=I + "08c_corne_compensateur.png", P=I + "09a_palonniers_gauche.png", GU=I + "01d_planche_guide2025_beige.png")
def crop(nom, im, x0, y0, x1, y1, k=1.0, pas=None, eq=True, gr=True):
    A = Image.open(FIC.get(im, im)).convert("RGB"); c = A.crop((x0, y0, x1, y1)); c = c.resize((int((x1 - x0) * k), int((y1 - y0) * k)), Image.LANCZOS)
    if eq:
        m = np.asarray(c).astype(float); lo, hi = np.percentile(m, .5), np.percentile(m, 99.7); m = np.clip((m - lo) / (hi - lo), 0, 1) ** .75 * 255; c = Image.fromarray(m.astype(np.uint8))
    if gr:
        d = ImageDraw.Draw(c); f = ImageFont.load_default(12); pas = pas or max(10, round(100 / k / 50) * 50) or 50
        for x in range((x0 // pas + 1) * pas, x1, pas): u = (x - x0) * k; d.line((u, 0, u, c.size[1]), fill=(0, 255, 255) if x % (5 * pas) == 0 else (0, 110, 110), width=1); d.text((u + 2, 1), str(x), fill="yellow", font=f)
        for y in range((y0 // pas + 1) * pas, y1, pas): v = (y - y0) * k; d.line((0, v, c.size[0], v), fill=(0, 255, 255) if y % (5 * pas) == 0 else (0, 110, 110), width=1); d.text((1, v + 1), str(y), fill="yellow", font=f)
    c.save(Z + nom + ".png"); print(Z + nom + ".png", c.size)
if __name__ == "__main__":
    a = sys.argv[1:]; crop(a[0], a[1], *map(int, a[2:6]), float(a[6]) if len(a) > 6 else 1.0, gr=(len(a) < 8 or a[7] != "nu"))
