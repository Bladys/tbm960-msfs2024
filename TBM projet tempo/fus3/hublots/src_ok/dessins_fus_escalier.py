# -*- coding: utf-8 -*-
"""Etiquette du module escalier : dessine(dossier) ecrit un PNG a 300 points par pouce (Python et Pillow, hors de Blender).
Placard 26 du manuel PIM TBM 960 (page 2.9.9, « On the last step of stairs ») : une seule personne a la fois sur l'escalier, la main sur la rampe. Pictogrammes redessines avec des formes simples, sans texte."""
import math, os

PPP, E = 300, 4                                      # finesse de l'image, surechantillonnage
TAILLE = (2.10, 1.02)                                # largeur, hauteur en pouces ; pieces_fus_escalier.py la lit aussi
NOIR, BLANC = (18, 18, 20, 255), (240, 240, 236, 255)
K = 2.10 / 790                                       # les cotes ci-dessous sont en 790emes de la largeur, y vers le bas


def dessine(dossier):
    from PIL import Image, ImageDraw
    os.makedirs(dossier, exist_ok=True); l, h = TAILLE; q = PPP * E * K; im = Image.new("RGBA", (round(l * PPP * E), round(h * PPP * E)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = lambda x, y: (x * q, y * q)
    H = h / K; d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 29 * q, fill=BLANC, outline=NOIR, width=round(3.4 * q))

    def bande(a, b, e, c=NOIR, bouts=True):
        """trait epais, a bouts ronds ou coupes."""
        n = math.dist(a, b); u = ((b[0] - a[0]) / n * e / 2, (b[1] - a[1]) / n * e / 2); d.polygon([P(a[0] - u[1], a[1] + u[0]), P(b[0] - u[1], b[1] + u[0]), P(b[0] + u[1], b[1] - u[0]), P(a[0] + u[1], a[1] - u[0])], fill=c)
        for x, y in ((a, b) if bouts else ()): d.ellipse((*P(x - e / 2, y - e / 2), *P(x + e / 2, y + e / 2)), fill=c)

    def marches(x, y):
        """escalier vu de cote, quatre marches."""
        d.polygon([P(x + u, y + v) for u, v in ((0, 0), (38, 0), (38, -39), (76, -39), (76, -76), (114, -76), (114, -104), (166, -104), (41, 34), (0, 34))], fill=NOIR)

    def personne(x, y, fin=1.0):
        """bonhomme qui monte vers la droite, une main sur la rampe ; x, y : centre de la tete ; fin : longueur du bout de rampe devant lui."""
        g = lambda u, v: (x + u, y + v); bande(g(-44, 111), g(22, 66), 13, bouts=False); bande(g(60, 41), g(60 + 72 * fin, 41 - 49 * fin), 13, bouts=False)      # rampe
        corps = [(g(-7, 32), g(-9, 100), 27), (g(-8, 31), g(-45, 60), 21), (g(-45, 60), g(-48, 91), 20), (g(-3, 34), g(27, 62), 20), (g(27, 62), g(52, 45), 19)]
        for a, b, e in corps: bande(a, b, e + 9, BLANC)
        for a, b, e in corps + [(g(-9, 100), g(-10, 189), 27), (g(2, 98), g(31, 112), 25), (g(31, 112), g(29, 151), 24)]: bande(a, b, e)
        d.ellipse((*P(x - 18, y - 18), *P(x + 18, y + 18)), fill=NOIR)
    marches(95, 314); personne(165, 77)                                                                                         # permis : une personne
    marches(483, 316)
    for a, b in (((394, 37), (683, 342)), ((687, 37), (398, 342))): bande(a, b, 11, bouts=False)                              # interdit : deux personnes
    personne(476, 160, .55); personne(590, 57, .75)
    im.resize((round(l * PPP), round(h * PPP)), Image.LANCZOS).save(os.path.join(dossier, "esc_une_personne.png"))
