# -*- coding: utf-8 -*-
"""trace les contours des chariots sur les photos des vraies pieces : surphoto.py <sortie.png> ; rouge = contour actuel"""
import sys; sys.dont_write_bytecode = True
sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import numpy as np, mouv_aile_mecavolet as V
from PIL import Image, ImageDraw
D = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/"
def inv(P, a0, b0, a1, b1):
    a0, b0, a1, b1 = (complex(*q) for q in (a0, b0, a1, b1)); k = (b0 - a0) / (b1 - a1); return [((a0 + k * (complex(*p[:2]) - a1)).real, (a0 + k * (complex(*p[:2]) - a1)).imag) for p in P]
for nom, C, cal, k in (("ci2", V.CHARIOT_I, ((339, 647), (997, 628)), "I"), ("ce1", V.CHARIOT_E, ((333, 738), (1008, 712)), "E")):
    im = Image.open(D + "ref/%s.png" % nom).convert("RGB"); d = ImageDraw.Draw(im); f = lambda P: inv(P, *cal, *V.GAL[k])
    P = f(C["contour"]); d.line(P + P[:1], fill=(255, 0, 0), width=3)
    e = abs(complex(*cal[0]) - complex(*cal[1])) / np.hypot(*(np.array(V.GAL[k][0]) - np.array(V.GAL[k][1]))); print(nom, im.size, "px/mm %.3f" % e)
    for L, r, c in ((C["boulons"], 3.2, (0, 255, 0)), (C["bloc"], 4.9, (0, 200, 255)), (V.GAL[k], 5.9, (255, 200, 0)), ([V.ECR[k][:2]], 4.9, (255, 0, 255))):
        for x, y in f(L): d.ellipse([x - r * e, y - r * e, x + r * e, y + r * e], outline=c, width=3)
    im.save(D + "vues/sp_%s.png" % nom)
