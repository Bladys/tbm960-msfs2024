# Refus du coordinateur, 16 h 46 (images coin9_*, avant de rendre la porte)
Acquis, à ne plus toucher : fente fine et sombre, plaque des limites lisible, arcs PULL & TURN / HOLD entiers, voyants ovales, montant propre.
Deux défauts BLOQUANTS, visibles depuis le siège :
1. **Prise de main froissée** (coin9_prise, coin9_coin). On voit une facette plate, un pli dur en segments à gauche, un creux qui finit en pointe en haut à gauche et un pli en bas.
   À faire : un seul volume tendu, comme `930_prise_de_main_porte_ouverte.webp` : la garniture descend dans l'ouverture de la vitre en une lèvre longue et régulière, **lisse côté pilote** (ni creux ni facette) ; le creux n'existe que **côté vitre**.
   Méthode : ne pas pousser des sommets de la grille existante. Tracer 3 courbes le long de la porte (naissance, crête, bord bas) avec des extrémités à tangente nulle, faire la surface entre elles avec au moins 24 sections, puis raccorder à la garniture avec continuité de courbure ; normales calculées sur la surface finale. Aucun angle entre faces voisines au-dessus de 4 degrés hors du bord bas (rayon 5 mm).
2. **Bord de la fente en dents de scie** (coin9_gros, coin9_large, moitié haute) : une dizaine de marches régulières du bord de la garniture de porte.
   À faire : ré-échantillonner le bord de la garniture ET le retour sombre sur LA MÊME courbe lisse que `POUR_LA_PORTE.md`, mêmes sommets des deux côtés ; largeur 2 à 3 mm, écart au plus 0,2 mm entre points voisins. Vérifier avec le montant de `cockpit_d/zones/coque/sortie/coque_bas.blend` de 16 h 17.
Ensuite : 51 377 triangles pour 47 500 → rentrer dans le budget sur les pièces cachées ; trier les 13 contacts (corriger ceux qui se voient, expliquer les joints qui se touchent normalement).
Preuve : refaire coin, prise, gros, large, zebre aux mêmes angles, et les trois vues des photos du joueur. Ne pas rendre la porte tant que 1 et 2 se voient.
