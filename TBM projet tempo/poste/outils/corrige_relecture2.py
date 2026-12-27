# -*- coding: utf-8 -*-
"""Suite des corrections de la relecture : points-virgules dans les descriptions des vues (le point-virgule ouvre un commentaire dans un cfg), outil et extrait livre."""
import os
ICI = os.path.dirname(os.path.abspath(__file__)); R = lambda *p: os.path.join(ICI, *p)
def change(f, L):
    t = open(f, encoding="utf-8", newline="").read()
    for a, b, n in L:
        assert t.count(a) == n, (f, t.count(a), a); t = t.replace(a, b)
    open(f + ".neuf", "w", encoding="utf-8", newline="").write(t); os.replace(f + ".neuf", f); print("corrige", os.path.basename(f))
A = [("en entier ; le volant s'efface", "en entier : le volant s'efface", 1), ("frein de parc ; le volant du pilote s'efface", "frein de parc : le volant du pilote s'efface", 1)]
change(R("vues_instruments.py"), A); change(R("..", "sortie", "config", "cameras_instruments_extrait.cfg"), A)
