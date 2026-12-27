# -*- coding: utf-8 -*-
"""Corrections demandees par la relecture du poste : levier de volets, ordre de la generatrice, points-virgules dans les titres de vues."""
import os
ICI = os.path.dirname(os.path.abspath(__file__)); R = lambda *p: os.path.join(ICI, *p)
def change(f, L):
    t = open(f, encoding="utf-8", newline="").read()
    for a, b, n in L:
        assert t.count(a) == n, (f, t.count(a), a); t = t.replace(a, b)
    open(f + ".neuf", "w", encoding="utf-8", newline="").write(t); os.replace(f + ".neuf", f); print("corrige", os.path.basename(f))
change(R("commandes.py"), [('(58, v(6.1)), (100, v(12.1))])', '(58, v(6.1)), (100, autour(P, rot("X", 12.1) @ tra(0, .10, 0)))])', 1)])
