# -*- coding: utf-8 -*-
"""Apres noircissement d'EMPENNAGE : les texels changes (par rapport a Noir_Integral, decor exclu) sont-ils tous dans les pieces choisies ou leur marge propre ? Cherche ceux qui bordent (moins de 8 texels) un ilot non choisi plus proche."""
import numpy as np, avion as A, rendu as R, uvmap as U, noircir as Z, peintre as P
from PIL import Image
alb = "TBM960_EMPENNAGE_ALBD.png"; L = P.lot(); G = [i for i, g in enumerate(L.groupes) if g["alb"] == alb]; m = np.isin(L.g, G); T, N, UV, g = L.P[m], L.N[m], L.UV[m], L.g[m]; nom = np.array([q["noeud"] for q in L.groupes])[g]; c = T.mean(1)
z = (nom == "FUSELAGE_MESH") & ((c[:, 1] > 29) | Z.dans(T, Z.ANTENNE) | Z.dans(T, Z.GRILLE)); n = 4096; C = U.remplit(UV, n); a, b = np.asarray(Image.open(R.NOIR + "/" + alb)).astype(int), np.asarray(Image.open(R.SORTIE + "/" + alb)).astype(int)
noirci = (a.min(2) > 110) & (b.max(2) < 45); inside = C >= 0; print("noircis", noirci.sum(), "| dans un ilot choisi", (noirci & inside & z[np.maximum(C, 0)]).sum(), "| dans un ilot NON choisi", (noirci & inside & ~z[np.maximum(C, 0)]).sum(), "| hors ilots", (noirci & ~inside).sum())
E = U.etend(C, 8); marge = (E >= 0) & ~inside; mauvais = noirci & marge & ~z[np.maximum(E, 0)]; print("dans la marge de 8 texels d'un ilot non choisi :", mauvais.sum()); yy, xx = np.nonzero(mauvais)
if len(yy):
    q = E[yy, xx]; nn = nom[q]; cc = c[q]
    for s in np.unique(nn): k = nn == s; print("   ", s, k.sum(), "x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f" % (cc[k, 0].min(), cc[k, 0].max(), cc[k, 1].min(), cc[k, 1].max(), cc[k, 2].min(), cc[k, 2].max()))
    np.save(A.TRAVAIL + "/mauvais.npy", np.stack([yy, xx]))
