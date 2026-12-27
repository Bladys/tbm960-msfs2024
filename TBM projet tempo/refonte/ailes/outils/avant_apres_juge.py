# -*- coding: utf-8 -*-
"""planche des defauts du juge : sa vue a gauche, la meme zone apres correction a droite"""
from PIL import Image, ImageDraw, ImageFont
B = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/ailes/"; J = B + "juge/images/"; N = B + "images/"; f = lambda t: ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", t)
L = (("Collerettes du radar (défaut 3)", J + "radar/radar_oreille_avant.png", N + "t5j/radar_oreille_avant.png"), ("Collerettes vues de dessus (défaut 3)", J + "radar/radar_oreille_dessus.png", N + "t5j/radar_oreille_dessus.png"), ("Bande rouge du winglet (défaut 4)", J + "radar/winglet_bande.png", N + "t5j/winglet_bande.png"), ("Zébrures au-dessus des feux (défaut 5)", J + "z_bout_g.png", N + "t5z/z_bout_g.png"), ("Lentilles du phare (défaut 6)", J + "d_30_feux.png", N + "t5z/d_30_feux.png"))
W = 900; R = []
for t, a, b in L: R.append((t, [(lambda i: i.resize((W, int(W * i.height / i.width)), Image.LANCZOS))(Image.open(p).convert("RGB")) for p in (a, b)]))
P = Image.new("RGB", (2 * W + 60, 80 + sum(56 + max(i.height for i in I) for _, I in R)), (248, 248, 246)); D = ImageDraw.Draw(P); D.text((20, 18), "AVANT (vue du juge)", font=f(34), fill=(150, 40, 30)); D.text((W + 40, 18), "APRÈS CORRECTION", font=f(34), fill=(20, 100, 50)); y = 74
for t, I in R:
    D.text((20, y + 6), t, font=f(27), fill=(30, 30, 30)); y += 50
    for k, i in enumerate(I): P.paste(i, (20 + k * (W + 20), y))
    y += max(i.height for i in I) + 6
P.save(N + "avant_apres_juge.jpg", quality=88); P.thumbnail((1000, 2400)); P.save(B + "travail/t5/aj.jpg")
