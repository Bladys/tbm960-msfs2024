# -*- coding: utf-8 -*-
"""Tour 5 : lentilles du phare, suite : bord clair, cone sombre, coeur clair, comme la photo du constructeur (en gris uni elles se lisaient comme des pastilles)."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); from remplace import remplace
remplace(os.path.join(ICI, "..", "..", "atelier", "aile", "pieces_aile_saumon.py"), [('f = ["joint_blanc", "lentille_phare", "gris_boitier", "lentille_phare"]; cl', 'f = ["joint_blanc", "phare_platine", "lentille_phare", "gris_boitier"]; cl')])
