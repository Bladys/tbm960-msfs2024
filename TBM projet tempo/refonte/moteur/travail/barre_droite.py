# -*- coding: utf-8 -*-
"""La barre entiere et son pied, des deux cotes, avec metal, relief et occlusion."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
S = charge_pbr(["CAPOT", "MOTEUR", "FUSELAGE"], pose_porte(3.33, 3.33))
g = [rend_pbr(S, regarde(V(c * 40, 17, 45), V(c * 21, 25, 62), .52), 620, 820) for c in (1, -1)]
cote_a_cote(g, 820, "barre_entiere.png", ["barre gauche", "barre droite"])
p = [rend_pbr(S, regarde(V(c * 33, 14, 58), V(c * 20.6, 10.4, 65.8), .20), 760, 620) for c in (1, -1)]
cote_a_cote(p, 620, "pied_gauche_droite.png", ["pied de barre gauche", "pied de barre droit"])
