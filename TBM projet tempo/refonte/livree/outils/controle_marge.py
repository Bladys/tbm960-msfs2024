# -*- coding: utf-8 -*-
"""Marge des ilots : a chaque niveau reduit (blocs de 2, 4, 8, 16 texels), compare la moyenne du bloc entier a la moyenne des seuls texels d'ilot. Bords d'ilots seulement (blocs couverts entre 15 et 85 %). Ecart en valeurs 0-255 ; temoin : Noir_Integral."""
import numpy as np, avion as A, rendu as R, uvmap as U, peintre as P
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
L = P.lot()
for alb in P.FLANCS:
    G = [i for i, g in enumerate(L.groupes) if g["alb"] == alb]; C = U.remplit(L.UV[np.isin(L.g, G)], 4096) >= 0; a, b = (np.asarray(Image.open(d + "/" + alb).convert("RGB")).astype(np.float32) for d in (R.NOIR, R.SORTIE)); dec = (np.abs(b - a).max(2) > 40); t = []
    for k in (2, 4, 8, 16):
        n = 4096 // k; r = lambda x: x.reshape(n, k, n, k, -1).mean((1, 3)); c = r(C.astype(np.float32))[..., 0]; bord = (c > .15) & (c < .85) & (r((dec & C).astype(np.float32))[..., 0] > .02)
        if not bord.any(): t.append("%2d : -" % k); continue
        e = [np.abs(r(x)[bord] - (r(x * C[..., None])[bord] / c[bord][:, None])).max(1) for x in (a, b)]; t.append("blocs de %2d (%5d) : temoin med %.1f p95 %.1f | livree med %.1f p95 %.1f" % (k, bord.sum(), np.median(e[0]), np.percentile(e[0], 95), np.median(e[1]), np.percentile(e[1], 95)))
    print(alb); [print("    ", q) for q in t]
