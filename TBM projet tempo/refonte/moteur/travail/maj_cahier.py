# -*- coding: utf-8 -*-
F = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/CAHIER.md"; t = open(F, encoding="utf-8").read()
def r(a, b):
    global t; assert t.count(a) == 1, (t.count(a), a[:70]); t = t.replace(a, b)
r("| Barre | tiers du bas presque noir | alu nu, clair de haut en bas | point 3 ; garder les diamètres (0,355 et 0,385 in) |",
  "| Barre | tiers du bas presque noir ; bout trop haut et trop vers le moteur (0,35 in) | alu nu, clair de haut en bas ; bout à (20,60 ; 10,93 ; s 65,11) | dans `_tirant`, point F = bouche + (−0,10 ; −0,44 ; 0,38 devant) au lieu de (−0,36 ; −0,20 ; 0,36) : 0,6° de plus, le reste se recalcule ; diamètres bons (0,355 et 0,385 in) |")
r("| Barre rangée | crochet noyé dans le raidisseur du bas de la porte ; patin presque noir et trop mince | agrafe noire et patin beige clair [934] | éloigner la barre rangée de 0,5 in environ et tourner la tige d'un quart de tour pendant qu'elle coulisse ; patin plus épais et clair |",
  "| Barre rangée | 2,4 in du pied à moitié enfoncés dans le raidisseur du bas de la porte, crochet noyé ; patin presque noir, trop mince | agrafe noire et patin beige clair [934] ; hauteur non visible | agrafe à 1,25 in sous la peau au lieu de 0,80 ; la tige tourne d'un quart de tour, pointe vers la charnière, pendant qu'elle coulisse ; patin plus épais et clair |")
r("- Portes à mi-course : MI_COURSE", "- Portes à mi-course (15 vues, 0,7 à 2,8 s) : aucune face vue de dos, rien ne manque à l'œil, sauf le crochet cassé du point 1.")
r("Les autres sont des jonctions normales.", "Presque tous les autres sont des jonctions normales.")
r("Le 930 ne sert qu'à juger la finesse : toutes les formes demandées ici viennent du 960.",
  "Le 930 ne sert qu'à juger la finesse : toutes les formes demandées ici viennent du 960.\n**Images.** 01 vue d'ensemble ; 02 tube effacé ; 03 à 08 pied de barre ; 09 et 10 cartes des tubes ; 11 à 13 bouts libres ; 14 ombres ; 15 et 16 portes ; 17 batterie dans le manuel ; 18 et 19 matières ; 20 bras ; 21 crochet cassé. Nous à gauche, référence à droite.")
open(F, "w", encoding="utf-8", newline="\n").write(t); print(t.count("\n"), "lignes")
