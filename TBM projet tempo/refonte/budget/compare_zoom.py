# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/budget")
from compare_niveaux import *
from PIL import ImageDraw, ImageFont
P2 = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", n)
mods = ["FUSELAGE", "COCKPIT", "AILE_GAUCHE"]; S = {}
for n in (0, 1): S[n] = [s for s in charge(mods, OUVERT, niveau=n) if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]
a = Image.open(ICI + "user_1.png").convert("RGB"); f = 6.
R = [("haut de la porte cabine", (940, 238, 1125, 305)), ("bas de la porte et marches", (915, 540, 1100, 650))]
w = int(185 * f); Hs = [int((r[3] - r[1]) * f) for _, r in R]
o = Image.new("RGB", (3 * 620 + 20, sum(int(h * 620 / w) for h in Hs) + 60 * len(R)), "white"); d = ImageDraw.Draw(o); y = 0
for (nom, r), h in zip(R, Hs):
    hh = int(h * 620 / w); L = [a.crop(r).resize((620, hh), Image.LANCZOS)] + [cadre(S[k], r, f).resize((620, hh), Image.LANCZOS) for k in (0, 1)]
    for i, (im, t) in enumerate(zip(L, ("dans le jeu (photo)", "notre niveau 0", "notre niveau 1"))): d.text((i * 630 + 6, y + 14), "%s : %s" % (nom, t), font=P2(19), fill="black"); o.paste(im, (i * 630, y + 50))
    y += hh + 60
o = o.resize((1200, int(o.size[1] * 1200 / o.size[0])), Image.LANCZOS); o.save(MOI + "niveaux_zoom.png"); print(o.size)
