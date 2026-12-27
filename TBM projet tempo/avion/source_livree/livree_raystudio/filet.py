# -*- coding: utf-8 -*-
"""Gros plan du joint bas de la porte de capot, avec Noir_Integral puis avec la livree : le filet rouge vient-il de ma peinture ?"""
import numpy as np, avion as A, rendu as R
from PIL import Image
L = A.complet(modules=("TBM960_CAPOT", "TBM960_FUSELAGE", "TBM960_MOTEUR"), garde=A.dehors); S = R.Scene(L, nom="filet"); T = []
for d in (R.NOIR, R.SORTIE):
    for v, larg in (((-6.2, -38), 12.0), ((-4, -52), 50.0)):
        im, _ = R.rendu(S, R.ortho(True, v, larg, 900, 500), 900, 500, R.Tex([d, R.TEX]), fond=(.7, .7, .75), soleil=(.6, .5, .5)); T.append(im)
S.ferme(); Image.fromarray(np.concatenate([np.concatenate(T[:2], 1), np.concatenate(T[2:], 1)])).save(A.TRAVAIL + "/filet.png")
