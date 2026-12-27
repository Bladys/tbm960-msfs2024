# Faits : cabine passagers du Daher TBM 960 (2022 à 2025)

Écrit le 24 décembre 2026. Données par pièce : `faits_cabine.json` (places en pouces H, dimensions en mm ; `modele` ou `remplace` : nom de la pièce actuelle ; `bras_centre_in` : bras du milieu de la pièce, calculé). Images : `images/`, avec leur adresse dans `sources.md`. Points ouverts : `questions.md`.

## 0. À lire d'abord

- **Marques** : [D] document officiel (manuel PIM du TBM 960, édition 0, révision 04 ; guide d'intérieur de Daher de mai 2022), [P] vu sur photo, [M] mesuré sur photo ou dans notre modèle, [E] estimé.
- **Repère H**, le même que celui du poste, en pouces : x > 0 à gauche de l'avion, y vers le haut, a vers le nez. a = 43,25 − bras officiel. Plancher y = −15,6.
- **« PIM p. N »** : page N du fichier PDF du manuel, pas le numéro imprimé.
- **« Guide p. N »** : page N du guide « TBM 960 Interior Guide ».
- **Sens des photos** : quand on regarde vers l'arrière, la gauche de l'image est le côté DROIT de l'avion (issue de secours, table, écran de confort). La porte de cabine est à gauche de l'avion.

## 1. Cotes

Les cotes [M] viennent de huit photos calées dans le repère H : trois de F-HAHF (série 1409, Genève 2023), quatre de N960MR (annonce de vente) et une de l'avion du Guide (page 11). Précision : environ 5 à 15 mm pour les pièces fixes, 15 à 25 mm pour les sièges, qui glissent et s'inclinent, et 40 mm pour la paroi gauche, vue surtout sur la photo du Guide. Contrôle de la méthode : la poignée de porte et le bouton CLOSE DOOR, qui n'ont pas servi au calage, ressortent à 13 mm et 24 mm de la place qu'ils avaient déjà dans le modèle.

### 1.1 Volume et ouvertures

| cote | valeur | marque | source | vaut pour |
|---|---|---|---|---|
| Largeur maximale de cabine | 1,21 m (3,97 ft) | [D] | PIM p. 16 ; tbm.aero ; Essential p. 18. Recoupé [M] : 1,19 m dans notre modèle à a −160 | 960 |
| Longueur de cabine | 4,05 m (13,29 ft) | [D] | PIM p. 16 ; tbm.aero ; Essential p. 18 | 960 |
| … entre quels points ? | de la face des écrans (a −113,2) à la cloison étanche arrière (a −273,3) : 4,07 m | [E] | seul couple de repères du modèle qui redonne 4,05 m ; Daher ne dit pas d'où à où | 960 |
| Hauteur maximale de cabine | 1,22 m (4 ft) | [D] | PIM p. 16 ; tbm.aero. Recoupé [M] : 1,219 m dans notre modèle à a −160 | 960 |
| Volume de cabine | 3,5 m³ (123 ft³) | [D] | tbm.aero ; Essential p. 18 | 960 |
| Hauteur sous plafond à la porte (a −215) | 1,19 m | [M] | modèle, faits_cotes 1.2 | 960 |
| Porte de cabine, ouverture | 1,08 m de large, 1,19 m de haut | [D] | PIM p. 16-17. Recoupé [M] : dans le modèle, 1,05 m entre garnitures (a −239,0 à −197,7) et 1,13 m au chant | 960 |
| Porte pilote, ouverture | 0,70 m de large, 0,97 m de haut en moyenne | [D] | PIM p. 17 (porte en option sur certains avions) | 960 |
| Issue de secours, joint visible dedans | 587 mm de large en haut (a −193,6 à −170,5), 574 mm à la ceinture (a −193,7 à −171,1) | [M] | F-HAHF 652, 653 ; N960MR | 960 |
| Hublots de cabine | 7 : trois à gauche (F1, F2, F3 dans la porte), quatre à droite (R1, R2 dans l'issue, R3, R4) | [P] | F-HAHF, N960MR ; modèle | 960 |
| Issue de secours, panneau | 487 mm de large, 625 mm de haut (y 7,1 à 31,7) ; garniture intérieure 571 × 520 mm (y 10,2 à 30,7) | [M] | modèle, `ISSUE_PEAU` et `ISSUE_GARNITURE` ; le manuel ne donne pas de cote | 960 |
| Escalier | 419 mm de large hors tout, limons de 631 mm, deux marches pliantes de 342 et 335 mm de large ; il occupe la moitié avant de la porte (a −216,7 à −200,2) | [M] | modèle, `ESC_*` ; largeur retrouvée à 414 mm sur la photo du Guide p. 11 | 960 |
| Centre des hublots | F1 a −160,2, y 20,8 ; F2 a −184,5, y 20,0 ; F3 a −215,0, y 19,2 ; R1 a −159,4, y 20,7 ; R2 a −183,4, y 20,0 ; R3 a −208,2, y 19,6 ; R4 a −232,5, y 19,0 | [M] | modèle ; les pattes de teinte de R2, R3 et R4, au milieu du bord bas, sont retrouvées à 20 mm près sur N960MR | 960 |
| Verre d'un hublot | 290 × 317 mm ; partie visible de l'intérieur 278 × 305 mm | [M] | modèle, bord visible réduit de 6 mm par le cadre (calage F-HAHF) | 960 |
| Couloir entre les assises intermédiaires | 145 à 175 mm | [M] | N960MR, deux photos | 960 |
| Couloir entre les dossiers intermédiaires | 188 mm | [M] | N960MR | 960 |
| Épaisseur garniture + isolant + tôle au hublot | environ 63 mm entre la peau (x 25,6) et la garniture (x 23,1) à y 15 | [M] | modèle, faits_cotes 1.2 | 960 |

Certaines fiches donnent 4 ft de large (FlyCraft l'écrit « 3 ft 12 in ») : c'est un arrondi, on garde 1,21 m.

### 1.2 Bagages

| cote | valeur | marque | source |
|---|---|---|---|
| Soute avant | 50 kg, bras 128,0 in (3,250 m), a −84,7 | [D] | PIM p. 66, 576 |
| Soute arrière | 100 kg, bras 303 in (7,695 m), a −259,7 | [D] | PIM p. 66, 576 |
| Zone des sièges arrière, sièges ôtés | 80 kg | [D] | PIM p. 576, 577 |
| Bagages en tout | 230 kg (507 lb) à 4 sièges, 150 kg (330 lb) à 6 sièges | [D] | tbm.aero ; Essential p. 18 ; Aviation Week |
| Volume, grand filet, 4 sièges | 0,989 m³ (35 ft³) | [D] | tbm.aero ; Essential p. 18. Le 940 est donné à 30,25 ft³ (Aviation Week) |
| Petit filet | charge 710 mm (28 in) de haut au plus, 9 points sur les rails, entre les cadres C11 et C13bis | [D] | PIM p. 66, 576, 611, 687 |
| Grand filet | charge 565 mm (22 in) de haut au plus ; 7 points sur les rails, 6 sur les flancs au cadre C14 | [D] | PIM p. 67, 576, 610, 688 |
| Filet de séparation, avion à 6 places | 4 points au plancher, 6 sur les côtés, cadre C14, a −246,3 | [D] | PIM p. 598, 687 |
| Soute arrière, place utile | 686 mm de long, du filet (a −246,3) à la cloison (a −273,3) ; au plus 1,12 m de large et 1,00 m de haut | [M] | modèle, `CABINE_SOUTE_PAROI` et `CABINE_PLANCHER` |
| Soute avant, dedans | 395 mm de long (a −91,4 à −75,9) ; au plus 1,05 m de large et 685 mm de haut ; porte de 400 × 556 mm à gauche | [M] | modèle, `SOUTE_FOND` et `SOUTE_PORTE_PEAU` |
| Marche du plancher de soute | le plancher monte de y −15,6 à y −8,7, soit 175 mm | [M] | modèle, `CABINE_PLANCHER` |

### 1.3 Sièges

Hauteurs comptées depuis la moquette (y −15,6).

| cote | siège intermédiaire | siège arrière | marque et source |
|---|---|---|---|
| Axe du siège | x ± 12,0 | x ± 10,1 | [M] F-HAHF, N960MR (± 10 mm) |
| Largeur du dossier | 430 mm | 440 mm | [M] N960MR |
| Largeur de l'assise | 450 mm | 490 mm ; les deux assises se touchent dans l'axe | [M] N960MR |
| Bord avant de l'assise | a −192,7 ; 396 mm de haut | a −213,5 ; 384 mm de haut | [M] N960MR (± 20 mm) |
| Creux de l'assise | non mesuré, prendre 320 mm | 320 mm | [M] arrière ; [E] intermédiaire |
| Profondeur, du bord avant à la couture du dossier | 440 mm | 440 mm | [M] F-HAHF 653 et 654 ; [E] arrière, même dessin |
| Haut des épaules | 725 à 780 mm | 850 mm | [M] N960MR |
| Haut de l'appuie-tête | 850 mm, dossier très incliné | 950 mm, dossier presque droit | [M] N960MR |
| Appuie-tête | 228 mm de large, 160 mm de haut | pareil | [M] N960MR |
| Empiècement central du dossier, en sablier | 185 mm en haut, 260 mm au plus large, 175 mm en bas, 312 mm de long | pareil | [M] F-HAHF 654 |
| Inclinaison vue du dossier | 29° de la verticale | environ 10 à 15° | [M] F-HAHF, N960MR ; [E] arrière |
| Dessous du nez de l'assise | 180 mm du sol | environ 230 mm du sol | [M] N960MR |
| Espace entre les deux dossiers | 188 mm (couloir) | 90 mm : accoudoir central relevé | [M] N960MR |
| Masse | 15,45 kg (34,06 lb) | 20,98 kg (46,25 lb) la pièce | [D] PIM p. 598 |

**Écart en club** : 1,075 m entre les bras officiels des occupants (224,8 et 267,1 in) [D] ; 530 mm entre les bords avant des assises face à face sur N960MR [M].

**Rails** : le modèle en a deux par côté de a −243,6 à −119 (3,16 m) [M]. Les sièges passagers glissent sur les mêmes rails que les sièges avant [D] PIM p. 675. Le manuel ne donne pas la course des sièges ; il montre des rails à trous, avec des repères de couleur aux places permises [D] PIM p. 922-932. Pas des trous : 25,4 mm, valeur courante des rails d'avion [E].

### 1.4 Table, tablettes, écran, petits équipements

| pièce | cotes | place dans H | marque et source |
|---|---|---|---|
| Table ouverte | 465 mm de long, en deux battants égaux de 232 mm ; 350 mm de large à l'avant, 320 mm à l'arrière ; dessus à 630 mm du sol | x −20,5 à −5,8 ; y 9,2 ; a −214,4 à −196,0 ; pli en travers à a −205,1 ; le battant avant touche la tablette fixe, le battant arrière est échancré autour du gobelet | [M] N960MR, deux photos recoupées (± 20 mm) |
| Panneau de table, fermé | 295 mm de long, 409 mm de haut, couture en travers à y 4,2 | x −22,4 (haut) à −21,2 (bas) ; y −7,1 à 9,0 ; a −207,0 à −195,4 | [M] F-HAHF 652 (± 10 mm) |
| Panneau de table, ouvert | penché de 14° vers le couloir, soit 18° de course autour de son bord bas | son bord haut arrive à y 8,5, juste sous le battant avant | [E] reconstruit : angle lu sur N960MR en lui donnant la largeur du panneau de F-HAHF ; [P] panneau penché sous la table, Guide p. 11 |
| Pastille PUSH du panneau | 34 mm de diamètre | x −22,2 ; y 7,6 ; a −206,0 | [M] F-HAHF 652 |
| Pochette carbone pour iPad et documents | 152 mm de haut ; bout arrière en quart de rond ; deux filets chromés à a −194,6 et −206,4 | y −7,1 à −1,1 ; a −211,9 à −192 au moins : le siège cache le bout avant | [M] F-HAHF 652, N960MR |
| Tablette fixe, côté table | 655 mm de long, 25 mm de large, 80 mm au renflement du gobelet | a −219,6 à −193,8 ; y 9,0 à 9,7 ; bord x −21,5, renflement x −19,2 de a −213 à −206 | [M] N960MR |
| Anneau porte-gobelet droit | 80 mm de diamètre | x −21,05 ; y 9,45 ; a −208,3 | [M] N960MR |
| Écran de confort (PCD) | 138 × 94 mm ; zone allumée 112 × 68 mm | x −22,7 ; y 13,4 à 17,1 ; a −199,75 à −194,3 | [M] N960MR, quatre photos (± 5 mm) |
| Commande de teinte d'un hublot | 98 × 59 mm | au milieu du bord bas, dans l'ébrasement, près du verre : R2 x −24,5, y 14,9, a −183,2 ; R3 x −24,1, y 14,2, a −207,5 ; R4 x −22,9, y 13,5, a −232,5 | [M] N960MR, deux photos recoupées (± 15 mm) |
| Bouches d'air à liseuse, deux paires | anneau de 98 mm, posé dans la pente du plafond | 1) x ± 7,25, y 32,1, a −184,4 ; 2) x ± 7,1, y 30,9, a −217,2 | [M] F-HAHF, N960MR, Guide p. 11 (95 à 98 mm sur les trois) |
| Porte-casques arrière | disque noir plat de 80 mm, à crochet escamotable | x ± 6,35 ; y 29,9 ; a −233 | [M] N960MR, Guide p. 11 ; [P] Guide p. 5, Daher Magnan-258 |
| Coupelles d'accrochage du filet, sur l'arche | coupelle claire à anneau chromé | x ± 13,5 ; y 26,6 ; a −239,4 | [M] N960MR ; [P] Guide p. 5 et 11 |
| Plafonnier rond avant | anneau de 102 mm, lumière de 63 à 94 mm | x ± 7,3 ; y 32,7 ; a −164,5 | [M] F-HAHF et N960MR |
| Panneau central du plafond | 478 mm de large à l'avant | bord avant y 31,9, a −170,9 ; x ± 9,4 jusqu'à a −184, ± 9,0 à a −217, ± 8,4 à a −231 ; il passe derrière l'arche. Deux fentes noires de 40 mm au milieu, à a −208,3 et −205,0 | [M] F-HAHF, N960MR, Guide p. 11 ; fentes aussi sur l'avion de Daher [P] |
| Trappe à masques droite | 209 mm (long) × 133 mm | a −216,5 à −208,2 ; x −16,6 à −11,5 ; y 27,4 à 30,5 | [M] N960MR, trois photos |
| Trappe à masques gauche | environ 165 mm (long) × 135 mm | a −190,8 à −184,2 ; x 11,5 à 16,3 ; y 28,4 à 31,2 | [M] N960MR, deux photos |
| Cache de la poignée d'issue | trou rond, puis second trou avec goupille | premier trou x −15,5, y 29,3, a −182,1 ; second x −16,7, y 28,3, a −182,1 | [M] F-HAHF, N960MR |
| Accoudoir de paroi, siège intermédiaire droit | environ 470 mm de long | a −193,3 à −174,8 ; dessus de y 3,8 à l'arrière à y 5,4 à l'avant | [M] F-HAHF 652 (bout arrière), N960MR (bout avant), ± 25 mm |
| Accoudoir de paroi, siège intermédiaire gauche | pareil, en miroir | bout arrière à a −192,7, y 3,4 | [M] Guide p. 11 (± 40 mm) |
| Porte-gobelet rabattable gauche | volet de 142 × 70 mm sous un creux arrondi | x 22,2 ; y 5,6 à 8,4 ; a −196,0 à −190,3 | [M] Guide p. 11 (± 40 mm) |
| Accoudoir de paroi, siège arrière droit | environ 440 mm de long | y 3,6 à 2,3 ; a −233,6 à −216,0 | [M] N960MR |
| Prises casque et USB | dans un creux sous l'accoudoir de paroi | arrière droite a −228, y −0,6 ; intermédiaire droite a −178,9, y −0,2 | [M] N960MR, F-HAHF 652 |
| Interrupteur de siège chauffant | bas du bord avant de l'assise, côté couloir | intermédiaires x −5,9 et +5,5, y −5,3, a −192,7 ; arrière x −2,6 et +2,4, y −5,7, a −214 | [M] F-HAHF, N960MR |
| Poignée intérieure de porte | 320 mm de long | x 21,5 ; y 10,8 à 11,8 ; a −220,9 à −208,2 | [M] N960MR ; le modèle a la même à 13 mm près |
| Bouton CLOSE DOOR | rond | x 22,8 ; y 15,6 ; a −191,2 | [M] N960MR, deux photos |
| Pictogramme « défense de fumer » | rond de 30 mm | paroi haute : x 23,2 ; y 12,0 ; a −183,4. Paroi basse, sur l'avion du Guide : x 22,3 ; y 8,6 ; a −186,5 | [M] N960MR, Guide p. 11 ; paroi haute aussi sur l'avion de référence [P]. Le modèle suit le Guide : **100 mm plus bas et 90 mm plus en arrière que sur l'avion de référence** |

### 1.5 Ce qui change dans le modèle actuel

| pièce du modèle | aujourd'hui | à faire |
|---|---|---|
| `CABINE_PLAFOND` | bandeau jusqu'à x ± 14,7 à l'avant | panneau central de 478 mm (x ± 9,4) entre a −171 et −232, avec un jour lumineux de chaque côté |
| `CABINE_ECRAN_CONFORT` | y 12,6 à 16,6 ; a −201,0 à −195,6 | monter de 16 mm, avancer de 33 mm : y 13,4 à 17,1 ; a −199,75 à −194,3 |
| `CABINE_TRAPPES_OXYGENE` | a −219,3 à −185,3 | les deux trappes aux places du tableau 1.4 |
| `ETIQUETTE_CAB_FUMER` | y 7,4 à 8,6 ; a −187,5 à −186,3 | centre à y 12,0, a −183,4, sur la garniture haute |
| `CABINE_TABLE` | appelée « table repliée » ; y −8,0 à 0,0 ; a −217,6 à −193,5 | c'est en fait la pochette carbone : la refaire à y −7,1 à −1,1, a −211,9 à −189. La vraie table se range derrière le panneau de cuir, au-dessus : ajouter le panneau, la pastille PUSH et les deux battants |
| `CABINE_BOUCHES_AIR`, `CABINE_PLAFONNIERS` | anneaux de 91 mm à x ± 6,8 ; troisième paire à a −242,8 | anneaux de 98 mm aux places du tableau 1.4 ; la troisième paire est en fait celle des porte-casques : disque plat de 80 mm à a −233, sans lampe |
| `ETIQUETTE_PAVE_*` | signes à x 21,9 à 23,3 | une patte en relief, 25 à 32 mm plus près du verre |
| `CABINE_SIEGES_PASSAGERS` | y jusqu'à 21,5 ; a −242,8 à −168,2 | refaire ; la boîte est bonne, les sièges arrière montent à 950 mm du sol |

## 2. Ce que la cabine de 2022 a de nouveau

Le 960 reçoit une cabine appelée **Prestige**. En 2022, c'était un ensemble en option : prix de base 4 565 789 $, avec l'ensemble 4 778 964 $ (communiqué de lancement, extrait lu dans un moteur de recherche). Le guide de 2025 donne la masse à vide « avec cabine Prestige » : presque tous les 960 doivent donc l'avoir [E]. Le 910 garde la cabine d'avant, appelée **Elite**.

| nouveauté | ce qui est sûr | marque et source | 930 et 940 |
|---|---|---|---|
| Sièges redessinés | dessin neuf fait avec un ergonome ; cuir pleine fleur ; ruban d'Ultrasuede sur les côtés ; surpiqûres sur les accoudoirs | [D] Guide p. 2, 4 ; Essential p. 19 | cuir, côtés en simili (« Ultra-leather ») [D] Essential p. 32-33, pour le 910 |
| Sièges chauffants à deux forces | assise et dossier ; interrupteur LOW, OFF, HI sur chaque siège ; bouton général au poste | [D] PIM p. 665-675 | aussi sur le 910 récent [D] Essential p. 32 |
| Hublots à teinte électrique | commande « − ● ● ● ● ● + » et CABIN sous chaque hublot ; remplacent les stores ; verres minces X-Lite de Vision Systems (groupe Gauzy) et Verre Industrie, selon Gauzy (février 2023) | [D] PIM p. 664 (« si installés ») ; Essential p. 20 ; [P] F-HAHF, N960MR, avion de référence | stores en cuir tirés à la main [D] Essential p. 32 |
| Rubans lumineux | un ruban de chaque côté du panneau central du plafond, sur toute la longueur | [D] Guide p. 5 ; [P] N960MR, Daher | absents |
| Écran tactile des passagers (PCD) | température, ventilateur, lumière de cabine et de soute, sur la paroi droite au-dessus de la table | [D] Guide p. 4-5 ; PIM p. 813, 832-834 ; [P] N960MR | absent du 930 |
| Conditionnement d'air neuf | zone cabine réglée par l'écran ou par le poste | [D] Guide p. 4-5 ; PIM p. 832-834 | ancien système |
| Liseuses neuves | lampe en anneau autour de chaque bouche d'air ; on touche la lampe pour allumer et doser | [D] PIM p. 813 ; [P] tbm.aero | liseuse séparée de la bouche, dans une platine ovale [P] 930 du jeu |
| Table pliante redessinée | deux battants, rangés derrière un panneau de cuir qui bascule et leur sert de pied ; tablettes fixes de chaque côté | [D] Guide p. 2 ; Essential p. 20 ; [P] Guide p. 11, N960MR | grande table pliante centrale, à couvercle de rangement [D] Essential p. 32, pour le 910 |
| Porte-gobelets à toutes les places | au format américain, « dans toutes les configurations » | [D] Guide p. 5 | non vérifié |
| Rangement pour iPad | pochette carbone au bas du panneau de table, entre les sièges face à face | [D] Guide p. 5 ; [P] F-HAHF 652, Guide p. 11 et 17 | non vérifié |
| Prises | « cinq prises USB-A et USB-C en tout », prise 115 V, prises 14/24 V | [D] Guide p. 5 | prises 14/24 V avec USB [D] Essential p. 32, pour le 910 |
| Porte-casques | « à chaque place » selon le guide ; deux se voient, au-dessus des sièges arrière : disque noir plat à crochet escamotable, limité à 1,6 kg | [D] Guide p. 5, PIM p. 91 ; [P] Guide p. 5 et 11, N960MR | non vérifié |
| Grand meuble amovible | remplace le siège intermédiaire gauche : 2 porte-gobelets, 2 USB-A, une prise 115 V | [D] Guide p. 4, 36 | non vérifié |
| Isolation phonique et thermique | améliorée, sans chiffre | [D] Guide p. 2 ; Essential p. 19 | — |

### Points à ne pas confondre

- **Nombre de prises USB** : le guide de 2022 écrit cinq [D]. Des annonces d'avions de 2022 et 2023 écrivent sept (aircraft.com 247341497, controller.com 260238731). Je crois les deux : sept quand le grand meuble à deux prises est compris [E]. Pour notre avion à six sièges, cinq.
- **Toilettes** : l'option « Elite Privacy » existe sur le 960 (cabine démontable à l'arrière) [D] Guide p. 37. Notre avion de référence ne l'a pas [P].
- **« Multi-mission »** : aucun document de Daher sur le 960 n'emploie ce nom. L'idée y est : sièges et meubles à dépose rapide, vingt configurations de charge C1 à C20 [D] PIM p. 681-682.
- **TBM 980** (janvier 2026) : prises USB de 100 W à chaque siège, autre avion. Ne pas s'en servir.

## 3. Plan de la cabine

### 3.1 Places et bras

Six places au plus. Vue de dessus, nez en haut :

```
          gauche                 droite
  a -135  pilote                 passager avant
  a -160  meuble bas             meuble bas
  a -182  intermédiaire (dos à   intermédiaire (dos à
          la route)              la route)
  a -205  porte de cabine        table, écran, issue juste devant
  a -224  arrière gauche         arrière droit      (face à la route)
  a -246  filet de séparation, puis soute
```

| élément | bras, in | a | marque et source |
|---|---|---|---|
| Sièges avant | 178,5 | −135,25 | [D] PIM p. 66, 582 |
| Occupants intermédiaires | 224,8 | −181,55 | [D] PIM p. 66, 582 |
| Occupants arrière | 267,1 | −223,88 | [D] PIM p. 66, 582 |
| Siège arrière, centre de gravité | 278,62 | −235,37 | [D] PIM p. 598 |
| Meubles bas derrière les sièges avant | 203,74 | −160,49 | [D] PIM p. 597 |
| Moquettes, garnitures | 211,42 | −168,17 | [D] PIM p. 597-598 |
| Filet de séparation | 289,53 | −246,28 | [D] PIM p. 598 |
| Soute arrière | 303 | −259,7 | [D] PIM p. 66, 582 |

Le bras dit où pèse l'objet, pas où est son bord. Pour la forme, prendre les places mesurées du chapitre 1. Ce manuel ne donne le bras d'aucun autre équipement de cabine : la liste complète est sur le portail client MyTBM.aero (PIM p. 600). Pour les autres pièces, le bras est donc calculé, bras = 43,25 − a, au milieu de la pièce : voir 3.5 et le champ `bras_centre_in` du JSON. Contrôle : le filet de séparation du modèle donne 289,6 in, pour 289,53 au manuel.

### 3.2 Configurations

- **Six places** : intermédiaires dos à la route, deux sièges arrière face à la route [D] PIM p. 675, 681. C'est celle de F-HAHF, de N960MR et de l'avion de référence [P].
- **Quatre places** : les deux intermédiaires se posent face à la route, à la place des sièges arrière. On les échange de côté pour garder l'accoudoir au couloir [D] PIM p. 676, 925. La soute gagne le grand ou le petit filet.
- **Avec grand meuble** : il prend la place du siège intermédiaire gauche [D] Guide p. 36.

### 3.3 Sièges

| point | intermédiaires | arrière | marque et source |
|---|---|---|---|
| Sens | dos à la route (six places) | face à la route | [D] PIM p. 675, 681 |
| Pieds | caisson à deux jambes noires, fixé par quatre plots dans les rails ; sacoche de cuir noir sous l'assise | deux jambes par siège, platines métalliques, mêmes rails ; sous le bord avant, un caisson garni du cuir du siège, entre deux glissières, environ 360 × 117 mm vers a −220 (une seule vue : de a −214 à −224). Le modèle a déjà une façade de 401 × 121 mm à a −220,6 : la garder, ajouter les glissières | [P] F-HAHF 652, 654, Guide p. 11 et 17 ; [D] PIM p. 930-932 ; [M] caisson |
| Dossier | cuir en trois panneaux, empiècement central perforé en sablier, appuie-tête à bas arrondi | même dessin ; coque arrière en carbone | [P] F-HAHF ; [D] Guide p. 29 |
| Ruban | Ultrasuede sur le chant du dossier et de l'assise, entre deux surpiqûres | pareil | [P] F-HAHF 654, Daher Magnan-130 |
| Accoudoir | un seul, côté couloir, qui se relève contre le dossier ; l'autre est l'accoudoir de paroi | accoudoir central commun qui se relève entre les dossiers, capuchon chromé | [P] F-HAHF, N960MR ; [D] figures PIM p. 678, 932 |
| Ceinture | trois points : sangle de hanche et bretelle ; œillet de la bretelle sur le pion de la languette ; renvoi à l'épaule côté paroi, boucle triangulaire chromée | pareil | [D] PIM p. 684-685 ; [P] F-HAHF |
| Chauffage | interrupteur au bas du bord avant, côté couloir ; deux points en relief sous HI (symbole II), un sous LOW (symbole I) | pareil, près de l'axe | [D] PIM p. 668-674 ; [M] |
| Prises casque | dans la paroi, à droite du siège droit | accoudoir du siège droit ; siège gauche branché derrière le dossier du droit | [D] PIM p. 620, 923 |

### 3.4 Parois et mobilier

| pièce | description | marque et source |
|---|---|---|
| Garniture haute | cuir clair d'une pièce par baie ; joints fins à l'avant et à l'arrière de l'issue et de la porte ; ébrasement lisse à chaque hublot | [P] N960MR |
| Ligne de ceinture | jonc plat carbone ou bois sur toute la longueur, élargi en tablette fixe devant la table et sur la porte | [P] F-HAHF, N960MR, avion de référence |
| Garniture basse | cuir plus foncé, panneaux cousus ; accoudoir de paroi en coin à chaque place ; creux à prise dessous | [P] F-HAHF 652 |
| Table | rangée derrière un panneau de cuir, sous l'écran ; pastille PUSH en haut du panneau, côté arrière ; deux battants à pli transversal ; le panneau basculé porte le battant avant | [P] F-HAHF 652, N960MR, Guide p. 11 |
| Pochette à documents | planche de carbone au bas du panneau, en trois morceaux séparés par deux filets chromés : les bouts, en quart de rond, restent au mur ; le milieu bascule avec le panneau. F-HAHF y range ses fiches HomeSafe | [P] F-HAHF 652, Guide p. 11, 17 |
| Meubles bas | un de chaque côté, derrière les sièges avant ; trois versions : seul, avec support de sacoche, avec meuble haut | [D] Guide p. 36, PIM p. 597 |
| Porte | large tablette, poignée horizontale dans un creux, petits trous de contrôle des verrous ; en bas, le dessous de l'escalier replié, garni de cuir, entre deux limons chromés, avec sa poignée escamotable | [P] N960MR, Guide p. 11, 17 |
| Paroi gauche, devant la porte | bouton CLOSE DOOR en haut ; en bas, porte-gobelet rabattable, puis accoudoir de paroi | [P] Guide p. 11, 17 |
| Plancher | moquette rase, joints en long au droit des rails ; bouches d'air au plancher entre meubles et sièges | [P] N960MR ; [D] PIM p. 833, 934 |
| Soute | plancher surélevé, garniture claire, filet noir à larges sangles | [P] Guide p. 17, tbm.aero |

### 3.5 Secours

| pièce | place | marque et source |
|---|---|---|
| Masques passagers | quatre, dans deux boîtiers de plafond : un à gauche devant la porte, bras 230,8 in (227,4 à 234,1) ; un à droite au-dessus de R3-R4, bras 255,6 in (251,4 à 259,8) | [D] PIM p. 841-844 ; [M] tableau 1.4 |
| Extincteur | garniture droite du poste, à l'avant du siège droit ; bras 169,3 in | [D] PIM p. 869 ; déjà dans le modèle (`CABINE_EXTINCTEUR`, a −126) |
| Lunettes anti-fumée | tiroir du meuble derrière le siège avant droit ; bras du meuble 203,74 in | [D] PIM p. 841 |
| Issue de secours | à droite, hublot R2 ; poignée au milieu du cadre du haut ; bras 225,7 in (214,4 à 236,9) | [D] PIM p. 661-663 |
| Trousse de secours | jamais nommée dans le manuel ; proposée dans le meuble bas gauche, bras 203,74 in [E] | voir `questions.md` |

Bras des masques, de l'extincteur et de l'issue : calculés sur la place de la pièce [M]. Celui du meuble est officiel [D] PIM p. 597.

### 3.6 Étiquettes de cabine

| texte | place | forme | marque et source |
|---|---|---|---|
| pictogramme « défense de fumer » | sous le hublot, au siège intermédiaire gauche ; sur la paroi haute (N960MR, avion de référence) ou sur la paroi basse (Guide p. 11, 17) | rond blanc, dessin noir | [D] PIM p. 85, n° 11 |
| TABLE MUST BE STOWED DURING TAKE-OFF AND LANDING | au-dessus de la table | bande fine, lettres noires | [D] PIM p. 85, n° 12 |
| CLOSE DOOR | devant la porte, autour du bouton | arc blanc sous le bouton, lettres noires | [D] PIM p. 88, n° 21 |
| HOLD TO UNLOCK ; PULL & TURN | porte de cabine, dedans | flèche droite et arc, rouge et blanc | [D] PIM p. 88, n° 22 |
| PULL COVER ; PULL TO OPEN ; flamme REMOVE BEFORE FLIGHT | cache et poignée de l'issue | rouge et blanc | [D] PIM p. 89, n° 24 |
| EXIT | au-dessus de l'issue | plaque en écu, lettres rouges | [D] PIM p. 89, n° 25 |
| OXYGEN MASKS | sur chaque trappe à masques | cadre noir fin | [D] PIM p. 90, n° 27 |
| MAX WEIGHT CAPACITY 1,6 kg - 3,5 lbs | patères et crochets | petite plaque | [D] PIM p. 91, n° 31 |
| limites du petit filet ; limites du grand filet | panneau bas droit ; garniture droite de soute | plaques noires sur clair | [D] PIM p. 82-92 |

Les avions livrés en France ont les mêmes plaques en deux langues (« SORTIE », « TIRER LE CACHE », « MASQUES A OXYGENE ») : vu sur F-HAHF [P].

## 4. Couleurs et matières

### 4.1 Nuancier officiel, valeurs mesurées

Trois mesures par échantillon, parce que Daher les a photographiés trois fois : **A** carré sous la photo d'harmonie (Guide p. 9 à 23), **B** bande de la page 29, **C** échantillon réel sur fond blanc pur (Guide p. 27). Pour un matériau PBR, partir de **C** (fond à #FFFFFF, ombre légère) ; A et B sont plus froids. Tout est [M] sur document [D].

| matière | nom | A | B | C |
|---|---|---|---|---|
| Cuir | WHITE SAND | #D8DDDB | #D2D8D7 | #EEEEEA |
| Cuir | LIGHT SAND | #DDD5C9 | #DCD3C7 | #CDC1AD |
| Cuir | BEIGE GRAY | #A1988A | #978E80 | #A59786 |
| Cuir | TAUPE GRAY | #7C7C7C | #757574 | #89827C |
| Cuir | LIGHT BROWN | #AC9581 | #A48C77 | #A38B74 |
| Cuir | BLACK EBONY | #2C343C | #242C34 | #282D32 |
| Moquette | LIGHT BROWN | #6A5E55 | #756960 | #6B5B4D |
| Moquette | TAUPE GRAY | #4B474C | #4B494C | #45403F |
| Moquette | CHARCOAL BLACK | #1C1E26 | #1C1D24 | #1B1D25 |
| Ruban Ultrasuede | BONE | #C2B59E | – | – |
| Ruban Ultrasuede | ELEPHANT | #594A40 | – | – |
| Ruban Ultrasuede | MINK | #6D736F | – | – |
| Ruban Ultrasuede | BLACK ONYX | #231D17 | – | – |
| Sangle | SOFT MOON | – | #E2DFDB | – |
| Sangle | OATMEAL | – | #BDB6AF | – |
| Sangle | CHROME GRAY | – | #7C7A7D | – |
| Sangle | BLACK JET | – | #272D33 | – |
| Table | KOTO MAT (bois clair mat) | #C7C7C5 | #C1C2C0 | #E0DAD2 |
| Table | SAPELLI MAT (bois sombre mat) | #504F53 | #4B4B4E | #38302A |
| Table | GLOSSY WALNUT (noyer verni) | #9B7157 | #B6917E | #835A39 |
| Table | CARBON (carbone verni) | #14181E | #0B0D12 | #302F31 |
| Métal | FLAT BLACK | #565B61 | #666C73 | #47484E |
| Métal | BRUSHED STAINLESS | #929491 | #B9B9B6 | #535353 |
| Métal | GOLD | #C3AB87 | #D3BC98 | #AA926D |

### 4.2 Les huit harmonies de série [D]

Guide p. 8 à 23 ; mêmes noms dans l'Essential Guide de mars 2025 (p. 22-23), donc valables de 2022 à 2025.

| harmonie | siège | ruban | sangle | paroi haute | paroi basse | moquette | table | métal |
|---|---|---|---|---|---|---|---|---|
| BLACKFRIARS | BLACK EBONY | BLACK ONYX | BLACK JET | WHITE SAND | BLACK EBONY | CHARCOAL BLACK | CARBON | FLAT BLACK |
| **LONDON** | BLACK EBONY | BLACK ONYX | BLACK JET | **LIGHT SAND** | **BEIGE GRAY** | CHARCOAL BLACK | **CARBON** | FLAT BLACK |
| GOOSE BAY | TAUPE GRAY | MINK | CHROME GRAY | WHITE SAND | TAUPE GRAY | TAUPE GRAY | SAPELLI MAT | BRUSHED STAINLESS |
| LABRADOR | TAUPE GRAY | MINK | CHROME GRAY | WHITE SAND | LIGHT SAND | TAUPE GRAY | SAPELLI MAT | BRUSHED STAINLESS |
| ATACAMA | LIGHT SAND | BONE | SOFT MOON | WHITE SAND | LIGHT SAND | LIGHT BROWN | KOTO MAT | BRUSHED STAINLESS |
| SAN PEDRO | LIGHT SAND | BONE | SOFT MOON | WHITE SAND | LIGHT BROWN | LIGHT BROWN | GLOSSY WALNUT | GOLD |
| OSLO | BEIGE GRAY | ELEPHANT | OATMEAL | WHITE SAND | BEIGE GRAY | LIGHT BROWN | SAPELLI MAT | BRUSHED STAINLESS |
| FJORD | BEIGE GRAY | ELEPHANT | OATMEAL | WHITE SAND | BLACK EBONY | CHARCOAL BLACK | CARBON | BRUSHED STAINLESS |

La surpiqûre a toujours la couleur du siège. Contradiction sur la moquette d'OSLO : le guide de 2022 écrit CHARCOAL BLACK p. 20 et montre LIGHT BROWN p. 21 ; celui de 2025 écrit LIGHT BROWN. Je crois LIGHT BROWN (deux documents, et la photo).

En option : 40 cuirs et 12 rubans de plus (10 000 $), finition bois ou carbone étendue au panneau central du plafond, à la table et aux portes des meubles (8 600 $) [D] Guide p. 29, 34. Coque des sièges de la couleur du cuir ; coque arrière des sièges arrière en carbone [D] Guide p. 29.

### 4.3 Avion de référence (vidéo V0XP2xJzegQ, 2025)

| surface | couleur lue | image et éclairage | couleur officielle la plus proche | marque |
|---|---|---|---|---|
| Paroi haute | #CABA99 | porte pilote ouverte, plein jour, 1485 s | **LIGHT SAND** | [M] |
| Paroi haute, blanc corrigé sur l'étiquette | #CABFA7 à #CEC3A9 | porte pilote fermée, jour gris, 1211 s | **LIGHT SAND** (C : #CDC1AD) | [M] |
| Paroi basse | #A59480 | porte pilote ouverte, plein jour, 1485 s | **BEIGE GRAY** (C : #A59786) | [M] |
| Jonc et tablettes | noir à trame | 1604, 1612, 1628 s | **CARBON** | [P] |
| Moquette | #6F5B4A | relevé de l'équipe du poste | **LIGHT BROWN** (C : #6B5B4D) | [M] |
| Sangles | #D3B793 au soleil chaud, donc gris très clair en lumière neutre | 1604 s | SOFT MOON ou OATMEAL | [M] |
| Sièges | cachés sous des housses noires TBM DAHER | toutes les images | inconnu | [P] |
| Hublot teinté | #2A63B6 au soleil, #173D60 à l'ombre | 1604 et 1612 s | bleu | [M] |

**Conclusion.** Les parois de l'avion de référence sont celles de l'harmonie LONDON, la seule qui marie LIGHT SAND en haut, BEIGE GRAY en bas et le carbone. La moquette brune et les sangles claires n'en font pas partie : c'est donc un mélange, pas une harmonie de série telle quelle. Avant la mesure, ATACAMA semblait possible ; elle est exclue, sa paroi haute est blanche.

### 4.4 Palette proposée pour notre cabine

| élément | nom officiel | couleur de base | fini |
|---|---|---|---|
| Paroi haute, plafond, ébrasements | LIGHT SAND | #CDC1AD | cuir lisse, rugosité 0,55 |
| Paroi basse, accoudoirs de paroi, porte | BEIGE GRAY | #A59786 | cuir, surpiqûre ton sur ton |
| Sièges | LIGHT SAND (choix, voir `questions.md`) | #CDC1AD | cuir pleine fleur, empiècement perforé |
| Ruban des sièges | BONE | #C2B59E | Ultrasuede, mat, rugosité 0,9 |
| Sangles | SOFT MOON | #E2DFDB | tissage serré |
| Moquette | LIGHT BROWN | #6B5B4D | poil ras |
| Jonc, tablettes, table | CARBON | #302F31 | trame 2×2 sous vernis brillant |
| Limons, boucles, capuchons | BRUSHED STAINLESS | #929491 | métal brossé |
| Verres teintés | – | bleu #173D60 | transparent, jamais opaque |

Les rugosités sont estimées [E]. Pour BRUSHED STAINLESS, la valeur vient de la colonne A : dans la colonne C, l'échantillon est une boule en partie dans l'ombre (#535353), trop sombre pour un métal en PBR.

## 5. Mouvements et commandes

Je n'ai regardé aucune vidéo en mouvement, seulement des images fixes : aucune durée n'est donc mesurée. Les durées et les courses marquées [E] sont des choix de départ. Pour les corriger, regarder la vidéo de référence (V0XP2xJzegQ) entre 1200 et 1650 s.

### 5.1 Sièges

| pièce | geste | sens et course | marque et source |
|---|---|---|---|
| Dossier intermédiaire | tirer vers le haut la poignée latérale | vers l'arrière du siège ; vu à 29° de la verticale ; prendre 12° à 32° | [D] PIM p. 675 ; [M] F-HAHF ; course [E] |
| Dossiers arrière | tirer vers le haut la poignée à l'avant gauche de chaque siège | se rabattent vers l'avant, sur l'assise ; prendre 12° en arrière à 75° en avant | [D] PIM p. 675 ; course [E] |
| Siège arrière gauche entier | rabattre le dossier, puis tirer la poignée arrière (repère 13) | tout le siège bascule vers l'avant autour de ses pieds avant, pour ouvrir la soute ; prendre 60° | [D] PIM p. 676-677, figure B p. 930 ; angle [E] d'après la figure |
| Banquette arrière, longueur | tirer la poignée à l'avant droit (repère 14) | glisse dans les rails ; prendre 100 mm par crans de 25 mm | [D] PIM p. 676 ; course [E] |
| Accoudoir côté couloir | à la main | se relève contre le dossier, 90° | [P] F-HAHF, N960MR ; angle [E] |
| Accoudoir central arrière | à la main | se relève entre les dossiers, 90° | [P] N960MR, Guide p. 11 |
| Appuie-tête | à la main | monte sur deux tiges ; prendre 60 mm | [D] figure PIM p. 932 ; course [E] |
| Siège chauffant | interrupteur à trois positions | pour la personne assise : à droite HI (deux points en relief), au centre OFF, à gauche LOW (un point) | [D] PIM p. 668-674 ; symboles II = HI et I = LOW déduits en rapprochant la figure et le texte [E] |

Le chauffage demande un groupe de parc ou la génératrice, et le bouton SEATS HTRS MASTER au poste. En HI, la chaleur se sent après environ trois minutes [D] PIM p. 674-675.

### 5.2 Table, rangements

| pièce | geste | sens et course | marque et source |
|---|---|---|---|
| Table | pousser la pastille PUSH du panneau, sous l'écran | le panneau de cuir bascule de 18° vers le couloir autour de son bord bas ; la table pliée sort et se couche, battant avant posé sur le bord haut du panneau ; le battant arrière se déplie de 180° vers l'arrière | [E] reconstruit, confiance moyenne : panneau fermé [M] F-HAHF, table ouverte [M] N960MR, panneau penché sous la table [P] Guide p. 11 |
| Table, fermeture | étiquette PUSH sur le chant côté couloir, près du pli | l'inverse ; rangée au décollage et à l'atterrissage | [P] N960MR ; [D] PIM p. 85 |
| Porte-gobelet rabattable | à la main | plaque de la paroi gauche, devant la porte ; s'ouvre vers le couloir, 90° | [P] Guide p. 11, 17 ; angle [E] |
| Tiroirs des meubles bas | à la main | vers le couloir ; prendre 200 mm | [D] PIM p. 841 (tiroir) ; course [E] |
| Porte-casque | à la main | le crochet se déplie du disque vers le bas, 90° ; 1,6 kg au plus | [P] Guide p. 5 ; [D] PIM p. 91 ; angle [E] |

### 5.3 Lumière, air, hublots

| pièce | commande | effet | marque et source |
|---|---|---|---|
| Teinte d'un hublot | touches − et + de sa patte | opacité de 0 à 50 % ; cinq points lumineux | [D] PIM p. 664 |
| Teinte de tous les hublots | touche CABIN d'une patte | toutes les fenêtres ensemble pendant quelques secondes, puis retour au réglage un par un | [D] PIM p. 664 |
| Teinte sans courant | – | 50 % : hublots bleus quand l'avion est coupé | [D] PIM p. 664 ; [P] avion de référence, N279SF |
| Passage clair à foncé | – | progressif ; prendre 3 s | [E] |
| Liseuses : six selon le manuel, quatre situées (une par bouche d'air) | toucher la lampe, ou écran PCD | allumage, extinction, dosage (doigt maintenu : [E]) ; CABIN sur OFF au poste les éteint toutes | [D] PIM p. 813 |
| Rubans et lumières d'ambiance | écran PCD, page AMBIENT LIGHTING : boutons CABIN AREA et BAGGAGE AREA | allumage de la cabine ou de la soute | [P] N960MR ; [D] PIM p. 813 |
| Plafonniers ronds d'accès | touche ACCESS du poste ou PCD | deux en cabine, deux en soute ; coupure après trois minutes si le levier CRASH est baissé | [D] PIM p. 813 |
| Température et ventilateur | écran PCD, page CABIN COMFORT | deux cadrans : ventilateur (AUTO, OFF), température bleu à orange | [D] PIM p. 832-834 ; [P] tbm.aero |
| Écran bloqué | FAN sur OFF, ou CABIN CTRL au poste | l'écran affiche PILOT IN CONTROL | [D] PIM p. 833-834 |
| Bouches d'air, deux paires | à la main | buse orientable et réglable ; prendre 30° autour de l'axe | [D] PIM p. 833 ; angle [E] |

### 5.4 Porte, issue, secours

| pièce | geste | sens et course | marque et source |
|---|---|---|---|
| Porte, ouverture dedans | bouton à gauche de la poignée, tirer la poignée vers soi, la lever, pousser la porte vers le haut | bascule vers le haut, tenue par deux vérins | [D] PIM p. 655-656 |
| Porte, fermeture | bouton CLOSE DOOR devant la porte | un moteur la descend presque jusqu'au bout ; on la tire, puis poignée vers le bas ; repères verts visibles | [D] PIM p. 655 |
| Porte, fermeture de dehors | poussoir sur le fuselage, à droite de la porte | le même moteur la descend ; on pousse, poignée vers le bas, puis poignée rentrée dans son creux | [D] PIM p. 656 |
| Porte, moteur en panne | tirer la porte vers le bas | il faut vaincre les deux vérins ; AOPA (avril 2023) parle d'une sangle pour cela, à propos des TBM récents et du PC-12 | [D] PIM p. 656 |
| Escalier | le pousser dehors | bascule vers le bas, freiné par deux vérins à gaz ; la main courante se déploie seule | [D] PIM p. 655-656 |
| Escalier, rentrée | goupille sur le limon avant, poignée escamotable, tirer vers soi | se replie dans la cabine, la main courante aussi | [D] PIM p. 655, 657 |
| Lumière | ouverture de la porte | sur le 910, l'ouverture allume la cabine ; non écrit pour le 960 | [D] Essential p. 32 |
| Issue de secours | ôter le cache, tirer la poignée | le panneau bascule vers l'intérieur, de haut en bas ; on le pose dans la cabine ou on le jette dehors par l'ouverture | [D] PIM p. 173, 661-663 |
| Masques passagers | automatique entre 13 000 et 14 000 ft de cabine, ou inverseur DEPLOY | les deux trappes s'ouvrent, deux masques tombent de chaque ; on tire le cordon, le sac vert se gonfle | [D] PIM p. 841-844 |
| Filet de soute | anneaux dans les rails | se décroche à la main | [D] PIM p. 610-611, 687-688 |

## 6. Cabine du TBM 930 du jeu et cabine du 960

Comparé aux 38 images de `cockpit_d/references_930/` (images 10, 17 à 23, 30, 31 pour la cabine). Elles servent à comprendre une forme ; aucune cote, aucun dessin n'en vient.

| endroit | 930 du jeu | 960 | verdict |
|---|---|---|---|
| Volume de cabine, place des hublots, de la porte et de l'issue | même fuselage | même fuselage | **pareil** |
| Six places, intermédiaires dos à la route | oui | oui | **pareil** |
| Masques passagers | deux trappes de plafond, étiquettes rouges | deux trappes, texte noir fin OXYGEN MASKS | **pareil**, étiquette à changer |
| Masques d'équipage | pendus derrière les sièges avant | pareil | **pareil** |
| Porte à deux vérins, escalier à deux marches pliantes | oui | oui | **pareil** |
| Poignée de porte | longue, étiquettes rouges | même principe, poignée chromée | **pareil** |
| Issue de secours | hublot R2, plaque EXIT rouge | pareil, cache à trou rond et flamme | **pareil** |
| Bouches d'air | platines ovales : une bouche et une lampe séparées | un seul rond : bouche au milieu, lampe en anneau | **remplacé** |
| Panneau central du plafond | bandeau noir ou carbone, sans lumière | cuir clair (carbone ou bois en option), ruban LED de chaque côté | **remplacé** |
| Hublots | trois cadres noirs superposés, pas de store visible | un ébrasement lisse, verre teinté bleu, commande en patte au bas | **remplacé** |
| Dossiers | bourrelets horizontaux, appuie-tête en bloc | empiècement perforé en sablier, appuie-tête à bas arrondi, ruban Ultrasuede | **remplacé** |
| Surpiqûres | blanches, contrastées | ton sur ton | **remplacé** |
| Table | droite, carbone, poignée encastrée | deux battants portés par un panneau de cuir qui bascule, pastille PUSH | **remplacé** |
| Commande de confort | petite platine à deux inverseurs au-dessus d'un hublot droit | écran tactile entre l'issue et R3 | **déplacé et remplacé** |
| Filet de soute | sangles, six ancrages de paroi, quatre au plancher | mêmes points : quatre au plancher, six sur les côtés | **pareil** |
| Coiffe rembourrée des appuie-tête | absente | absente ; housses TBM DAHER sur l'avion de référence | choix, voir `questions.md` |
| Rubans LED | – | oui | **nouveau** |
| Écran tactile passagers | – | oui | **nouveau** |
| Interrupteur de siège chauffant | pas vu | sur chaque assise | **nouveau** |
| Porte-casques au plafond | pas vus | deux disques à crochet, au-dessus des sièges arrière | **nouveau** |
| Prises USB-A et USB-C sous les accoudoirs | pas vues | oui | **nouveau** |
| Pochette carbone pour iPad, au bas du panneau de table | pas vue | oui | **nouveau** |
| Grand meuble à prises, toilettes | – | en option | **nouveau**, pas sur notre avion |

Rien de la cabine du 930 n'est purement « absent du 960 » : chaque pièce a sa remplaçante. Seuls la platine à deux inverseurs et les cadres noirs de hublot disparaissent.

## 7. Contrôles, contradictions, sources

### 7.1 Contradictions et choix

| sujet | source 1 | source 2 | je crois |
|---|---|---|---|
| Volume de soute | 35 ft³ (tbm.aero, Aviation Week) | 30 ft³ (jetadvisors.com) ; 33 ft³ (aircraftcostcalculator.com) | 35 ft³ : c'est le grand filet avec quatre sièges ; 30,25 ft³ est la valeur du 940 |
| Largeur de cabine | 1,21 m (Daher) ; 3 ft 11 in (Muncie Aviation) | « 4 ft » (AOPA, GlobalAir), « 3 ft 12 in » (FlyCraft) | 1,21 m : les autres valeurs sont arrondies ; notre profil mesuré donne 1,19 m |
| Prises USB | cinq (Guide 2022) | sept (annonces de vente) | cinq sans le grand meuble, sept avec |
| Sens de HI et LOW | texte : HI à droite, LOW à gauche (PIM p. 674) | figure : II à gauche, I à droite (PIM p. 668, 672) | les deux : la figure regarde le siège de face, le texte parle à la personne assise ; II = HI |
| Moquette d'OSLO | CHARCOAL BLACK (Guide p. 20) | LIGHT BROWN (Guide p. 21, Essential p. 23) | LIGHT BROWN |
| Pictogramme « défense de fumer » | paroi basse (Guide p. 11, 17) | paroi haute (N960MR, avion de référence) | paroi haute pour notre avion |
| Moteur de la porte | fermeture seulement (PIM p. 655-656) | ouverture et fermeture (AOPA, avril 2023) | fermeture seulement : le manuel décrit une ouverture à la main |
| Liseuses des passagers | six [D] PIM p. 813 | quatre situées, une par bouche d'air, sur N960MR et sur l'avion du Guide [P] | les deux : il en reste deux à situer |
| Teinte des hublots | opacité de 0 à 50 % (PIM p. 664) | bleu profond, presque uni, sur F-HAHF et sur l'avion de référence | les deux : 50 % est le réglage le plus foncé du manuel ; la couleur se prend sur les photos [M] ; la transparence reste à régler en jeu [E] |

### 7.2 Comment les cotes ont été contrôlées

- Cotes de Daher : lues dans le manuel, puis sur tbm.aero et dans le guide de mars 2025. Ces trois sources viennent de Daher ; le recoupement indépendant est notre profil de cabine mesuré (faits_cotes 1.2).
- Mesures : huit photos de trois avions, calées sur les hublots et sur des points communs. Écart d'environ 1 pixel sur N960MR, 3 à 5 pixels sur F-HAHF (images quatre fois plus grandes), 1 à 9 pixels sur la photo du Guide.
- Contrôle sur des points qui n'ont pas servi au calage : poignée de porte à 13 mm et bouton CLOSE DOOR à 24 mm de leur place dans le modèle ; l'écart entre les deux disques porte-casques de N960MR se retrouve à 1 % près sur la photo du Guide.
- Table : hauteur du plateau mesurée à y 9,2 ; bord haut du panneau calculé à y 8,5, plus 15 mm de plateau : les deux se rejoignent.
- Pattes de teinte : à la place mesurée sur N960MR, R3 et R4 tombent à 9 et 4 pixels de la photo du Guide ; à leur place actuelle dans le modèle, à 32 et 14 pixels.
- Ce qui reste fragile : tout ce qui bouge (sièges, accoudoirs), et les pièces noires sur fond noir (pieds, sacoches, dessous de table).

### 7.3 Outils

`outils/faisceau.py` et `faisceau_mr2.py` calent les photos ; `guide11.py` cale la photo du Guide ; `mesures.py`, `parois.py`, `details.py`, `table.py`, `panneau_table.py`, `pattes.py` et `caisson.py` donnent les cotes ; `couleurs.py` lit les teintes ; `pieces.py` écrit le JSON ; `assemble.py` écrit ce fichier. Pour mesurer un point de plus : le lire dans `travail/loupes/`, l'ajouter à `parois.py`.
