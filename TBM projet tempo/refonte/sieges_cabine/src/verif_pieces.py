# -*- coding: utf-8 -*-
"""Verifications avant de conclure : ceintures (triangles par morceau clair), cadres de hublot (couleur peinte), appuie-tete (largeur), etiquettes posees sur la cabine."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from cabine_morceaux import *
import numpy as np, scene
from lumiere import carte
V, U, N, c, ar, au, col, S = morceaux(); A = carte("TBM960_CABINE_ALBD.png"); h = A.shape[0]; w = U.mean(1) % 1; C = A[(w[:, 1] * h).astype(int), (w[:, 0] * h).astype(int)].astype(float); L = []
for k in range(c.max() + 1):
    g = c == k; x = V[g].reshape(-1, 3); L.append((k, int(g.sum()), np.average(C[g], axis=0, weights=ar[g] + 1e-12).round().astype(int), x.min(0), x.max(0), ar[g].sum()))
print("-- morceaux clairs pres des sieges (sangles, boucles)")
for k, n, q, a, b, s in sorted(L, key=lambda e: -e[5]):
    if q.min() > 135 and a[2] > -6.2 and b[2] < -4.2 and abs((a[0] + b[0]) / 2) < .5 and b[1] < .5 and a[1] > -.3: print("  morceau %3d %5d t %7.0f cm2 rvb %s  x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (k, n, s * 1e4, q, a[0], b[0], a[1], b[1], a[2], b[2]))
print("-- cadres de hublot")
for k, n, q, a, b, s in L:
    if n in (142, 290): print("  morceau %3d %5d t %6.0f cm2 rvb %s z %.3f..%.3f epaisseur x %.0f mm" % (k, n, s * 1e4, q, a[2], b[2], 1e3 * (b[0] - a[0])))
print("-- appuie-tete")
for k, n, q, a, b, s in L:
    if n in (456, 400) and a[1] > .2: print("  morceau %3d %5d t largeur %.0f hauteur %.0f profondeur %.0f mm rvb %s" % (k, n, 1e3 * (b[0] - a[0]), 1e3 * (b[1] - a[1]), 1e3 * (b[2] - a[2]), q))
