# planche_cotes : colonnes gauche et droite, bas de planche, dessous

Matière `CKP_PLANCHE_B`. Avion suivi : MOD70-0800-00, disposition C (ANCILL. sous capot, CB LIGHT dans la colonne gauche).

## Ce qui est fait

- Colonne gauche : DISPLAY BACKUP, BARO, CB LIGHT, SEATS HTRS MASTER. Colonne droite : DISPLAY BACKUP, BARO.
- Bas de planche, de gauche à droite : ANCILL. sous capot, compteur d'heures et son poussoir, MICRO NORM/MASK sous volet ; dégivrage (ICE LIGHT, AUTO/MAN, INERT SEP, AIRFRAME, PROP, WINDSHIELD, PITOT L/R & STALL HTR) ; frein de parc ; train (levier, N L R, GEAR UNSAFE, CHECK DOWN, LIGHT TEST) ; PRESSURIZATION (DUMP sous capot, BLEED) ; ECS (FAN, TEMP avec l'arc bleu et rouge, CABIN CTRL, désembuage) ; les deux écrans tactiles GTC 585 avec boutons et touches ; prise statique de secours ; étiquette RAM AIR ; prises USB de droite.
- Dessous : lèvre arrondie, tôle noire, prise USB et prise casque côté pilote, tirette RAM AIR et son verrou côté droit.
- Toute la peinture des plans « bas » et « colonne », d'un flanc à l'autre, avec les joints noirs de 1,1 mm, et la tôle noire jusqu'à la casquette. Visserie : 25 vis bombées, 8 vis cruciformes, 8 vis des cadres Garmin.
- Les pièces des versions d'avant (GAU_004, GAU_013, CEN_003, CEN_004, CEN_007, DRO_013, DRO_014) ne sont pas construites.

## Fichiers

- `planche_cotes_bas.blend` (collection BAS), `planche_cotes_haut.blend` (collection HAUT, noms `<nœud>__H`).
- `texture/CKP_PLANCHE_B_ALBD.png`, `_COMP.png`, `_NORM.png`, en 4096 × 4096.
- `mouvements.json` (50 mouvements), `voyants.json` (41 voyants), `gravures.json` (105 gravures), `noms_kit.json`, `controle.json`, `images/`.
- Vitres des écrans tactiles : `CEN_032_VERRE` (matière `TBM960_ECRAN_TAC_G`) et `CEN_036_VERRE` (`TBM960_ECRAN_TAC_D`), un quadrilatère plat chacune, coordonnées 0 à 1 dans le sens de lecture. Afficheur du compteur d'heures : `GAU_015_VERRE`.

## Contrôles (`controle.tout`, `livraison.defauts`)

| Contrôle | Résultat |
|---|---|
| Triangles | 24 009 pour un budget de 45 000 (176 nœuds) |
| Plus gros nœuds | PLC_FOND 1 659, PLC_BAS 1 584, CEN_032 768, CEN_036 768, GAU_029 702, GAU_036 688, DRO_006 550, GAU_033_FIXE 478 |
| Faces à plus de quatre côtés | 0 |
| Arêtes de sens contraire, arêtes multiples | 0, 0 |
| Faces en double, faces nulles | 0, 0 |
| Faces longues et fines | 162, presque toutes dans des surfaces planes ou des chanfreins |
| Faces vues de dos (rayons tirés) | PLC_BAS 5 sur 17374, GAU_030_LUM 2 sur 793, CEN_042_FIXE 2 sur 56 |
| Collisions en mouvement, à l'arrêt | 2, 0 |
| Recouvrement des textures | 0.000 % ; image remplie à 51 % |
| Finesse des textures | 6.9 px/mm sur les plaques du côté pilote et les commandes (cible 8) ; 5 à 6 sur les plaques de droite, 3 à 4 sur la peinture entre les plaques et le dessous |
| Pixels sans forme haute en face, à la cuisson | voir le journal de cuisson |
| Règles de livraison | voir le journal |

## Choix faits sans source [E]

- Codes `GAU_038` et `GAU_039` pour ANCILL. et son capot ; couleurs de ses mots (OFF blanc, ON vert).
- Couleurs non données par le manuel : DUMP pressé en ambre, MASK et PITOT OFF en blanc, CABIN CTRL et désembuage en marche en vert, CB LIGHT en marche en vert.
- Profondeurs qu'aucune photo ne montre : fond des platines, dessous des capots, socle des poussoirs, dos des tôles.
- Courses : poussoirs 0,9 à 2 mm, prise statique 15 mm, RAM AIR 40 mm, capots 100 degrés ; un cran des boutons Garmin vaut 15 degrés.
- Petit support sous le ressort des capots, pour que l'axe tienne à quelque chose.
- Bourrelet des écrans tactiles et bossages de leurs boutons : 1,05 mm de haut.
- Prise USB-C placée sous la prise USB-A à droite, à l'écart lu sur une seule photo.
- Rebord du dessous arrêté à x = ±4,20 devant la console centrale.
- Afficheur du compteur d'heures livré vide : les chiffres sont à afficher par le jeu.

## Ce qui reste imparfait

- Finesse des textures un peu sous la cible de 8 px/mm. Les textes n'en dépendent pas : ils viennent de l'image commune des gravures, à 16 px/mm.
- Les anciennes photos (2022, 2023) montrent une bague argentée autour de DISPLAY BACKUP ; la photo de 2025 montre une bague noire, c'est elle qui est suivie.
- Rien de tout cela n'a encore été vu dans le simulateur.
