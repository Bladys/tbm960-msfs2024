# -*- coding: utf-8 -*-
"""Apres correction de la marge : les texels changes sont-ils tous HORS des ilots ? (dedans, rien ne doit bouger : les rendus deja controles restent valables)"""
import numpy as np, avion as A, rendu as R, uvmap as U, peintre as P
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
L = P.lot()
for alb in P.FLANCS:
    G = [i for i, g in enumerate(L.groupes) if g["alb"] == alb]; C = U.remplit(L.UV[np.isin(L.g, G)], 4096) >= 0; a, b = (np.asarray(Image.open(d + "/" + alb)).astype(int) for d in (A.TRAVAIL + "/avant_marge", R.SORTIE)); d = (a != b).any(-1); n = np.abs(a - b).max(-1); print("%-28s texels changes %7d, dont dans un ilot %d (ecart max %d)" % (alb, d.sum(), (d & C).sum(), n[C].max()), flush=True)
c, e = (np.asarray(Image.open(d + "/TBM960_EMPENNAGE_COMP.png")) for d in (A.TRAVAIL + "/avant_marge", R.SORTIE)); print("EMPENNAGE_COMP identique :", (c == e).all())
