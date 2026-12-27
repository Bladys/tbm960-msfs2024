# -*- coding: utf-8 -*-
"""Tour 5, famille (suite) : au niveau 1, fonds de joint et cadre de la glace entiers ; les petits morceaux du mecanisme gardent le seuil commun (aucune piece mobile ne doit disparaitre)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier")
change(R + "/aile/famille.py", textes=[('dict(garde=.32, petit1=.8, surface1=.5))', 'dict(garde=.32))'),
    ('(("AILE_BOUDIN_FOND",), dict(niv=2)),', '(("AILE_BOUDIN_FOND",), dict(niv=2)), (("SAUMON_JOINTS",), dict(_SANS, part1=1.0, niv=2)),'),
    ('(("SAUMON_COMPARTIMENT",), dict(_PEAU, niv=5,', '(("SAUMON_COMPARTIMENT",), dict(_PEAU, niv=5, part1=.70,'), ('(("SAUMON_CADRE",), dict(_PEAU, part1=.70,', '(("SAUMON_CADRE",), dict(_PEAU, part1=1.0,')], essai="essai" in sys.argv)
