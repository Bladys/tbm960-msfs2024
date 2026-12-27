# -*- coding: utf-8 -*-
"""contours.py : ecrit sortie/contours.json, les bords que la casquette (zone coque) doit suivre. Hors de Blender."""
import json, os, sys
sys.dont_write_bytecode = True
import essai as ES, ecrans as EC, bandeau as BA, numpy as np, repere as R
from outils2d import *
B = R.PLANS["bandeau"]; HS = R.Plan("homesafe", (0, 22.66, -119.30), (0, 1, 0), (0, 0, -1)); f = lambda pl, C, z: [[round(float(q), 4) for q in pl.p(u, v, z)] for u, v in C]
C = EC.contour_bandeau(0); n = len(EC.XF); haut = np.vstack([C[n - 1:], C[:1]]); P0 = np.array(EC.HAUT, float)
ec = distance(EC.contour_bandeau(1), [ferme(EC.contour_bandeau(0))]).max(); ep = distance(EC.contour_bandeau(1), [ferme(np.vstack([[(x, EC.VB) for x in EC.XF], P0, [(0, 46.1)], [(-x, y) for x, y in reversed(EC.HAUT)]]))]).max()
print("ecart basse / haute %.3f mm ; courbe / ligne brisee des points releves %.3f mm" % (ec, ep))
X = dict(repere="H, pouces : x vers la gauche de l'avion, y vers le haut, a vers le nez", bandeau_haut_pli=f(B, haut, -EC.R_PLI), bandeau_haut_retour=f(B, haut, -8.0), homesafe_face=f(HS, BA.contour_hs(0), 0.0), homesafe_dos=f(HS, BA.contour_hs(0), -1.6), notes="bandeau_haut_pli : arete ou le bord du bandeau quitte la face (rayon 1,1 mm) ; le retour part ensuite vers le nez jusqu'a bandeau_haut_retour (6,6 mm). De droite (x < 0) a gauche.")
g = EC.S.replace("socle", "zones/planche_centre/sortie/contours.json"); open(g + ".neuf", "w", encoding="utf-8", newline="\n").write(json.dumps(X, ensure_ascii=False)); os.replace(g + ".neuf", g); print(len(haut), "points ;", X["bandeau_haut_pli"][0], X["bandeau_haut_pli"][len(haut) // 2])
