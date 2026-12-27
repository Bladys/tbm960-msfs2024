# -*- coding: utf-8 -*-
"""Bords des images : la ou rien n'est peint, on recopie le pixel peint le plus proche.
De loin, le jeu utilise des images reduites ou le fond se melange aux bords des pieces : un fond noir y dessine des traits sombres sur les coutures.
python bords.py <dossier de textures> [...]      corrige TBM960_CONE_ALBD.png et TBM960_CONE_COMP.png de chaque dossier. Sans effet s'ils le sont deja."""
import os, sys
import numpy as np
from PIL import Image


def voisins(vide):
    """pour chaque pixel, indice du pixel peint le plus proche (sauts de moitie en moitie)"""
    H, L = vide.shape; Y, X = np.mgrid[0:H, 0:L].astype(np.int32); y, x = np.where(vide, -1, Y), np.where(vide, -1, X); d = np.where(vide, np.int64(1) << 40, 0); p = 1 << (max(H, L) - 1).bit_length() - 1
    while p:
        for dy in (-p, 0, p):
            for dx in (-p, 0, p):
                if not dy and not dx: continue
                a, b = slice(max(0, dy), H + min(0, dy)), slice(max(0, dx), L + min(0, dx)); c, e = slice(max(0, -dy), H + min(0, -dy)), slice(max(0, -dx), L + min(0, -dx))
                u, v = y[c, e], x[c, e]; n = (u.astype(np.int64) - Y[a, b]) ** 2 + (v.astype(np.int64) - X[a, b]) ** 2; m = (u >= 0) & (n < d[a, b])
                y[a, b] = np.where(m, u, y[a, b]); x[a, b] = np.where(m, v, x[a, b]); d[a, b] = np.where(m, n, d[a, b])
        p //= 2
    return y, x


def cone(dossier, cache={}):
    a, c = (os.path.join(dossier, "TBM960_CONE_%s.png" % k) for k in ("ALBD", "COMP"))
    if not os.path.exists(a): return "pas de cone ici"
    A = np.asarray(Image.open(a).convert("RGB")); V = (A == 0).all(-1)
    if V.mean() < .01: return "deja fait"
    k = V.tobytes()
    if k not in cache: cache[k] = voisins(V)
    y, x = cache[k]
    for p in (a, c):
        I = np.asarray(Image.open(p).convert("RGB")); J = I[y, x]; assert (J[~V] == I[~V]).all(), p; Image.fromarray(J).save(p + ".neuf", "PNG", compress_level=6); os.replace(p + ".neuf", p)
    return "%.1f %% de fond remplace" % (100 * V.mean())


if __name__ == "__main__":
    for d in sys.argv[1:]: print("%-34s %s" % (os.path.basename(d), cone(d)))
