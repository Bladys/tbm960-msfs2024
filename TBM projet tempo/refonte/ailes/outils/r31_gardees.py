# -*- coding: utf-8 -*-
"""Volet sorti, on voyait le ciel au travers de l'aile entre x 130 et 175 : l'exporteur effacait 281 des 374 faces du longeron arriere (grands triangles presque caches, quatre points d'essai). Le longeron, les nervures de bout et les fonds du logement restent entiers."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/aile/famille.py", textes=[('FACES_GARDEES = ("PUITS_FAISCEAU_BOUT",)', 'FACES_GARDEES = ("PUITS_FAISCEAU_BOUT", "AILE_LONGERON_AR", "AILE_NERVURE_", "AILE_DOUBLURE_", "AILE_JOUE_SPOILER", "AILE_LEVRE_SPOILER", "COMMANDE_FOND")')], essai=essai)
