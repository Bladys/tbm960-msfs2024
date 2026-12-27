# -*- coding: utf-8 -*-
"""Marquages de l'aile, module « mecavolet » : autocollant JACKING POINT, plaquettes AVIAC des paliers et des vérins, références des bielles.
dessine(dossier) écrit les images mv_*.png (Pillow, hors de Blender). Tout est redessiné d'après les photos, sans numéro de série : les cases à frapper restent vides."""
import os
from PIL import Image, ImageDraw, ImageFont
E = 4                                                                            # suréchantillonnage
NOIR, BLANC, JAUNE, OR = (19, 19, 21), (232, 232, 226), (204, 146, 32), (178, 142, 58)      # JAUNE : jaune orange du point de levage, [M] F-HEGM et N101NX


def police(px, style="Bold"):
    p = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", round(px))
    try: p.set_variation_by_name(style)
    except Exception: pass
    return p


class Toile:
    """dessin en millimètres, origine en haut à gauche"""
    def __init__(s, l, h, ppmm, fond): s.k = ppmm * E; s.i = Image.new("RGBA", (round(l * ppmm) * E, round(h * ppmm) * E), fond + (255,) if len(fond) == 3 else fond); s.d = ImageDraw.Draw(s.i)
    def rect(s, x0, y0, x1, y1, c, r=0.0): s.d.rounded_rectangle([v * s.k for v in (x0, y0, x1, y1)], r * s.k, fill=c + (255,))
    def poly(s, P, c): s.d.polygon([(x * s.k, y * s.k) for x, y in P], fill=c + (255,))
    def texte(s, x, y, t, h, c, ancre="mm", style="Bold"): s.d.text((x * s.k, y * s.k), t, font=police(h * s.k * 1.38, style), fill=c + (255,), anchor=ancre)      # h : hauteur des capitales
    def fini(s, dossier, nom): s.i.resize((s.i.width // E, s.i.height // E), Image.LANCZOS).save(os.path.join(dossier, nom + ".png"))


def dessine(dossier):
    # autocollant du point de levage : film transparent de 63 x 70 mm au contour à peine visible, cric stylisé d'un seul tenant (corps carré, deux pieds écartés), texte fin de la même couleur, debout ; relevé sur la pièce T700A5755078001 (+-1 mm)
    t = Toile(63, 70, 8, JAUNE + (0,)); t.d.rounded_rectangle([.6 * t.k, .6 * t.k, 62.4 * t.k, 69.4 * t.k], 2.6 * t.k, fill=(214, 208, 190, 12), outline=(190, 176, 138, 84), width=round(.32 * t.k))
    t.poly([(19.0, 5.7), (45.0, 5.7), (45.0, 31.7), (55.6, 55.2), (46.4, 56.6), (32.2, 34.6), (17.0, 56.6), (7.6, 55.0), (19.0, 31.7)], JAUNE); t.texte(31.5, 61.8, "JACKING POINT", 3.7, JAUNE, style="Regular"); t.fini(dossier, "mv_jacking_point")
    # plaquette du palier : lettres et cases dorées sur fond noir
    t = Toile(32, 19, 16, NOIR); t.poly([(.8, 5.2), (2.0, 1.4), (2.9, 1.4), (4.1, 5.2), (3.2, 5.2), (2.45, 2.9), (1.7, 5.2)], OR); t.texte(18, 3.3, "PALIER AVIAC", 3.5, OR)
    t.texte(1.0, 8.4, "Réf", 1.7, OR, "lm", "SemiBold"); t.rect(6.6, 6.8, 18.6, 10.0, OR); t.texte(19.6, 8.4, "N°", 1.7, OR, "lm", "SemiBold"); t.rect(23.2, 6.8, 31.0, 10.0, OR)
    t.texte(1.0, 12.3, "DATE", 1.7, OR, "lm", "SemiBold"); t.rect(6.6, 10.8, 18.6, 13.8, OR); t.texte(19.6, 12.3, "Cle", 1.7, OR, "lm", "SemiBold"); t.rect(23.2, 10.8, 31.0, 13.8, OR); t.texte(1.0, 16.5, "AMENDEMENT", 1.7, OR, "lm", "SemiBold")
    for i in range(5): t.rect(14.6 + 3.35 * i, 15.0, 17.4 + 3.35 * i, 18.0, OR)
    t.fini(dossier, "mv_palier_aviac")
    # réglette du tube du vérin : noire et blanche, cases vides
    for nom, l in (("mv_verin_externe", 52.0), ("mv_verin_interne", 37.0)):
        t = Toile(l, 7.5, 14, NOIR); t.texte(1.0, 1.9, "Date", 1.7, BLANC, "lm", "SemiBold"); t.texte(1.0, 5.6, "Amendt", 1.7, BLANC, "lm", "SemiBold"); t.rect(9.5, .5, l * .54, 3.4, BLANC); t.texte(l * .56, 1.9, "Cle(insp)", 1.6, BLANC, "lm", "SemiBold"); t.rect(l * .56 + 9.0, .5, l - .6, 3.4, BLANC); n = 7; w = (l - 10.1) / n
        for i in range(n): t.rect(9.5 + w * i, 4.1, 9.5 + w * (i + 1) - .5, 7.0, BLANC)
        t.fini(dossier, nom)
    # références des bielles
    for i, r in enumerate(("5687-969", "5687-958", "5687-857", "5687-1209"), 1): t = Toile(44, 9, 12, BLANC); t.rect(.5, .5, 43.5, 8.5, NOIR, .5); t.rect(.9, .9, 43.1, 8.1, BLANC, .4); t.texte(22, 4.6, "P/N " + r, 3.4, NOIR); t.fini(dossier, "mv_bielle_%d" % i)
