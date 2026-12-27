# -*- coding: utf-8 -*-
"""Eclat blanc de l'emplanture gauche : quelle piece, quelle texture ?"""
import numpy as np, avion as A, rendu as R
from PIL import Image
L = A.complet(modules=("TBM960_AILE_GAUCHE", "TBM960_FUSELAGE", "TBM960_TRAIN_GAUCHE"), garde=A.dehors); S = R.Scene(L, nom="eclat"); W, H = 1300, 900; K = R.cam((170, 190, -40), (52, -8, -140), .15); tri, u, v, d = S.lance(K, W, H); z = tri[408:432, 448:478]; I = np.unique(z[z >= 0]); print("triangles vus :", len(I))
w = 1 - u - v; g = L.g[I]
for i in np.unique(g): G = L.groupes[i]; T = I[g == i]; print("  ", G["noeud"], G["mat"], G["alb"], (np.isin(z, T)).sum(), "px  x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f" % (L.P[T][..., 0].min(), L.P[T][..., 0].max(), L.P[T][..., 1].min(), L.P[T][..., 1].max(), L.P[T][..., 2].min(), L.P[T][..., 2].max()))
yy, xx = np.nonzero(tri[408:432, 448:478] >= 0); t = z[yy, xx]; P = L.P[t]; uu, vv = u[408:432, 448:478][yy, xx][:, None], v[408:432, 448:478][yy, xx][:, None]; p = P[:, 0] * (1 - uu - vv) + P[:, 1] * uu + P[:, 2] * vv; c = p.mean(0); print("centre", c.round(1)); T = []
n = np.array([.45, .75, .48]); n /= np.linalg.norm(n)
for dos in (R.NOIR, R.SORTIE): im, _ = R.rendu(S, R.cam(c + n * 60, c, .06), 800, 600, R.Tex([dos, R.TEX]), fond=(.95, .95, .95), soleil=(.55, .75, .35)); T.append(im)
S.ferme(); Image.fromarray(np.concatenate(T, 1)).save(A.TRAVAIL + "/eclat.png")
