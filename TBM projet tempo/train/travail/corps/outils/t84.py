# -*- coding: utf-8 -*-
"""Petite oreille : boulon d'arret de l'axe et largeur de la joue, sur gar_haut (w74.jpg) et sur la fonderie (w75.jpg)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, rayons as Ry
from trace import Photo, Vue
from t71 import brut
def lecteur(n, c, demi, t=900):
    V = Vue(n, 1.0); a, b = V.px(np.array([c, (c[0], c[1] + 1, c[2])])); u = np.hypot(*(a - b)); r = demi * u; x0, y0 = int(a[0] - r), int(a[1] - r); P = Photo(n); inv = lambda p: ((V.px(np.array([p]))[0] - [x0, y0]) * t / (2 * r)).round(0); return (lambda X, Y, ax, v: P.sur(x0 + X * 2 * r / t, y0 + Y * 2 * r / t, ax, v)), P, inv
q, P, inv = lecteur("gar_haut", (1.2, 21.9, 2.5), 2.0); C, d = P.rayon(300, 300); print("camera gar_haut dans T", np.round(C, 1))
v = C - np.array([.9, 22.1, 3.4]); v /= np.linalg.norm(v); print("direction oreille -> camera", np.round(v, 2), "elevation dans T %.0f, azimut %.0f" % (np.degrees(np.arcsin(v[1])), np.degrees(np.arctan2(v[0], v[2]))))
for n, p in (("boulon centre", (350, 114)), ("boulon haut", (350, 35)), ("boulon bas", (350, 200)), ("joue int", (237, 400)), ("joue ext", (490, 400)), ("axe haut", (100, 180)), ("axe bas", (100, 500)), ("bord bas joue", (300, 700))): print("  %-14s" % n, p, *["Z%.1f %s" % (z, np.round(q(*p, "Z", z), 2)[:2]) for z in (2.5, 3.0, 3.4)])
print("  trou gauche  ", *["X%.2f : haut %s bas %s av %s arr %s" % (x, *[np.round(q(*p, "X", x), 2)[1:] for p in ((575, 174), (575, 484), (538, 330), (618, 330))]) for x in (1.24, 1.45)])
print("modele : boulon attendu selon phi (centre de tete, rho .90)")
for f in (-10, 0, 5, 10, 15, 20): a = np.radians(f); print("   phi", f, inv((.9, 21.97 + .90 * np.sin(a), 2.45 + .90 * np.cos(a))))
print("   axe : centre du bout", inv((1.45, 21.95, 2.55)), inv((1.24, 21.95, 2.55)))
qF, qB = "F:1.0,21.8,2.6:1000:-90", "B:1.4,21.9,1.8:1000:-90"
print("F : boulon, vis, silhouette du flanc")
for n, a in (("bout du boulon", (510, 490)), ("ecrou", (515, 490)), ("rondelle ext d", (632, 480)), ("rondelle ext g", (400, 495)), ("bord ext joue", (648, 440)), ("bord ext joue", (700, 250)), ("bord ext joue", (605, 620)), ("ouverture", (408, 352))): print("  %-16s" % n, *["z%.1f %s" % (z, np.round(Ry.sur_z("F", *brut(qF, *a), z), 2)[:2]) for z in (2.2, 3.0, 3.4)])
