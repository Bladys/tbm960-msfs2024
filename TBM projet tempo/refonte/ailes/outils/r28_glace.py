# -*- coding: utf-8 -*-
"""glace des feux : dans le jeu la couleur du verre teinte ce qu'on voit au travers ; une couleur sombre eteint le feu (essai du 25/12, 7 h 10, CONTRAT.md). Verre clair, alpha .04 : le fond reste noir parce que la baie l'est."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/aile/famille.py", textes=[
    ('(.010, .011, .013), .05)}           # glace du bout d\'aile : sombre et neutre comme le verre du poste ; claire a .14, elle blanchissait toute la baie', '(.93, .95, .97), .04)}           # glace du bout d\'aile [M] essai dans le jeu du 25/12 : la couleur du verre teinte ce qu\'on voit au travers, sombre elle eteint le feu ; claire a .14, elle blanchissait toute la baie'),
], essai=essai)
