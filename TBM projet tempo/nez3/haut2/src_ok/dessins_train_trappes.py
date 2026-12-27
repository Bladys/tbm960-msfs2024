# -*- coding: utf-8 -*-
"""Placard de remorquage colle a l'interieur de la trappe droite (limite de braquage 28 degres), redessine au trait d'apres le dessin du manuel [O] et sa pose vue sur photo [P].
dessine(dossier) ecrit placard_remorquage.png, 300 points par pouce. Pillow, hors de Blender."""
import math, os
from PIL import Image, ImageDraw, ImageFont

L, H, PPP = 2.75, 2.05, 300
NOIR, BLANC = (18, 18, 20), (240, 240, 236)


def dessine(dossier):
    k = 4; s = L * PPP * k / 1340.0; im = Image.new("RGB", (int(L * PPP * k), int(H * PPP * k)), BLANC); d = ImageDraw.Draw(im); p = lambda x, y: (x * s, y * s); e = lambda w: max(1, int(round(w * s)))

    def trait(P, w=5):
        d.line([p(*q) for q in P], fill=NOIR, width=e(w), joint="curve")
        for q in P: x, y = p(*q); r = e(w) / 2; d.ellipse((x - r, y - r, x + r, y + r), fill=NOIR)

    def fleche(x, y, sens): d.polygon([p(x, y), p(x - 26 * sens, y - 10), p(x - 26 * sens, y + 10)], fill=NOIR)

    def police(nom, h): return ImageFont.truetype(os.path.join("C:/Windows/Fonts", nom), int(h * s))
    # double filet
    d.rectangle((*p(30, 22), *p(1310, 978)), outline=NOIR, width=e(9)); d.rectangle((*p(58, 50), *p(1282, 950)), outline=NOIR, width=e(3))
    # cote d'angle : de part et d'autre de l'axe, 28 degres
    trait([(160, 171), (480, 171)], 5); fleche(200, 171, 1); fleche(440, 171, -1)
    for x in (289, 350): d.ellipse((*p(x - 9, 162), *p(x + 9, 180)), fill=NOIR)
    f = police("arial.ttf", 52)
    for x in (258, 410): d.text(p(x, 138), "28°", font=f, fill=NOIR, anchor="mm", stroke_width=e(1))
    # silhouette du compas et de la fourche, vus de devant
    trait([(178, 230), (470, 230)], 6); trait([(178, 230), (178, 361), (109, 425), (109, 513)], 6); trait([(470, 230), (470, 361), (530, 425), (530, 513)], 6); trait([(109, 513), (530, 513)], 6)
    for x in (200, 289, 350, 440): trait([(x, 155), (x, 425)], 4)
    for a, b in ((125, 199), (289, 350), (440, 516)): d.rectangle((*p(a, 425), *p(b, 513)), fill=NOIR)
    trait([(151, 513), (151, 685), (190, 722), (190, 829)], 6); trait([(489, 513), (489, 685), (449, 722), (449, 829)], 6)
    trait([(190 + 259 * i / 40, 829 + 16 * math.sin(2 * math.pi * i / 40)) for i in range(41)], 5)
    y = 102
    while y < 930:                                                       # axe mixte
        trait([(320, y), (320, min(y + 46, 930))], 3); trait([(320, y + 58), (320, min(y + 66, 930))], 3); y += 78
    f = police("arial.ttf", 65)                                            # texte cale a gauche sur la vignette posee, centre sur le dessin du manuel [P]
    for t, y in zip(("WHEN TOWING A", "VEHICLE DO NOT", "EXCEED THE NOSE", "GEAR TURNING", "ANGLE. (28°MAXI)"), (298, 392, 484, 574, 662)):
        d.text(p(612, y), t, font=f, fill=NOIR, anchor="lm", stroke_width=e(2.2))
    im = im.resize((int(L * PPP), int(H * PPP)), Image.LANCZOS); f = os.path.join(dossier, "placard_remorquage.png"); im.save(f, dpi=(PPP, PPP)); return [f]


if __name__ == "__main__":
    import sys
    print(dessine(sys.argv[1]))
