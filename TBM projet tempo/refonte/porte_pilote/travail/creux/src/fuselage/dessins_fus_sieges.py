# -*- coding: utf-8 -*-
"""Etiquettes du module sieges : dessine(dossier) ecrit un PNG par nom de DECORS, a 300 points par pouce (Python et Pillow, hors de Blender).
siege_press : PRESS, en blanc sur le poussoir noir des boucles. siege_chauffage : HI, OFF, LOW avec leurs points, en blanc sur la platine noire de l'interrupteur (photos 03 et 05)."""
import os

PPP, E = 300, 4; MM = 1 / 25.4


def dessine(dossier):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dossier, exist_ok=True); q = PPP * E * MM; blanc = (232, 232, 228, 255); POL = r"C:\Windows\Fonts"

    def police(nom, h): f = ImageFont.truetype(os.path.join(POL, nom), 1000); b = f.getbbox("H", anchor="ls"); return ImageFont.truetype(os.path.join(POL, nom), max(6, round(h * q * 1000 / (b[3] - b[1]))))

    def toile(l, h): im = Image.new("RGBA", (round(l * q), round(h * q)), blanc[:3] + (0,)); return im, ImageDraw.Draw(im)

    def texte(d, l, h, x, y, t, f):
        b = f.getbbox("H", anchor="ls"); d.text(((x + l / 2) * q, (h / 2 - y) * q + (b[3] - b[1]) / 2), t, font=f, fill=blanc, anchor="ms")

    def garde(im, nom, l, h): im.resize((max(1, round(l * MM * PPP)), max(1, round(h * MM * PPP))), Image.LANCZOS).save(os.path.join(dossier, nom + ".png"))
    im, d = toile(18, 6); texte(d, 18, 6, 0, 0, "PRESS", police("arialbd.ttf", 2.7)); garde(im, "siege_press", 18, 6)
    im, d = toile(36, 7); f = police("arialbd.ttf", 2.1)
    for x, t, n in ((-12.0, "HI", 2), (0, "OFF", 0), (12.0, "LOW", 1)):
        texte(d, 36, 7, x, -1.6, t, f)
        for i in range(n): c = x + (i - (n - 1) / 2) * 2.0; r = .62; d.ellipse(((c + 18 - r) * q, (3.5 - 1.7 - r) * q, (c + 18 + r) * q, (3.5 - 1.7 + r) * q), fill=blanc)
        if n == 0: d.rectangle(((x + 18 - 1.0) * q, (3.5 - 1.7 - .3) * q, (x + 18 + 1.0) * q, (3.5 - 1.7 + .3) * q), fill=blanc)
    garde(im, "siege_chauffage", 36, 7)


if __name__ == "__main__":
    import sys; dessine(sys.argv[1] if len(sys.argv) > 1 else ".")
