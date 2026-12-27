# -*- coding: utf-8 -*-
"""Sonie seconde par seconde d'un enregistrement du jeu. usage : au_fil.py fichier.wav [pas s]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mesures"))
from bandes import lire, lufs, tiers
import numpy as np
fe, x = lire(sys.argv[1]); p = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
o = []
for i in range(int(len(x) / fe / p)):
    y = x[int(i * p * fe):int((i + 1) * p * fe)]; o.append("%.0f:%.1f" % (i * p, lufs(np.concatenate([y[:int(.2 * fe)], y]), fe)))
print(" ".join(o))
