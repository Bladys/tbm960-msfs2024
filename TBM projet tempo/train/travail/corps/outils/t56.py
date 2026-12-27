# -*- coding: utf-8 -*-
"""Hauteur du pli entre le fut et la jupe sur la photo officielle : rayon de chaque pixel lu, coupe avec le cylindre du fut. Decalage de la camera corrige sur les deux trous de la nervure."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Vue, Photo
V = Vue("gar_haut", 6.0); q = V.px(np.array([(.1, 17.4, 2.4)]))[0]; b = (int(q[0] - 700), int(q[1] - 700)); k = 1400 / 900; P = Photo("gar_haut")
def vue(x, y): return (b[0] + x * k) / 6, (b[1] + y * k) / 6
def zoom(p): q = V.px(np.array([p]))[0]; return (q[0] - b[0]) / k, (q[1] - b[1]) / k
print("trous projetes (18.05 / 16.40, Z 2.70) :", np.round(zoom((.2, 18.05, 2.7)), 0), np.round(zoom((.2, 16.40, 2.7)), 0), " lus : (480, 205) (408, 530)")
dx, dy = np.mean([np.array(zoom((.2, 18.05, 2.7))) - (480, 205), np.array(zoom((.2, 16.40, 2.7))) - (408, 530)], 0); print("decalage", dx, dy)
for n, x, y, R in (("pli gauche image", 110, 490, 1.84), ("pli", 200, 460, 1.84), ("pli pres nervure", 270, 455, 1.84), ("pli droite", 580, 455, 1.84), ("pli", 700, 480, 1.84), ("pli", 800, 515, 1.84), ("pli bout droit", 895, 560, 1.84), ("ligne basse gauche", 10, 815, 2.35), ("ligne basse", 100, 775, 2.35), ("ligne basse droite", 600, 770, 2.35), ("haut embase", 600, 215, 1.9), ("embase", 600, 250, 1.95), ("embase", 575, 450, 1.95)):
    C, d = P.rayon(*vue(x + dx, y + dy)); A = d[0] ** 2 + d[2] ** 2; B = 2 * (C[0] * d[0] + C[2] * d[2]); c = C[0] ** 2 + C[2] ** 2 - R * R; D = B * B - 4 * A * c
    if D < 0: print("%-20s hors du cylindre" % n); continue
    t = (-B - np.sqrt(D)) / 2 / A; p = C + t * d; print("%-20s X %.2f  Y %.2f  Z %.2f" % (n, *p))
