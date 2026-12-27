# -*- coding: utf-8 -*-
"""essai_console.py (sans Blender) : jour entre le bord interieur du siege pilote et la console (mailles relues par voisins.py), siege dans toutes ses positions. Meme methode que murs.py, cote allee."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, murs
from murs import *


def console(cote):
    A = np.load(T + "voisins_mailles.npz"); L, H = int((A1 - A0) / P), int((Y1 - Y0) / P); B = np.full(H * L, -99.0); Q = np.full(H * L, -1); noms = sorted({k[:-2] for k in A if k.split("|")[0] in ("console", "planche_centre", "volants")})
    for i, n in enumerate(noms):
        b_ = A[n + "|v"].astype(float) / .0254; w = np.stack([b_[:, 0] * cote, b_[:, 2], -b_[:, 1]], 1); t = A[n + "|t"]
        if w[:, 0].max() < 0 or w[:, 2].max() < A0 or w[:, 2].min() > A1 or w[:, 1].min() > Y1: continue
        t = t[(w[t][:, :, 0] < 12).all(1) & (w[t][:, :, 0] > 0).any(1)]
        if not len(t): continue
        p = np.stack([(w[:, 2] - A0) / P, (w[:, 1] - Y0) / P], 1); px, k, b1, b2 = raster(p, t, H, L); x = w[t[k, 0], 0] * (1 - b1 - b2) + w[t[k, 1], 0] * b1 + w[t[k, 2], 0] * b2; o = np.argsort(x); g = x[o] > B[px[o]]; px, x = px[o][g], x[o][g]; np.maximum.at(B, px, x); Q[px[np.abs(B[px] - x) < 1e-9]] = i
    return B.reshape(H, L), Q.reshape(H, L), noms


if __name__ == "__main__":
    f = sys.argv[1] if len(sys.argv) > 1 else T + "basses.npz"; S = siege(f, ("assise", "dossier"))
    for c in (1, -1):
        B, Q, noms = console(c)
        for n, p in S.items():
            p = p.copy(); p[:, 0] = 2 * 12.3 - p[:, 0]          # bord allee : symetrique du bord exterieur
            for av in (-125, 0, 35, 70):
                for ha in (-15, 0, 25):
                    q = p + np.array([0, ha / 25.4, av / 25.4]); i, j = ((q[:, 1] - Y0) / P).astype(int), ((q[:, 2] - A0) / P).astype(int); g = (i >= 0) & (j >= 0) & (i < B.shape[0]) & (j < B.shape[1])
                    if not g.any(): continue
                    d = (q[g, 0] - B[i[g], j[g]]) * 25.4; k = int(np.argmin(d)); e = q[g][k]; w = Q[i[g][k], j[g][k]]
                    if d[k] < 500: print("%2d %-8s avance %4d hauteur %3d : %6.1f mm a x %.2f y %.2f a %.2f %s" % (c, n, av, ha, d[k], *e, noms[w]))
