# Compte rendu : câbles, tresses, connecteurs, équipements et moteur PT6E-66XT

Repère : pouces, x > 0 à gauche de l'avion, y vers le haut, s = distance derrière le cône d'hélice (z = -3,85 - s). [V] lu sur la vidéo du vrai 960, [F] photo, [P] document du constructeur, [E] estimé.

## 1. État

- Les pièces de la zone sont **posées dans `refonte/avion/src`** depuis le 25/12 à 9 h 30 (`construire_moteur.py`, `pieces_moteur.py`, `pieces_alentour.py`). Rien n'est installé dans le jeu.
- La même version est dans `refonte/essais/cables_moteur/src`, où ont été faits la forme, la construction complète, la cuisson, la peinture et les rendus.
- **À refaire par l'assembleur** : toute construction commencée avant 9 h 30, et la cuisson des planches M et N.
- Images : `avant_apres.jpg` (quatre vues de la vidéo, avec matières), `images/avant_apres_details.jpg` (dix vues libres), `images/apres_*.png`.

## 2. Fait et vérifié

- **Câbles** : chacun part d'une prise, d'une borne ou d'un faisceau et y arrive. Contrôle par calcul (`travail/bouts_cm.py`, 356 bouts) : un seul bout libre dans mes pièces, le fil de la sonde du clapet (voir 4). Un second bout signalé est un raccord bouché, donc normal.
- **Démarreur** : quatre câbles noirs avec cosses serties, écrous et capuchons rouges ; les doublons n155 à 158 sont supprimés.
- **Grosse tresse verte** : écartée du bras, prolongée jusqu'à une fiche à droite ; à l'arrière, manchon gris puis cloison. Son motif suit le câble (vu avec matières).
- **Équipements** : alternateur, compresseur, support, tendeur, courroies, démarreur, boîtier d'allumage et régulateur refaits en coques fermées. Contrôle `travail/sens.py` : 134 coques ouvertes gardées exprès ; 8 sont signalées « vers le dedans », toutes dans les creux du support doré, et elles se voient correctement à l'image.
- **Moteur** : voyant, bouchon, réservoir, injecteurs, rampes et allumeurs redessinés. BOUCHON_HUILE garde son nœud et sa position ; son mouvement n'a pas été rejoué.
- **Cloison** : tôle inox, raidisseurs, passe-cloisons, rivets utiles.
- **Étiquettes** : vues en place sur le démarreur, l'alternateur, le compresseur et le boîtier d'allumage.
- **Vues regardées** : avec matières, 865d, 865g, 877, 906, le côté droit, le dessus et les gros plans demandés (démarreur, alternateur, allumage, bouchon) ; forme seule, 854, 873, 874, 876, et les vues à 8, 10 et 13 m.

Six tours devant les images du vrai (`images/t1` à `t6`).

Les rendus avec matières datent de juste avant le dernier allègement de 9 h 30 (trois câbles blancs de 12 à 10 côtés, CARTER_REDUCTEUR et BRIDE_C un peu plus légers) : ces trois retouches ont passé la construction complète et le contrôle des bouts, mais n'ont pas été revues en image.

## 3. Consignes du chapitre 9 et des ajouts de 7 h 10 et 7 h 35

- Appliqué : tubes « vus en l'air » n82, 145, 152, 153, 163, 168, 170, 179, 199, 201, 210, 211, 212, 94 et 37 raccordés, sauf n168 côté sonde.
- Appliqué : les filets blancs n171 à 178 restent nets, ce sont des faces du câble lui-même (`_raye`).
- Appliqué en partie : jugé à 8, 10 et 13 m, mais sur la **forme pleine**. Le niveau 1 allégé n'existe qu'après l'export : il n'a pas été vu.
- Rien n'a été jugé dans le jeu.

## 4. Reste faux ou estimé

- **Fil de la sonde du clapet (n168)** : il commence à 9 in de toute pièce, en (15,38 ; -4,74 ; s 43,59). Il attend la nouvelle place de la sonde dans VANNES_PRELEVEMENT (zone tuyaux, pas encore posée à 9 h 58). **Si cette pièce ne vient pas, ce bout reste en l'air.**
- **[E]** : prise du faisceau au sommet du boîtier d'accessoires ; boîtier de jonction des trois câbles rayés ; prises vertes du dessus du démarreur ; petite prise du long fil de l'alternateur ; tout le côté droit, sans photo du vrai. La fonction de VANNE_CLOISON n'est pas identifiée.
- **Tubes sous la règle des côtés**, pour tenir le budget : Ø 17 mm à 14 côtés (règle 20), Ø 8 à 12 mm à 10 ou 12 (règle 16), rampes Ø 5 mm à 6. Quelques coudes restent un peu anguleux à 30 cm (câbles d'allumage) ; angle visible le plus fort : 34°.
- **Contacts** (`travail/chocs_cm.py`, 130 croisements, presque tous des branches qui entrent dans leur faisceau) : TUBES_HUILE traverse PLENUM de 0,38 in en (6,35 ; -7,12 ; s 50,1) et de 0,28 in en (7,93 ; -6,73 ; s 33,6), défaut d'origine non corrigé ; la tresse verte appuie de 3,7 mm sur la gaine rouge en (14,07 ; 8,13 ; s 49,1).
- **Coin arrière de 865d** : le vrai a un gros manchon noir et des plis sur les gaines rouges (zone tuyaux).
- **vert_pale** tire un peu sur le crème au soleil. Mon conseil de 9 h 15 à la chaîne était trop jaune ; correction facultative écrite dans DEMANDES.md : (.490, .610, .405).

## 5. Ce que l'assembleur doit savoir

1. **Question à poser au joueur** (cahier commun) : le réglage facultatif `TBM960_MOTEUR_TOUJOURS_VISIBLE` montre le moteur sans capot. Treize pièces de l'avant, que personne ne voit, sont supprimées : NEZ_REDUCTEUR, BOULONS_BRIDE_A, COUVERCLES_LATERAUX, BRIDES_REDUCTEUR, BRIDE_ARRIERE, CAPTEURS_BETA, CAPTEUR_COUPLE, BALAIS_DEGIVRAGE, DETECTEUR_LIMAILLE, FERRURES_CONDUIT, PRISE_P3, ENTREE_AIR, JOINT_ENTREE_AR. ARBRE_HELICE, CARTER_REDUCTEUR, REGULATEUR_HELICE et BRIDE_C restent en silhouettes simples. Avec ce réglage, l'avant du moteur sera pauvre. Les originaux sont dans `avant/`.
2. Les noms exigés par l'exporteur sont tous là, et leurs étiquettes aussi.
3. La zone tuyaux écrit dans le même `pieces_alentour.py`. Après sa pose, relancer `travail/bouts_cm.py` et `travail/chocs_cm.py`. Si l'arrivée d'une gaine à la cloison change, corriger la table PASSAGES de la cloison.
4. **MOTEUR_OUVERTURES dépasse son budget** : 35 941 triangles exportés pour 18 000. Aucune des pièces de ce groupe n'est dans mes fonctions, SORTIES_SEPARATEUR (17 000 environ) pèse le plus : à réduire par leur auteur. SILENTBLOCS est à la zone barre_capot : je n'y ai pas touché.
5. n210 est partagé : le bossage est à moi, la gaine et ses colliers sont aux tuyaux.
6. Piège d'image : `outils/regarde.py` cache par **début de nom**. `remplace=COLLIERS` cache donc aussi COLLIERS_PRELEVEMENT, et des vides noirs apparaissent dans les tuyaux inox. Ce n'est pas un défaut des pièces ; on le voit sur `images/t5` et les `apres_forme_*.png`. Corrigé dans ma copie `travail/regarde_cm.py`.

## 6. Fichiers et fonctions changés

- `pieces_moteur.py` : 31 fonctions changées, 28 aides nouvelles, 14 fonctions ôtées (celles des pièces supprimées, plus `calculateur`).
- `pieces_alentour.py` : `tresses_avant` et `tresses_arriere` (nouvelles), les lignes des tresses dans `durites_avant` et `durites_arriere`, `alternateur_secours`, `courroies`, `demarreur_generateur`, `vanne_cloison`, `boitiers_divers`, `faisceaux_cloison`, `compresseur_clim`, `cables_clim`, `_support_clim`, `_conge`, `_tete_hexa`, `ressort_simple`, `bras_tendeur`, `cloison_pare_feu` et ses aides.
- `construire_moteur.py` : douze lignes retirées, trois lignes modifiées (joint d'entrée unique, deux descriptions).
- Sources de travail : `travail/neuf_*.py`. Pour reposer après une correction : `. synchro.sh`, puis `bash transfert.sh vrai`, qui s'arrête si le fichier commun a changé.

## 7. Triangles

« Export » = après retrait des faces que personne ne voit, mesuré sur la dernière construction.

| Budget | Permis | Source | Export |
|---|---|---|---|
| TRESSES, FAISCEAUX, FAISCEAUX_CLOISON, CONNECTEURS | 28500 | 30082 | 28432 |
| DEMARREUR_GENERATEUR, BOITIER_ALLUMAGE, BRAS_TENDEUR, REGULATEUR_CARBURANT | 19000 | 17234 | 16129 |
| ALTERNATEUR_SECOURS, COMPRESSEUR_CLIM | 26000 | 23287 | 21807 |
| CLOISON_PAREFEU | 17000 | 14695 | 13952 |
| CARTER_COMPRESSEUR, PRISE_P3, VANNE_DECHARGE, JOINT_ENTREE_AV, JOINT_ENTREE_AR, ENTREE_AIR, RESERVOIR_HUILE, VOYANT_HUILE, PLATINES_DROITES, BOITIER_ACCESSOIRES, REGULATEUR_CARBURANT, ECHANGEUR_HUILE, POMPE_RECUPERATION, RACCORDS_SUPERIEURS, BOITIER_ALLUMAGE | 19000 | 21427 | 18872 |
| NEZ_REDUCTEUR, CARTER_REDUCTEUR, BOULONS_BRIDE_A, COUVERCLES_LATERAUX, BRIDES_REDUCTEUR, BRIDE_ARRIERE, CAPTEURS_BETA, REGULATEUR_HELICE, CAPTEUR_COUPLE, BALAIS_DEGIVRAGE, DETECTEUR_LIMAILLE, FERRURES_CONDUIT, BRIDE_C | 1000 | 862 | 989 |
| CARTER_GAZ, INJECTEURS, RAMPES_CARBURANT, ALLUMEURS, CLOISON_MOTEUR_1, CLOISON_MOTEUR_2, CLOISON_MOTEUR_3, ANNEAU_FIXATION, VIS_ANNEAU | 12000 | 13292 | 13098 |
| TUBES_HUILE, TUBES_DROITE, FAISCEAUX, COLLIERS, CONNECTEURS | 16000 | 19689 | 17644 |

Les budgets fixés à la zone sont tenus, sauf MOTEUR_OUVERTURES (voir 5). Les deux dernières lignes sont des repères du cahier, pas des plafonds de la zone : dépassés de 1 098 et de 1 644. COLLIERS et COLLIERS_DURITES ensemble : 14 120 pour un repère de 10 500, surtout COLLIERS_DURITES (tuyaux).

| Pièce | Source avant | Source après | Export avant | Export après |
|---|---|---|---|---|
| TRESSES | 11546 | 18372 | 9297 | 17245 |
| COMPRESSEUR_CLIM | 15041 | 10925 | 11391 | 10185 |
| CLOISON_PAREFEU | 14893 | 14695 | 6573 | 13952 |
| ALTERNATEUR_SECOURS | 14551 | 12362 | 10838 | 11622 |
| INJECTEURS | 13076 | 3752 | 1411 | 2658 |
| CARTER_REDUCTEUR | 12118 | 284 | 0 | 414 |
| COLLIERS | 11781 | 3768 | 5205 | 3724 |
| REGULATEUR_HELICE | 10326 | 94 | 1051 | 116 |
| DEMARREUR_GENERATEUR | 9990 | 7933 | 6015 | 7078 |
| RAMPES_CARBURANT | 9520 | 1232 | 771 | 1051 |
| BRIDE_C | 8244 | 484 | 1593 | 459 |
| FAISCEAUX | 8208 | 4732 | 6724 | 4530 |
| REGULATEUR_CARBURANT | 7298 | 5139 | 4739 | 4889 |
| CLOISON_MOTEUR_1 | 6996 | 3160 | 2610 | 2810 |
| TUBES_DROITE | 6685 | 3857 | 972 | 2686 |
| NEZ_REDUCTEUR | 6550 | supprimée | 0 | 0 |
| CONNECTEURS | 6450 | 4820 | 3222 | 4520 |
| CLOISON_MOTEUR_2 | 6412 | 612 | 690 | 409 |
| CLOISON_MOTEUR_3 | 6116 | 1468 | 157 | 552 |
| POUTRE_CENTRALE | 5959 | 5959 | 4843 | 5830 |
| BOULONS_BRIDE_A | 5814 | supprimée | 0 | 0 |
| RESERVOIR_HUILE | 5256 | 2386 | 3579 | 2346 |
| CONDUIT_ECHAPPEMENT | 5144 | inchangée | 0 | 4758 |
| CARTER_COMPRESSEUR | 5100 | 1440 | 466 | 395 |
| ANNEAU_FIXATION | 4656 | inchangée | 0 | 3174 |
| BOITIER_ACCESSOIRES | 4573 | 2288 | 2390 | 1946 |
| FAISCEAUX_CLOISON | 4498 | 2158 | 3116 | 2137 |
| POMPE_RECUPERATION | 3287 | 1996 | 1545 | 1830 |
| TUBES_HUILE | 3260 | 2512 | 1242 | 2184 |
| VANNE_DECHARGE | 3204 | 1444 | 1991 | 1073 |
| CAPTEUR_COUPLE | 3070 | supprimée | 0 | 0 |
| BRIDES_REDUCTEUR | 2851 | supprimée | 0 | 0 |
| BOITIERS_DIVERS | 2839 | 1877 | 2633 | 1864 |
| VANNE_CLOISON | 2685 | 2740 | 1070 | 2559 |
| BOITIER_ALLUMAGE | 2436 | 2390 | 1511 | 2444 |
| CARTER_GAZ | 2376 | 1152 | 1082 | 844 |
| PLATINES_DROITES | 2338 | 892 | 2328 | 888 |
| CAPTEURS_BETA | 2288 | supprimée | 0 | 0 |
| ENTREE_AIR | 2128 | supprimée | 0 | 0 |
| VOYANT_HUILE | 2036 | 1156 | 1911 | 1190 |
| COUVERCLES_LATERAUX | 2000 | supprimée | 0 | 0 |
| BALAIS_DEGIVRAGE | 1962 | supprimée | 531 | 0 |
| BRAS_TENDEUR | 1916 | 1772 | 1206 | 1718 |
| FERRURES_CONDUIT | 1910 | supprimée | 0 | 0 |
| ARBRE_HELICE | 1864 | 240 | 0 | 240 |
| JOINT_ENTREE_AV | 1536 | 480 | 54 | 86 |
| TURBINE_PUISSANCE | 1408 | 1408 | 439 | 868 |
| BOUCHON_HUILE | 716 | 1372 | 570 | 1372 |
| JOINT_ENTREE_AR | 1344 | supprimée | 0 | 0 |
| PRISE_P3 | 1340 | supprimée | 0 | 0 |
| VIS_ANNEAU | 1288 | 736 | 381 | 445 |
| ECHANGEUR_HUILE | 1208 | 1096 | 700 | 1065 |
| ALLUMEURS | 1020 | 1180 | 825 | 1155 |
| COURROIES | 800 | 1104 | 560 | 1037 |
| BRIDE_ARRIERE | 1036 | supprimée | 726 | 0 |
| RACCORDS_SUPERIEURS | 688 | 720 | 588 | 720 |
| DETECTEUR_LIMAILLE | 324 | supprimée | 0 | 0 |
| GRILLE_ENTREE | 192 | 192 | 0 | 192 |

« Export avant » à 0 pour CONDUIT_ECHAPPEMENT, ANNEAU_FIXATION, GRILLE_ENTREE, CARTER_REDUCTEUR et ARBRE_HELICE : non relevé ou nul, à ne pas lire comme une mesure sûre.

## 8. À quoi sert chaque pièce

| Pièce | À quoi elle sert |
|---|---|
| TRESSES | Câbles et tresses électriques du compartiment, leurs fiches, cosses, manchons et attaches : chacun relie deux équipements ou un équipement à la cloison. |
| COMPRESSEUR_CLIM | Compresseur de climatisation [F] : la courroie large l'entraine par son embrayage. Carter coule clair et lisse, support dore usine d'une piece, languette du connecteur, capuchon rouge couche. |
| CLOISON_PAREFEU | Tole inox a l'arriere du compartiment, ouverte au passage du train avant : elle separe le feu possible du moteur de la cabine. Raidisseurs rivetes, plaques de traversee des cables et des gaines, raccords des tuyaux du puits. |
| ALTERNATEUR_SECOURS | Alternateur de secours [F] : il donne le courant de bord si le demarreur-generateur tombe en panne ; la courroie etroite l'entraine. Carter avant gris a huit ouies, sillon et fil frein ; stator noir feuillete ; carter arriere a deux oreilles ; quatre tirants ; ventilateur de tole ; poulie doree ; bornes coiffees de noir, vernis rouge. Ses gros cables entrent dans la branche de la tresse verte, le petit va au demarreur. |
| INJECTEURS | Quatorze injecteurs, chacun sur sa bride à deux écrous : ils pulvérisent le carburant dans la chambre. |
| CARTER_REDUCTEUR | Reducteur en silhouette : le cone d'helice, le capot avant et le conduit d'echappement le cachent, portes ouvertes ou non. Il garde sa forme generale pour le reglage facultatif qui montre le moteur sans capot, et le disque qui porte l'ecusson. |
| COLLIERS | Colliers coussinés et passe-câbles qui tiennent les faisceaux blancs. |
| REGULATEUR_HELICE | Regulateur d'helice (PCU) en silhouette, meme raison ; son dessus incline porte la plaque. |
| DEMARREUR_GENERATEUR | Demarreur-generateur, sur la semelle gauche du boitier d'accessoires : il lance la turbine, puis fournit le courant de bord. Devant lui, sur le meme axe, la poulie cannelee de l'alternateur puis la large poulie du compresseur. Bornier a quatre goujons, cloisons isolantes et deux capuchons rouges ; deux prises sur le dessus pour les petites tresses vertes, une au flanc pour le fil de l'alternateur de secours. |
| RAMPES_CARBURANT | Double rampe : deux tubes courts d'un injecteur au suivant, une bague à chaque bout. |
| BRIDE_C | Bride C : elle serre la section de puissance contre le generateur de gaz. On n'en voit qu'un arc, par le haut des portes : boulons a ces seuls endroits. |
| FAISCEAUX | Câbles blancs du moteur : capteurs, sondes T5, régulateurs, allumeurs ; chacun va d'une prise à une prise. |
| REGULATEUR_CARBURANT | Regulateur de carburant (FCU) et son alternateur a aimants, sur la semelle droite du boitier d'accessoires [P] : il dose le carburant des injecteurs sur ordre du calculateur. Fonderies noires a nervures, couvercle a huit vis, filtre et son bol, corps d'alternateur nickele, deux prises coudees, raccords de carburant. |
| CLOISON_MOTEUR_1 | Premier ecran : il tient l'air chaud de la turbine a l'ecart des accessoires. |
| TUBES_DROITE | Tubes inox du flanc droit et du dessous : drain et air des joints, de la bride C au boitier d'accessoires ; trois drains, du carter au boitier. Un raccord a chaque bout. |
| CONNECTEURS | Connecteurs des faisceaux blancs : embase, bague moletée, joint bleu, manchon noir. |
| CLOISON_MOTEUR_2 | Deuxieme ecran, derriere l'anneau de fixation. |
| CLOISON_MOTEUR_3 | Troisieme ecran, contre la paroi du plenum. |
| POUTRE_CENTRALE | Poutre superieure, primaire vert, sous la bande centrale : lame fixe des deux charnieres et ses noeuds, broche, goupilles filetees au pas de 2,745 in, ame pliee, tole presque horizontale a quatre trous ronds a bord tombe, gousset boulonne. Releve sur la video (865, 906, 874, 873), camera recalee. |
| RESERVOIR_HUILE | Reservoir d'huile annulaire, coule avec l'avant du boitier d'accessoires : bride boulonnee, plage plane du voyant avec ses bourrelets de fonderie, platines du cote droit, nervures, anneau de levage. |
| CARTER_COMPRESSEUR | Carter du compresseur, entre l'ecran 2 et le joint bleu avant : bride boulonnee, bossages de la prise P3 et de la vanne de decharge. |
| BOITIER_ACCESSOIRES | Boitier d'accessoires (AGB) : il entraine pompes, alternateurs et demarreur. Cone de fonderie sombre [P] : grosse semelle ronde a gauche, a l'epaule arrondie, semelle carburant, semelle basse des pompes, bossages, raccord du retour d'huile qui revient du radiateur. |
| FAISCEAUX_CLOISON | Deux gros faisceaux blancs entre le moteur et le calculateur, qui est derriere la cloison : du dos des deux connecteurs du bas aux deux prises de la cloison, tenus ensemble par un collier double [E] ; cables de l'embrayage du compresseur de climatisation. |
| POMPE_RECUPERATION | Pompes de recuperation d'huile, sous le boitier d'accessoires [P] : elles ramenent l'huile du reducteur et l'envoient au radiateur par le gros coude de sortie. |
| TUBES_HUILE | Les deux gros tubes inox du flanc gauche : retour d'huile du reducteur vers les pompes du boitier d'accessoires. |
| VANNE_DECHARGE | Vanne de decharge du compresseur, cote droit : elle lache l'air en trop au ralenti. Son tube de commande va d'un raccord coude, sur la vanne, a une bride du carter. |
| BOITIERS_DIVERS | Boitier electronique dore [F], derriere la poulie du compresseur : regulateur de tension de l'alternateur de secours [E], sur deux rails visses a la cloison ; ses deux prises, au flanc gauche, recoivent les gros cables noirs. Petit miroir de lecture du niveau d'huile, tenu a la poutre. |
| VANNE_CLOISON | Vanne noire verticale fixee a la cloison derriere le montant [V], sa plaque, son raccord a ressort de rappel, sa ferrure verte. Fonction exacte non identifiee ; [E] robinet coupe-feu du carburant. |
| BOITIER_ALLUMAGE | Boitier d'allumage haute energie [P], sur quatre plots contre la face avant de la cloison pare-feu [E] : il envoie les etincelles aux deux allumeurs pendant le demarrage. Deux sorties haute tension blindees, une prise d'alimentation, une tresse de masse. |
| CARTER_GAZ | Carter du generateur de gaz : il enferme la chambre de combustion et la turbine du compresseur ; une seule coque fermee, bossages d'allumeurs et de sonde, cordons de soudure. |
| PLATINES_DROITES | Deux platines du flanc droit du reservoir : plaque grise a six vis (acces a la crepine), couvercle noir a quatre vis sur une prise libre. |
| VOYANT_HUILE | Voyant de niveau d'huile, cote gauche : lisere clair, filet noir, plaque rouge, verte puis rouge, fente noire au milieu et huit vis. [V] haut, milieu et pointe du bas ; [P] limite basse du vert. |
| BRAS_TENDEUR | Bielle vert clair en S [F], entre les oreilles du support et celle de l'alternateur : elle regle la tension de la courroie de l'alternateur. Tete fendue serree par une vis, coude a angles vifs, bras a deux evidements a fond gris, bout arrondi. |
| ARBRE_HELICE | Arbre et bride de l'helice, en silhouette : le cone d'helice et le capot les cachent sous tous les angles. La piece reste, car son noeud tourne avec l'helice. |
| TURBINE_PUISSANCE | Cone interieur du conduit et sortie de turbine de puissance, visibles par les sorties d'echappement. |
| BOUCHON_HUILE | Goulotte de remplissage d'huile (fonte sombre) et son bouchon a jauge [P] : col et gros bouchon d'aluminium tourne, oreille dentelee pour le tourner, goupille de securite. |
| VIS_ANNEAU | Huit vis de l'anneau de fixation, sur les plages gauche et droite. |
| ECHANGEUR_HUILE | Rechauffeur de carburant par l'huile du moteur, bas arriere droit [P] : corps de fonderie a angles ronds, cylindre du regulateur de temperature au-dessus, deux conduits qui les joignent, equerre de tole vissee a la bride du boitier d'accessoires. L'huile chaude y empeche le carburant de givrer. |
| ALLUMEURS | Deux allumeurs haute energie : corps visse dans le carter, coude blinde, manchon noir d'ou part le cable du boitier d'allumage ; un bossage de sonde obture par son bouchon. |
| COURROIES | Courroies : la large, plate, mene le compresseur de climatisation ; l'etroite, devant elle, l'alternateur de secours. |
| RACCORDS_SUPERIEURS | Au sommet du reservoir [P] : raccord coude de mise a l'air, bouche, et sonde de temperature d'huile sur sa bride a deux ecrous. |
| GRILLE_ENTREE | Tamis inox : cylindre a texture ajouree, maille de 0,22 in. |


## 9. Tubes, numéro par numéro

| N° | Pièce | Verdict de l'examen | Fait |
|---|---|---|---|
| 1, 2, 3, 4, 5, 6, 7 | réducteur, régulateur d'hélice, capteur de couple, balais, conduit | supprimer / absents | Retirés de la source avec leurs pièces. |
| 8, 9, 20 à 23, 32 à 35 | rampes de carburant | garder | Gardés, 6 côtés (Ø 5 mm, règle : 12 ; vus de 1 m au plus près, par une fente), une bague à chaque bout. |
| 10 à 19, 24 à 31 | rampes, dessus et dessous | absents | Gardés dans la source (20 triangles chacun, 360 en tout) : le tri plus récent de la chaîne les entrevoit entre le haut des portes et la bride C, et la rampe fait tout le tour. Ce qui ne se voit pas part à l'export. |
| 36, 38 | coudes des allumeurs | garder | Redessinés : corps vissé, coude blindé. |
| 37, 39 | manchons des allumeurs | raccorder | Le câble part maintenant du fond du manchon (n95 dans n37, n94 dans n39). |
| 73 | commande de la vanne de décharge | garder | De la bride du carter au raccord coudé de la vanne. |
| 74, 75 | cordons de fonderie du voyant (pas des tuyaux) | garder | 7 côtés, à moitié noyés dans le réservoir. |
| 76, 77 | prises coudées du régulateur | retoucher | Connecteurs nickelés remis, fermés, avec manchon et câble. |
| 78 | retour de carburant du régulateur | absent | Remis en une ligne courte, visible derrière le régulateur : coude nickelé de 12 côtés. |
| 79 | coude de sortie de la pompe | garder | Bride et collerette fermées. |
| 80 | retour d'huile du réducteur, Ø 20 mm | garder | 20 côtés ; l'avant finit sur la silhouette du réducteur, l'arrière dans la pompe par un raccord. |
| 81 | second retour d'huile, Ø 15 mm | garder | 18 côtés ; un raccord à chaque bout. |
| 82 | air des joints, Ø 12 mm | raccorder | Raccord union sur la bride C, bossage sur le boîtier d'accessoires. |
| 83, 84, 85 | trois drains du dessous | retoucher | 10 côtés (l'examen disait 8 : la chaîne les voit mieux depuis le puits), un raccord à chaque bout, sur le carter et sous le boîtier. |
| 86 | tube caché du côté droit | absent | Retiré. |
| 87 | mise à l'air du réservoir | garder | Coude fermé, bride à écrous. |
| 88, 89 | débuts des deux grands faisceaux | retoucher | Un seul câble caché, 8 côtés, du réducteur au manchon noir. |
| 90, 91 | grands faisceaux blancs | garder | 14 côtés (Ø 17 mm) ; finissent au dos des deux gros connecteurs du bas. |
| 92 | rameau de la vanne de décharge | garder | Passe-câble et prise. |
| 93 | rameau du bas du faisceau | garder | Fondu dans n92 : un seul rameau va à la prise de la vanne de décharge, l'autre prise n'existe plus. |
| 94, 95 | câbles haute tension | raccorder | Du manchon de l’allumeur à la sortie blindée du boîtier d’allumage ; 10 côtés. |
| 96 | câble des capteurs du réducteur | garder | Jusqu’au passage gauche de la cloison ; 10 côtés. |
| 97 | alimentation du boîtier d'allumage | retoucher | De la prise du boîtier au passage (-8,7 ; -8,45) de la cloison. |
| 98 à 101 | fils de capteurs cachés | retoucher | Retirés avec les capteurs du réducteur, que personne ne voit. |
| 102 à 105 | quatre fils des sondes T5 | raccorder / absents | Des quatre bornes dorées de la bride C au grand faisceau n90, sous le manchon du faisceau. |
| 107, 109 | coudes nickelés des capteurs de tours | garder | Pied, écrou frein, coude, large bague. |
| 108, 110 | câbles des capteurs de tours | garder | Se fondent dans le faisceau n91 au sommet, sous un manchon noir. |
| 106 | fil de liaison entre deux rameaux | absent | Retiré. |
| 111, 112 | câbles du régulateur | garder | Un à la prise du coude de carburant, l'autre au capteur de la pompe. |
| 113 à 119 | bâti-moteur | — | Zone barre_capot. |
| 142, 143, 144, 146, 148 à 151 | fils freins, capuchons et gros câble de l'alternateur | garder | Refaits fermés, capuchons noirs, cosses. |
| 145, 147, 152 | câbles de l'alternateur | raccorder | Réunis sous un manchon dans la branche verte n166. |
| 153 | long fil de l'alternateur | raccorder | Jusqu'à une petite prise au flanc du démarreur [E]. |
| 154 | câble du compresseur | garder | De la prise au manchon de la tresse. |
| 155 à 158 | quatre câbles en double du démarreur | supprimer | Supprimés après avoir mené n184, 187, 190, 193 aux bornes. |
| 163 | grosse tresse verte | raccorder | Écartée du bras, prolongée à droite le long de l'arceau jusqu'à une fiche tenue par une plaque et un collier ; à l'arrière, manchon gris à bague blanche puis cloison [V]. |
| 164, 165, 166, 167 | branches de la grosse tresse | garder | Chacune part sous un lien et arrive à une prise. n166 suit le bras reculé. |
| 168 | fil de la sonde du clapet | raccorder | De la sonde (nouvelle place, zone tuyaux) à la branche de l'alternateur. |
| 169 | gaine crème du bas | retoucher | Pavillon évasé remis, bouche tournée vers le haut et l'arrière [V]. |
| 170, 173, 176 | trois câbles noirs rayés | raccorder | De trois fiches d'un boîtier de jonction au dos de l'arceau [E] à la cloison ; le premier passe par la bouche de la gaine crème [V]. |
| 171, 172, 174, 175, 177, 178 | filets blancs de 1 mm | supprimer | Supprimés : ce sont des pans du câble lui-même (`_raye`), nets et sans triangle de plus. |
| 179 | conduit vert | raccorder | Écrou, presse-étoupe et tresse jusqu'au boîtier de jonction. |
| 182 | câble de charge de la batterie | garder | De la cloison au caisson, dans le creux des deux gaines rouges, manchons étagés [F]. |
| 184, 187, 190, 193 | quatre gros câbles du démarreur | raccorder | De la gaine rouge, sous feuillard, à une cosse sertie sur le goujon, écrou et capuchon. |
| 185, 188, 191 | bouts métalliques des gaines rouges du démarreur, à la cloison | garder | Lignes des gaines rouges, zone tuyaux ; inchangés par moi. |
| 194, 195, 196 | petites tresses vertes | raccorder | Deux prises sur le dessus du démarreur [E] ; la troisième rejoint la première sous un manchon. |
| 197, 198 | manchon gris froissé et sa cosse | garder | Cosse à écrou sur une tige filetée de la cloison. |
| 199, 200 | gros câbles du boîtier doré | raccorder | Prises coudées nickelées sur le flanc du boîtier. |
| 201 | petit fil noir | raccorder | Part de la grosse tresse sous un lien. |
| 202, 203 | deux fils blancs | garder | Jusqu'à la cloison. |
| 206, 207 | coudes d'aluminium de la climatisation | — | Dans `gaines_fluides`, zone tuyaux. |
| 210 | retour d'huile au radiateur | raccorder | Bossage de fonderie sous le boîtier d'accessoires ; l'embase, la gaine et les colliers sont dans `gaines_fluides` (zone tuyaux). |
| 211, 212 | gros faisceaux vers le calculateur | raccorder | Du dos des deux connecteurs du bas aux deux prises de la cloison, collier double. |
| 213, 214 | câbles de l'embrayage | garder | La prise crème est reliée par un fil court au même passe-fil. |
| 215 | ressort de la vanne | retoucher | Remis, fermé, six tours. |
| 223 | tuyau de liaison de la cloison | garder | Raccords passe-cloison, coudes, colliers. |
| 224, 225 | bords roulés de la poutre centrale | — | Zone barre_capot. |
