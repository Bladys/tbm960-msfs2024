# -*- coding: utf-8 -*-
"""Chemins de l'atelier : le dossier de la famille de pieces (variable d'environnement FAMILLE : gpu ou aile) passe devant les fichiers communs.
Chaque famille a son famille.py (noms, planches de texture, commandes, budgets), son cotes_<famille>.py et un fichier pieces_<famille>_<module>.py par module."""
import os, sys
sys.dont_write_bytecode = True
COMMUN = os.path.dirname(os.path.abspath(__file__)); ATELIER = os.path.dirname(COMMUN); FAMILLE = os.environ.get("FAMILLE", "")
assert FAMILLE, "variable FAMILLE absente : gpu ou aile"
DOSSIER = os.path.join(ATELIER, FAMILLE)
for d in (COMMUN, DOSSIER):                                                      # le dossier de la famille finit en tete
    if d in sys.path: sys.path.remove(d)
    sys.path.insert(0, d)
