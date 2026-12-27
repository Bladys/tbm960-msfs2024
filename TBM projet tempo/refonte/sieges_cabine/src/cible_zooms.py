# -*- coding: utf-8 -*-
"""Agrandissements de l'image cible, avec une grille en pixels d'origine, pour mesurer a l'oeil puis au calcul."""
from PIL import Image, ImageDraw, ImageOps
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; O = T + "refonte/sieges_cabine/images/"
im = Image.open(T + "pause_2412/retour_2512/cible_10_qualite_des_sieges.png").convert("RGB"); print(im.size)
Z = dict(couture_haut=(200, 300, 520, 420), couture_bas=(520, 640, 900, 740), centre=(320, 380, 800, 600), grain=(40, 380, 300, 540), pli=(820, 370, 1100, 560), dossier=(1020, 0, 1247, 300))
for n, (a, b, c, d) in Z.items():
    k = min(6, int(1200 / (c - a))); c_ = im.crop((a, b, c, d)).resize(((c - a) * k, (d - b) * k), Image.LANCZOS); c_ = ImageOps.autocontrast(c_, cutoff=.3)
    D = ImageDraw.Draw(c_)
    for x in range((a // 20 + 1) * 20, c, 20):
        D.line([((x - a) * k, 0), ((x - a) * k, 8 if x % 100 else 18)], fill=(255, 200, 0)); 
        if x % 100 == 0: D.text(((x - a) * k + 2, 18), str(x), fill=(255, 200, 0))
    for y in range((b // 20 + 1) * 20, d, 20):
        D.line([(0, (y - b) * k), (8 if y % 100 else 18, (y - b) * k)], fill=(255, 200, 0))
        if y % 100 == 0: D.text((20, (y - b) * k - 6), str(y), fill=(255, 200, 0))
    c_.save(O + "zoom_cible_%s.png" % n); print(n, c_.size, "x%d" % k)
