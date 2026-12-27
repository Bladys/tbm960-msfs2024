# -*- coding: utf-8 -*-
"""Anneaux candidats du bord de la jupe, traces sur les photos de face."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Vue
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/ref/"
A = [(2.335, 14.50, (0, 255, 60)), (2.49, 14.50, (255, 0, 255)), (2.49, 14.65, (255, 170, 0)), (2.335, 14.70, (0, 220, 255))]
for v, z in (("6prd11", (150, 200, 950, 480)), ("7b222a", (330, 760, 960, 1020))):
    V = Vue(v, 3.0)
    for r, y, c in A:
        a = np.radians(np.arange(0, 361, 4)); V.ligne([(r * np.sin(t), y, r * np.cos(t)) for t in a], c, 2)
    V.sauve(R + "y_%s.jpg" % v, z)
