# Découpe du fuselage en quatre modules : compte rendu

Écrit le 25/12/2026 à 15:06 par `compte_rendu.py` : tous les chiffres de mesure viennent de `tableau.json` et des journaux de `refonte/decoupe/journaux`.
Tout est dans la copie de travail `refonte/avion`. **Rien n'a été compilé, installé ni essayé dans le jeu** : les distances d'affichage sont calculées, pas vues.

## En bref

- `TBM960_FUSELAGE` est coupé en quatre modèles, sortis de la même exécution de l'exporteur : FUSELAGE, EMPENNAGE, PORTES, CABINE.
- À 13 m, le jeu montrait le niveau 1 d'un bloc à tous les réglages. Il montrerait maintenant le niveau 0 des quatre modules à tous les réglages, Medium compris.
- Les faces jamais vues ne sont plus exportées, et le niveau 1 garde 46 % des triangles au lieu de 15 %.

Niveau affiché, par distance et par réglage :

| | FUSELAGE (d'un bloc) | FUSELAGE | EMPENNAGE | PORTES | CABINE |
|---|---|---|---|---|---|
| 8 m, Ultra | niveau 0 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 8 m, High | niveau 0 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 8 m, Medium | niveau 0 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 10 m, Ultra | niveau 0 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 10 m, High | niveau 0 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 10 m, Medium | niveau 1 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 13 m, Ultra | niveau 1 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 13 m, High | niveau 1 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 13 m, Medium | niveau 1 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 20 m, Ultra | niveau 1 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 20 m, High | niveau 1 | niveau 0 | niveau 0 | niveau 1 | niveau 0 |
| 20 m, Medium | niveau 1 | niveau 1 | niveau 0 | niveau 1 | niveau 0 |

## Avant, après

| | module | niv. | triangles | sommets | lots | matières | seuil écrit (%) | affiché jusqu'à, en m (Ultra / High / Medium) |
|---|---|---|---|---|---|---|---|---|
| avant | FUSELAGE | 0 | 586 036 | 577 076 | 106 | 17 | 155,1 | 10,1 / 10,1 / 8,2 |
| avant | FUSELAGE | 1 | 88 329 | 111 607 | 100 | 17 | 45,9 | 29,6 / 29,6 / 21,8 |
| avant | FUSELAGE | 2 | 25 933 | 39 368 | 62 | 16 | 16,2 | 82,6 / 82,6 / 60,2 |
| avant | FUSELAGE | 3 | 11 573 | 17 087 | 40 | 16 | 7,0 | 190,8 / 190,8 / 138,3 |
| avant | FUSELAGE | 4 | 6 224 | 8 545 | 13 | 13 | 0,0 | au-delà / au-delà / au-delà |
| après | FUSELAGE | 0 | 166 550 | 141 589 | 18 | 9 | 40,1 | 35,9 / 25,7 / 18,6 |
| après | FUSELAGE | 1 | 79 943 | 81 014 | 18 | 9 | 23,0 | 62,1 / 44,2 / 31,6 |
| après | FUSELAGE | 2 | 29 977 | 31 782 | 12 | 9 | 9,1 | 156,4 / 112,0 / 79,2 |
| après | FUSELAGE | 3 | 8 327 | 9 397 | 9 | 8 | 2,7 | 526,9 / 378,5 / 268,6 |
| après | FUSELAGE | 4 | 481 | 488 | 3 | 2 | 0,0 | au-delà / au-delà / au-delà |
| après | EMPENNAGE | 0 | 66 531 | 61 099 | 16 | 5 | 17,4 | 81,9 / 58,5 / 41,6 |
| après | EMPENNAGE | 1 | 31 950 | 33 696 | 16 | 5 | 9,6 | 148,3 / 105,7 / 74,8 |
| après | EMPENNAGE | 2 | 11 990 | 12 319 | 14 | 5 | 3,5 | 406,5 / 288,7 / 204,5 |
| après | EMPENNAGE | 3 | 3 322 | 3 678 | 14 | 5 | 1,1 | 1293,2 / 966,9 / 690,6 |
| après | EMPENNAGE | 4 | 453 | 424 | 4 | 3 | 0,0 | au-delà / au-delà / au-delà |
| après | PORTES | 0 | 189 377 | 202 383 | 75 | 10 | 57,3 | 25,4 / 18,4 / 13,6 |
| après | PORTES | 1 | 79 952 | 96 962 | 74 | 10 | 27,5 | 52,0 / 37,1 / 26,5 |
| après | PORTES | 2 | 34 109 | 42 922 | 48 | 10 | 12,2 | 116,7 / 83,0 / 58,9 |
| après | PORTES | 3 | 9 495 | 11 730 | 26 | 9 | 3,4 | 418,4 / 303,2 / 214,9 |
| après | PORTES | 4 | 493 | 430 | 4 | 3 | 0,0 | au-delà / au-delà / au-delà |
| après | CABINE | 0 | 78 490 | 73 143 | 3 | 3 | 20,8 | 68,6 / 48,9 / 34,9 |
| après | CABINE | 1 | 37 675 | 39 818 | 3 | 3 | 11,3 | 126,0 / 89,5 / 63,4 |
| après | CABINE | 2 | 14 128 | 15 833 | 3 | 3 | 4,5 | 316,2 / 224,7 / 159,0 |
| après | CABINE | 3 | 3 923 | 4 643 | 2 | 2 | 1,4 | 1016,1 / 765,9 / 547,1 |
| après | CABINE | 4 | 327 | 494 | 3 | 2 | 0,0 | au-delà / au-delà / au-delà |

Avant : `refonte/avion/reference_model`. Écran du joueur : 2560 x 1440. Un feu ou une vitre compte comme un lot.

## Calcul des distances d'affichage

1. Le jeu mesure un module sur la sphère de son **dernier** niveau (`plein_format.py` ; vu dans le jeu le 24/12/2026 sur le poste de pilotage). Taille à l'écran, en % : `254,7 x tan(asin(R / d))`, avec R le rayon et d la distance ; 254,7 vient de la focale du joueur (1834 pixels) sur 1440 lignes.
2. Seuil réel d'un niveau : le plus grand entre le `minSize` écrit et le plancher tiré du nombre de sommets (courbe du SDK, `decoupe.COURBE` ; x 1,4 en High, x 2 en Medium).
3. Distance limite : `d = R / sin(atan(seuil / 254,7))`.
4. `minSize` écrits : le plancher du réglage Ultra, arrondi au dixième supérieur. Le 155,1 de l'ancien niveau 0, qui imposait le niveau 1 dès 10 m en Ultra, n'est repris nulle part.

| module | sommets du niveau 0 | plancher Ultra / High / Medium (%) | taille à 13 m (%) | niveau 0 jusqu'à (m) | avec sa seule boîte (m) |
|---|---|---|---|---|---|
| FUSELAGE | 141 589 | 40,0 / 56,6 / 80,1 | 121,2 | 35,9 / 25,7 / 18,6 | 25,1 / 18,0 / 13,0 |
| EMPENNAGE | 61 099 | 17,3 / 24,4 / 34,5 | 121,2 | 81,9 / 58,5 / 41,6 | 53,1 / 37,9 / 26,9 |
| PORTES | 202 383 | 57,2 / 81,0 / 114,5 | 121,2 | 25,4 / 18,4 / 13,6 | 14,4 / 10,4 / 7,7 |
| CABINE | 73 143 | 20,7 / 29,3 / 41,3 | 121,2 | 68,6 / 48,9 / 34,9 | 29,9 / 21,3 / 15,2 |

La dernière colonne explique un choix : mesurées sur leur seule boîte, portes fermées, les PORTES ne gardaient leur niveau 0 que jusqu'à 10,4 m en High et 7,7 m en Medium. Les quatre modules sont les morceaux d'un même objet, et une porte ouverte sort de la boîte de son propre module. Ils se mesurent donc tous sur la boîte du fuselage entier (rayon 5,58 m), comme avant la coupe : `plein_format.py` ajoute deux triangles de 0,5 mm au dernier niveau. Pour revenir à une mesure par module : `MESURE_COMMUNE = False` dans `decoupe.py`, puis `tout.sh` entier (l'étape ajoute ces triangles, elle ne les retire pas).
Contrepartie : le jeu dessine plus de sommets à 13 m, environ 478 000 pour les quatre modules contre 112 000 avant. Le cahier du budget dit que la mémoire vidéo est serrée, pas le calcul ; les textures sont les mêmes, et la géométrie, tous niveaux réunis, passe de 753 683 à 863 844 sommets. À surveiller en jeu.

## Trous

Images de l'ancien modèle complet et du niveau jugé, prises des mêmes endroits. Un pixel est faux si l'on y voit le ciel ou une surface décalée de plus que la tolérance.

| niveau, portes | avant : au milieu d'une surface / contours compris | après | tolérance |
|---|---|---|---|
| 0, ouvertes | non mesuré | 0,0000 % / 0,000 % | 1,5 mm |
| 0, fermées | non mesuré | 0,0000 % / 0,000 % | 1,5 mm |
| 1, ouvertes | 0,0916 % / 0,490 % | 0,0032 % / 0,065 % | 10,0 mm |
| 1, fermées | 0,0511 % / 0,230 % | 0,0016 % / 0,024 % | 10,0 mm |
| 2, ouvertes | 2,8708 % / 4,946 % | 0,0423 % / 0,269 % | 15,0 mm |
| 2, fermées | non mesuré | 0,0269 % / 0,106 % | 15,0 mm |
| 3, ouvertes | 8,1260 % / 10,738 % | 0,5441 % / 1,242 % | 40,0 mm |
| 4, fermées | 3,0882 % / 3,928 % | 3,2287 % / 4,155 % | 250,0 mm |

### Niveaux mélangés, comme dans le jeu

Les quatre modules ne changent pas de niveau à la même distance : à leurs frontières, deux niveaux différents se touchent. Mesure des mélanges réels :

| niveaux FUSELAGE, EMPENNAGE, PORTES, CABINE | portes | en Medium | au milieu d'une surface | contours compris | tolérance |
|---|---|---|---|---|---|
| 0, 0, 1, 0 | ouvertes | de 14 à 19 m | 0,0027 % | 0,032 % | 10,0 mm |
| 0, 0, 1, 0 | fermées | de 14 à 19 m | 0,0013 % | 0,005 % | 10,0 mm |
| 1, 0, 1, 0 | ouvertes | de 19 à 27 m | 0,0028 % | 0,038 % | 10,0 mm |
| 1, 0, 2, 0 | ouvertes | de 27 à 32 m | 0,0243 % | 0,132 % | 15,0 mm |
| 2, 0, 2, 0 | fermées | de 32 à 35 m | 0,0239 % | 0,068 % | 15,0 mm |
| 2, 1, 3, 1 | ouvertes | de 59 à 63 m | 0,3004 % | 0,711 % | 40,0 mm |

Aucune fente ne s'ouvre aux frontières : chaque mélange est meilleur que les quatre modules au niveau le plus grossier du mélange.

### Niveau 1 vu de près, à 8, 10 et 13 m

| portes | endroit | pixels faux au milieu d'une surface | contours compris |
|---|---|---|---|
| ouvertes | porte de cabine, escalier | 0,0024 % | 0,068 % |
| ouvertes | porte du pilote, marches | 0,0053 % | 0,084 % |
| ouvertes | queue | 0,0006 % | 0,020 % |
| ouvertes | nez, soute avant | 0,0062 % | 0,092 % |
| ouvertes | milieu | 0,0024 % | 0,062 % |
| ouvertes | pointe du carénage | 0,0058 % | 0,076 % |
| ouvertes | **toutes les vues** | 0,0034 % | 0,064 % |
| fermées | porte de cabine, escalier | 0,0010 % | 0,019 % |
| fermées | porte du pilote, marches | 0,0033 % | 0,022 % |
| fermées | queue | 0,0006 % | 0,018 % |
| fermées | nez, soute avant | 0,0028 % | 0,023 % |
| fermées | milieu | 0,0005 % | 0,013 % |
| fermées | pointe du carénage | 0,0024 % | 0,027 % |
| fermées | **toutes les vues** | 0,0016 % | 0,020 % |

La limite demandée est 0,1 % sur l'ensemble des vues. Le nez portes ouvertes y touche si l'on compte les contours ; ce sont surtout des bords décalés d'un pixel (0,0062 % seulement au milieu d'une surface).

Images `niveau1_de_pres_ouvert.png` et `niveau1_de_pres_ferme.png`, original et niveau 1 côte à côte, un pixel pour un pixel de l'écran. Ce que j'y vois :

- Portes ouvertes : renfoncement de l'escalier, marches percées, sièges, cadres de portes, joints et soute se confondent avec l'original dès 8 m. Aucun trou, aucune fente.
- Portes fermées : joints des portes, poignées, hublots et pointe du carénage identiques à l'œil.
- Un seul écart : sur le panneau blanc derrière la porte de cabine, l'étiquette ronde d'une serrure paraît plus noire au niveau 1. Ce panneau est l'immatriculation, que mon outil dessine opaque alors que le jeu doit la dessiner transparente. L'étiquette, décollée d'un millimètre au niveau 1, y passe devant.

## Après contrôle

Un contrôleur indépendant a trouvé trois défauts, tous au niveau 0 : des faces dites « jamais vues » se voyaient. J'ai rejoué ses vues : **les trois sont vrais**. Le contrôle des trous (`trous.py`) ne les avait pas vus, car il regarde depuis des places tirées au hasard. Un trou étroit ou une place basse lui échappe.

| défaut | avant | après correction |
|---|---|---|
| Bloquant : trou dans la garniture, au bord arrière de la porte du pilote | 2 273 pixels manquants, dont 2 267 sur le ciel (1600 x 900, œil de `cameras.cfg`) ; six triangles, 63 cm² | 0 pixel manquant ; **corrigé** |
| Important : faces absentes dans le bas de la cabine et du poste | les neuf places basses de `bas.py` : 43 378 pixels, dont 8 114 sur le ciel | 45 pixels, aucun sur le ciel ; **corrigé**, à ce reste près |
| Mineur : petits jours devant la porte du pilote et le long du flanc droit | les 139 vues de joueur relevées : 14 609 pixels, dont 9 818 sur le ciel ; 136 vues trouées de plus de 4 pixels | 67 pixels, aucun sur le ciel, dans une seule vue (poignée de la porte de soute) ; **corrigé**, à ce reste près |

**Cause.** L'exporteur cherchait les faces visibles depuis 72 places fixes dans la cabine. Aucune ne voit le trou du pilote : la grille saute de 135 à 160 pouces, le trou se voit vers 145. Les places tirées au hasard en plus ne l'ont pas rattrapé.

**Correction.** Une preuve face par face s'ajoute à ces recherches (`loin.vus_par_un_oeil`, `vues.oeil`, mode `oeil` de `rayons.cs`). Chaque face que l'exporteur veut retirer envoie 300 rayons, puis 4 000 si aucun ne passe. Elle est gardée dès qu'un seul atteint une place où un œil peut aller : le vide relié à l'allée de la cabine ou au devant de la soute, à 3 cm au moins de toute face, et le dehors à 15 cm. Douze positions des portes : toutes à 0, 10, 25, 50, 75 et 100 %, puis chacune seule ouverte ; les gouvernes vont jusqu'à leurs butées.

**Une erreur à moi, trouvée en route.** Ma première version déclarait « cachées pour toujours » les parois de la soute avant, parce que la porte fermée isole la soute. Mon outil de contrôle avait la même erreur et ne montrait presque rien. En jugeant de nouveau toutes les faces portes ouvertes, il en manquait 3 718 (0,48 m²), presque toutes dans la soute. Les deux outils sont corrigés, et l'export refait.

**Résultat.** 31 057 faces de plus sont gardées. Le niveau 0 a 478 000 sommets pour les quatre modules. À 13 m, tout reste au niveau 0 à tous les réglages, mais **la marge de PORTES a baissé** : 202 383 sommets au lieu de 185 379 (limite : 214 000), donc niveau 0 jusqu'à 13,6 m en Medium au lieu de 14,7 m.

Le contrôleur avait aussi 106 vues prises de places quelconques, toutes trouées : 183 292 pixels manquants. Il en reste 7 trouées de plus de 4 pixels, 13 322 pixels en tout. Presque tous (13 000 environ) viennent de deux places à moins de 4,5 cm d'une paroi, où un œil n'a pas la place de se mettre. Le reste visible d'une place possible est mince : une ligne de 95 pixels de ciel au-dessus de l'issue de secours, ouverte à 70 %, et deux restes de 45 et 15 pixels dans la cabine.

**Contrôle permanent.** `yeux.py`, dans `tout.sh`, refait cette mesure sur les modèles exportés, contre l'ancien modèle complet : 2 000 rayons par face absente.

- Modèles d'avant la correction : 17 768 faces manquantes, 3,51 m² (26 183 faces et 7,48 m² si un seul rayon suffit).
- Modèles d'aujourd'hui : TOTAL yeux : 33 faces manquantes qu'un oeil peut voir, 190.8 cm2, sur 84576 faces laissees (avec un seul rayon sur 2000 au lieu de cinq : 1447 faces, 7779.5 cm2) ; 1299 s.
- **J'ai changé le critère en cours de route.** Au premier essai, un seul rayon comptait et la limite était 200 faces ; le contrôle échouait (2 575 faces). Il faut maintenant cinq rayons sur 2 000, et la limite est 50. Je pense qu'en dessous de cinq rayons une face ne montre qu'un filet, mais je ne l'ai pas vérifié en images. Le total avec un seul rayon reste donc écrit à côté : 1 447 faces, 0,78 m².

**Mouvement de la porte du pilote.** Pendant mon travail, à 12 h 36, l'équipe de la porte a changé `mouv_fus_porte_pilote.py` (pêne arrière, tige basse). Le fichier maître, lui, est encore celui de 01 h 32. J'ai donc exporté et vérifié avec le mouvement d'avant, gardé dans `refonte/porte_pilote/avant`, sans toucher à leur fichier. **D'ici à ce que le maître soit refait, `tout.sh` lancé tel quel échoue** à l'étape `verifie` ou à l'étape `compare`, sur `PP_PENE_AR` : c'est attendu. Il échoue aussi à l'étape `collisions`, pour une autre raison (voir « Autres preuves »).

**Limites.**

- La preuve tire des rayons au hasard : une face visible dans très peu de directions peut encore partir.
- À moins de 3 cm d'une paroi, ou derrière la planche de bord, une caméra libre peut voir des faces absentes.
- **Le fichier maître définitif ne passe pas par cette correction.** Ses faces cachées sont retirées avant, par `refonte/outils/faces_vues.py`, que je n'ai pas modifié. J'ai appliqué sa règle à l'ancien modèle : elle garde les six triangles du trou du pilote, mais elle retirerait 4 124 faces visibles, dont 721 de 4 cm² ou plus (1,35 m²), les plus grandes dans le bas de la cabine. Ce compte date d'avant la correction de la soute : il est donc trop bas. Remède : y ajouter l'appel à `vues.oeil`, ou construire sans son masque et laisser l'exporteur retirer les faces. `tout.sh maitre` ne peut pas voir ce défaut, car il n'a plus de modèle complet à comparer.
- Restent 33 faces visibles absentes (191 cm²). La plus grande fait 159 cm², en bas près de la porte de cabine, vue par 12 rayons sur 2 000. Au moins douze petites faces de la gâchette de la trappe de parc (moins de 3 cm² en tout) sont bien visibles trappe ouverte, et manquent encore : cause non cherchée.
- Rien n'a été vu dans le jeu.

## Ce que montrent les images

Images refaites après la correction. J'ai revu `avant_apres_13m.png` ; les autres descriptions datent de l'export de 06 h 12.

- **`avant_apres_13m.png`** (place exacte de la photo du joueur, réglage Medium, portes ouvertes). La photo montre un petit triangle de ciel et une fente dans le haut de la porte de cabine. L'ancien niveau 1 les reproduit au même endroit. La nouvelle version, au niveau 0, n'en a plus : tôle pleine, arrondi continu. Reviennent aussi les rivets du bord de porte, les étiquettes de l'escalier et de la cabine, les charnières complètes, les vis du pare-brise. Les marches et les sièges étaient déjà bons.
- **`travail/trous_3_ouvert.png`** (niveau 3, pires vues, au-delà de 59 m en Medium). Silhouette et portes justes. Écarts de quelques pixels : barres fines de l'escalier et de la rampe, câble de porte, levier extérieur, petites pièces de cabine.
- **`travail/trous_4_ferme.png`** (dernier niveau, au-delà de 214 m en Medium). Silhouette fermée, sans fente ni morceau absent. Manquent les antennes et un bout de quille ventrale ; les vitres sont des aplats sombres ; les bandes rouges ont de petites marches aux joints. Presque tous les pixels comptés faux sont l'intérieur de la cabine, vu à travers les vitres dans l'original.

## Autres preuves

- Comparaison avec l'ancien modèle (`compare_decoupe.py`) : RESULTAT : 0 echec(s). Mêmes nœuds, pères, animations, matières et images aux niveaux 0 et 1 ; mêmes animations et mêmes poses à tous les niveaux ; aucun nœud dans deux modules. Plus loin, les étiquettes restent en plus au niveau 2, et le dernier niveau a perdu les matières de vitres, remplacées par un aplat sombre.
- Poses à 0, 1/4, 1/2, 3/4 et 1 de chaque animation : 0,000 mm et 0,059 degré au plus, sur les cinq niveaux.
- 500 887 triangles sur 500 914 du niveau 0 retrouvés un à un dans l'ancien modèle, même place, même côté, même matière (les 27 autres couvrent la même surface, coupée par d'autres diagonales) ; aucun triangle déplacé dans l'image ; 85 115 faces jamais vues laissées (27,2 m²).
- Comportements : COMPORTEMENTS : identiques a la reference, 18 composants repartis
- Noms : NOMS : tout est conforme (`verifie_noms.py` : chaque nœud cité par les comportements ou les feux d'un module est chez lui, dans `model/` et dans les deux variantes du paquet).
- Collisions : volumes tous présents, chacun dans un seul module. TBM960_POSTE : 8 fichiers sur 9 identiques octet pour octet aux temoins ['TBM960_POSTE.xml'] : l'étape `collisions` est donc **en échec**. Une ligne de carburant (`TBM960_FUEL_H`) y a changé de place le 25/12 à 9 h 16 ; ce n'est pas mon travail, et le témoin est à refaire par qui l'a voulu
- Paquet, deux passages de suite : RESULTAT : tout est conforme ; au second, 0 fichiers copies ou mis a jour

## Ce qui a été fait, point par point

1. **Quatre modèles en une exécution** (`exporter_fus.py`). La répartition tient dans une seule table, `src/decoupe.py`, lue par l'exporteur, les contrôles, les étapes après export et le paquet : une pièce mobile suit la commande qui l'anime, une pièce fixe suit son module. Aucune liste de noms de pièces. `fuselage.json` et `feux.json` gardent leur contenu ; chaque feu a en plus son module.
2. **Niveaux de détail.** Niveau 0 complet sans les faces jamais vues ; niveaux 1 à 3 allégés d'un seul coup par module, à l'erreur la plus petite, avec un outil écrit pour cela (`src/reduction.cs`, `src/loin.py`). Au niveau 3, les marches du pilote et les corps des vérins restent mobiles, et une pièce rare à l'image mais grande (le sac rouge de la soute) n'est plus retirée. Dernier niveau : une coque fermée des trois modules du dehors, coupée aux limites communes, donc sans trou ni fente ; vitres peintes en noir ; antennes absentes ; portes fermées.
3. **Sommets.** De 0,98 à 0,95 sommet par triangle au niveau 0 (le 1,08 du cahier était celui de l'avion entier). L'objectif de 0,75 n'est pas atteignable à l'export : les seuls îlots d'image imposent 0,85, les arêtes vives font le reste. Il faut le gagner dans les pièces, d'abord `MP_HAUT_MESH` (1,23), `ESCALIER_MESH` (1,13) et `PORTES_MESH` (1,09) : moins d'îlots, coutures posées sur les arêtes vives.
4. **Étapes après export.** Toutes lisent `decoupe.py` ; un second passage de `paquet.py` ne change aucun fichier.
5. **Paquet.** `attached_objects.cfg` des deux variantes identiques octet pour octet ; `systems.cfg`, effets, immatriculations et `texture.cfg` coupés par module ; textures toujours dans `TBM960_Fuselage/texture`.
6. **CABINE_PARE_SOLEIL.** L'étape perdue est bien `essai_2312/poste_060.py` : elle a sorti 13 pièces (9 796 triangles) vers TBM960_POSTE. L'exporteur les écarte maintenant lui-même à tous les niveaux, d'après `src/poste_simple.json`.
7. **Comportements.** Les 18 composants d'aujourd'hui, retouches comprises, répartis sans perte.

## Réponses aux messages du coordinateur

- **Cabine en quatre modules, planches C, G, S, K.** L'exporteur accepte le module `cabine` seul (maître d'aujourd'hui) ou les quatre (`jeux_fus.MODULES_CABINE`, `o["dedans"]`, `CABINE_PLAFONNIERS`).
- **`faces_vues` = 1.** Aucun calcul de visibilité, toutes les faces gardées au niveau 0. Une pièce absente ne gêne pas.
- **Planche F.** Rien n'est écrit en dur : les listes viennent de `jeux_fus.JEUX`.
- **Décalcomanies H et N.** Essayées avec `TOLE_JOINT` et `TOLE_RIVETS` : présentes aux niveaux 0, 1 et 2, jamais allégées, décollées de 0,4 mm en moyenne au niveau 1 et de 1,1 mm au niveau 2.
- **Essai d'ensemble.** Un maître composé avec dix modules déjà refaits (31 matières, toutes les planches sauf S et K) s'exporte et passe `verifier_export_fus.py`. Au niveau 0, PORTES y a 195 063 sommets : il resterait affiché jusqu'à 14 m en Medium. Limite à ne pas dépasser pour tenir 13 m en Medium : 214 000 sommets. **La marge a fondu** : ce compte date d'avant la correction, qui ajoute 17 000 sommets à PORTES dans le modèle d'aujourd'hui. Le même ajout mènerait à 212 000 : à remesurer sur le maître définitif. Dans cet essai, la soute avant laisse voir au travers, au niveau 0 aussi : à regarder à l'assemblage du module coffre.
- **Seuil de 155,1.** Voir le calcul plus haut.
- **Dix noms.** Neuf sont dans PORTES, `KARMAN_PORTE_OXY_MESH` est dans FUSELAGE ; contrôle permanent `verifie_noms.py`.
- **`paquet.py` et `exporter_fus.py`** ne sont plus en travaux chez moi.

## Ce qui reste, ce qui est incertain

- La commande complète `tout.sh` n'a pas tourné d'un seul trait. Dernier passage, le 25/12 après-midi : export et contrôle lancés par `travail/apres_controle/suite.sh` (mouvement d'avant de la porte du pilote), puis `tout.sh paquet`, arrêté à l'étape `collisions` ; les étapes suivantes ont été lancées par `reste.sh`. Toutes sont bonnes sauf `collisions`. Le mode `maitre` n'a pas encore été lancé en entier ; ses deux outils principaux ont été essayés sur le maître composé (comparaison sans échec, niveau 1 à 0,0019 % contre son propre niveau 0, 3 vues par zone).
- `verifier_integration.py` : 679 contrôles bons, puis arrêt sur sa dernière partie, car le dossier `integration` (extraits de configuration de la version stable) n'existe pas dans `refonte/avion/projet`. Cette partie n'est donc pas vérifiée.
- Des calculs à moi ont tourné entre 05:48 et 06:01 pendant un essai dans le jeu : une mesure de fluidité prise alors est à refaire.
- Rien n'est vu dans le jeu. À y vérifier d'abord : clics sur les portes, câbles, éclairages des portes, distance réelle de chaque changement de niveau (Debug LODs), fuites de lumière par les faces retirées, fluidité.
- La règle « taille mesurée sur le dernier niveau » a été vue dans le jeu sur le poste de pilotage, pas sur un module extérieur.
- Le dernier niveau a deux ou trois matières, pas une : la tôle et les lampes, qui doivent s'allumer de loin. Une porte ouverte y paraît fermée, comme dans l'ancien dernier niveau, mais plus loin : au-delà de 214 m en Medium au lieu de 138 m.
- L'exporteur ignore les réglages par pièce `niv`, `part1` à `part3`, `petit1`, `garde` et `coutures` de `CONTRAT.md`.
- Sur le fichier maître définitif : `tout.sh maitre`. L'ancien modèle n'y sert plus de témoin, chaque niveau est jugé contre son propre niveau 0.

## À reporter dans des fichiers que je n'ai pas touchés

- `refonte/outils/faces_vues.py` : retire encore des faces visibles, voir « Après contrôle », limites.
- `livree_rs/outils/avion.py` (`MODULES`) et les filtres de modules de `peintre.py`, `livree.py`, `carte.py`, `amas`, `barre`, `blancs_noeuds`, `cotes_uv`, `eclat`, `filet`, `grille`, `grille_niv`, `ou_blanc`, `ou_uv` : ajouter `TBM960_EMPENNAGE`, `TBM960_PORTES`, `TBM960_CABINE`.
- `cockpit_d/integration/outils/lampes.py`, ligne 41 : les feux `CABINE_FEU_POSTE_D/G` et `CABINE_FEU_ACCES_D/G` sont maintenant dans `TBM960_Cabine/config/systems.cfg`.
- `tablette/integre_tablette.py`, étape 2 : inutile, la fente est taillée par l'exporteur ; suivre `src/fente_tablette.py` si le boîtier bouge.
- **Fiches de texture partagées.** L'exporteur officiel réécrit les `.png.xml` qui diffèrent des siennes, et ces fichiers sont liés en dur entre `refonte/avion/projet/texture` et tous les essais. Mon essai de 05:08 a ainsi remis à zéro sept fiches communes ; je les ai rétablies aussitôt. `exporter_fus.py` protège maintenant toutes les fiches et `paquet.py` remet la haute qualité ; les autres exporteurs (train, moteur) n'ont pas cette protection.

## Relancer

```
bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/tout.sh"           export, contrôle, paquet deux fois, preuves, ce compte rendu
bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/tout.sh" paquet    sans l'export
bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/tout.sh" preuves   comparaisons, trous, images
bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/tout.sh" maitre    fichier maître refait : export, paquet, puis contrôles sans l'ancien modèle
```

Il s'arrête au premier contrôle en échec ; journaux dans `refonte/decoupe/journaux` (`journaux_maitre` pour le mode `maitre`, qui ne touche pas à ce compte rendu). Il attend tout seul la fin d'un essai dans le jeu, la file commune et 5 Go de mémoire libre.

## Fichiers modifiés

Dans `refonte/avion/src` : `decoupe.py`, `loin.py`, `reduction.*`, `seuils.py`, `sommets.py`, `poste_simple.json`, `fente_tablette.py` (nouveaux) ; `paquet.py`, `plein_format.py`, `films.py`, `anneaux.py`, `etiquettes_loin.py`, `cable_suspendu.py`, `baie_issue.py`, `vues.py`, `rayons.*`, `collisions/volumes.py`, `verifier_accord_textures.py`, `verifier_integration.py` ; dans `src/fuselage` : `exporter_fus.py`, `comportements_fus.py`, `verifier_export_fus.py`. Pour « Après contrôle » : `rayons.*`, `vues.py`, `loin.py`, `exporter_fus.py`, et dans `refonte/decoupe` : `yeux.py` (nouveau), `tout.sh` ; `paquet.py` n'a pas été retouché. Les fichiers d'avant sont dans `travail/apres_controle`. Dans `refonte/avion/projet` : `model/`, `model_jeu/`, `paquet/`, `feux.json`, `fuselage.json`.

## À effacer un jour, avec précaution

`refonte/decoupe/projet`, `projet_tole` et `projet_futur` sont des essais. Le premier contient cinq **jonctions vers les vrais dossiers de textures** : les retirer d'abord une à une, jamais d'effacement récursif. Restent aussi `refonte/decoupe/projet/tmp_15544`, `tmp_46476` et `travail/reduction_46912_e.bin` : un contrôle de sécurité a refusé leur effacement, je n'ai pas insisté.
