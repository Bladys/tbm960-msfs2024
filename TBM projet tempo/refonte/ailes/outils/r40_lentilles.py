# -*- coding: utf-8 -*-
"""Tour 5 : lentilles du phare : 16 pans gardes, matieres et facettes alternees de l'essai 4 remises (r38 et r39 les faisaient lire comme des rondelles ; vues comparees dans travail/t5/lcmp.png)."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); from remplace import remplace
F = os.path.join(ICI, "..", "..", "atelier", "aile", "pieces_aile_saumon.py"); L = open(F, encoding="utf-8").read().split("\n"); i = [k for k, l in enumerate(L) if '"phare_platine", "lentille_phare", "gris_boitier"]; cl' in l]; assert len(i) == 1
remplace(F, [('f = ["joint_blanc", "phare_platine", "lentille_phare", "gris_boitier"]; cl', 'f = ["lentille_phare", "joint_blanc", "gris_boitier", "phare_platine"]; cl'), (L[i[0]] .split("; cl = ")[1], L[i[0]].split("; cl = ")[1] + '\n    for l in (cl, mi): l.m = ["lentille_phare" if a == "joint_blanc" and k % 2 else a for k, a in enumerate(l.m)]      # optiques a facettes : une sur deux renvoie la lumiere')])
