# -*- coding: utf-8 -*-
"""Tableau « dans le jeu et sur le vrai avion » du mode d'emploi, a partir des mesures du 24/12/2026.   python faire_bilan.py <sortie.json>
Chaque ligne : nom, valeur du jeu, valeur du manuel, unite, decimales. Les ecarts sont calcules ici."""
import json, sys
fr = lambda x, d=0: ("%.*f" % (d, x)).replace(".", ",") if x < 1000 or d else "{:,.0f}".format(x).replace(",", " ")
m = lambda ft: ft * .3048
L = [
 ("Vitesse maximale en palier, 5 000 ft, 6 650 lb", 229.9, 231.3, "kt", 0),
 ("Vitesse propre à pleine puissance, 28 000 ft, 7 100 lb", 316, 326, "kt", 0),
 ("Montée à 124 kt, train et volets rentrés, 5 000 ft", 2347, 2327, "ft/min", 0),
 ("Couple pour tenir 120 kt en palier", 28.2, 26.5, "%", 1),
 ("Couple pour tenir 150 kt en palier", 34.2, 35.5, "%", 1),
 ("Couple pour tenir 200 kt en palier", 64.3, 66.7, "%", 1),
 ("Décrochage, volets rentrés, 6 650 lb", 75.7, 75.2, "kt", 0),
 ("Décrochage, volets TO", 70.9, 71.2, "kt", 0),
 ("Décrochage, volets LDG", 61.7, 61.1, "kt", 0),
 ("Finesse, sans l’effet de l’hélice, vers 115 kt", 13.9, 13.7, "", 1),
 ("Roulage au décollage, 7 390 lb", m(1721), m(1717), "m", 0),
 ("Passage de 15 m au décollage, 7 390 lb", m(2396), m(2436), "m", 0),
 ("Roulage au décollage, 6 585 lb", m(1337), m(1264), "m", 0),
 ("Vitesse au toucher, 7 107 lb", 78.1, 78, "kt", 0),
 ("Demi-tour au sol, entre bouts d'aile", 24.2, 24.0, "m", 1),
 ("Régime de l'hélice, du décollage à la croisière", 1921, 1925, "tr/min", 0),
 ("Consommation au décollage, niveau de la mer", 591, 593, "lb/h", 0),
 ("Consommation en croisière maximale, 28 000 ft", 435, 437, "lb/h", 0),
 ("Consommation à 200 kt, 10 000 ft", 412, 405, "lb/h", 0),
]
T = []
for n, a, b, u, d in L:
    e = (a / b - 1) * 100; T.append([n, (fr(a, d) + " " + u).strip(), (fr(b, d) + " " + u).strip(), ("%+.1f %%" % e).replace(".", ",").replace("+0,0", "0").replace("-0,0", "0").replace("-", "−")])
for x in T: print(" | ".join(x))
K = json.load(open(sys.argv[2], encoding="utf-8")) if len(sys.argv) > 2 else {}
B = {"tableau": T, **K}; json.dump(B, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(len(T), "lignes")
