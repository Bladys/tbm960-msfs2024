# Journal de la zone console (24/12/2026)

## État au 25/12 (la pause est levée depuis 6 h 23)

Livré. Le dépôt de `sortie/` (10 h 25) est complet : forme, cartes 4096, mouvements, gravures, voyants, zones de clic, LISEZMOI, images. Aucun calcul en cours. Images d'avant et d'après : `images/avant_2512/`, `images/apres_2512/`, `images/avant_apres_grain.png`.

## Journal

- 20:08 : consigne commune et faits (cotes, photos, commandes) lus ; dossier créé.
- 20:12 à 20:25 : cotes prises sur nos photos calées (E, D, B, puis G, V, Z, J calées à leur tour) : dessus, dos de la manette, joues, face arrière, volant, porte des volets, garde.
- 20:22 : pommeau ajusté sur ses contours dans cinq vues (0,45 à 0,66 mm d'écart moyen sur les trois photos nettes) ; il est plus long de 8 mm vers la droite.
- 20:27 : bords annoncés à `coque` et à `planche_cotes`.
- 20:39 : formes en deux niveaux écrites (`outils/fixes.py`, `outils/mobiles.py`), même code pour la forme basse et la forme haute.
- 20:45 : superposition sur sept photos : dessus, dos, volant, porte, sélecteur et pommeau tombent sur les contours ; à reprendre : basculeur trop haut de 4 mm, palette de volets trop haute de 4 mm, caisse.
- 20:47 : message du coordinateur lu (vues du 930) ; elles confirment les formes, nos relevés du 960 restent la référence.
- 20:56 : caisse reprise (arête arrière vive, fondu long vers l'avant), basculeur et palette redescendus : les contours tombent sur E, B et J.
- 21:01 : premiers volumes calculés dans Blender (16 670 triangles pour toute la zone) ; coordonnées des inscriptions mesurées sur les photos.
- 21:12 : image des volumes montrée (vue d'ensemble).
- 21:14 : inscriptions du sélecteur relevées sur quatre photos redressées (secteurs blancs de 37 à 65 degrés, index L et R à ±57 degrés, et non ±64 comme sur la figure du manuel) ; bouton AT DISC placé d'après la figure 7.6.3.
- 21:23 : premières images de la forme haute avec toutes les inscriptions (100 textes et filets) : dessus, pommeau, sélecteur.
- 21:27 à 21:42 : contrôles écrits et passés sur la forme basse (`outils/trajets.py`, `heurts.py`, `doubles.py`, `dos_ou.py`) : chaque pièce mobile suit son vrai trajet sans rien toucher ; faces superposées et faces vues de dos supprimées ; trajet des volets tracé dans la grille en zigzag ; pan avant arrêté à y 4,21, comme demandé par `planche_cotes`.
- 21:33 : graisse des inscriptions mesurée sur la photo B (0,60 mm pour 4,1 mm de haut) : passées en gras ; cuir du pommeau et simili de la caisse affinés d'après B et E.
- 21:50 à 22:07 : images comparées aux photos B, E et J prises des mêmes points de vue. Corrigé : tige avancée de 3,3 mm, pied de tige qui descend entre les lèvres, toile refaite (deux bords de lèvre qui serrent la tige, ouverture de 5 mm qui se referme), coutures toujours du côté du cuir, cuir jusque sous le pommeau, garde de GND FEATHER à 23 × 25,6 mm avec sa charnière et son ressort, trou vide dans la joue de la gâchette.
- 22:05 : tous les trajets revérifiés après ces changements : rien ne se touche. Sélecteur livré sur L (position 0), comme le demande `socle`.
- 22:08 : notes laissées à `comportements`, `planche_cotes`, `coque` et `socle`.
- 22:10 : deux images montrées (œil du pilote, gros plan de la manette).
- 22:14 : garde contrôlée sur quatre photos, volets contrôlés en position TO sur la vidéo J : les contours tombent.
- 22:28 à 22:36 : première cuisson d'essai en 2048, images de la forme basse avec ses textures ; pièces mobiles écartées pendant la cuisson pour que leur ombre ne reste pas peinte dessous.
- 22:37 à 23:01 : forme basse affinée là où elle s'écartait trop de la forme haute (pommeau autour du cuir et du bouton TO/GA, pied de tige, palette, bouton du sélecteur, coin bas des joues) ; joues de la gâchette fermées des deux côtés, ourlets repliés au bout de la toile. 23 544 triangles. Trajets revérifiés : rien ne se touche.
- 23:04 à 23:12 : cuisson en 4096, contrôles du socle passés, contrôle de livraison sans défaut (lancé à 23:20).
- 23:14 : deux images montrées (œil du pilote, gros plan de la manette) avec les textures 4K ; note laissée à `integration`.
- 23:15 à 23:22 : vu sur l'image du sélecteur que le grain était étiré près de l'arrondi des joues et du dos de la manette : textures déroulées aux longueurs vraies. Face avant du pylône rangée à part, plus fine. Rugosités écartées (coque du pommeau 0,32 ; cuir et tige 0,50 ; simili 0,53 ; dessus 0,62 ; toile 0,88). Ombre peinte retirée du volant de profondeur, qui tourne sans fin. Bras sous la toile assombri, bord net. Seconde cuisson demandée à la file.
- 23:22 à 23:41 : demande restée en attente dans la file (simulateur ouvert). Pendant ce temps : jante du volant rangée à part pour une texture plus fine, `outils/lisezmoi.py` et `outils/bords.py` écrits.
- 23:41 : pause demandée ; demande retirée de la file avant d'avoir commencé, sorties relues, aucun calcul à moi en route.
- 25/12 06:23 : reprise ; REPRISE_2512 et consignes de la cabine lues.
- 06:26 à 06:40 : zones de clic calculées pour tout le pylône (`outils/prises.py`, `sortie/prises_console.json`), données à `comportements` (note signée et message).
- 06:41 à 06:52 : photo B regardée de nouveau en grand. Ajouté : pommeau plus rond (4 718 triangles au lieu de 3 444, serrés là où il tourne), noix du levier de volets et tôle verte visibles dans la grille, basculeur d'ailerons gris clair, moquette commune à la cabine (`outils/tapis.py`), poussières claires sur les noirs. Trajets passés, un contact corrigé dans le logement des volets.
- 06:54 : seconde cuisson 4096 mise dans la file.
- 06:55 à 09:11 : attente d'une place de calcul (l'ordre de passage était tiré au sort ; corrigé par le coordinateur à 8 h 55).
- 09:12 à 09:28 : seconde cuisson 4096 passée, 25 405 triangles, 0 défaut de livraison. 09:33 : quatre faces à six côtés coupées (`outils/retouche.py`), normales inchangées à 0,04° près.
- 09:35 : vu en gros plan : le grain de la face avant était encore étiré en bandes près des coins arrondis (4,5 fois). La correction du 24 n'avait pas suffi. Nouveau déroulé (`uv_rigides` dans `forme.py`) : plus aucune face du simili déformée de plus de 1,5 fois (`outils/etire.py`). Faces à six côtés corrigées à la source.
- 09:42 : troisième cuisson 4096 mise dans la file ; elle remplacera le dépôt de 9 h 33.
- 09:42 à 10:01 : troisième cuisson passée, 0 défaut, mais les bandes de la face avant sont toujours là : le déroulé n'était pas la cause.
- 10:02 à 10:11 : vraie cause trouvée (`outils/sonde.py`, puis la carte agrandie) : dans les coins arrière, la forme haute passait jusqu'à 1,4 mm devant la forme basse, alors que les rayons de cuisson partent de 0,8 mm. Ils rataient la surface et le trou était comblé par étalement. Forme basse resserrée dans les coins et sur le pied (26 205 triangles). `outils/depasse.py` signale désormais ces endroits : il n'en reste qu'un, sous le surplomb des joues, et 9 mm² de fil.
- 10:12 : quatrième cuisson 4096 mise dans la file.
- 10:16 à 10:27 : quatrième cuisson passée : 26 641 triangles, 0 défaut, 0 face à plus de quatre côtés. Regardé de près : les bandes ont disparu, reste un grain un peu plus gros et plus clair dans les coins.
- 10:30 : LISEZMOI refait, images posées, deux images montrées, notes laissées à `integration` et `socle`. Rien vu dans le jeu.
