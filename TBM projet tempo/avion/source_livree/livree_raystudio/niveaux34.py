# -*- coding: utf-8 -*-
"""Niveaux de detail 3 et 4 (modeles actuels du projet, lus seulement), livree finale : trois quarts avant gauche, flanc gauche, trois quarts arriere droit. Lecture seule."""
import sys, numpy as np
import avion as A, rendu as R
from PIL import Image
A.MODELES = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model"
o = []
for niv in (3, 4):
    L = A.Lot()
    for m in A.MODULES: L.ajoute(m, niv=niv, dossier=A.MODELES, garde=A.dehors, sans=("PROP_ROTATION",))
    L.ferme(); print("niveau", niv, len(L.P), "triangles", flush=True); S = R.Scene(L, nom="n%d" % niv); T = R.Tex([R.SORTIE, R.TEX]); c = []
    W, H = 1900, 730
    for K, so in ((R.cam((330, 95, 330), (0, 12, -185), -225 * H / W * 1.15, (0, 1, 0)), (.6, .6, .5)), (R.ortho(True, (21.4, -188), 446.6, W, H), (.75, .6, .45)), (R.ortho(False, (21.4, -188), 446.6, W, H), (-.75, .6, .45))):
        im, _ = R.rendu(S, K, W, H, T, fond=(.95, .95, .95), soleil=so, contraste=1.28); c.append(im)
    S.ferme(); o.append(np.concatenate(c))
Image.fromarray(np.concatenate(o, 1)).resize((1900, 1095), Image.LANCZOS).save(A.TRAVAIL + "/niveaux34.png")
