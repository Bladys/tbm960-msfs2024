# -*- coding: utf-8 -*-
"""tubes des boudins : creux .055 mm, pente 1,1 degre (r24 donnait .6, invisible avec une rugosite de .20)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/aile/patine_aile.py", textes=[('(-.0013 * (.20 / w) * np.exp(-(g / (.5 * w)) ** 2))', '(-.0022 * (.20 / w) * np.exp(-(g / (.5 * w)) ** 2))'), ('creux .033 mm [E].', 'creux .055 mm [E].')], essai=essai)
