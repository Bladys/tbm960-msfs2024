# -*- coding: utf-8 -*-
"""Pied de barre : nous sous l'angle de l'image du 930, l'image du 930, et la barre entiere du 930."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
S = charge_pbr(["CAPOT", "MOTEUR", "FUSELAGE"], pose_porte(3.33, 0)); R = T + "pause_2412/retour_2512/"
A = rend_pbr(S, regarde(V(35.5, 15.5, 55.5), V(21.4, 11.6, 66.4), .21), 900, 547); B = Image.open(R + "930_6_support_de_la_barre.png").convert("RGB").resize((900, 547), Image.LANCZOS); cote_a_cote([A, B], 547, "barre_930.png", ["nous (barre gauche)", "TBM 930 d'Asobo (image envoyee), pour le niveau de detail"])
