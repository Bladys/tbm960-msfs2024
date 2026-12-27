# Ailes sans le train : journal

Zone : peaux, boudins de dégivrage, saumons et ailerettes, feux, radar, volets et leur mécanisme, ailerons, aérofreins, équipements.
Travail dans la copie `refonte/atelier/aile/` ; essais dans `refonte/essais/ailes*/` ; état de départ de chaque fichier dans `avant/`.
Repère H : (x vers le bout d'aile gauche, y vers le haut, a vers le nez), en pouces. Seule l'aile gauche est décrite, la droite est son miroir.

## 1. Écarts vus au départ (images `images/avant/`, modèle 0.7.0)

| n° | vu | où | constat du cahier |
|---|---|---|---|
| 1 | boudins gris nuageux, reflet flou, taches ; bande claire de 28 mm au raccord avec le karman | DESSUS, p_radar, p_boudin_joint | 2, 13 |
| 2 | baie des feux laiteuse : la glace voile tout, optiques gris clair sans contraste | FEUX, BOUT | 6 |
| 3 | trait blanc devant l'aérofrein, languette de l'encoche plus claire que la peau, points blancs des rivets d'aileron, embases des mèches en métal clair | p_spoiler, p_meches | 4 |
| 4 | anneau blanc entre le radome noir et la nacelle | p_radar | 4 |
| 5 | bande antidérapante tachée de brun et de noir comme du camouflage | DESSUS, VOLET_HAUT | 4 (patine) |
| 6 | trappes : trait noir d'épaisseur inégale, à facettes, têtes de vis plates sans relief | p_trappe | 16 |
| 7 | aucune tôle : ni joint ni rang visible dans un reflet, à 30 cm la peau est vide | p_fente, p_trappe | 9, 16 |
| 8 | bas des carénages mobiles à facettes (silhouette en ligne brisée) | RAIL_C, p_rail | 8 |
| 9 | carré du film autour du repère jaune de levage, visible à 50 cm | p_rail | 15 |
| 10 | rails crème tachés, toile du logement en moiré | RAIL_C, p_rail | 4 |
| 11 | ailerette : filet blanc en travers du bord d'attaque avec des bavures, bord du dessin rouge en escalier | BOUT | 8 |
| 12 | diodes du bout, bandes parafoudre du radome à cinq côtés | p_boudin_joint | détail |

Bon et à garder : forme générale, fentes de volet et d'aileron noires, mécanisme complet, vis des carénages, étiquettes, mèches.

## 2. Premiers réglages (outils/r01_reglages.py, faits à 03 h 27, pas encore vus)

- `patine_aile.py` : plus de voile, de poussière ni de film gris sur la peinture ; creux .20 → .06 ; gravillons des roues .030 → .008 ; trace de carburant .14 → .04 ; bruits 412 à 415 des boudins retirés ; graisse aux raccords des demi-carénages .26 → .07.
- `famille.py` : glace des feux (.010, .011, .013), alpha .05 ; matière `degivreur` propre à la famille : noir uni, rugosité .20, grain très fin.
- `cotes_aile.py` : bout intérieur du boudin 30,7 → 29,7 pouces (les deux côtés, miroir).

## 3. Places relevées sur les photos redressées (outils/redresse.py ; N101NX, TBM 700C2 à peinture usée ; écarts de calage .1 à .6 pouce, h676 écartée : 2,6)

- Dessous : trappes = joint fin sombre + 20 ou 24 vis sur un cercle de .87 du diamètre. Rang de rivets a ≈ −142,8 (x 30 → 78) ; second rang a ≈ −145,1 (x 62 → 80). Joint en corde x ≈ 81,4 (a −165 → −172) ; joint en corde x ≈ 171 sur toute la corde ; joint x 108,1 → 109,8 (a −147 → −166). Trait x ≈ 199,4 trop pâle : pas utilisé.
- Dessus : joint en envergure (110,3 ; −168,6) → (29,7 ; −171,9) ; rang de rivets juste devant (a −166,8 à x 98 ; −167,5 à 82 ; −168,5 à 55 ; −169,5 à 32) ; joint en corde x 110,3 ; rang le long du boudin 1 pouce derrière son bord ; rangs en corde x ≈ 81 (a −133,5 → −139 et −155 → −166) et x ≈ 73 (a −134 → −141).
- Pas des rivets ≈ 30 mm, estimé à l'œil. Sur les 900 et 960 peints, aucun rang n'est visible : tout doit rester à peine marqué.
- Vrai 960 : N961PG dessous comme un miroir, trappes en ellipses à peine visibles, boudin noir uni avec petites vis bronze ; N960AH (peinture sombre) : embases des mèches PEINTES, joint et vis du bout d'aile en petits points bronze, fente d'aileron noire.

## 4. Corrections posées (scripts dans `outils/`, un par lot ; ne pas les relancer)

| lot | fichiers | ce qui change |
|---|---|---|
| r02 | peau, saumon, volet, gauchissement, equipement, patine | petites pièces claires mises sur une planche que la livrée repeint (lèvre devant l'aérofrein, embases des mèches, vis de l'ailerette, prise d'air, anneau d'arrimage) ; joints des saumons et du radar noirs ; saletés des métaux 3 à 4 fois plus faibles |
| r03 | peau | boudins : normales de la surface exacte, 5° entre rangs (12° avant) ; joint du karman |
| r04 | famille | niveaux : bandes gardées au niveau 1 ; formes de loin des trappes retirées |
| r05 à r08 | peau | peaux maillées en rangs réguliers, sans aiguille ; joints, 13 trappes, rangs de rivets en bandes H ; `AILE_BORD_TRAIN` en joint noir |
| r09 | rubans.py (ajouts), peau | `faces_carte`, `sur_tole`, `pose` : poser des bandes et des pastilles sur une peau dépliée |
| r10 | saumon, volet | bandes de l'ailerette (`TOLE_WINGLET`) et du volet (`TOLE_VOLET`) |
| r11 | equipement | bandes parafoudre du radome : 16 étiquettes au lieu de points ; vis bombées |
| r12 | mecavolet | pièces vues à moins de 3 % : mêmes formes, moins de côtés ; vis à vraie fente ; contours simplifiés à moins de .25 mm ; carénages : colonnes réparties selon la courbure, quille gardée ; carré du film de levage retiré |
| r13 | gauchissement, rubans.py (`tete_croix`) | même principe ; fixations claires de l'aileron et du compensateur en pastilles H, donc peintes comme l'aileron |
| r14 | equipement | radome réparti (60, 30 puis 15 côtés vers le nez) ; pitot, purges, bouchon, nacelle plus sobres |
| r15 | saumon | vis à coupelle en vraie croix |
| r16 | volet, peau, famille | volet : surface réglée, 16 colonnes au lieu de 23 ; trappes à 56 côtés ; grain du nid d'abeilles moins marqué |
| r17 | famille, atlas.py (clé `rentre`), saumon, mecavolet | points de vue de l'exporteur enfermés dans le fuselage ou dans l'aile retirés (29 + 36 sur 907) ; logos de l'ailerette avec 7 mm de marge ; biellettes refermées |
| r18 | saumon (surface) | la surface exacte de l'ailerette avait des plis (4° d'un coup à q 240, ruptures à 237,8, 242, 250, 253) : tables mesurées lissées par des B-splines ; écart à l'ancienne surface .27 mm en moyenne, 5,3 mm au plus (dessous du coude), bord d'attaque 2 mm, raccord avec la peau de l'aile .087 mm |
| r19 | mecavolet | carénages : un rang de plus là où la quille tourne de plus de 8° d'un coup |
| r20 | famille, saumon, patine | vis du bout d'aile brun bronze (N960DH, F-HAHF) ; tubes des boudins en relief très léger dans le reflet (`RELIEF_W`) |
| r21 | famille | bronze plus clair (.30, .23, .165) d'après le gros plan de la baie des feux sur peinture bleue |
| r22 | peau | `chant_fixe` : la tranche des peaux en face du bout intérieur de l'aileron en gris très foncé, comme celle de la fente avant (DGA 1372 : trait sombre d'un bout à l'autre) |
| r23 | equipement, volet | radome : anneaux à écart de corde constant (.22 mm), 20 au lieu de 16, la silhouette ne montre plus de pans ; bande de caoutchouc du nez de volet : une section tous les 200 mm au lieu de 680 |
| r24, r25 | patine | tubes des boudins : sillon de 5 mm et .055 mm (pente 1,1°), rien sur les vis |
| r26 | famille (REGLAGES) | niveau 1 : peaux, boudins, ailerette, volet, aileron, compensateur, aérofrein gardés entiers (part1=1, normales exactes, reflets sans cassure) ; radome, collier et carénages .70 ; mécanisme (MVOLET_, COMMANDE_, SPOILER_ferrures) garde=.6 |
| r27 | peau | lentille claire dans la fente d'aileron : elle est à x 235 et non 227 ; la carte de la peau a un coude à cette abscisse, la corde du bord s'écartait de .9 mm ; pas de 4 mm autour du coude et chant reconnu jusqu'à 3 mm |
| r28 | famille | glace des feux claire (.93 .95 .97, alpha .04), d'après l'essai dans le jeu du 25/12 à 7 h 10 |
| r29 | peau, famille, equipement | après l'essai 3 : petit biseau des bouts de boudin en normales lisses (il renvoyait des morceaux de ciel facette par facette) ; logement du volet blanc uni (les alvéoles de 6 mm, 5 pixels, ne donnaient qu'un moiré) ; vis bronze 30 % plus sombres (N960DH, F-HAHF) ; radome noir uni sans nuage |

Le trait gris de la capture `user_1.png` (contre-examen 2, oubli 5) : dans la livrée du joueur les logos sont transparents, mais de loin la planche réduite mélange l'étiquette voisine (6 pixels d'écart) avec le bord de la décalcomanie. Remède : marge transparente de .30 hauteur de lettre dans l'image, et décalcomanie arrêtée à l'intérieur (`rentre=.28`).

## 5. Mesures

- Fente d'intrados de l'aileron : 14 à 18 mm au neutre, 22 mm au moins sur toute la course, aucune approche. Les tirets sombres vus au premier tour sous l'aileron étaient des rivets H dessinés bruts par voir.py : pas un défaut.
- Sens des faces (`outils/sens.py`) : les six modules comparés à la 0.7.0, aucune coque nouvelle à l'envers.
- Écart entre les faces des peaux et la surface exacte : .20 mm au plus au-dessus, .76 mm au plus en dessous (extrados) ; .17 et .49 (intrados).

## 6. Machine partagée : un essai complet dans un seul Blender

`outils/chaine.sh <dossier> <taille> etape etape …` (voir l'en-tête de `chaine.py`) enchaîne dessins, modules, réunion, cuisson, peinture, étiquettes, fichier fini, export, vues et contrôles dans une seule place de la file d'attente (`refonte/ATTENTE`, `refonte/PAUSE_JEU`). Résumé : `refonte/essais/<dossier>/journaux/suite.log`, tout le reste : `chaine.log`. Exemple : `chaine.sh ailes 4096 m:peau,saumon c u:WYX p:WYX e f "v:repos,pres@H:/…/images/t3" x`.
`voir_z.py` : `lots=repos,volet,pres,debout,plus` (vues de `vues_def.py`), `pixels=x,y;x,y image=0` (quelle pièce, quelle matière, quel point sous ces pixels), `livree=NOIR_INTEGRAL`, `zebre=1`, `fil=1`, `gris=1`.

## 7. Essais

- Essai 1 (r01 à r09, 1024) : `images/t1/`. Zébrures des peaux continues.
- Essai 2 (r01 à r17, 1024, fini à 05 h 46) : `images/t2/`. Vu : dessous comme un miroir, trappes à peine visibles, fentes noires, baie des feux noire et nette, boudin noir. Restait : tranche claire en tirets sous le nez du volet (RAIL_I), pièce claire dans la fente d'aileron vers x 227, jour clair au bout intérieur de l'aileron, contour du radome à pans, plis du coude de l'ailerette (r18), vis du bout trop claires (r20, r21), carénages à pans (r19). Les anneaux clairs du soufflet (p_rail) sont un défaut de la petite planche de 1024 : îlots d'un pixel et demi, à revérifier en 4096.

> **Coordinateur, 25/12, 7 h 10** : lire la fin de `refonte/CONTRAT.md` (« ce que le jeu a montré ») et relire `ailes/A_LIRE_MAINTENANT.md` avant le compte rendu ; dire dans le compte rendu ce qui a été appliqué.

- Sondes du 25/12 à 6 h 52 (pixels nommés par `voir_z.py`) : la bande signalée près du compensateur (232,3–236,6 ; −177,6) est le bord de `TAB_CORPS`, sur la planche Y, donc repeint par la livrée ; le coin du boudin (183,9 ; −132,3) est `AILE_INTRADOS` et `EQ_RADAR_*`, planches W et Y, repeints aussi ; l'éclat clair du volet sorti est le chant de `AILE_EXTRADOS`.
- Essai 3 (r01 à r27, 4096) : lancé à 07 h 13 par `chaine.sh`, images dans `images/t3/`.

Essai 3 fini de peindre à 09 h 39. Images ouvertes une à une. Bon : baie des feux (noire, optiques et diodes nettes derrière une glace claire), boudin noir avec vis lisibles et raccord net, dessous comme un miroir, trappes à peine marquées, fentes noires, carénages lisses avec leurs vis à coupelle, articulation d'aileron, mécanisme complet volet sorti, tranche claire du nez de volet disparue (RAIL_I), pièce claire de la fente disparue (p_fente).
Défauts trouvés : 1) deux éclats noirs sous le bout d'aile (AILERON_BAS 135;600 et 145;530, DESSOUS 1217;475), absents avant : une pièce noire intérieure ou un trou dans la peau, à trouver sur l'export ; 2) biseau des boudins, moiré du logement, vis trop claires, reflets du radome ondulés : r29.

Essai 3 exporté à 11 h 11 (81 min de rayons pour les faces jamais vues). Contrôles sur l'export : noms, animations et durées identiques à l'ancien ; un seul matériau nouveau, `TBM960_TOLE`.

- r30 : le voile noir intérieur de `nervure()` (pieces_aile_saumon.py) perçait la peau relissée par r18, jusqu'à 0,6 mm, entre a -151 et -155 : c'étaient les deux éclats noirs. Il se cale maintenant 2,3 mm sous la peau.
- Niveaux 0 et 1 en Noir intégral vus à 8, 10 et 13 m (`images/n1n/planche.jpg`) : aucun trou, boudins et radome noirs.
- Sondes de jours sur les fichiers exportés (`outils/jours.py`, `outils/jours_ou.py`) : volet sorti, le regard passait au travers du longeron arrière et sortait par la peau (x 130 à 177). L'exporteur effaçait 281 des 374 faces de l'âme. Le défaut existait déjà dans l'ancien export. r31 : longeron, nervures de bout, doublures, joues d'aérofrein et fond de commande restent entiers (`FACES_GARDEES` de famille.py).
- Essai 4 (r29, r30, r31, 4096) : mis en file à 11 h 16, images dans `images/t4/` et `images/t4n/` (Noir intégral).


> **Coordinateur, 25/12, 11 h 50 : FINIS ET RENDS LA MAIN.** L'utilisateur veut d'abord : porte, fuselage, cockpit, séquence de démarrage. Il reste environ 28 % du quota de la semaine.
1. Termine seulement l'étape en cours et enregistre ; pas de nouveau tour.
2. Écris ce qui reste à faire dans ton compte rendu.
3. Laisse passer les calculs des portes et des peaux du fuselage.
4. Tous les contrôles obligatoires restent dus (trous, croisements, noms, animations, triangles et sommets). Ce qui n'est pas contrôlé est écrit « non contrôlé ».
5. N'attends jamais par une suite de `sleep` : chaque réveil relit tout ton contexte. Lance le calcul en tâche de fond et termine ton message, tu seras réveillé à la fin. Regarde des planches réduites, pas chaque image une par une.
6. Compte rendu court (60 lignes au plus) dans `COMPTE_RENDU.md`, puis rends la main.

Essai 4 fini à 12 h 41 (52 min dans Blender), contrôles et planches dans `COMPTE_RENDU.md`. Éclats noirs partis, moiré du logement parti, radome sans nuage, plus de ciel au travers du longeron. Zone rendue ; ce qui reste est au chapitre 3 du compte rendu.

## 8. Cinquième tour : défauts du juge (essai 5, 2048, `essais/ailes5`)

Originaux d'avant ce tour : `avant/essai4/`. Scripts posés, ne pas les relancer :
- r32 : bout d'aile (`pieces_aile_saumon.py`) : bord d'attaque sans ondulation (`_av`, écart aux mesures 1,6 mm au plus), pièce peinte autour des feux à coins arrondis (`_couv`), fonds de joint sous tous les joints du bout (`fonds_joints`), bande du winglet partant du joint (`tole_winglet`), dépliage du winglet en trois îlots à l'échelle vraie (`deplie_winglet`), lentilles à 16 pans.
- r33 : collerettes du radar (`oreilles()`, `pieces_aile_equipement.py`) : 2,0 mm au lieu de 2,7, pied posé sur la vraie peau du capotage, filets presque plats. r36 y ajoute la limite de décalage.
- r34, r35 : `famille.py`, faces gardées à l'export (SAUMON_JOINTS, SAUMON_COMPARTIMENT, SAUMON_CADRE, AILE_BOUDIN_FOND) et réglages du niveau 1.
- r36, r37 : maille du winglet et du cadre (diagonales choisies dans l'espace, rangs serrés sur le coude).
- r38, r39 puis r40 : essais de matière des lentilles ; r38 et r39 les faisaient lire comme des rondelles, r40 remet les facettes alternées de l'essai 4, avec 16 pans. Vues comparées : `travail/t5/lcmp.png`.
- `propositions/decoration_aile.py` : bord net de la bande rouge, fichier d'un autre auteur, pas posé. Essayé par `outils/peint_propose.py` : `images/t5p/`.
Outils : `fentes.py` (rayons dans les joints, faces vues de dos comprises), `zebre_ens.py`, `vues_juge.py`, `vues_juge2.py` (caméras et zébrures du juge), `dos_t5.py`, `avant_apres_juge.py`, `apres_export.sh`.
- r41 : baie des feux : la paroi derrière la levre de la fenêtre s'évase (.62 po) ; vue d'en dessous, on voyait le ciel entre la courbe de la fenêtre et les pans de la coque noire. Trouvé sur le premier export de l'essai 5 : `fentes.py` comptait la glace comme pleine dans le fichier maître et ne le voyait pas ; corrigé (glace ignorée partout). Vues : `images/t5dos/b_av_*.png` et `b_ap_*.png`.
- Essai 5 relancé en entier après r41 (premier export fini à 17 h 40, sans r41).
- Essai 5 complet après r41 : exporté à 18 h 35 (33 min de rayons), contrôles finis à 18 h 38 (`mesures/t5_*.txt`, `essais/ailes5/journaux/chaine_export.log`). `essais/ailes5c` : essai jetable (peinture proposée, r41).
- 18 h 42 : `atelier/aile/decoration_aile.py` était devenu identique à la proposition (posée à 18 h 14, pas par moi) ; planche W de l'essai 5 repeinte avec, vues repos et vues du juge refaites.
