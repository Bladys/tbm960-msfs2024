# -*- coding: utf-8 -*-
"""Controle : place de la planche dans le repere H selon les photos retenues (rien n'est enregistre)"""
import numpy as np
from grand2 import V, solve
K = list(V)
s, v, sd, n = solve(); t = v[n:]
for nom, cl in (("sans F", [k for k in K if k[0] != "F"]), ("F seule", [k for k in K if k[0] == "F"]), ("D seule", [k for k in K if k[0] == "D"])): print(nom); solve(cl, t)
