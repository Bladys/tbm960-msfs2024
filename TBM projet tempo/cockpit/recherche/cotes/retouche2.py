# -*- coding: utf-8 -*-
s = open("ecrire_faits.py", encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
r('("Bras du coffre avant", -84.72,', '("Bras du coffre avant", -84.70,')
r('("Sièges arrière", -223.87,', '("Sièges arrière", -223.88,')
r('6,785 m (267,1 in), a −223,87', '6,785 m (267,1 in), a −223,88')
r('"x +10,85 à −11,0 ; y 29,0 à 31,6 ; a −130,8 à −134,9"', '"x +10,8 à −10,9 ; y 29,1 à 31,6 ; a −130,8 à −135,0"')
r('["Planche entière, de la lèvre basse à la casquette", "1 124 mm",', '["Planche entière, de la lèvre basse à la casquette", "1 124 mm (bord gauche x 22,13 lu, droite par symétrie)",')
r("La hauteur bouge de −2 à +2 mm (+8 mm avec F seule, moins sûre). L'avancée bouge de 2 à 4 mm (31 ± 15 mm avec F seule, écartée).", "Par rapport au calage retenu, la hauteur bouge de −4 mm (sans F, ou D seule) à +7 mm (F seule, moins sûre). L'avancée bouge de 1 à 2 mm (29 ± 15 mm avec F seule, écartée).")
r('["Contrôleurs et bas de planche", "–",', '["Contrôleurs et bas de planche", "inclinaison non relevée",')
r('"plat, x ±12,25 avec ses niches", "bombé, x ±10,9, pente 36,8°", "refaire"', '"x ±12,25 ; y 27,2 à 33,1, avec le montant et les niches", "tôle bombée, x ±10,9, pente 36,8°", "refaire sur cette tôle"')
r('"avancer d\'environ 15 mm vers le pilote"', '"avancer de 10 à 20 mm vers le pilote ; c\'est dans l\'incertitude"')
open("ecrire_faits.py", "w", encoding="utf-8").write(s)
