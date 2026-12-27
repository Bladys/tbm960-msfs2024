# -*- coding: utf-8 -*-
"""Rapport de lumiere barre / bras blanc, vraie image et modele, aux memes endroits de la meme image : python couleur_barre.py <dossier de rendus>"""
import sys, os
import numpy as np
from PIL import Image
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; D = sys.argv[1]; lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def med(im, x, y, r): 
    a = np.asarray(im.convert("RGB"))[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].reshape(-1, 3); return np.median(a, 0)
# rectangles (dans l'image de la video) : colonne de la barre, tube blanc ; reperes lus sur les planches comparees
V = {"865d": dict(barre=[(x, y) for y in range(60, 300, 20) for x in range(1150, 1190, 3)], blanc=[(x, 640) for x in range(1300, 1500, 10)])}
for v, q in V.items():
    ph = Image.open(T + "outils/video_moteur/v%s.png" % v).convert("RGB"); r = Image.open(os.path.join(D, "r_v%s.png" % v)).convert("RGB"); k = r.width / ph.width; print(v, "photo", ph.size, "rendu", r.size)
    # barre : a chaque hauteur, moyenne en travers de la barre (bords trouves par le contraste au voisinage de la colonne attendue)
    for nom, im, f in (("vrai", ph, 1.0), ("modele", r, k)):
        a = np.asarray(im, float) / 255; print("  ", nom, "bande en travers, y = 100, 160, 220 (photo) :")
        for y in (100, 160, 220):
            l = a[int(y * f), int(1120 * f):int(1230 * f)]; print("     ", [int(round(255 * float(p.mean()))) for p in l[::max(1, int(6 * f))]])
