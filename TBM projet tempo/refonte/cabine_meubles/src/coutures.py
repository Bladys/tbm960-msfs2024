# -*- coding: utf-8 -*-
"""Lignes de couture et bords roules du module cabine_meubles, pour relief_meubles.py : bl coutures.py [dossier du module]   ->  coutures.json a cote de ce fichier
genre « bord » : contour d'un panneau de cuir ou d'une ouverture, au nu de la paroi ; « point » : chaque rang de surpiqure des accoudoirs. Points (x, y, a) en pouces du repere H. A relancer si un panneau change."""
import json, os, sys

ICI = os.path.dirname(os.path.abspath(__file__)); SF = os.path.normpath(os.path.join(ICI, "..", "..", "avion", "src", "fuselage")); A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.path.insert(0, SF)
if A: sys.path.insert(0, A[0])
import numpy as np
import pieces_fus_cabine_meubles as M

L, vrai = [], M.panneau


def panneau(c, C, trous=(), **k):
    for K in [C] + list(trous): Q, _ = M.au_mur(c, M.dense(M.direct(K), .25)); L.append(dict(genre="bord", P=np.round(np.vstack([Q, Q[:1]]), 4).tolist()))
    return vrai(c, C, trous, **k)


M.panneau = panneau; M.paroi(M.G_); M.paroi(M.D_); M.panneau_table()
for c, P, N in M.accoudoirs()[1]: L.append(dict(genre="point", P=np.round(P, 4).tolist()))
json.dump(L, open(os.path.join(ICI, "coutures.json"), "w")); print("coutures.json : %d bords, %d rangs de surpiqure, module %s" % (sum(l["genre"] == "bord" for l in L), sum(l["genre"] == "point" for l in L), M.__file__))
