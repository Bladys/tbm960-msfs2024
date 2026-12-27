# -*- coding: utf-8 -*-
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from outils import *
from maille import *
def masque(V, X, F, boite, ech=1.0):
    x0, y0, x1, y1 = boite; q = (vproj(V, X) - [x0, y0]) * ech; im = Image.new("L", (int((x1 - x0) * ech), int((y1 - y0) * ech))); d = ImageDraw.Draw(im)
    for t in F: d.polygon([tuple(q[k]) for k in t], fill=255)
    return np.asarray(im) > 0
def contour(m, ep=1):
    im = Image.fromarray((m * 255).astype(np.uint8)); a = np.asarray(im.filter(ImageFilter.MaxFilter(2 * ep + 1))) > 0; return a & ~m
def vue_photo(p, n=3000, c=(0, 0, 0)):
    C = cam(p); az, el, r, d = reglage(C["pos"], c, n, n); return C, vcam(az, el, r, c, n, n)
def superpose(p, V, boite, ech, X=[], coul=((0, 255, 0), (255, 0, 255), (0, 255, 255), (255, 200, 0)), ep=1, C=None):
    im = np.asarray(redresse(p, V, boite, ech, C)).copy()
    for i, (x, f) in enumerate(X): im[contour(masque(V, x, f, boite, ech), ep)] = coul[i % len(coul)]
    return Image.fromarray(im)
from PIL import ImageFont
def grille(im, x0, y0, ech, pas=50, coul=(255, 255, 0)):
    """axes gradues en px du visionneur sur une image recadree"""
    im = im.copy(); d = ImageDraw.Draw(im); w, h = im.size
    for u in range(int(np.ceil(x0 / pas)) * pas, int(x0 + w / ech) + 1, pas):
        x = (u - x0) * ech; d.line([(x, 0), (x, h)], fill=coul, width=1); d.text((x + 2, 2), str(u), fill=(255, 0, 0))
    for v in range(int(np.ceil(y0 / pas)) * pas, int(y0 + h / ech) + 1, pas):
        y = (v - y0) * ech; d.line([(0, y), (w, y)], fill=coul, width=1); d.text((2, y + 1), str(v), fill=(255, 0, 0))
    return im
def vue_zoom(p, n=2400, demi=50.0, c=(0, 0, 0), C=None):
    """camera a la place de la photo, visant c, cadre de +-demi pouces a la distance de c"""
    C = C or cam(p); az, el, r, d = reglage(C["pos"], c, n, n); V = vcam(az, el, r, c, n, n); V["f"] = n / 2 / (demi / d); return C, V
