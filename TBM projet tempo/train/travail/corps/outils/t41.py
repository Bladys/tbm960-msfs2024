# -*- coding: utf-8 -*-
"""Axe chrome sur 28kemb : diametre et position d'apres ses deux bords ; oreille et mastic."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo, K
A = Photo("28kemb"); ya, za = K.Y_AXE_AVANT, K.Z_AXE_AVANT; print("K axe Y %.2f Z %.2f r %.2f" % (ya, za, K.AXE_CHROME["r"]))
def ecart(u, v):
    """distance signee du rayon a l'axe (positive : au-dessus)"""
    C, d = A.rayon(u, v); a = np.array([1.0, 0, 0]); n = np.cross(d, a); n /= np.linalg.norm(n); e = (np.array([0, ya, za]) - C) @ n; n = n if n[1] > 0 else -n; return -(np.array([0, ya, za]) - C) @ n
for x in (400, 430, 450): print("x", x, "haut gris %.3f  haut noir %.3f  bas %.3f" % (ecart(x, 581), ecart(x, 595), ecart(x, 700)))
for n, p in (("oreille haut", (290, 518)), ("rondelle creme haut", (225, 549)), ("rondelle creme bas", (225, 743)), ("mastic haut", (373, 565)), ("mastic bas", (420, 729))): print(n, "%.3f" % ecart(*p))
for n, p, z in (("rondelle creme bord gauche", (207, 640), 3.4), ("oreille bord gauche", (229, 640), 3.7), ("oreille face interieure", (352, 640), 3.7), ("oreille coin interieur", (366, 640), 3.0), ("mastic bord", (384, 640), 3.05), ("bout de la langue", (440, 710), 2.3)): print(n, "a Z", z, "X %.2f Y %.2f" % tuple(A.sur(*p, "Z", z)[:2]))
