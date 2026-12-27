# -*- coding: utf-8 -*-
"""Etiquettes de la jambe du train principal, redessinees : placard de pression des pneus (photo Daher b), plaque du verin (vue AVEX), plaque a bord noir du collier (photo AVEX arriere), plaque rivetee du sommet des bras (C-GOWX).
Les cases propres a chaque avion (reference, numero de serie, amendement) restent vides : aucun numero invente. Les plaques posees sur un cylindre sont dessinees a plat puis resserrees vers les bords."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PPP, SUR = 300, 3; U = PPP * SUR; POLICES = "C:/Windows/Fonts/"; NOIR = (24, 24, 26, 255)


def _police(nom, h):
    """police dont les capitales ont h pouces de haut"""
    f = ImageFont.truetype(POLICES + nom, 200); b = f.getbbox("H"); return ImageFont.truetype(POLICES + nom, max(6, round(200 * h * U / (b[3] - b[1]))))


def _toile(l, h, fond=(0, 0, 0, 0)): return Image.new("RGBA", (round(l * U), round(h * U)), fond)
def _finit(im, dossier, nom, l, h): im.resize((round(l * PPP), round(h * PPP)), Image.LANCZOS).save(os.path.join(dossier, nom + ".png"))


def _texte(d, x, y, t, f, c=NOIR, ancre="lm", large=None):
    """texte pose en pouces ; large : largeur imposee"""
    if large is None: d.text((x * U, y * U), t, font=f, fill=c, anchor=ancre); return
    w = d.textlength(t, font=f); e = (large * U - w) / max(1, len(t) - 1); x = x * U - (0 if ancre[0] == "l" else large * U if ancre[0] == "r" else large * U / 2)
    for q in t: d.text((x, y * U), q, font=f, fill=c, anchor="lm"); x += d.textlength(q, font=f) + e


def _cintre(im, corde, R):
    """image a plat (largeur = arc) -> image projetee (largeur = corde)"""
    A = np.asarray(im, np.float32); h, w = A.shape[:2]; n = round(corde * U); X = ((np.arange(n) + .5) / n - .5) * corde; L = 2 * R * math.asin(corde / 2 / R); s = R * np.arcsin(np.clip(X / R, -1, 1)); u = np.clip((s / L + .5) * w - .5, 0, w - 1.001); i = u.astype(int); k = (u - i)[None, :, None]
    return Image.fromarray((A[:, i] * (1 - k) + A[:, i + 1] * k).round().astype(np.uint8), "RGBA")


def _arc(corde, R): return 2 * R * math.asin(corde / 2 / R)


def _cases(d, x, y, n, c=.075, e=.028):
    d.line((round(x * U), round((y + .038) * U), round((x + n * (c + e)) * U), round((y + .038) * U)), fill=NOIR, width=max(1, round(.008 * U)))      # ligne a remplir : des cases vides se lisaient comme des caracteres manquants


def pression(dossier):
    l, h, R = 2.05, .80, 2.22; L = _arc(l, R); im = _toile(L, h, (236, 236, 233, 0)); d = ImageDraw.Draw(im); f = _police("arial.ttf", .096); r = L / 2 + .98
    _texte(d, L / 2 - .02, .16, "MAIN LANDING GEAR", f, ancre="mm"); _texte(d, r, .49, "TIRE PRESSURE : 8,96 bar", f, ancre="rm"); _texte(d, r, .68, "130 psi", f, ancre="rm"); _finit(_cintre(im, l, R), dossier, "placard_pression", l, h)


def verin(dossier):
    l, h, R = 2.55, 1.32, 1.14; L = l; im = _toile(L, h); d = ImageDraw.Draw(im); g = round(.10 * U)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=g, fill=(196, 176, 134, 235)); d.rectangle((round(.085 * U), round(.085 * U), im.width - round(.085 * U), im.height - round(.085 * U)), fill=(226, 226, 222, 255))
    # logo redessine : carre noir a demi-cercle clair, nom sur deux lignes
    d.rectangle((round(.17 * U), round(.17 * U), round(.35 * U), round(.40 * U)), fill=NOIR); d.pieslice((round(.20 * U), round(.20 * U), round(.35 * U), round(.37 * U)), 90, 300, fill=(226, 226, 222, 255)); G = _police("arialbd.ttf", .092); _texte(d, .39, .225, "HYDRO", G); _texte(d, .39, .350, "LEDUC", G)
    f, p = _police("arial.ttf", .066), _police("arial.ttf", .038); _texte(d, 2.40, .19, "FR", p, ancre="rm"); _texte(d, .18, .56, "Désignation :", f); _texte(d, .76, .56, "VERIN DE TRAIN EQUIPE", _police("arialbd.ttf", .060)); _texte(d, .18, .72, "P/N :", f); _texte(d, .18, .88, "S/N :", f); _cases(d, .80, .88, 9); _texte(d, .18, 1.06, "Amendement :", f); _cases(d, 1.10, 1.06, 8)
    _finit(im, dossier, "plaque_verin", l, h)


def collier(dossier):
    l, h, R = 1.26, .82, 2.17; L = _arc(l, R); im = _toile(L, h); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=round(.07 * U), fill=(20, 20, 22, 255)); d.rectangle((round(.125 * U), round(.125 * U), im.width - round(.125 * U), im.height - round(.125 * U)), fill=(198, 199, 197, 255))
    f = _police("arial.ttf", .060)
    for y, t in ((.21, "P/N"), (.34, "S/N"), (.47, "AMDT"), (.60, "CTRL")): _texte(d, .175, y, t, f); d.line((round(.46 * U), round((y + .03) * U), round((L - .17) * U), round((y + .03) * U)), fill=(70, 70, 74, 255), width=round(.008 * U))
    _finit(_cintre(im, l, R), dossier, "plaque_collier", l, h)


def bras(dossier):
    l, h = 1.0, .54; im = _toile(l, h, (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (38, 38, 42, 255); f = _police("arial.ttf", .044); d.rectangle((round(.02 * U), round(.02 * U), im.width - round(.02 * U), im.height - round(.02 * U)), outline=c, width=round(.007 * U)); _texte(d, .5, .095, "MAIN LANDING GEAR LH", _police("arialbd.ttf", .046), c, "mm")
    for y, t in ((.21, "P/N"), (.33, "S/N"), (.45, "AMDT")): _texte(d, .07, y, t, f, c); d.line((round(.30 * U), round((y + .03) * U), round(.93 * U), round((y + .03) * U)), fill=c, width=round(.005 * U))
    _finit(im, dossier, "plaque_bras", l, h)


def dessine(dossier):
    pression(dossier); verin(dossier); collier(dossier); bras(dossier)
