# -*- coding: utf-8 -*-
"""Met a jour les commentaires de poser_060.py pour la variante finale (K2)."""
import os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "poser_060.py"); t = open(p, encoding="utf-8", newline="").read()
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:90]); t = t.replace(a, b)
r("le ressort continue jusqu'a deux fois cette valeur pour rester souple, l'animation s'arrete a 7.30 in ;", "le ressort finit a 1.5 fois cette valeur, juste apres la fin de l'animation (7.30 in) ;")
r("; petit pas en vol : 19.5 officiels [O1 1.3.1] + 2.5. Le jeu fige", "; petit pas en vol : 19.5 officiels a 30 pouces de l'axe [O1 1.3.1], environ 18 la ou le jeu compte l'angle [E], + 2.5. Le jeu fige")
r("ici, freinage a fond de 0.28 g et arret sur la distance du manuel [O PIM 5.13], et les freins tiennent encore\\n;   l'avion a pleine puissance [mesure dans le jeu]", "ici, freinage a fond de 0.26 a 0.33 g, comme un avion de cette taille, et les freins tiennent encore\\n;   l'avion a pleine puissance ; la distance d'atterrissage du manuel [O PIM 5.13] demande environ la moitie des pedales [mesure dans le jeu]")
r(' "fuel_flow_controller_p":', ' "governor_prop_pitch_rate": "; [regle en vol] vitesse des pales, en degres par seconde : sans cette valeur, l\'helice montait a 2 142 tr/min a la remise des gaz ; 1 989 maintenant",\n "ignition_auto_type": "; allumage sur AUTO : les bougies ne travaillent qu\'avec le demarreur [O PIM 7.6] ; sans cette cle, elles restaient allumees tout le temps [mesure dans le jeu]",\n "fuel_flow_controller_p":')
open(p + ".neuf", "w", encoding="utf-8", newline="").write(t); os.replace(p + ".neuf", p); print("poser_060.py a jour")
