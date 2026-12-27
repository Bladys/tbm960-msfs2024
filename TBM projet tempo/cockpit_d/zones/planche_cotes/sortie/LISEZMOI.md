# planche_cotes : colonnes gauche et droite, bas de planche, dessous

Matière `CKP_PLANCHE_B`. Avion suivi : MOD70-0800-00, disposition C (ANCILL. sous capot, CB LIGHT dans la colonne gauche).

## Ce qui est fait

- Colonne gauche : DISPLAY BACKUP, BARO, CB LIGHT, SEATS HTRS MASTER. Colonne droite : DISPLAY BACKUP, BARO.
- Bas de planche, de gauche à droite : ANCILL. sous capot, compteur d'heures et son poussoir, MICRO NORM/MASK sous volet ; dégivrage (ICE LIGHT, AUTO/MAN, INERT SEP, AIRFRAME, PROP, WINDSHIELD, PITOT L/R & STALL HTR) ; frein de parc ; train (levier, N L R, GEAR UNSAFE, CHECK DOWN, LIGHT TEST) ; PRESSURIZATION (DUMP sous capot, BLEED) ; ECS (FAN, TEMP avec l'arc bleu et rouge, CABIN CTRL, désembuage) ; les deux écrans tactiles GTC 585 avec boutons et touches ; prise statique de secours ; étiquette RAM AIR ; prises USB de droite.
- Dessous : lèvre arrondie ; tôle noire qui s'incline de 15,6 degrés vers le nez sous son bord droit, avec un bossage autour de la prise casque (côté pilote seulement) et un gousset de chaque côté de la console, tracés d'après cinq photos recoupées ; prise USB et son étiquette, prise casque ; à droite, tirette RAM AIR (boîtier carré, pastille ronde) et son verrou.
- Toute la peinture des plans « bas » et « colonne », d'un flanc à l'autre, avec les joints noirs de 1,1 mm, et la tôle noire jusqu'à la casquette et derrière la garniture de paroi (x 23,86). Visserie : 25 vis bombées, 8 vis cruciformes, 8 vis des cadres Garmin.
- Les pièces des versions d'avant (GAU_004, GAU_013, CEN_003, CEN_004, CEN_007, DRO_013, DRO_014) ne sont pas construites.

- Boutons FAN, TEMP, BARO et boutons des écrans tactiles : cannelures en vraie forme, pas seulement dans la texture.
- PARK BRAKE et prise statique : axe relevé de 5 degrés, lu sur la photo eb656 ; le frein y tombe à 0,3 mm près.

## Fichiers

- `planche_cotes_bas.blend` (collection BAS), `planche_cotes_haut.blend` (collection HAUT, noms `<nœud>__H`).
- `texture/CKP_PLANCHE_B_ALBD.png`, `_COMP.png`, `_NORM.png`, en 4096 × 4096.
- `mouvements.json` (50 mouvements), `voyants.json` (41 voyants), `gravures.json` (105 gravures), `noms_kit.json`, `controle.json`, `images/`.
- Vitres des écrans tactiles : `CEN_032_VERRE` (matière `TBM960_ECRAN_TAC_G`) et `CEN_036_VERRE` (`TBM960_ECRAN_TAC_D`), un quadrilatère plat chacune, coordonnées 0 à 1 dans le sens de lecture. Afficheur du compteur d'heures : `GAU_015_VERRE` (`TBM960_ECRAN_HOR`, page de 512 × 125 pixels), à montrer seulement pendant l'affichage ; au repos on voit la face gris violet de `GAU_015`, derrière.
- Mots des poussoirs carrés (OFF, ON, AUTO, MAN, MICRO, MASK, NORM, DUMP) : lettres découpées dans la maille des nœuds `_LUM_`, sans cartouche autour. Chaque nœud `_LUM_` est à montrer quand la lampe est allumée, à cacher sinon ; la liste est dans `voyants.json`.

## Contrôles (`controle.tout`, `livraison.defauts`)

| Contrôle | Résultat |
|---|---|
| Triangles | 40 690 pour un budget de 45 000 (176 nœuds) |
| Plus gros nœuds | PLC_FOND 2 315, GAU_029 2 314, PLC_BAS 2 198, DRO_006 1 238, CEN_032 1 104, CEN_036 1 104, GAU_033 1 042, GAU_033_FIXE 920 |
| Faces à plus de quatre côtés | 0 |
| Arêtes de sens contraire, arêtes multiples | 0, 0 |
| Faces en double, faces nulles | 0, 0 |
| Faces longues et fines | 529, presque toutes dans des surfaces planes ou des chanfreins |
| Faces vues de dos (rayons tirés) | GAU_017 1 sur 1027, GAU_030_LUM 1 sur 544 |
| Collisions en mouvement, à l'arrêt | 0, 0 |
| Recouvrement des textures | 0.000 % ; image remplie à 48 % |
| Finesse des textures | 6.8 px/mm sur les plaques du côté pilote et les commandes (cible 8) ; 5 à 6 sur les plaques de droite, 3 à 4 sur la peinture entre les plaques et le dessous |
| Pixels sans forme haute en face, à la cuisson | 0.00 % |
| Règles de livraison | 0 défaut(s) |

## Choix faits sans source [E]

- Codes `GAU_038` et `GAU_039` pour ANCILL. et son capot ; couleurs de ses mots (OFF blanc, ON vert).
- Couleurs non données par le manuel : DUMP pressé en ambre, MASK et PITOT OFF en blanc, désembuage et CB LIGHT en marche en vert. Le vert de CABIN CTRL, de MICRO et de NORM est vu sur la photo 03e.
- Profondeurs qu'aucune photo ne montre : fond des platines, dessous des capots, socle des poussoirs, dos des tôles, creux de la prise casque (4,6 mm). RAM AIR est 15 mm devant la tôle, à 5 mm près.
- Courses : poussoirs 0,9 à 2 mm, prise statique 15 mm, RAM AIR 40 mm, capots 100 degrés ; un cran des boutons Garmin vaut 15 degrés.
- Petit support sous le ressort des capots, pour que l'axe tienne à quelque chose.
- Prise statique de secours : gorge entre le bourrelet et le dôme de la tête, tige derrière la tête ; ses cotes sont lues sur deux photos peu nettes, à 1 mm près, 1,5 mm en profondeur.
- Bourrelet des écrans tactiles et bossages de leurs boutons : 1,05 mm de haut.
- Prise USB-C placée sous la prise USB-A à droite, à l'écart lu sur une seule photo.
- Rebord du dessous arrêté à x = ±4,20 devant la console centrale ; retour de 18 mm vers le nez le long du bossage et des goussets.
- Roue du levier de train : creux et moyeu lus sur la joue gauche (photo eb656) ; la joue droite est faite pareille.

## Ce qui reste imparfait

- La garniture de paroi de `coque` a reculé comme demandé : sur ses surfaces de travail du 25/12 (6 h 42), aucun de mes boutons ni aucune de mes vis de bord n'est caché depuis l'œil du pilote (14 points essayés par le calcul). À revérifier sur sa forme déposée.
- Finesse des textures un peu sous la cible de 8 px/mm. Les textes n'en dépendent pas : ils viennent de l'image commune des gravures, à 16 px/mm.
- Les anciennes photos (2022, 2023) montrent une bague argentée autour de DISPLAY BACKUP ; la photo de 2025 montre une bague noire, c'est elle qui est suivie.
- Le contrôle commun signale des faces voisines très proches sur les socles du frein et de la prise statique ; un calcul à part (12 000 points par socle) n'y trouve aucune face superposée.
- Ces deux socles et le fond noir ont été retouchés de 0,2 mm au plus après la cuisson des cartes ; les cartes n'ont pas été recuites et la forme haute n'a pas été retouchée. `src/` contient les mêmes corrections.
- La prise statique tirée n'a pas été regardée en image, seulement contrôlée par le calcul.
- Rien de tout cela n'a encore été vu dans le simulateur.
