# -*- coding: utf-8 -*-
"""EMPENNAGE : a quelles pieces appartiennent les marges claires bordant un ilot sombre, absentes chez le temoin ?"""
import numpy as np, avion as A, rendu as R, uvmap as U, peintre as P
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
alb = "TBM960_EMPENNAGE_ALBD.png"; M = np.load(A.TRAVAIL + "/marge_EMPENNAGE.npy"); y, x, vy, vx = M.T; a, t = (np.asarray(Image.open(d + "/" + alb).convert("RGB")) for d in (R.SORTIE, R.NOIR)); clair = (a[y, x].max(1) > 120) & (a[vy, vx].max(1) <= 120); y, x, vy, vx = (q[clair] for q in (y, x, vy, vx)); print("marges claires contre un bord sombre :", len(y))
c = a[y, x].astype(int); rouge = c[:, 0] - c[:, 1] > 60; neuf = np.abs(a[y, x].astype(int) - t[y, x].astype(int)).max(1) > 20; bord = np.abs(a[vy, vx].astype(int) - t[vy, vx].astype(int)).max(1) > 20
for n, m in (("marge rouge ou blanche peinte par moi", neuf & ~bord), ("marge peinte et bord change", neuf & bord), ("marge inchangee, bord noirci par moi", ~neuf & bord), ("rien change", ~neuf & ~bord)): print("  %-42s %6d dont rouges %6d ; marge mediane %s, bord median %s, bord temoin %s" % (n, m.sum(), (m & rouge).sum(), np.median(a[y[m], x[m]], 0) if m.any() else "-", np.median(a[vy[m], vx[m]], 0) if m.any() else "-", np.median(t[vy[m], vx[m]], 0) if m.any() else "-"))
L = P.lot(); G = [i for i, g in enumerate(L.groupes) if g["alb"] == alb]; k = np.nonzero(np.isin(L.g, G))[0]; C = U.remplit(L.UV[k], 4096); f = k[C[vy, vx]]; ctr = L.T[f].mean(1) if hasattr(L, "T") else None
for n, m in (("peint", neuf & ~bord), ("noirci", ~neuf & bord)):
    if not m.any(): continue
    print(n); g = L.g[f[m]]; u, nb = np.unique(g, return_counts=True)
    for i, q in sorted(zip(u, nb), key=lambda z: -z[1])[:8]:
        z = m.copy(); z[m] = g == i; print("    %-24s %-22s %6d texels ; ilot autour de u %4d-%4d v %4d-%4d%s" % (L.groupes[i]["noeud"], L.groupes[i]["mat"], q, *np.percentile(x[z], (5, 95)), *np.percentile(y[z], (5, 95)), "" if ctr is None else " ; position x %.0f a %.0f, y %.0f a %.0f, a %.0f a %.0f" % tuple(np.percentile(ctr[z][:, j], w) for j in (0, 1, 2) for w in (5, 95))))
