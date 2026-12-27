# -*- coding: utf-8 -*-
"""vis du bout d'aile : bronze plus clair que r20. Gros plan de G. Mussot (peinture bleu nuit) : tetes et rondelles claires, un peu dorees ; N960DH (peinture blanche) : brunes. Un metal dore moyen donne les deux."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/aile/famille.py", textes=[
('"vis_bronze": ((.172, .124, .088), .31, 1, .08, .07, ((.42, .34, .26), .35), .20, "vis du bout d\'aile, acier au film bronze"),      # [M] N960DH, F-HAHF, N961PG : tetes et rondelles brun sombre, 5 fois plus sombres que la peinture blanche',
 '"vis_bronze": ((.300, .232, .165), .29, 1, .06, .06, ((.50, .42, .33), .30), .15, "vis du bout d\'aile, acier un peu doré"),      # [M] brunes sur la peinture blanche (N960DH, F-HAHF), claires et dorees sur la peinture bleu nuit (photo Mussot)'),
], essai=essai)
