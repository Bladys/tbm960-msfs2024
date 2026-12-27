# -*- coding: utf-8 -*-
"""Dessine les plaques et etiquettes du train avant (Python avec Pillow, hors de Blender) : python dessiner_train.py <dossier de travail>
Chaque fichier dessins_train_<module>.py offre dessine(dossier) et y ecrit <nom>.png, a 300 points par pouce, pour chaque entree de DECORS du module."""
import sys, os, glob, importlib
sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); D = os.path.join(sys.argv[1], "decors"); os.makedirs(D, exist_ok=True)
for f in sorted(glob.glob(os.path.join(ICI, "dessins_train_*.py"))):
    importlib.import_module(os.path.basename(f)[:-3]).dessine(D); print("dessins de", os.path.basename(f))
print(len(glob.glob(os.path.join(D, "*.png"))), "images dans", D)
