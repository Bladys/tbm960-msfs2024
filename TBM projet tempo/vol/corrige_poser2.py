# -*- coding: utf-8 -*-
import os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "poser_060.py"); t = open(p, encoding="utf-8", newline="").read(); c = "\r\n" in t; t = t.replace("\r\n", "\n")
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
r('"governor_prop_pitch_rate": "PLACE_PAS"', '"governor_prop_pitch_rate": "; degres/s [regle en vol] : avec 15, la valeur par defaut [D], l\'helice montait a 2 142 tr/min a la remise des gaz ; 1 989 avec 20"')
r("pour un virage de 0.25 a 0.3 g a 20 kt et 0.4 g a 30 kt sans glisser [mesure dans le jeu]", "a fond de palonnier : 0.4 g a 17 kt, 0.37 g a 25 kt, sans glisser ; demi-tour en 24 m [mesure dans le jeu]")
open(p + ".neuf", "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if c else t); os.replace(p + ".neuf", p); print("commentaires completes")
