# -*- coding: utf-8 -*-
"""Quelle piece est la barre blanche du flanc droit, vers a -75 a -90, y -21 ? Et quelles autres pieces claires reste-t-il dehors ?"""
import numpy as np, avion as A, rendu as R
from PIL import Image
L = A.complet(modules=("TBM960_CAPOT", "TBM960_FUSELAGE", "TBM960_TRAIN"), garde=A.dehors); S = R.Scene(L, nom="barre"); W, H = 1200, 700
K = R.ortho(False, (-20.0, -84.0), 36.0, W, H); tri, u, v, d = S.lance(K, W, H); im, _ = R.rendu(S, K, W, H, R.Tex([R.SORTIE, R.TEX]), fond=(.7, .7, .75), soleil=(-.6, .5, .5)); S.ferme(); Image.fromarray(im).save(A.TRAVAIL + "/barre.png")
g = np.where(tri >= 0, L.g[np.maximum(tri, 0)], -1)
for i in np.unique(g[g >= 0]):
    z = g == i; yy, xx = np.nonzero(z); q = L.groupes[i]; uv = L.UV[tri[z]].mean(1); print("%-22s %-24s %-32s %7d px  colonnes %d-%d lignes %d-%d uv %.3f-%.3f %.3f-%.3f" % (q["noeud"], q["mat"], q["alb"], z.sum(), xx.min(), xx.max(), yy.min(), yy.max(), uv[:, 0].min(), uv[:, 0].max(), uv[:, 1].min(), uv[:, 1].max()))
