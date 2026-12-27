# -*- coding: utf-8 -*-
"""Voyant de generatrice : la tension et l'interrupteur, car ELECTRICAL GENERATOR ACTIVE reste a 1 interrupteur coupe et moteur arrete [mesure dans le jeu, 24/12]."""
import os, re
ICI = os.path.dirname(os.path.abspath(__file__))
def change(f, L):
    p = os.path.join(ICI, f); t = open(p, encoding="utf-8", newline="").read()
    for a, b in L: assert t.count(a) == 1, (f, t.count(a), a); t = t.replace(a, b)
    open(p + ".neuf", "w", encoding="utf-8", newline="").write(t); os.replace(p + ".neuf", p); print("corrige", f)
change("comportements.py", [('    "(A:ELECTRICAL GENERATOR ACTIVE:1, Bool) (A:ELECTRICAL GENERATOR SWITCH:1, Bool) and !",\n', '    "(A:ELECTRICAL GENERATOR VOLTAGE:1, volts) 20 < (A:ELECTRICAL GENERATOR SWITCH:1, Bool) ! or",      # ACTIVE reste a 1 interrupteur coupe et moteur arrete [mesure dans le jeu]\n')])
change("simule.py", [('"ELECTRICAL GENERATOR ACTIVE:1": gen,', '"ELECTRICAL GENERATOR ACTIVE:1": gen, "ELECTRICAL GENERATOR VOLTAGE:1": 28. * gen,')])
change("formules.py", [('SIM = {', 'SIM = {"ELECTRICAL GENERATOR VOLTAGE:1": (0, 4, 28), ')])
