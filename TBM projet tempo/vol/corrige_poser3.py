# -*- coding: utf-8 -*-
import os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "poser_060.py"); t = open(p, encoding="utf-8", newline="").read(); c = "\r\n" in t; t = t.replace("\r\n", "\n")
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
r('ENT = t\n', '''a = "; Densite de l'air (slug/ft3) : facteur sur la consommation finale, neutre ; a regler apres mesure a 28 000 ft, valeur officielle 435 lb/h [O1 5.11.6]"; assert t.count(a) == 1
t = t.replace(a, "; Densite de l'air (slug/ft3) : facteur sur la consommation finale, cale sur les debits du manuel a pleine puissance, du niveau de la mer a 31 000 ft [O1 5.11.6].\\n;   Mesure dans le jeu : 593 lb/h au sol et 439 a 28 000 ft, pour 593 et 437 au manuel. Sans effet sur la puissance [D]. A puissance reduite, le moteur du jeu consomme encore trop")
ENT = t
''')
open(p + ".neuf", "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if c else t); os.replace(p + ".neuf", p); print("consommation : commentaire pret")
