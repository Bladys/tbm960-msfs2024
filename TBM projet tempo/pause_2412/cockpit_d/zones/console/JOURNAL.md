# Journal de la zone console (24/12/2026)

## REPRISE (écrit à 23:42, pause demandée par l'utilisateur ; ne rien relancer avant le message « reprise » du coordinateur)

**Fini**
- Forme basse, forme haute, inscriptions, mouvements, voyant : faits. Dépôt complet dans `sortie/`, daté de 23:11 : `console_bas.blend` (23 544 triangles, 28 nœuds), `console_haut.blend`, les trois cartes 4096, `mouvements.json`, `gravures.json`, `voyants.json`, `controle.json`, `LISEZMOI.md`. Fichiers relus en entier à 23:41 : rien n'est à moitié écrit.
- Contrôle de livraison du socle sur ce dépôt : 0 défaut. Trajets des 18 mouvements (23:01) : rien ne se touche.
- Deux images montrées à 23:13 avec les textures 4K ; `integration` prévenue dans son `A_LIRE.md`.

**En cours, pas fait**
- Seconde cuisson 4096 : elle attendait dans la file, elle n'a jamais commencé (demande retirée à 23:41). Elle doit corriger le grain étiré de la face avant, l'ombre peinte sur le volant de profondeur, la séparation des matières par la rugosité, le bras sous la toile.
- Le code est prêt dans `outils/` (`fixes.py`, `mobiles.py`, `forme.py`, `construit.py`), mais **ces derniers changements n'ont jamais tourné dans Blender** ; seul l'export de la forme basse a été fait (23 132 triangles hors inscriptions et vis, aucun bord ouvert sur le volant). Copies d'avant : `brouillon/fixes_2316.py`, `mobiles_2316.py`, `forme_2316.py`, `construit_2319.py`.

**Prochaine commande exacte** (dans Git Bash, une fois `cockpit_d/outils/PAUSE` retiré ; environ 10 minutes de calcul)

```
cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils"
( DUREE=1800 bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/tour.sh" bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils/suite2.sh" oeil pommeau > ../brouillon/cuit5.log 2>&1 & )
```

Elle refait la forme haute, cuit, contrôle et rend `images/bas_oeil.png` et `images/bas_pommeau.png`. Ensuite, dans l'ordre :
1. lire `brouillon/cuit5.log` jusqu'à « fini en », regarder les deux images ;
2. `python -X utf8 trajets.py` (les flancs du volant ont été redécoupés), puis `python -X utf8 lisezmoi.py` (remplit `sortie/LISEZMOI.md` avec les nouveaux chiffres ; Python du `venv` du projet) ;
3. montrer les deux images avec `outils/montre.py`, copier les images utiles dans `sortie/images/` (vide) ;
4. signer une note « second dépôt posé » dans `integration/A_LIRE.md`, relire mon `A_LIRE.md`, puis compte rendu de livraison.

**À ne pas toucher**
- `sortie/` : le .blend et les trois cartes vont ensemble. Ne pas lancer `construit.py -- bas` ni `-- detail` seuls : ils réécriraient `console_bas.blend` avec les nouvelles coordonnées de texture et les anciennes cartes.
- `travail/cuisson/` : passes gardées pour l'occlusion d'ensemble du `socle`.
- `brouillon/` : `valeurs.json`, `etiquettes.json`, `cams.json`, `pieces_0.npz` (déjà au nouveau code), `pieces_1.npz` (encore à l'ancien, refait par `suite2.sh`).

**Ce que j'attends des autres zones** : rien de bloquant.
- `socle` : l'occlusion d'ensemble, une fois toutes les formes livrées.
- `coque` et `planche_cotes` : les bords du plancher et du bas de la planche, à 0,5 mm ; je ne les ai pas vérifiés dans l'avion complet.
- `integration` : prendre le dépôt de 23:11 tel quel en attendant le second.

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
