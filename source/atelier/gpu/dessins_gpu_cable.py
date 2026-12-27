# -*- coding: utf-8 -*-
"""Marquages de la fiche du câble 28 V : nom moulé, pôles, trait vert d'enfoncement. dessine(dossier) écrit les images gpu_fiche_*.png (Pillow). Police Bahnschrift, comme les autres marquages du groupe ; rien n'est copié d'une photo."""
import os
from PIL import Image, ImageDraw, ImageFont
PPP, E = 150, 4                                                                  # points par pouce, suréchantillonnage
GRIS, CLAIR, VERT = (118, 120, 124), (190, 192, 196), (10, 150, 62)


def toile(l, h): return Image.new("RGBA", (round(l * PPP) * E, round(h * PPP) * E), (0, 0, 0, 0))
def police(haut, gras=True):
    p = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", round(haut * PPP * E))
    try: p.set_variation_by_name("Bold" if gras else "SemiBold")
    except Exception: pass
    return p


def fini(i, dossier, nom, fond):
    b = Image.new("RGBA", i.size, fond + (0,)); b.alpha_composite(i); b.resize((i.width // E, i.height // E), Image.LANCZOS).save(os.path.join(dossier, nom + ".png"))


def dessine(dossier):
    i = toile(1.90, 1.14); d = ImageDraw.Draw(i); u = PPP * E; m = i.width / 2; d.text((m, .36 * u), "RAYSTUDIO", font=police(.375), fill=CLAIR, anchor="mm"); d.line([(.14 * u, .62 * u), (1.76 * u, .62 * u)], fill=GRIS, width=round(.022 * u)); d.text((m, .85 * u), "28 V DC  400 A", font=police(.235, False), fill=GRIS, anchor="mm"); fini(i, dossier, "gpu_fiche_nom", CLAIR)
    i = toile(1.10, .10); ImageDraw.Draw(i).rounded_rectangle((.01 * u, .02 * u, 1.09 * u, .08 * u), .03 * u, fill=VERT); fini(i, dossier, "gpu_fiche_repere", VERT)
    for nom, k in (("gpu_fiche_plus", 1), ("gpu_fiche_moins", 0)):
        i = toile(.26, .26); d = ImageDraw.Draw(i); d.rectangle((.03 * u, .105 * u, .23 * u, .155 * u), fill=CLAIR); k and d.rectangle((.105 * u, .03 * u, .155 * u, .23 * u), fill=CLAIR); fini(i, dossier, nom, CLAIR)
