# -*- coding: utf-8 -*-
"""Tour 5 : lentilles du phare : fin bord clair, cone transparent sombre (l'anneau entier en blanc faisait des rondelles de plastique)."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); from remplace import remplace
remplace(os.path.join(ICI, "..", "..", "atelier", "aile", "pieces_aile_saumon.py"), [('f = ["lentille_phare", "joint_blanc", "gris_boitier", "phare_platine"]; cl', 'f = ["joint_blanc", "lentille_phare", "gris_boitier", "lentille_phare"]; cl')])
