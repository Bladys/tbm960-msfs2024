# -*- coding: utf-8 -*-
"""Etiquettes du module bas, redessinees : pression du pneu, reference peinte sur le bras."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PPP, SUR = 300, 3                                 # points par pouce ; surechantillonnage
BLANC = (228, 228, 227)                           # peinture du train (train_blanc) : le fond d'une inscription peinte se confond avec la piece
POLICES = "C:/Windows/Fonts/"


def _police(nom, h):
    """Police dont les capitales ont h pixels de haut."""
    f = ImageFont.truetype(POLICES + nom, 200); b = f.getbbox("H"); return ImageFont.truetype(POLICES + nom, max(6, round(200 * h / (b[3] - b[1]))))


def _toile(l, h, fond): return Image.new("RGB", (round(l * PPP * SUR), round(h * PPP * SUR)), fond)
def _finit(im, dossier, nom): im.resize((im.width // SUR, im.height // SUR), Image.LANCZOS).save(os.path.join(dossier, nom + ".png"))


def _ligne(d, x, y, t, f, c, large=None):
    """Texte cale a gauche en x, centre en hauteur sur y ; large : largeur imposee (espacement des lettres)."""
    w = d.textlength(t, font=f); e = 0 if large is None else (large - w) / max(1, len(t) - 1)
    for q in t:
        d.text((x, y), q, font=f, fill=c, anchor="lm"); x += d.textlength(q, font=f) + e


def pression(dossier):
    l, h = 1.93, .93; im = _toile(l, h, (236, 236, 233)); d = ImageDraw.Draw(im); u = PPP * SUR; n = (24, 24, 26)
    d.rounded_rectangle((.02 * u, .02 * u, im.width - .02 * u, im.height - .02 * u), .05 * u, outline=(150, 150, 148), width=round(.006 * u))
    f = _police("arialbd.ttf", .105 * u)
    _ligne(d, .10 * u, .20 * u, "NOSE LANDING GEAR", f, n, 1.70 * u); _ligne(d, .10 * u, .465 * u, "TIRE PRESSURE : 6,5 bar", f, n, 1.73 * u); _ligne(d, 1.24 * u, .73 * u, "94 psi", f, n, .56 * u)
    _finit(im, dossier, "bas_pression")


def reference(dossier):
    """Reference ecrite au feutre violet noir sur le bras de fourche : chiffres droits et serres, places comme sur la photo [P]."""
    l, h = 1.04, .17; im = _toile(l, h, (227, 227, 226)); u = PPP * SUR; f = _police("Inkfree.ttf", .145 * u); r = np.random.default_rng(3); m = Image.new("L", im.size, 0)
    for c, x in zip("22590-000-02", (.040, .107, .181, .272, .357, .436, .504, .566, .640, .696, .753, .855)):
        g = Image.new("L", im.size, 0); x = (x + .07) * u; ImageDraw.Draw(g).text((x, (h / 2 + r.normal(0, .003)) * u), c, font=f, fill=255, anchor="mm", stroke_width=round(.0055 * u), stroke_fill=255); g = g.transform(g.size, Image.AFFINE, (1 / .78, 0, x - x / .78, 0, 1, 0), Image.BICUBIC).rotate(r.normal(0, 2.5), Image.BICUBIC, center=(x, h / 2 * u)); m.paste(255, mask=g)
    im.paste((44, 14, 54), mask=m.filter(ImageFilter.GaussianBlur(.0012 * u))); _finit(im, dossier, "bas_reference")


def dessine(dossier):
    os.makedirs(dossier, exist_ok=True); pression(dossier); reference(dossier)


if __name__ == "__main__":
    import sys
    dessine(sys.argv[1])
