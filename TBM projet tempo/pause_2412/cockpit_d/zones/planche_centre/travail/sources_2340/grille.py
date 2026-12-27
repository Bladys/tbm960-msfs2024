# -*- coding: utf-8 -*-
from redresse import *
from PIL import ImageDraw, ImageFont
import math
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/travail/ref/"
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
def vue(k, plan, x0, x1, s0, s1, e, nom, g=1.8, ga=.75, h=0., pas=10, sous=None):
    """x en mm (gauche > 0), s en mm depuis le point du plan"""
    im = redresse(k, plan, x0 / 25.4, x1 / 25.4, s0, s1, e, h, None, g, ga); d = ImageDraw.Draw(im); q = math.ceil(x1 / pas) * pas
    while q <= x0:
        u = (x0 - q) * e; g5 = q % (5 * pas) == 0; d.line((u, 0, u, 14 if g5 else 7), fill=(255, 60, 60)); d.line((u, im.size[1], u, im.size[1] - (14 if g5 else 7)), fill=(255, 60, 60))
        if g5: d.text((u + 2, 2), str(int(q)), fill=(255, 255, 0), font=F)
        q += pas
    q = math.ceil(s0 / pas) * pas
    while q <= s1:
        v = (s1 - q) * e; g5 = q % (5 * pas) == 0; d.line((0, v, 14 if g5 else 7, v), fill=(255, 60, 60)); d.line((im.size[0], v, im.size[0] - (14 if g5 else 7), v), fill=(255, 60, 60))
        if g5 or pas >= 10: d.text((16, v - 8), str(int(q)), fill=(255, 255, 0), font=F)
        q += pas
    im.save(Z + nom, quality=92); print(nom, im.size); return im
