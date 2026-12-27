# Journal, zone sieges (25/12/2026)

Repères : MI = sièges intermédiaires (tournés vers l'arrière), AR = sièges arrière. Le siège maître est l'intermédiaire ; l'autre moitié et les deux arrière reprennent ses UV.

- 2 h 45 à 4 h 30 : lecture (CONTRAT, CONSIGNES_CABINE, CAHIER des sièges, faits_cabine), relevé des photos 03, 05, 10, 20, images « avant » (`images/avant_*`), copies de départ dans `avant/`.
- Formes : `relief_sieges.py` décrit chaque panneau de cuir par une fonction exacte (nappe). La maille, les normales et le relief sortent de la même fonction. Flanc bombé par un champ de distances (aucune facette), pli profond, fronces en volume aux coins avant, plis des reins, dos à panneau rapporté, appuie-tête à bas arrondi.
- Rubans et surpiqûres : posés sur les facettes mêmes du cuir (classe Peau) ; plus de pointe ni de trou (images g1 à g6).
- 5 h 24 : première quincaillerie complète (ceintures, boucle, renvoi, bras de dossier, socles, sacoche, interrupteur, embout chromé, coque de carbone) : images g7 et g8.
- 5 h 29 : module installé, construit et cuit à 1024 sans erreur : 19 objets, 69 554 triangles, jumelles vérifiées par la chaîne.
- 5 h 36 : passe de relief écrite et essayée : 94 % des pixels de cuir retrouvés sur leur nappe à 1024, 96,5 % à 2048 ; le reste est la façade arrière, sans nappe.
- 5 h 46 : premier siège fini à 2048 (images r1) : grain, ruban et points lisibles à 30 cm.
- 5 h 48 à … : pause de jeu, écriture seulement. Contre-examen 2 lu, chapitre 0 : ruban des passagers à 6 ou 7 mm et rangs à 16 ou 18 mm ; sous les sièges arrière, caisson de la couleur du siège posé entre deux glissières rainurées. Les deux sont reportés dans le code.

> **Coordinateur, 25/12, 7 h 10** : lire la fin de `refonte/CONTRAT.md` (« ce que le jeu a montré ») et relire `sieges/A_LIRE_MAINTENANT.md` avant le compte rendu ; dire dans le compte rendu ce qui a été appliqué.
- 6 h 53 à 9 h 20 : reprise par un second auteur. Constats : l'essai de 6 h 53 n'était pas fini (étape f coupée), ses rendus auraient été faux ; il est remplacé par un essai entier dans `essais/sieges_b`.
  Changements écrits pendant la file d'attente et vérifiés par des aperçus calculés sans Blender (`apercu_plis.py`, images `_plis_*.png`) :
  - arête en biais sur le flanc, au coude du ruban : elle venait du champ de distances ; remplacé par une distance douce (`distance_douce`) ;
  - nez de l'assise trop serré : profil refait en demi-rond de 85 mm, le ruban tourne maintenant en grand arc comme sur la photo 20 ;
  - fronces du coin avant et des reins plus franches et irrégulières (`fronces_fines`, `plis`) ;
  - caissons cachés sous les sièges dépliés à 62 % (place rendue aux cuirs).
  Outils : `tour.sh` + `tour.py` + `enchaine.py` font tout le tour dans un seul Blender (une seule place dans la file).
- 10 h 07 à 10 h 31 : tour 1 entier à 2048 (images r3) : 66 498 triangles, relief posé sur 88 % des pixels de cuir (le reste : caissons et façades plates). Jugé devant la cible et la photo 20 : ruban en grand arc, fronces, grain, ceintures, dos cousu : bons. Corrigé ensuite : petit angle du ruban à mi-assise (deux lignes de maille de plus), pan d'épaule marbré derrière l'appuie-tête (normale de la maille), bords ouverts voulus déclarés.
- Chocs avec la cabine 0.7.0 vide de ses sièges, portes et escalier fermés (`chocs.py`) : aucun ; méthode vérifiée en abaissant exprès les sièges d'un pouce.
- Preuve de matière (`preuve.py`, planche 2048) : 8,8 % en noir et 6,0 % en beige sur le flanc (demandé : 8,5 et 5).
