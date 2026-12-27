# -*- coding: utf-8 -*-
"""Grille arriere droite et antenne plate aux niveaux 1 et 2, avec Noir_Integral puis avec la livree."""
import numpy as np, avion as A, rendu as R
from PIL import Image
o = []
for niv in (0, 1, 2):
    L = A.complet(niv=niv, modules=("TBM960_FUSELAGE", "TBM960_CAPOT"), garde=A.dehors); S = R.Scene(L, nom="gn"); T = []
    for d in (R.NOIR, R.SORTIE):
        for c, l in (((-5, -285), 26.), ((-21, -82), 26.)):
            K = R.ortho(False, c, l, 640, 400); im, X = R.rendu(S, K, 640, 400, R.Tex([d, R.TEX]), fond=(.7, .7, .75), soleil=(-.6, .5, .5)); T.append(im)
            if d == R.SORTIE and c[1] == -285:
                t = X[0][0]; I = np.unique(t[t >= 0]); G = L.g[I]; print("niveau", niv, [(L.groupes[g]["noeud"], L.groupes[g]["mat"], int((G == g).sum())) for g in np.unique(G)])
    S.ferme(); o.append(np.concatenate(T, 1))
Image.fromarray(np.concatenate(o)).resize((1920, 900), Image.LANCZOS).save(A.TRAVAIL + "/grille_niv.png")
