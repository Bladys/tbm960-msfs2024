# -*- coding: utf-8 -*-
"""Cadre pilote : quelles faces forment le bord dechiquete, les jours et les taches vertes ?"""
from cale_vrai import *
from pointe import pointe
S = [s for s in charge(["FUSELAGE", "COCKPIT"]) if not s["noeud"].startswith(("PORTE_PIL", "PP_", "POR_", "VITRE_PILOTE", "SIE_"))]; g = 3; W = Image.new("RGB", (1510, 1510), (20, 20, 20)); Dr = ImageDraw.Draw(W)
V = (("montant arriere, bord dechiquete", (1.20, .45, -3.35), (.56, .47, -3.76), .20, (290, 40, 410, 540), [(330, 250), (350, 250), (366, 250), (372, 420), (385, 420), (330, 480), (325, 550)]),
     ("montant oblique, jour pres du receptacle", (1.05, .20, -3.45), (.55, .52, -3.24), .30, (340, 120, 560, 270), [(375, 215), (400, 203), (420, 195), (415, 212), (440, 215), (480, 190), (700, 60), (740, 40)]),
     ("montant avant, tache verte", (1.25, .15, -3.45), (.58, .12, -2.93), .42, (320, 80, 440, 230), [(352, 120), (352, 150), (353, 180), (356, 110), (365, 150), (347, 150)]),
     ("montant oblique, bout avant", (1.05, .20, -3.45), (.55, .52, -3.24), .30, (0, 360, 150, 510), [(10, 455), (20, 465), (40, 440), (60, 430), (100, 420), (150, 400)]))
for k, (n, o, v, c, b, P) in enumerate(V):
    K = vers(o, v, champ=c); im, Q = rend(S, K, 800 * g, 640 * g, None, soleil=(.8, .6, .1), force=1.0, sur=1); c_ = im.crop(tuple(t * g for t in b)); r = min(750 / c_.size[0], 720 / c_.size[1]); c_ = c_.resize((round(c_.size[0] * r), round(c_.size[1] * r)), Image.LANCZOS); x, y = (k % 2) * 760, (k // 2) * 755; W.paste(c_, (x, y + 26)); Dr.text((x + 8, y + 7), "nous, " + n, fill=(240, 240, 240)); pointe(S, K, 800 * g, 640 * g, [(a * g, d * g) for a, d in P], n)
W.save(ICI + "z_cadre_pilote.png")
