# Journal du socle

## REPRISE (25/12/2026, 11 h 10)

**Où en est le socle : assemblage final fait.**
- `socle/jeu/` est à jour (11 h 07) avec les dépôts finals des sept zones ; `verifie_jeu.py` 0 échec.
- Ombre d'ensemble valable pour les sept zones (`assemblage/`). À refaire seulement si une zone redépose une mise à plat.

**Si une zone redépose**
1. par `outils/tour.sh`, `DUREE=2400` ou plus : `passe.py -- livraison controle ensemble export` (9 minutes) ;
2. sans Blender : `verifie_jeu.py jeu`, `regard.py jeu n=1024`, `croquis.py` ;
3. prévenir `integration`.

**Reste ouvert** : rien n'a été vu dans le jeu avec cet export (copie 5 d'`integration`).

## Journal

- 20 h 08 : consigne lue ; ateliers existants (`avion/src`, `poste/outils`) et relevés lus ; photos de référence regardées.
- 20 h 32 : version 1 publiée (PRET.txt, MODE_D_EMPLOI.md). La cuisson est réécrite pour le processeur, car la carte graphique est réservée au simulateur ; essai en cours.
- 20 h 40 : version 2 publiée. Chaîne entière prouvée sur une platine d'essai (1 306 triangles en forme basse, 13 578 faces en forme haute) : rangement, cuisson en 2048 en 161 s, gravures, contrôles sans défaut.
- 20 h 47 : cuisson en 4096 prouvée au processeur (415 s, 1,2 Go) ; passes d'occlusion mises à demi-taille pour gagner du temps. Export vers le jeu écrit (jeu.py, verifie_jeu.py), à essayer.
- 21 h 08 : premier assemblage (planche_centre seule, 156 nœuds, 19 531 triangles) ; l'atlas commun, les contrôles de frontière et la vue de l'œil marchent.
- 21 h 13 : export essayé (cinq niveaux, pièces emboîtées, deux mouvements par nœud, animations, occulteur, collisions) : 0 échec au contrôle ; demandes de comportements et g3000 faites.
- 21 h 27 : assemblage de cinq zones (planche_centre avec ses cartes 4K, planche_cotes, console, volants, plafond) : 732 nœuds, 132 319 triangles ; vue d'ensemble montrée (`24_212727_socle.jpg`). Manquent coque et sieges.
- 21 h 34 : sièges reçus (43 988 triangles) : 786 nœuds, 176 307 triangles. Frontières : console contre lèvre du bas de planche, bagues des volants contre leurs plaques ; faces retournées signalées à volants (palonnier) et plafond (basculeurs).
- 21 h 36 : mon export provisoire a pris 16 Go (coordonnées de texture en mm dans les zones pas encore mises à plat) ; processus arrêté aussitôt, cause corrigée, et un plafond de 5 Go est maintenant posé sur chaque Blender qui charge atelier.py.
- 21 h 58 : coque déposée, les sept zones ont leurs volumes. Passe complète mise dans la file (livraison, frontières, export, deux vues). Un agent d'intégration lit socle/jeu.
- 22 h 27 : premier assemblage des sept zones (203 830 triangles) : livraisons, frontières, export (LOD0 207 108 triangles, dernier niveau 438 sommets, 682 positions rejouées dans le glTF), deux vues. Vue d'ensemble montrée. Notes envoyées aux sept zones.
- 22 h 46 : contrôle de visibilité ajouté (part de chaque commande cachée par une autre zone) et vues à fond magenta : MASTER WARNING caché à 79 % par la casquette, une vraie fente à l'avant des disjoncteurs. Zones prévenues.
- 23 h 13 : message du coordinateur (simulateur fermé, ordre de passage, occlusion d'ensemble, contrôle de visibilité à 20 %, facettes à plus de 3°). Ordre donné aux zones ; `ensemble.py` (lumière du ciel à travers les vitres, trois rebonds, toutes les zones comme écrans), `controle.facettes`, liste `caches_pilote.json` et mouvements contre les autres zones écrits, en attente d'une place.
- 23 h 42 : pause demandée. Passe en attente arrêtée avant d'avoir commencé, aucun processus du socle ne tourne, partie REPRISE écrite en tête.
- 25/12, 6 h 23 : reprise. Consignes de la nuit lues. Les contrôles se font d'abord sans Blender, sur l'export du 24 à 23 h 24 : `lu.py`, `regard.py`, `facettes_jeu.py`, `croquis.py`.
- 25/12, 6 h 28 : 393 commandes, voyants et écrans regardés depuis l'œil du pilote : MASTER WARNING n'est plus caché ; 6 pièces à corriger, 3 à vérifier, 56 cachées aussi sur l'avion (volant, siège, console), 16 par leur propre zone.
- 25/12, 6 h 51 : facettes mesurées sur `coque` (dépôt et travail en cours) et `plafond` ; listes envoyées avec leurs coordonnées.
- 25/12, 7 h 00 : grains communs acceptés dans toute la chaîne (`grains.py`), fiches de compilation écrites à côté des images, voyants éteints moins brillants. Écrit, contrôlé hors de Blender ; pas encore essayé dans Blender.
- 25/12, 7 h 09 : première image de l'export avec ses cartes 4K, ses écrans et ses gravures, faite sans Blender (`croquis.py`, 4 min la première fois) ; dernier niveau : normales retournées ramenées de 7 à 2 %.
- 25/12, 7 h 48 : `planche_cotes` a rendu sa version finale (7 h 41, cartes 4K). Atlas des gravures : 17 pixels par mm, dessins gardés en réserve (4 s au lieu de 8 min). Verre des instruments clair. Mon passage de contrôle attend toujours que les zones soient passées.
- 25/12, 8 h 28 : `plafond` a rendu ses cartes 4K (8 h 10). Deux zones finales sur sept ; `coque`, `planche_centre`, `console`, `volants` et `sieges` attendent leur place de calcul.
- 25/12, 8 h 45 à 8 h 50 : **passage de contrôle fait** (5 min 25 s, 245 160 triangles, sept zones, `coque` encore dans sa version d'hier). Tout le code jamais exécuté a marché du premier coup : ombre d'ensemble, commandes cachées, facettes, pièces mobiles, grains. Export d'essai : 0 échec, sauf les trois cartes de `coque` qui manquent ; force du grain correcte.
- 25/12, 9 h : deux corrections tirées des images : ombre d'ensemble trop bruitée (taches sur les tôles noires), maintenant adoucie îlot par îlot et calculée plus finement ; mesure des facettes qui comptait les coutures peintes. Six contacts de pièces mobiles entre zones signalés à `sieges`, `console` et `coque`.
- 25/12, 9 h 01 : file réparée par le coordinateur (priorité relevée, ordre d'arrivée). J'attends `coque`, `planche_centre`, `console` et `sieges`.
- 25/12, 9 h 37 : les sept zones ont déposé formes et cartes 4K (`coque` 9 h 31, `console` 9 h 31, `sieges` 9 h 27). Assemblage final lancé (`travail/passe5.log`).
- 25/12, 10 h 06 : passe finale sur les dépôts de 9 h 36 : 0 défaut de livraison dans les sept zones, export complet, ombre d'ensemble sans taches. Corrigé ensuite : dernier niveau (11 % de normales retournées), volume arrière provisoire laissé de côté, plaque d'immatriculation acceptée, contrôle des mouvements (il rejouait 0 position avec un chemin relatif ; refait : 692 positions, 0,15 mm). Nouvelle passe à faire après les seconds dépôts de `coque`, `console`, `planche_centre`.
- 25/12, 10 h 20 : seconde passe (10 h 07 à 10 h 16) avec la plaque d'immatriculation et la troisième console : 0 défaut. Défaut trouvé chez moi : l'ombre d'ensemble de la coque était refusée à l'export (empreinte faussée par le volume arrière) ; corrigé et vérifié. Dernier niveau : redressement neuf, 0 % à l'essai. Reste : second dépôt de `coque`, puis dernière passe.
- 25/12, 10 h 52 : **assemblage final fait.** Passe sur les seconds dépôts de `coque` et `sieges` et le quatrième de `console` : 0 défaut dans les sept zones ; export `socle/jeu/` 0 échec, dernier niveau compris ; ombre d'ensemble acceptée pour les sept zones ; commandes cachées relevées (`travail/regard_1045.log`). Reste à voir dans le jeu, par la copie 5 d'`integration`.
- 25/12, 11 h 10 : `sieges` a redéposé à 10 h 51 ; passe entière refaite (`travail/passe9.log`) : 0 défaut, 0 échec, sept ombres d'ensemble acceptées.
