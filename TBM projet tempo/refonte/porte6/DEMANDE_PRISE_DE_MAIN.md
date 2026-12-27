# PRISE DE MAIN : CORRECTION DE L'UTILISATEUR (26/12, 12 h 35), remplace tout ce qui était écrit ici
« La prise en main est mal placée, car elle devait être vers la vitre et pas de l'intérieur. »
Photo qui fait foi : `cockpit_d/references_930/photos_utilisateur_2512/930_prise_de_main_creux_cote_vitre.webp` (vue du dehors, à travers la vitre), puis `930_porte_4.webp` (vue d'en dessous), `930_prise_de_main_silhouette.jpg`.
1. **Face cabine du montant : LISSE. Aucun creux, aucune fente.** Du siège, on ne voit que le bossage arrondi qui déborde sur la vitre.
2. **Le creux s'ouvre sur la face du bossage tournée vers la VITRE** : on passe les doigts autour du bord, côté glace. Boutonnière allongée parallèle au montant oblique, environ 120 × 35 mm, 18 à 25 mm de profondeur, fond arrondi, bord franc adouci ; il reste une lèvre continue de 8 à 12 mm entre le creux et le bord libre du bossage.
3. **Étiquette « HANDLE HERE »** (plaque noire dessinée par nous, lettres blanches, pointe vers le creux, environ 45 × 28 mm) sur la même face côté vitre, au-dessus du creux, comme sur `930_porte_4.webp`. Objet `PP_ETIQUETTE_PRISE`.
4. FAIT PAR UN MODULE À PART : `src/pieces6_prise.py`. L'équipe « porte » ne la modélise pas : elle ne fait qu'enlever la boutonnière de la face cabine (`prise()` dans `garniture_haut()`).
5. Le contrôleur vérifie : rien sur la face cabine ; creux visible du dehors à travers la glace et d'en dessous ; étiquette à l'endroit.
6. Remarque du coordinateur (13 h 32, sur planche.jpg) : le principe est bon. SILHOUETTE à adoucir vue du siège (c) et porte ouverte (d) : sur `930_prise_de_main_silhouette.jpg` le bout HAUT du bossage naît en pente longue et douce (sur environ un tiers de sa longueur), seul le bout BAS finit en arrondi plus franc. Chez nous le bout haut fait une marche carrée. L'allonger en pente douce, sans toucher au creux ni à l'étiquette.

# 13 h 40 : RÉPONSE DE L'UTILISATEUR devant planche.jpg : « Adouci et largement moins volumineux » (l'emporte sur les cotes ci-dessus)
Ce que montre `930_prise_de_main_porte_ouverte.webp`, à regarder en grand : le bord du montant côté cabine file DROIT, sans décrochement ; le bossage est en retrait derrière ce bord, du côté de la vitre, et n'en dépasse que d'un filet bas et effilé. Le nôtre est une dalle épaisse qui prolonge la face cabine : 33 mm devant le bord de la glace, bouts carrés.
Cotes visées :
- dépassement vu du siège au-delà de l'alignement droit du bord du montant : 12 à 14 mm au plus, au lieu de 28 à 33 ; volume du bossage divisé par 2,5 au moins (à mesurer avant et après) ;
- la face cabine et son bord ne changent pas de ligne : ils passent tout droit ; le bossage naît sur l'ébrasement, au moins 10 mm derrière la face cabine ;
- bout haut : pente longue et douce, environ la moitié de la longueur ; bout bas : arrondi fondu, sans marche ni angle ;
- le creux est surtout pris dans l'ébrasement lui-même (57 mm de large) et peut être réduit : environ 100 × 24 à 28 mm, 14 à 18 mm de profondeur, lèvre fine de 6 à 8 mm. Il reste ouvert vers la vitre et visible du dehors et d'en dessous ;
- étiquette : inchangée.
En cas de conflit entre taille du creux et légèreté, la LÉGÈRETÉ gagne.

# 14 h 15 : COTES EN VIGUEUR, vérifiées par le coordinateur (remplacent celles de 13 h 40)
L'utilisateur, devant la version 2 : « Vérifie par toi-même ». Ce que j'ai fait : version 2 rendue porte ouverte au cadrage de sa photo (`img/prise/ma_verif/cmp.jpg`), mesures(), et deux VRAIS TBM (`img/prise/ma_verif/refs_zoom.jpg` : F-HAHF, un vrai 960, et N279SF).
**Preuve décisive, refs/01 (F-HAHF)** : le creux est sur l'ébrasement et son ovale entier se REFLÈTE dans la glace : l'ouverture regarde donc bien la vitre. Le bossage est un petit coussin moulé posé sur l'ébrasement, plus franc au bout bas.
Bon dans la version 2, à garder : face cabine lisse, bord du montant droit, bout haut en pente douce, étiquette, creux d'environ 100 × 21 à 24 mm.
À corriger :
1. **Trop mince maintenant** : 12,8 mm de saillie pour un montant de 69 mm, soit 18 % ; sur sa photo, la partie visible fait environ 28 % de la largeur du montant, chez nous environ 13 % vue du siège. Viser 16 à 18 mm de saillie, jamais plus de 18 (la version 1 en avait 28 à 33 : refusée), et une partie visible du siège, porte ouverte, de 20 à 25 % de la largeur du montant.
2. **Trop courte à l'œil** : 111 mm à mi-hauteur. Viser 130 à 140 mm ; bout haut en pente longue, bout bas arrondi et un peu plus franc.
3. **L'ouverture ne regarde presque pas la vitre** : facette à 96° (90 = de côté). Viser 110 à 120°, soit 20 à 30° vers la glace.
4. **Place** : milieu du creux à 42 % du bord oblique en partant du coin haut (XC 414) ; environ 45 à 53 % sur les deux vrais avions, lu à l'œil. Mesurer sur refs/01 et refs/08 avec une vue calée ; ne déplacer (vers le bas, avec l'étiquette) que si l'écart dépasse 25 mm.
5. Volume : rester au moins 2 fois sous la version 1. Entre deux valeurs, choisir la plus légère.
