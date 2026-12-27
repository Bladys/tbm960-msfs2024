# -*- coding: utf-8 -*-
"""troisieme passe sur l'escalier : cartes tournees sur la grille des pixels (aretes des limons)."""
import sys
F = sys.argv[1]; t = open(F, encoding="utf-8").read()
A = open(sys.argv[2], encoding="utf-8").read(); al = A[A.index("def aligne("):].rstrip() + "\n\n\n"
a = '''    p.uv = uv
    if not hasattr(p, "angle"): p.angle = 50.0
    return p


def tetes('''
assert t.count(a) == 1, t.count(a)
t = t.replace(a, a.replace("    p.uv = uv\n", "    p.uv = uv; aligne(p)\n").replace("def tetes(", al + "def tetes("))
open(F, "w", encoding="utf-8", newline="\n").write(t); print("ok")
