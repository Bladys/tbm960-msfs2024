# -*- coding: utf-8 -*-
"""Superpose les aretes du rendu aux photos de la fonderie demontee, autour d'un point du repere T, image redressee."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
from tracef import VueF
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def plaque(k, c, l, rot, taille=900, lum=1.5):
    V = VueF(k, 4.0); r = Image.open(D + "/vues/tr_%s.png" % k).convert("RGB").resize(V.im.size, Image.LANCZOS); a = V.coupe(c, l, l); V2 = VueF(k, 4.0); V2.im = r; b = V2.coupe(c, l, l)
    g = np.asarray(ImageOps.autocontrast(b.convert("L"))).astype(float); g = np.asarray(Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float); e = np.hypot(np.gradient(g, axis=0), np.gradient(g, axis=1)); m = Image.fromarray(((e > 5) * 255).astype(np.uint8))
    a = ImageEnhance.Brightness(a).enhance(lum); s = a.copy(); s.paste((0, 255, 60), mask=m); return [q.rotate(rot, expand=True).resize((taille, taille), Image.LANCZOS) for q in (a, s, b)]
if __name__ == "__main__":
    sortie = sys.argv[1]; sortie = sortie if os.path.dirname(sortie) else D + "/ref/" + sortie; L = []
    for q in sys.argv[2:]:
        k, c, l, rot, lum = q.split(":"); L.append(plaque(k, tuple(float(v) for v in c.split(",")), int(l), float(rot), 780, float(lum)))
    w = Image.new("RGB", (3 * 786, len(L) * 786))
    for i, R in enumerate(L):
        for j, im in enumerate(R): w.paste(im, (j * 786, i * 786))
    w.save(sortie, quality=91); print(sortie, w.size)
