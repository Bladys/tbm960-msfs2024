# -*- coding: utf-8 -*-
"""niveau 1 (celui que le joueur voit de 5 a 15 m) : les surfaces peintes gardent toutes leurs faces, donc leurs normales exactes et des reflets sans cassure ; le mecanisme, vu par les fentes seulement, paie la difference."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
P = lambda a, b: (a, a.replace("dict(_PEAU, part2", "dict(_PEAU, part1=%s, part2" % b, 1))
change(R + "/aile/famille.py", textes=[
    P('(("SAUMON_BORD_FUITE", "SAUMON_WINGLET", "SAUMON_SOMMET"), dict(_PEAU, part2=.30,', "1.0"), P('(("SAUMON_BORD",), dict(_PEAU, part2=.35,', "1.0"), P('(("SAUMON_CADRE",), dict(_PEAU, part2=.30,', ".70"), P('(("SPOILER_PLAQUE",), dict(_PEAU, part2=.50,', "1.0"),
    P('(("AILE_BOUDIN",), dict(_PEAU, part2=.28,', "1.0"), P('(("VOLET_CORPS",), dict(_PEAU, part2=.25,', "1.0"), P('(("AILERON_CORPS",), dict(_PEAU, part2=.40,', "1.0"), P('(("EQ_RADOME",), dict(_PEAU, part2=.24,', ".70"), P('(("MVOLET_CARENAGE",), dict(_PEAU, part2=.24,', ".70"),
    ('(("AILE_CLOISON_PIED",), {}),', '(("MVOLET_", "COMMANDE_", "SPOILER_BOULONS", "SPOILER_APPUI", "SPOILER_FERRURE"), dict(garde=.6)), (("AILE_CLOISON_PIED",), {}),'),
    ('(("EQ_RADAR_COLLIER", "EQ_RADAR_CORPS"), dict(part2=.3, part3=.10))', '(("EQ_RADAR_COLLIER", "EQ_RADAR_CORPS"), dict(part1=.70, part2=.3, part3=.10)), (("TAB_CORPS",), dict(_PEAU, part1=1.0, part2=.40, part3=.16, part4=.05))'),
], essai=essai)
