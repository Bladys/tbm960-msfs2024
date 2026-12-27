# -*- coding: utf-8 -*-
"""decoupes agrandies des captures du joueur : notre avion dans le jeu a gauche, le TBM 930 du jeu a droite (niveau de detail seulement)"""
from PIL import Image, ImageDraw, ImageFont
D = "../../pause_2412/retour_2512/"; A = Image.open(D + "user_1.png").convert("RGB"); B = Image.open(D + "930_1_profil_gauche.png").convert("RGB"); print(A.size, B.size)
ex, ey = A.size[0] / 2000., B.size[0] / 1842.
def c(im, e, x0, y0, x1, y1, h): q = im.crop([int(v * e) for v in (x0, y0, x1, y1)]); return q.resize((int(q.width * h / q.height), h), Image.LANCZOS)
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 20)
for nom, a, b in (("principal", (690, 560, 860, 745), (630, 610, 800, 820)), ("avant", (300, 560, 540, 690), (230, 620, 470, 760)), ("helice", (80, 285, 300, 625), (20, 335, 240, 730))):
    P, Q = c(A, ex, *a, 720), c(B, ey, *b, 720); o = Image.new("RGB", (P.width + Q.width + 10, 756), (20, 20, 20)); o.paste(P, (0, 36)); o.paste(Q, (P.width + 10, 36)); d = ImageDraw.Draw(o); d.text((8, 6), "notre avion, capture du joueur dans le jeu", font=F, fill=(255, 255, 255)); d.text((P.width + 18, 6), "TBM 930 du jeu (niveau de detail seulement)", font=F, fill=(255, 255, 255)); o.save("travail/jeu930_%s.png" % nom); print(nom, o.size)
