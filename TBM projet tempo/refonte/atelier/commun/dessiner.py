# -*- coding: utf-8 -*-
"""Dessine les etiquettes d'un module : dessins_<famille>_<module>.py doit offrir dessine(dossier). python dessiner.py <module> [module...]"""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemin, famille as FA
D = os.path.join(chemin.DOSSIER, "decors"); os.makedirs(D, exist_ok=True)
for m in sys.argv[1:] or FA.MODULES:
    if not os.path.exists(os.path.join(chemin.DOSSIER, "dessins_%s_%s.py" % (FA.NOM, m))): print(m, ": pas de dessins"); continue
    av = set(os.listdir(D)); importlib.import_module("dessins_%s_%s" % (FA.NOM, m)).dessine(D); print(m, ":", len(set(os.listdir(D))), "images dans", D, "; nouvelles", sorted(set(os.listdir(D)) - av)[:40])
