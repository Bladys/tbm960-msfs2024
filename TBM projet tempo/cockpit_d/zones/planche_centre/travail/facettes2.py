# -*- coding: utf-8 -*-
"""facettes2.py : detail des sauts d'eclairage de ma zone dans l'export : place dans le plan du bandeau, normale de la maille et normale avec la carte de chaque cote."""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle")
import numpy as np, facettes_jeu as F, lu
P = lu.charge("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/travail/jeu"); inv = {v: k for k, v in lu.ZONE_DE.items()}; nom = inv["planche_centre"]; S = np.flatnonzero(P.mat == P.mats.index(nom)); im = F.carte(os.path.join(P.dossier, "texture", nom + "_NORM.png"))
print("maille", len(S), "carte", im.shape)
m0 = F.mesure(P, S, None, 3.0); m1 = F.mesure(P, S, im, 3.0); v = F.vues(P, m1); q = np.flatnonzero((m1["saut"] > 3) & v); print("aretes retenues", len(q), "saut de la maille seule sur ces aretes : median %.1f, max %.1f" % (np.median(m0["saut"][q]), m0["saut"][q].max()))
print("saut maille seule > 3 :", int(((m0["saut"] > 3) & v).sum()), "longueur %.2f m" % (m0["mm"][(m0["saut"] > 3) & v].sum() / 1000))
o = q[np.argsort(-m1["mm"][q])][:60]
for i in o:
    a, b = m1["a"][i], m1["b"][i]; print("%6.1f mm pli %4.1f saut maille %5.1f carte %5.1f  H a %s b %s normale %s %s" % (m1["mm"][i], m1["pli"][i], m0["saut"][i], m1["saut"][i], np.round(a, 2).tolist(), np.round(b, 2).tolist(), np.round(m1["normale"][i], 2).tolist(), P.noeuds[m1["noeud"][i]]))
