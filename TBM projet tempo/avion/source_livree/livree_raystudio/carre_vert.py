# -*- coding: utf-8 -*-
"""Carre vert sous l'emplanture droite aux niveaux 3 et 4 : quelle piece, quelle texture, et y est-il aussi avec Noir_Integral ? Lecture seule."""
import numpy as np, avion as A, rendu as R
from PIL import Image
D = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model"; o = []
for niv in (0, 1, 2, 3, 4):
    L = A.Lot()
    for m in A.MODULES: L.ajoute(m, niv=niv, dossier=D, garde=A.dehors, sans=("PROP_ROTATION",))
    L.ferme(); S = R.Scene(L, nom="cv%d" % niv); c = []
    for d in (R.NOIR, R.SORTIE):
        K = R.ortho(False, (-18, -204), 44., 640, 400); im, X = R.rendu(S, K, 640, 400, R.Tex([d, R.TEX]), fond=(.95, .95, .95), soleil=(-.75, .6, .45)); c.append(im); q = im.astype(int); v = (q[..., 1] - q[..., 0] > 12) & (q[..., 1] > 60)
        if v.any():
            t = X[0][0]; I = np.unique(t[v & (t >= 0)]); g = np.unique(L.g[I]); print("niveau", niv, "Noir" if d == R.NOIR else "Raystudio", "pixels verts", int(v.sum()), [(L.groupes[k]["module"], L.groupes[k]["noeud"], L.groupes[k]["mat"], L.groupes[k]["alb"]) for k in g][:4], "position", L.P[I].reshape(-1, 3).min(0).round(1), L.P[I].reshape(-1, 3).max(0).round(1))
        else: print("niveau", niv, "Noir" if d == R.NOIR else "Raystudio", "aucun pixel vert")
    S.ferme(); o.append(np.concatenate(c, 1))
Image.fromarray(np.concatenate(o)).resize((960, 1500), Image.LANCZOS).save(A.TRAVAIL + "/carre_vert.png")
