# -*- coding: utf-8 -*-
"""Etiquettes du module corps, redessinees d'apres celles de la fonderie de TBM 700 (textes lisibles) et la vue arriere d'un TBM 960 (couleurs, bord sombre) :
consignes de l'amortisseur, etiquette d'identification, reference a l'encre. Les cases propres a chaque avion (reference, numero de serie, date, controle) restent vides.
Les deux plaques sont collees sur le fut cylindrique : elles sont dessinees a plat, puis resserrees vers les bords pour etre justes une fois projetees."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PPP, SUR = 300, 3                                 # points par pouce ; surechantillonnage
R_FUT = 1.83                                      # rayon du fut sous les plaques
BLANC = (228, 228, 227)                           # peinture du train : le fond d'une inscription a l'encre se confond avec la piece
POLICES = "C:/Windows/Fonts/"; U = PPP * SUR
PLAQUE_H, PLAQUE_B = dict(l=3.02, h=1.78), dict(l=2.84, h=2.66)      # largeur de corde et hauteur : les memes que dans pieces_train_corps.py


def _police(nom, h):
    """Police dont les capitales ont h pixels de haut."""
    f = ImageFont.truetype(POLICES + nom, 200); b = f.getbbox("H"); return ImageFont.truetype(POLICES + nom, max(6, round(200 * h / (b[3] - b[1]))))


def _toile(l, h, fond): return Image.new("RGB", (round(l * U), round(h * U)), fond)
def _finit(im, dossier, nom, l, h): im.resize((round(l * PPP), round(h * PPP)), Image.LANCZOS).save(os.path.join(dossier, nom + ".png"))
def arc(corde): return 2 * R_FUT * math.asin(corde / 2 / R_FUT)


def _texte(d, x, y, t, f, c, large=None, ancre="l"):
    """Texte centre en hauteur sur y ; x : bord gauche (ancre l), milieu (m) ou bord droit (r) ; large : largeur imposee, en jouant sur l'espacement."""
    w = d.textlength(t, font=f); e = 0 if large is None else (large - w) / max(1, len(t) - 1); w = w + e * (len(t) - 1); x = x - (w / 2 if ancre == "m" else w if ancre == "r" else 0)
    for q in t:
        d.text((x, y), q, font=f, fill=c, anchor="lm"); x += d.textlength(q, font=f) + e


def _cintre(im, corde):
    """Image a plat (largeur = arc) -> image projetee (largeur = corde)."""
    A = np.asarray(im, np.float32); h, w = A.shape[:2]; n = round(corde * U); X = ((np.arange(n) + .5) / n - .5) * corde; s = R_FUT * np.arcsin(np.clip(X / R_FUT, -1, 1)); u = np.clip((s / arc(corde) + .5) * w - .5, 0, w - 1.001); i = u.astype(int); k = (u - i)[None, :, None]
    return Image.fromarray((A[:, i] * (1 - k) + A[:, i + 1] * k).round().astype(np.uint8))


def _brosse(l, h, c, a=5.0, g=3):
    """Fond de tole legerement brossee."""
    r = np.random.default_rng(g); n = r.normal(0, a, (round(h * U) // 4 + 1, round(l * U) // 90 + 2)); im = Image.fromarray(np.clip(128 + n * 6, 0, 255).astype(np.uint8)).resize((round(l * U), round(h * U)), Image.BICUBIC); k = (np.asarray(im, np.float32) - 128) / 6
    return Image.fromarray(np.clip(np.array(c, np.float32)[None, None] + k[..., None], 0, 255).astype(np.uint8))


def amortisseur(dossier):
    """Plaque metallique du haut : textes lus sur la piece de TBM 700 ; les valeurs manuscrites ne sont pas reprises."""
    l, h = PLAQUE_H["l"], PLAQUE_H["h"]; L = arc(l); im = _brosse(L, h, (168, 169, 166)); d = ImageDraw.Draw(im); n = (22, 22, 24); W, H = im.size
    b = round(.045 * U); d.rectangle((0, 0, W, H), outline=(150, 118, 58), width=b); d.rectangle((b, b, W - b, H - b), outline=(74, 62, 40), width=round(.008 * U))      # bord d'adhesif ambre
    f, g, k = _police("arial.ttf", .084 * U), _police("arialbd.ttf", .104 * U), _police("arialbd.ttf", .116 * U); m = W / 2
    for y, t, p, x, w in ((.115, "SHOCK  ABSORBER  SERVICING  INSTRUCTIONS", f, m, 3.02), (.235, "FILLING UP", g, m, .92), (.355, "ACCORDING TO WORK CARD", f, m - .42 * U, 1.92), (.435, "FLUID USED", f, m - .46 * U, .82), (.525, "INFLATING", g, m, .80), (.625, "ACCORDING TO WORK CARD", f, m - .42 * U, 1.92),
                          (.700, "DRY NITROGEN PRESSURE", f, m - .55 * U, 1.80), (.700, "MPa", f, m + .84 * U, .24), (.785, "WARNING :", k, m, .98), (.865, "RELEASE NITROGEN IN SHOCK ABSORBER BEFORE", f, m, 3.10), (.930, "DISASSEMBLING", f, m, 1.10)):
        _texte(d, x, y * H, t, p, n, w * U, "m")
    _finit(_cintre(im, l), dossier, "corps_amortisseur", l, h)


def _logo(d, x, y, r, c, fond):
    """Rond noir coupe de trois traits clairs qui se rejoignent, redessine."""
    d.ellipse((x - r, y - r, x + r, y + r), outline=c, width=round(r * .14)); a = r * .80
    d.pieslice((x - a, y - a, x + a, y + a), -62, 118, fill=c)
    for k in (-1, 0, 1):
        q = y + k * r * .30; d.line([(x - r * 1.02, q), (x + r * .02, q), (x + r * .46, q - r * .24)], fill=c if k else c, width=round(r * .13), joint="curve"); d.line([(x + r * .02, q), (x + r * .50, q - r * .26)], fill=fond, width=round(r * .11))


def identification(dossier):
    """Etiquette blanche a bande jaune, sur un large bord d'adhesif brun fonce comme sur le TBM 960 photographie."""
    l, h = PLAQUE_B["l"], PLAQUE_B["h"]; L = arc(l); im = _toile(L, h, (62, 53, 46)); d = ImageDraw.Draw(im); n = (20, 20, 24); W, H = im.size; j = (232, 196, 22)
    x0, y0, x1, y1 = .34 * U, .29 * U, W - .27 * U, H - .36 * U; w, q = x1 - x0, y1 - y0; r = round(.05 * U)
    o = Image.new("L", im.size, 0); ImageDraw.Draw(o).rounded_rectangle((x0 - .02 * U, y0 - .02 * U, x1 + .02 * U, y1 + .05 * U), r, fill=150); im.paste((28, 23, 20), mask=o.filter(ImageFilter.GaussianBlur(.03 * U))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, y0, x1, y1), r, fill=(226, 225, 228)); yb = y0 + .845 * q; d.rounded_rectangle((x0, yb, x1, y1), r, fill=j); d.rectangle((x0, yb, x1, yb + r), fill=j)

    def T(x, y, t, p, large=None, ancre="l", c=n): _texte(d, x0 + x * w, y0 + y * q, t, p, c, None if large is None else large * w, ancre)
    G, B, P = _police("arialbd.ttf", .122 * U), _police("arialbd.ttf", .102 * U), _police("arialbd.ttf", .080 * U); fin = round(.007 * U)
    _logo(d, x0 + .115 * w, y0 + .112 * q, .072 * w, n, (226, 225, 228)); T(.225, .108, "Messier-Dowty", G, .44); T(.790, .082, "F0189", B, .180)
    T(.035, .236, "Messier-Dowty SA .", P, .455); T(.575, .230, "Vélizy .", P, .165); T(.825, .222, "France", P, .135)

    def trait(xa, ya, xb, yb_): d.line([(x0 + xa * w, y0 + ya * q), (x0 + xb * w, y0 + yb_ * q)], fill=(60, 60, 66), width=fin)
    a, b = .035, .970
    for y in (.275, .360, .690, .765, .845): trait(a, y, b, y)
    for y in (.440, .520, .605): trait(.225, y, b, y)
    for x, ya, yb_ in ((a, .275, .845), (b, .275, .845), (.225, .360, .690), (.530, .520, .690), (.735, .520, .690), (.815, .520, .690), (.892, .520, .690)): trait(x, ya, x, yb_)
    for k in range(8): trait(.225 + (b - .225) * k / 8, .765, .225 + (b - .225) * k / 8, .845)
    for y, t, g in ((.400, "REF", .100), (.482, "(PN)", .105), (.562, "N° (S/N)", .175), (.648, "DATE", .130)): T(.130, y, t, P, g, "m")
    T(.632, .562, "Contrôle", P, .175, "m"); T(.632, .648, "(INSP.)", P, .150, "m"); T(.045, .806, "Amdts", P, .150)
    for y, t, u, g in ((.888, "FLUIDE", "BASE MINERALE", .175), (.955, "FLUID", "MINERAL BASE", .150)): T(.045, y, t, P, g); T(.500, y - .006, u, P, .335)
    _finit(_cintre(im, l), dossier, "corps_identification", l, h)


def encre(dossier):
    """Reference tamponnee a l'encre noire, lettres rondes un peu irregulieres."""
    l, h = 1.24, .18; im = _toile(l, h, BLANC); m = Image.new("L", im.size, 0); d = ImageDraw.Draw(m); f = _police("lucon.ttf", .090 * U); r = np.random.default_rng(5); x = .07 * U; pas = 1.10 * U / 12
    for c in "22595.000.00": d.text((x + pas / 2, h * U / 2 + r.normal(0, .005) * U), c, font=f, fill=int(r.uniform(190, 245)), anchor="mm"); x += pas
    im.paste((26, 26, 34), mask=m.filter(ImageFilter.GaussianBlur(.004 * U))); _finit(im, dossier, "corps_encre", l, h)


def dessine(dossier):
    os.makedirs(dossier, exist_ok=True); amortisseur(dossier); identification(dossier); encre(dossier)


if __name__ == "__main__":
    import sys
    dessine(sys.argv[1])
