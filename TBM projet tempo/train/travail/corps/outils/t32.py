# -*- coding: utf-8 -*-
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo, Vue, K
print("K : Y_JUPE", K.Y_JUPE, "nervure", K.NERVURE_PHARE, "ALESAGE_JUPE", K.ALESAGE_JUPE, "TUBE", K.TUBE_TOURNANT)
for a in dir(K):
    if "INDEX" in a or "COLLIER" in a or "BRIDE" in a: print(a, getattr(K, a))
A, B = Photo("6prd11"), Photo("7b222a")
# le bord bas de la paroi avant, lu sur 7b222a et 6prd11, de part et d'autre de l'index
from PIL import Image
