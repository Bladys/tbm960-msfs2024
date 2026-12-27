# -*- coding: utf-8 -*-
"""Bord exterieur du talon droit et de la boite gauche sur les photos de face du 960 (w51.jpg), pour plusieurs Z ; oreilles sur 3l95vt (w71.jpg)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo, Vue
def lecteur(n, c, demi, t=900):
    V = Vue(n, 1.0); a, b = V.px(np.array([c, (c[0], c[1] + 1, c[2])])); u = np.hypot(*(a - b)); r = demi * u; x0, y0 = int(a[0] - r), int(a[1] - r); P = Photo(n); return (lambda X, Y, ax, v: P.sur(x0 + X * 2 * r / t, y0 + Y * 2 * r / t, ax, v)), P
q, P = lecteur("7b222a", (-1.3, 16.2, 1), 1.9)
C, d = P.rayon(100, 100); print("camera 7b222a dans T", np.round(C, 1))
print("7b222a, bord exterieur droit")
for p in ((160, 600), (157, 680), (152, 760), (150, 850), (148, 895)): print("  ", p, *["Z%.1f %s" % (z, np.round(q(*p, "Z", z), 2)[:2]) for z in (0, .6, 1.2, 1.8)])
print("bord bas de la jupe, droite :", *["Z%.1f %s" % (z, np.round(q(160, 700, "Z", z), 2)[:2]) for z in (1.8, 2.2)])
q, P = lecteur("7b222a", (1.3, 16.2, 1), 1.9)
print("7b222a, boite gauche")
for p in ((780, 344), (795, 360), (800, 500), (803, 700), (804, 850), (805, 895)): print("  ", p, *["Z%.1f %s" % (z, np.round(q(*p, "Z", z), 2)[:2]) for z in (-.6, 0, .6, 1.05)])
q, P = lecteur("3l95vt", (-1.6, 21.9, 2.5), 2.3); f = 900 / 662.
C, d = P.rayon(100, 100); print("camera 3l95vt dans T", np.round(C, 1))
print("3l95vt, grande oreille")
for n, p in (("bord ext haut", (110, 130)), ("bord ext", (105, 300)), ("bord ext", (118, 480)), ("coin bas", (133, 590)), ("diagonale", (180, 625)), ("diagonale", (215, 655)), ("haut", (200, 97)), ("haut int", (320, 97)), ("bord int", (335, 420)), ("rondelle ext", (62, 300)), ("axe haut", (420, 222)), ("axe bas", (420, 408)), ("anneau haut g", (360, 130)), ("anneau haut d", (560, 38))):
    print("  %-14s" % n, p, *["Z%.1f %s" % (z, np.round(q(p[0] * f, p[1] * f, "Z", z), 2)[:2]) for z in (.5, 1.5, 2.5, 3.0)])
print("modele, meme cadrage")
for n, p in (("bord ext", (83, 300)), ("bord ext bas", (118, 640)), ("haut", (200, 103)), ("rondelle ext", (41, 300)), ("axe haut", (420, 235)), ("axe bas", (420, 400))):
    print("  %-14s" % n, p, *["Z%.1f %s" % (z, np.round(q(p[0] * f, p[1] * f, "Z", z), 2)[:2]) for z in (.5, 1.5, 2.5, 3.0)])
