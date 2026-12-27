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

@BUDGET@

Les budgets fixés à la zone sont tenus, sauf MOTEUR_OUVERTURES (voir 5). Les deux dernières lignes sont des repères du cahier, pas des plafonds de la zone : dépassés de 1 098 et de 1 644. COLLIERS et COLLIERS_DURITES ensemble : 14 120 pour un repère de 10 500, surtout COLLIERS_DURITES (tuyaux).

@TRI@

« Export avant » à 0 pour CONDUIT_ECHAPPEMENT, ANNEAU_FIXATION, GRILLE_ENTREE, CARTER_REDUCTEUR et ARBRE_HELICE : non relevé ou nul, à ne pas lire comme une mesure sûre.

## 8. À quoi sert chaque pièce

@ROLE@

## 9. Tubes, numéro par numéro

@TUBES@
