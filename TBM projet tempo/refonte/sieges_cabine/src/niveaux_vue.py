# -*- coding: utf-8 -*-
"""La cabine vue de la porte ouverte aux niveaux 0, 1 et 2 du module FUSELAGE (ce que le jeu montre de pres, puis quand on recule)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from cote_a_cote_outil import cote
O = MOI + "images/"; K = regarde((1.75, .10, -5.05), (.05, -.02, -5.62), .42); L = []
for n in (0, 1, 2):
    S = charge(["FUSELAGE"], scene.OUVERT, lambda a, m: not a.startswith(("IMMAT", "GPU_CABLE", "CABLE_PP", "WINDSHIELD")), niveau=n); im, _, _ = rend(S, K, 620, 620, None, x2=2, cle=(.75, .45, .35), force=.45, expo=1.5, fond=(.45, .6, .8)); L.append(("niveau %d : cabine %s triangles" % (n, {0: "56 423", 1: "11 408", 2: "2 669"}[n]), im))
cote(L, O + "niveaux_cabine.png", 620)
