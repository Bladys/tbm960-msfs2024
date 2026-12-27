# -*- coding: utf-8 -*-
"""Reglage K3 : +3 % de poussee, d'apres les mesures de K2 dans le jeu. Une seule fois."""
import os
p = "H:/TBM 980/TBM 960/TBM projet tempo/helice5/ecrit_helice.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
r('"thrust_scalar": (0.985, "meme calcul : point fixe 2760 lb a 100 % de couple, pour 2800 environ sur l\'avion")', '"thrust_scalar": (1.015, "[mesure dans le jeu, 24/12/2026] .985 donnait 2600 lb au point fixe, 2330 a 50 kt, 1590 a 138 kt et 1068 a 228 kt, soit 1 a 4 % de moins que la poussee tiree du manuel (8 % au point fixe) : 3 % de plus")')
r("; la CFD du jeu ne rendait alors que 216 lb a l'arret [mesure dans le jeu] : angle augmente pour retrouver la poussee d'inversion [calcul]", "; la CFD du jeu ne rendait alors que 216 lb a l'arret. A -13 : 725 a 880 lb a l'arret, 1250 a 1690 lb entre 60 et 75 kt [mesures dans le jeu]")
open(p + ".neuf", "w", encoding="utf-8", newline="\n").write(s); os.replace(p + ".neuf", p)
