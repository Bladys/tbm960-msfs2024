# -*- coding: utf-8 -*-
"""Etiquettes du module bas, redessinees : pression du pneu, tableau de gonflage, reference peinte sur le bras."""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from finitions import F

PPP, SUR = 300, 3                                 # points par pouce ; surechantillonnage
BLANC = tuple(round(255 * (1.055 * v ** (1 / 2.4) - .055)) for v in F["train_blanc"][0])                           # peinture du train (train_blanc) : le fond d'une inscription peinte se confond avec la piece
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


def gonflage(dossier, R=1.472):
    """Tableau de gonflage du collier gauche. Disposition relevee sur le film d'un 960 de 2025 [V] : deux lignes de titre, deux rangs (sur roues, sur verins), BAR et PSI entre les rangs ; texte de la meme etiquette au manuel du TBM 980.
    Le decor est projete a plat sur un cylindre de rayon R : dessine d'abord developpe, puis resserre vers les bords pour garder des lettres egales."""
    l, h = 1.968, 1.20; u = PPP * SUR; A = 2 * R * math.asin(l / 2 / R); im = _toile(A, h, (229, 227, 220)); d = ImageDraw.Draw(im); n = (26, 26, 28); g = _police("arialbd.ttf", .070 * u); q = _police("arialbd.ttf", .058 * u); p = _police("arialbd.ttf", .046 * u); X = lambda f: (.05 + f * (A - .10)) * u
    c = lambda x, y, t, f: d.text((X(x), y * u), t, font=f, fill=n, anchor="mm")
    def titre(y, t, x0, x1): _ligne(d, X(x0), y * u, t, g, n, X(x1) - X(x0))
    for x in (.245, .620): d.line((X(x), .37 * u, X(x), 1.14 * u), fill=(196, 194, 187), width=round(.006 * u))
    titre(.115, "NOSE LANDING GEAR", .17, .82); titre(.245, "COLD TIRE INFLATION PRESSURE", .0, 1.0)
    for y, a, b, V in ((.44, "ON", "WHEELS", ("6.7", "7.1", "98", "103")), (.90, "ON", "JACKS", ("6.5", "6.8", "94", "99"))):
        c(.112, y - .015, a, q); c(.112, y + .105, b, q)
        for x, v, m in zip((.350, .520, .720, .895), V, ("MIN", "MAX") * 2): c(x, y, v, q); c(x, y + .120, m, p)
    c(.435, .735, "BAR", q); c(.807, .735, "PSI", q)
    a = np.asarray(im, np.float32); W = round(l * u); x = (np.arange(W) + .5) / u - l / 2; s = (R * np.arcsin(np.clip(x / R, -1, 1)) + A / 2) * u - .5; i = np.clip(np.floor(s).astype(int), 0, a.shape[1] - 2); w = (s - i)[None, :, None]; _finit(Image.fromarray((a[:, i] * (1 - w) + a[:, i + 1] * w).clip(0, 255).astype(np.uint8)), dossier, "bas_gonflage")


def reference(dossier):
    """Reference ecrite au feutre violet noir sur le bras de fourche : chiffres droits et serres, places comme sur la photo [P]."""
    l, h = 1.04, .17; im = _toile(l, h, BLANC); u = PPP * SUR; f = _police("Inkfree.ttf", .145 * u); r = np.random.default_rng(3); m = Image.new("L", im.size, 0)
    for c, x in zip("22590-000-02", (.040, .107, .181, .272, .357, .436, .504, .566, .640, .696, .753, .855)):
        g = Image.new("L", im.size, 0); x = (x + .07) * u; ImageDraw.Draw(g).text((x, (h / 2 + r.normal(0, .003)) * u), c, font=f, fill=255, anchor="mm", stroke_width=round(.0055 * u), stroke_fill=255); g = g.transform(g.size, Image.AFFINE, (1 / .78, 0, x - x / .78, 0, 1, 0), Image.BICUBIC).rotate(r.normal(0, 2.5), Image.BICUBIC, center=(x, h / 2 * u)); m.paste(255, mask=g)
    im.paste((44, 14, 54), mask=m.filter(ImageFilter.GaussianBlur(.0012 * u))); _finit(im, dossier, "bas_reference")


def dessine(dossier):
    os.makedirs(dossier, exist_ok=True); pression(dossier); gonflage(dossier); reference(dossier)


if __name__ == "__main__":
    import sys
    dessine(sys.argv[1])
