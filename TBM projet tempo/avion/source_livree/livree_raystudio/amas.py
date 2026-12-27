# -*- coding: utf-8 -*-
"""Amas 3D des zones claires non metalliques de l'empennage et des etiquettes blanches ou rouges : une ligne par objet (antennes, plaque, logo)."""
import sys
import numpy as np
from PIL import Image
import avion as A, rendu as R
from uvmap import remplit


def amas(P, r):
    """regroupe les points par cases de r pouces qui se touchent"""
    c = np.floor(P / r).astype(int); u, inv = np.unique(c, axis=0, return_inverse=True); inv = inv.ravel(); d = {tuple(k): i for i, k in enumerate(u)}; e = -np.ones(len(u), int); n = 0
    for i in range(len(u)):
        if e[i] >= 0: continue
        pile = [i]; e[i] = n
        while pile:
            x, y, z = u[pile.pop()]
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        j = d.get((x + dx, y + dy, z + dz))
                        if j is not None and e[j] < 0: e[j] = n; pile.append(j)
        n += 1
    return e[inv], n


if __name__ == "__main__":
    n = 2048; L = A.complet(modules=("TBM960_FUSELAGE",), garde=lambda a, b, c, d: c in ("TBM960_EMPENNAGE", "TBM960_ETIQUETTES"))
    for t in ("EMPENNAGE", "ETIQUETTES"):
        k = np.array([g["mat"] == "TBM960_" + t for g in L.groupes])[L.g]; I = np.nonzero(k)[0]; C = remplit(L.UV[I], n, ids=I); x = np.asarray(Image.open(R.NOIR + "/TBM960_%s_ALBD.png" % t).resize((n, n), Image.NEAREST)).astype(int); a = x[..., :3]; l = a.mean(2); s = a.max(2) - a.min(2)
        if t == "EMPENNAGE": c = np.asarray(Image.open(R.NOIR + "/TBM960_EMPENNAGE_COMP.png").convert("RGB").resize((n, n), Image.NEAREST)).astype(int); b = (C >= 0) & (l > 150) & (s < 20) & (c[..., 2] < 60)
        else: b = (C >= 0) & (x[..., 3] > 120)
        T = C[b]; P = L.P[T].mean(1); e, m = amas(P, 2.5); co = a[b]; print("==", t, m, "amas")
        for q in range(m):
            z = e == q
            if z.sum() < 25: continue
            p = P[z]; yx = np.argwhere(b)[z] * 2; print("  %6d texels  x %6.1f %6.1f  y %6.1f %6.1f  a %7.1f %7.1f  couleur %s  texture x %d-%d y %d-%d" % (z.sum(), p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max(), p[:, 2].min(), p[:, 2].max(), np.median(co[z], 0).astype(int), yx[:, 1].min(), yx[:, 1].max(), yx[:, 0].min(), yx[:, 0].max()))
