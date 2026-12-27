# -*- coding: utf-8 -*-
"""feuillure arriere / haut / oblique sur ho et dh : courbes (e, d) projetees, recalees sur le vrai bord de peau"""
from relief_test import *
from PIL import Image, ImageDraw
def trace(z, zone, ech, s0, s1, dec, courbes, nom, n=1):
    im = Image.open(ZOOM[z][1]).convert("RGB").crop(zone); im = im.resize((int(im.width * ech), int(im.height * ech)), Image.LANCZOS); im2 = im.copy(); D = ImageDraw.Draw(im2); s = np.arange(s0, s1, .25)
    for (e, d), c in courbes:
        q = projz(z, K.point(au(s, e)[0], d)) + dec; q = (q - zone[:2]) * ech; D.line([tuple(v) for v in q], fill=c, width=1)
    r = Image.new("RGB", (im.width * 2 + 6, im.height)); r.paste(im, (0, 0)); r.paste(im2, (im.width + 6, 0)); r.save(T0 + "vues/" + nom); print(nom, r.size)
C_ = [((0, 0), (255, 0, 0)), ((-.5, -.7), (0, 255, 0)), ((-1.0, -.7), (255, 255, 0)), ((-1.5, -.7), (0, 220, 255)), ((-.4, -1.75), (255, 0, 255))]
import sys
if __name__ == "__main__":
    dx = float(sys.argv[1]) if len(sys.argv) > 1 else 0
    trace("ho", (1420, 60, 1570, 420), 3.2, 40, 74, (dx, 0), C_, "feu_ho_ar1.png"); trace("ho", (1230, 700, 1530, 1240), 2.0, 14, 46, (dx, 0), C_, "feu_ho_ar2.png")
    dx = float(sys.argv[2]) if len(sys.argv) > 2 else 0
    trace("dh", (1130, 140, 1290, 460), 3.2, 44, 74, (dx, 0), C_, "feu_dh_ar1.png")
