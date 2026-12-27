# -*- coding: utf-8 -*-
"""encre.py : graisse des textes, par la quantite de lumiere (surface d'encre ramenee a la largeur d'un filet voisin), photo contre apercu."""
import sys; sys.path.insert(0, ".")
import numpy as np, ortho as O
from PIL import Image
px = 12; li = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def lum(im): a = li(np.asarray(im.convert("RGB"), float) / 255); return a @ [.2126, .7152, .0722]
def fond(a): return np.percentile(a, 30)
def aire_texte(L, U0, V1, u0, u1, v0, v1):
    a = L[int((V1 - v1) * px):int((V1 - v0) * px), int((u0 - U0) * px):int((u1 - U0) * px)]; h = np.r_[a[0], a[-1], a[:, 0], a[:, -1]]; return (a - np.median(h)).sum() / px ** 2
def trait_v(L, U0, V1, u, v0, v1, d=1.6):               # filet vertical : exces integre en travers, par mm
    a = L[int((V1 - v1) * px):int((V1 - v0) * px), int((u - d - U0) * px):int((u + d - U0) * px)]; b = np.minimum(np.median(a[:, :4]), np.median(a[:, -4:])); return (a.mean(0) - np.median(np.r_[a[:, :4].ravel(), a[:, -4:].ravel()])).sum() / px
def trait_h(L, U0, V1, u0, u1, v, d=1.6): a = L[int((V1 - v - d) * px):int((V1 - v + d) * px), int((u0 - U0) * px):int((u1 - U0) * px)]; return (a.mean(1) - np.median(np.r_[a[:4].ravel(), a[-4:].ravel()])).sum() / px
R = "rendus/"; ap = Image.open(R + "ap_n_colg_bas.png").convert("RGB"); s = ap.size[0] / 82.0
def notre(u0, u1, v0, v1): return ap.crop((int((u0 + 567) * s), int((82 - v1) * s), int((u1 + 567) * s), int((82 - v0) * s))).resize((int((u1 - u0) * px), int((v1 - v0) * px)), Image.LANCZOS)
for nom, (u0, u1, v0, v1), T, F in (("SEATS HTRS (V)", (-545, -485, -110, -45), (-535, -512, -65.2, -60.2), ("h", -506, -497, -92.9)), ("MASTER (V)", (-545, -485, -110, -45), (-531.5, -515.5, -70.2, -65.4), ("h", -506, -497, -92.9)), ("CB LIGHT (V)", (-545, -485, -60, 10), (-532, -515, -28.2, -23.4), ("h", -520, -500, -52)), ("BARO (V)", (-545, -485, -20, 30), (-523, -510, 11.5, 16.5), ("h", -520, -500, -11.5)), ("DISPLAY (E)", (-545, -485, 10, 60), (-519, -503.5, 49.2, 53.6), ("h", -525, -500, 20.8)), ("BACKUP (E)", (-545, -485, 10, 60), (-519, -503.5, 44.2, 48.6), ("h", -525, -500, 20.8))):
    ph = O.ortho(nom[-2], "colonne", u0, u1, v0, v1, px, 0, 1.0); 
    for q, im in (("photo", ph), ("apercu", notre(u0, u1, v0, v1))):
        L = lum(im); best = max((trait_h(L, u0, v1, F[1], F[2], F[3] + e / 10) for e in range(-12, 13))); t = aire_texte(L, u0, v1, *T); print("%-15s %-7s texte %.3f  filet %.4f  rapport %.2f mm" % (nom, q, t, best, t / best))
