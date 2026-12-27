# Train avant : journal

Dossier : T/refonte/train_avant (T = H:/TBM 980/TBM 960/TBM projet tempo). État de départ des sources : `avant/`. Outils : `outils/voir.py` (vues, photos calées, contexte), `outils/planche.py`, `outils/cale_1088.py` (caméra du film d'un 960, roue vue de gauche : 0,6 px d'écart sur la lèvre de la jante).

## Écarts à corriger, par importance pour l'œil (images avant_*.png, regardées une par une)
1. Peinture partout trop brillante (rugosité 0,12), presque blanc bleuté ; la vraie est crème satinée. Éclats sombres trop nombreux sur la fourche et le collier.
2. Jante : même gris clair partout, argent à moitié métallique ; la vraie a une couronne claire, un creux nettement plus sombre, trois boulons noyés dans des bossages creux, une gorge sombre interrompue par les bossages. Dans l'axe, la tige couleur laiton du boulon d'essieu, qui traverse à 0,5 in du bout (calculé avec la caméra 1088).
3. Bout de la fourche : rond chez nous (1,17 in sous l'essieu) ; sur le film il est coupé plat à 0,93 in.
4. Trappes : pli triangulaire, dessous très brillant, veines de bois ; dedans sale (taches mauves, traînées jaunes). Fermées : fil rouge, tirets clairs des charnières, liseré blanc des bords, fente claire au milieu.
5. Phare : peignes noirs et blancs, platine lavande, FLYWAT.COM en double (texte flottant et son ombre).
6. Bras à galet : pans droits. Collier gauche : pas de tableau de pression.
7. Étiquette droite : lignes fantômes (ombres cuites avec l'étiquette).
8. Pneu trop brillant (0,46), barbes de moulage blanches.
9. Logement : plafond presque noir, parois en nuages, beaucoup de triangles cachés.
10. Planches mal remplies (52, 55 et 43 %), 30 % de triangles jamais vus.

## Suite des travaux
- 03 h 41, essai 1 et 2 (roue, bas de jambe) : jante refaite d'après l'image 1088 du film d'un 960 (couronne claire, bande sombre, gorges en haricot, trois boulons dans leurs bossages, tige couleur laiton), pneu à 0,72, fourche coupée plat, tableau de pression du collier gauche, étiquettes qui ne projettent plus d'ombre cuite. Images `t2_*`, comparaison `cmp_v1088_t2.jpg`.
- 03 h 47 puis 04 h 00, essai 3 (phare, bras à galet, jambe) : optiques en relief d'un seul verre, creux presque noirs, stries claires brisées, pastille jaune dans sa bague ; bras à galet en grandes courbes. Images `p1_*`, `t3_*`. À éclaircir : platine et dents hautes du phare (fait dans finitions.py).
- 04 h 05, essai 4 (trappes) : trappe droite de 1,221 m modélisée à la source, à 0,17 mm près (95 % des points) de celle du jeu pour la peau extérieure. Vu à l'image : derrière la charnière arrière, la latte et le joint sortaient de la peau, car ils suivaient l'axe de charnière (droit) et non le ventre (bombé). Corrigé : lattes, lames, vis et joint sont posés sur la peau ; coin arrière rond comme l'ouverture du ventre ; nœuds et axes noirs.
- 04 h 26, construction complète : 219 784 triangles bruts. Le retrait des faces cachées (construire_train.py, `cherche_cachees`) a besoin de plus de dix minutes sur la machine chargée : lancer avec `LIMITE=2400`. Lanceur de rayons recompilé à priorité normale (`outils/vus_train.exe`, 16 s par état au lieu de 110).

## 25/12 5 h 00 - 6 h 05
- Allègement à la source (moins de pans et de segments, aucune pièce retirée) : soute, vérin, direction, phare, roue, trappes. Sauvegardes : `avant_allege/`.
- Faces cachées, nouvelle règle : 320 rayons par triangle, quatre états (posé, mi-course, braqué à fond des deux côtés) ; un triangle part s'il ne se voit pas, ou s'il est petit ET au fond d'un creux ; un trou d'une surface gardée est rebouché.
- Essai 6 : construit en 630 s. 183 000 triangles modelés, 46 600 cachés retirés. Trop de triangles rebouchés : règle resserrée (`ed_cachees3.py`).
- 5 h 42 : le cahier des trains est passé en version 2 et le contrat a un chapitre 9. Nouveau pour ma zone : constats 23 (niveaux 1 et 2 cassés à 13 m), 25 (lettres de roue en relief dans la planche), 15 complété (gravure d'un TBM 700 sur le bras), 1 (rugosité du dehors des trappes dans la livrée).
- Constat 25 : nouveau module `pieces_train_lettres.py` ; toutes les inscriptions de la jante, les petits textes du pneu et le repère rouge sont dans la planche ; les grandes lettres du flanc restent en volume de près et sont aussi dans le relief, juste dessous ; elles ne font plus d'ombre à la cuisson.
- Constat 15 : gravure du bras retirée.
- Constat 23 : `exporter_train.py` fabrique ses niveaux lui-même (classe `Niveaux`) : écart réel mesuré, 1 / 4 / 11 / 40 mm, normales reprises du modèle fin. Seuils 60 / 15,5 / 8 / 2,5 / 0.
- Construction : les modules inchangés sont repris (`modules/`), les fontes ne sont plus refaites pour rien.
- 5 h 47 - … : `PAUSE_JEU`, aucun calcul ; code écrit pendant ce temps.

## 25/12 6 h 08 - 6 h 30
- Essai 7 (forme seule, 10 min) : 201 168 triangles modelés, 51 418 cachés retirés, 149 750 gardés, 156 555 points (1,05 par triangle). Planches 4096 : TRAIN 79 % 2,46 px/mm, SOUTE 75 % 2,0 px/mm, ROUE 64 % 4,7 px/mm. Encore 7 200 triangles au-dessus de la limite.
- Allègement à la main, pièce par pièce (`outils/ed_allege2.py`), sauvegarde dans `avant_allege2/`. La référence en relief des leviers de galet n'est plus modelée : elle est contre le plafond du puits.
- `construire_train.py` : `soude_normales` réunit à chaque sommet les normales presque égales (8 à 20 degrés) ; seuils des faces cachées un peu plus hauts pour le logement seulement.
- 6 h 24 : le coordinateur règle le nombre de Blender (six à la fois, `refonte/ATTENTE`, `outils/garde_jeu.ps1`). `bl` attend son tour, et un Blender en marche peut être endormi : mettre un grand `LIMITE`.

## 25/12 6 h 57, reprise apres changement de reglage
- Sources relues : tout se lit. Essai 8 (chaine complete dans un seul Blender, plan_8.json) relance.

> **Coordinateur, 25/12, 7 h 10** : lire la fin de `refonte/CONTRAT.md` (« ce que le jeu a montré ») et relire `train_avant/A_LIRE_MAINTENANT.md` avant le compte rendu ; dire dans le compte rendu ce qui a été appliqué.

- 8 h 56, tour 2 : essai 8 regarde ; languettes noires aux encoches des charnieres, mastic plus pale, axe, ecrou, pivots et boulons du bras avec plus de pans, vis de came et corniere droite rabaissees (contacts de 1 mm au braquage), lettres du pneu en volume au niveau 0 seulement, niveau 1 allege. Essai 9 (2048, plan_9.json), avec rappel des faces retirees qui se voient.
