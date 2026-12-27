# -*- coding: utf-8 -*-
"""Etiquettes de la roue du train principal, redessinees : plaque a cases du compteur de changements de disque (plan Parker 30-311) et etiquette noire du fabricant sur la jante (photo Daher b, illisible sur la photo : le texte est compose avec ce que disent les documents Parker).
Les cases des numeros propres a chaque roue restent vides : aucun numero invente."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PPP, SUR = 300, 3; U = PPP * SUR; POLICES = "C:/Windows/Fonts/"; NOIR = (26, 26, 28, 255)


def _police(nom, h):
    """police dont les capitales ont h pouces de haut"""
    f = ImageFont.truetype(POLICES + nom, 200); b = f.getbbox("H"); return ImageFont.truetype(POLICES + nom, max(6, round(200 * h * U / (b[3] - b[1]))))


def _finit(im, dossier, nom, l, h): im.resize((round(l * PPP), round(h * PPP)), Image.LANCZOS).save(os.path.join(dossier, nom + ".png"))


def _texte(d, x, y, t, f, c, ancre="lm", large=None):
    """texte pose en pouces ; large : largeur imposee"""
    if large is None: d.text((x * U, y * U), t, font=f, fill=c, anchor=ancre); return
    w = d.textlength(t, font=f); e = (large * U - w) / max(1, len(t) - 1); x = x * U - (0 if ancre[0] == "l" else large * U if ancre[0] == "r" else large * U / 2)
    for q in t: d.text((x, y * U), q, font=f, fill=c, anchor="lm"); x += d.textlength(q, font=f) + e


def _rect(d, x0, y0, x1, y1, ep, c, fond=None): d.rectangle([round(v * U) for v in (x0, y0, x1, y1)], outline=c, width=max(1, round(ep * U)), fill=fond)


def compteur(dossier):
    """deux rangees de dix cases, double filet [O] ; titre entre les rangees [E]"""
    l, h = 2.45, .53; im = Image.new("RGBA", (round(l * U), round(h * U)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); g = (150, 151, 150, 255); t = (58, 58, 60, 255)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=round(.04 * U), fill=(196, 197, 195, 255), outline=(120, 120, 120, 255), width=round(.010 * U)); _rect(d, .028, .028, l - .028, h - .028, .007, t); p = (l - .20) / 10
    for y in (.052, h - .052 - .158):
        for k in range(10): x = .10 + p * (k + .5); _rect(d, x - .079, y, x + .079, y + .158, .009, t, (184, 185, 183, 255))
    _texte(d, l / 2, h / 2, "ROTOR DISC CHANGE COUNTER", _police("arialbd.ttf", .050), t, "mm", 1.95); _finit(im, dossier, "roue_compteur_disque", l, h)


def parker(dossier):
    """etiquette noire courbe : arc de 2,68 in vu suivant une corde de 2,62 in ; lettres claires"""
    l, h, R = 2.62, .50, 3.73; L = 2 * R * math.asin(l / 2 / R); im = Image.new("RGBA", (round(L * U), round(h * U)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); b = (214, 214, 208, 255)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=round(.05 * U), fill=NOIR); d.rounded_rectangle([round(v * U) for v in (.022, .022, L - .022, h - .022)], radius=round(.035 * U), outline=b, width=round(.007 * U))
    _texte(d, .10, .138, "PARKER", _police("arialbd.ttf", .092), b); f = _police("arial.ttf", .050); _texte(d, .68, .138, "AIRCRAFT WHEEL & BRAKE", _police("arialbd.ttf", .052), b); _texte(d, .10, .270, "WHEEL ASSEMBLY", f, b); _texte(d, .86, .270, "40-489", _police("arialbd.ttf", .058), b); _texte(d, 1.45, .270, "TIRE 18 X 5.5", f, b)
    _texte(d, .10, .395, "SERIAL NO.", f, b); _rect(d, .60, .345, 1.32, .445, .006, b); _texte(d, 1.45, .395, "DATE", f, b); _rect(d, 1.74, .345, 2.40, .445, .006, b)
    A = np.asarray(im, np.float32); hh, w = A.shape[:2]; n = round(l * U); X = ((np.arange(n) + .5) / n - .5) * l; s = R * np.arcsin(np.clip(X / R, -1, 1)); u = np.clip((s / L + .5) * w - .5, 0, w - 1.001); i = u.astype(int); k = (u - i)[None, :, None]
    _finit(Image.fromarray((A[:, i] * (1 - k) + A[:, i + 1] * k).round().astype(np.uint8), "RGBA"), dossier, "roue_etiquette_parker", l, h)


def dessine(dossier): compteur(dossier); parker(dossier)
