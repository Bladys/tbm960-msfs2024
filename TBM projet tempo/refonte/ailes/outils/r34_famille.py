# -*- coding: utf-8 -*-
"""Tour 5, famille : les fonds de joint du bout d'aile restent entiers a l'export (l'exporteur les effacait : fentes ouvertes de 12 cm autour de la glace) ; niveau 1 allege : mecanisme, carenages, vis des boudins, radome."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier")
change(R + "/aile/famille.py", textes=[
    ('"AILE_LEVRE_SPOILER", "COMMANDE_FOND")', '"AILE_LEVRE_SPOILER", "COMMANDE_FOND", "SAUMON_JOINTS", "SAUMON_COMPARTIMENT", "SAUMON_CADRE", "AILE_BOUDIN_FOND")'),
    ('(("AILE_VIS_BOUDIN",), dict(_SANS, part1=.34, niv=2))', '(("AILE_VIS_BOUDIN",), dict(_SANS, part1=.20, niv=2))'),
    ('(("MVOLET_CARENAGE",), dict(_PEAU, part1=.70,', '(("MVOLET_CARENAGE",), dict(_PEAU, part1=.50,'),
    ('(("MVOLET_", "COMMANDE_", "SPOILER_BOULONS", "SPOILER_APPUI", "SPOILER_FERRURE"), dict(garde=.6))', '(("MVOLET_", "COMMANDE_", "SPOILER_BOULONS", "SPOILER_APPUI", "SPOILER_FERRURE"), dict(garde=.32, petit1=.8, surface1=.5))'),
    ('(("EQ_RADOME",), dict(_PEAU, part1=.70,', '(("EQ_RADOME",), dict(_PEAU, part1=.50,')], essai="essai" in sys.argv)
