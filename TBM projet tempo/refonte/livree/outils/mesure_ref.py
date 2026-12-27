# -*- coding: utf-8 -*-
"""Mesure des bandes rouges sur les vues gauche et droite de reference (3840 x 2160) : centres et epaisseurs, en pixels ; silhouette haute et basse."""
import sys
import numpy as np
from PIL import Image
import avion as A
V = A.ANCIEN + "/archive/Raystudio-TBM960-Black-Edition/01_Vues_4K/"


def rouge(I):
    I = I.astype(int); r, g, b = I[..., 0], I[..., 1], I[..., 2]; return (r > 110) & (r > 1.9 * g) & (r > 1.9 * b)


def runs(m):
    d = np.diff(np.r_[0, m.astype(int), 0]); return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]))


if __name__ == "__main__":
    for nom, s in (("01_Gauche.png", 1), ("02_Droite.png", -1)):
        I = np.asarray(Image.open(V + nom).convert("RGB")); 
        if s < 0: I = I[:, ::-1]
        R = rouge(I); G = I.astype(int).sum(2) < 3 * 215; print(nom, I.shape)
        for x in list(range(600, 3400, 50)):
            q = [(a, b) for a, b in runs(R[:, x]) if b - a >= 4]; print("%5d" % x, " ".join("%d-%d" % t for t in q))
