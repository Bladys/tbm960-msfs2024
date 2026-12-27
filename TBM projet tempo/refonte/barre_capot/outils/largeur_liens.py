# -*- coding: utf-8 -*-
"""Largeur des liens bleus et des rubans bruns du bras de haut (gauche), lue sur les vraies images : le bras est deroule avec la camera calee, puis on mesure les bandes de couleur le long de l'axe."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/barre_capot/outils")
import numpy as np, projette as p
from PIL import Image
a, b = np.array((11.42, 6.86, 35.25)), np.array((20.01, 10.30, 68.4)); t = (b - a) / np.linalg.norm(b - a); r = .64; S = np.arange(40, 67, .02)
for n in ("865d", "877", "874"):
    I = np.asarray(Image.open(p.VD + "/v%s.png" % n).convert("RGB")).astype(float); c = np.array(p.Q["cameras"][p.Q["vues"][n]["cam"]]["C"]); cam = np.array([c[0], c[1], (-c[2] - 3.85 - 31.53) * .967 + 31.6]); L = []
    for ang in (-35, -15, 5, 25):
        Q = a + (b - a) * ((S - a[2]) / (b[2] - a[2]))[:, None]; w = cam - Q; w = w - (w @ t)[:, None] * t; w /= np.linalg.norm(w, axis=1)[:, None]; h = np.cross(t, w); k = np.radians(ang); P = Q + r * (np.cos(k) * w + np.sin(k) * h); u, _ = p.projette(n, P); ok = (u[:, 0] > 1) & (u[:, 0] < I.shape[1] - 2) & (u[:, 1] > 1) & (u[:, 1] < I.shape[0] - 2)
        c_ = np.full((len(S), 3), np.nan); c_[ok] = I[u[ok, 1].astype(int), u[ok, 0].astype(int)]; bleu = (c_[:, 2] > c_[:, 0] + 50) & (c_[:, 2] > 110); brun = (c_[:, 0] > c_[:, 2] + 45) & (c_[:, 0] > 90) & (c_[:, 0] < 215)
        def bandes(m):
            d = np.diff(np.r_[0, m.astype(int), 0]); i, j = np.where(d == 1)[0], np.where(d == -1)[0]; return [(S[x], S[min(y, len(S) - 1)] - S[x]) for x, y in zip(i, j) if y - x >= 5]
        L.append((ang, bandes(bleu), bandes(brun)))
    print(n, "%.0f px par pouce" % p.echelle(n, Q[len(Q) // 2]))
    for ang, B, R in L: print("   angle %4d  liens" % ang, " ".join("%.2f(%.2f)" % (x + l / 2, l) for x, l in B), "| rubans", " ".join("%.2f(%.2f)" % (x + l / 2, l) for x, l in R))
