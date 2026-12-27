# Train principal : journal de travail

Zone : jambe, coulisse, compas, vérin, portes, roue, frein, logements dans l'aile. Un seul côté est modélisé (gauche), l'autre est son miroir.
Outils : `outils/env_tp.sh` (première ligne de chaque commande), `outils/vues_tp.py` (toutes les vues, mêmes caméras avant et après), `outils/reduit.py`.
Images : `images/avant_*.png` (état du 23/12, planches 4096), `images/apres_*.png` (mêmes angles).

## Ce que montrent les photos du vrai avion
- **daher_trappe_basse_b.jpg** (caméra calée : 1,3 pixel d'écart au plus) : fonderies blanc crème qui reflètent les fenêtres, grands congés doux partout ; bras de contrefiche à arêtes arrondies ; compas aux formes fondues, axes finis par bague acier + anneau sombre + alésage, entretoise blanche entre deux joints noirs fins, graisseur à fleur, sommet à bagues acier et coiffe conique grise. Porte de jambe : bord = gros boudin lisse, brillant, de la même couleur que le plateau. Porte basse : moitié extérieure du bord lisse, moitié intérieure avec un tissage en biais très fin, sans couleur. Jante gris brun satinée, lèvre plus claire, ouvertures sombres.
- **daher_trappe_basse_e.jpg** : ligne sombre et fine (joint noir) le long du bord de porte ; corps du vérin gris brun, tube bronze ; logement blanc dans l'ombre.
- **daher_trappe_basse_d.png** : frein gris clair uni, coude bleu, clés argent à boulons dorés ; aucune lettre coulée lisible. Les lettres en relief ne se voient que sur un frein de TBM 700C2 (autre modèle, illisibles) : on n'en ajoute pas.
- **cmp_portes_fermees.jpg** : sur le vrai, le joint des portes fermées est sombre et presque invisible.

## Écarts, par importance pour l'œil
1. Nuages gris et taches sur toutes les peintures ; jante blanchâtre couverte de suie ; frein marbré (constats 7, 8, 9).
2. Bande hachurée en zigzag autour des deux portes (3).
3. Traînée brune en bas du fût, qui traverse compas et porte (2).
4. Portes fermées : trait blanc continu autour de la porte et arc blanc épais autour de la poche (6).
5. Logement flou : panneaux unis avec des taches noires, pas de rivets lisibles (12).
6. Bord de la contrefiche en dents de scie ; compas anguleux (16).
7. Fente et trait en pointillé au bord des portes (5), triangle manquant (4).
8. Lèvre de jante à pans visibles.
9. Triangles que personne ne voit : 15 233 sur 66 779 (22).

## Causes trouvées
- Traînée : `patine_aile.py`, graisse posée selon la hauteur, bande de ± 1,1 in ; les `foyer` autour des axes sont infinis le long de x, donc ils marquent aussi la porte derrière.
- Hachures : grain « maille » de `nid_blanc` (`famille.py`), maille de 0,17 in et 0,1 mm de haut.
- Nuages : `voile` + `poussiere` + `creux` + suie de `ATLAS_J`, plus la « crasse » des finitions, cuite.
- Trait blanc : tranches en `composite_blanc` (portes) et moulure `AILE_BORD_TRAIN` (`pieces_aile_peau.py`, fichier de l'auteur des ailes).
- Dents de scie : congés de 1 à 1,5 mm calculés sur une grille de 1,3 mm.


## 3 h 50 à 5 h 50 : trois tours devant la photo officielle b
Chaque tour : modules reconstruits, planches cuites et peintes en 2048, douze vues, comparaison par paires à la même caméra.

**Tour 1 (matière, puis forme).** Peinture satinée unie, saleté réduite au creux et à 70 mm de l'axe graissé ; jante gris brun ; frein gris clair ; bord des portes en vraie moulure lisse et bombée ; tissage de la porte basse en relief seul ; congés des compas et du fût adoucis dans les normales ; planche neuve `PUITS_PRINCIPAL` (lettre P) pour les logements, avec ses rivets en relief. Restait faux : jante trop claire, tissage trop fort, plafond trop vide.

**Tour 2.** Clartés mesurées sur la photo (jante / porte, disque du bouchon, cale bleue, blocs beige doré) et reportées dans les matières ; lisses, cornières, brides de tuyaux et connecteurs dans le logement ; tube qui s'arrêtait dans le vide prolongé dans la cloison (il ne manquait pas : l'exporteur effaçait son bout). Restait faux : lignes claires sur les bords (débord des images à 1024, un pixel de marge), trait du racleur mal placé.

**Tour 3.** Rangement serré des deux planches (`outils/serre/serre_uv.py` : 45 % → 76 % et 48 % → 81 % du carré), marges plus larges autour des grands îlots ; trait du racleur à 1,10 in au-dessus du collier ; marque rouge ; bouchon de caoutchouc. À la même caméra que la photo, l'image est très proche.

**Ce que le tour 3 laissait encore voir** (corrigé au tour 4) : petits tirets clairs entre chrome et joint (21 facettes contre 22), coudes du flexible à pans, fil de masse cassé, bagues des compas à 15 facettes, chapeau du sommet trop long et trop brillant, trait du racleur trop régulier, chrome trop miroir, écrous de jante trop clairs, marque rouge du pneu trop vive, rainures du pneu pas assez noires, attaches de la porte basse à coins vifs.

## Contrat, chapitre 9 (corrections de 5 h 45)
Relu et appliqué : pas de lettres coulées sur le frein ; quatre têtes de vis de la porte basse gardées, peintes comme la porte ; compas adoucis sans changer leur forme ; bas de poche resté découvert portes fermées : il a la peinture du dessous d'aile, donc noir sur la livrée noire ; noms du chapitre gardés.

> **Coordinateur, 25/12, 7 h 10** : lire la fin de `refonte/CONTRAT.md` (« ce que le jeu a montré ») et relire `train_principal/A_LIRE_MAINTENANT.md` avant le compte rendu ; dire dans le compte rendu ce qui a été appliqué.

## Reprise de 6 h 54 (nouvel auteur, mêmes fichiers)
- Contrôle de l'état trouvé : tous les fichiers de pièces se lisent, les neuf retouches des tours 3 et 4 sont bien posées, `ens1.blend` et la finition de la famille entière étaient entiers ; seul l'export n'avait pas commencé.
- Tour 4 complété, sur la photo b : jante, lèvre et bride d'un cran plus sombres (`famille_10`) : rapport jante / jambe .27 sur la photo, .63 chez nous ; jante / porte .54 et .50 ; moyenne des deux.
- Tour 5 : gaines et tubes de 7 à 10 côtés paraissaient à pans (arête dure au-delà de 35°) : normales lissées, sans triangle de plus (`puits_9`, `jambe_8`). Plaque du vérin : les cases vides se lisaient comme des caractères manquants, remplacées par une ligne à remplir (`dessins_jambe_1`). Cerne des rivets du logement élargi à 1,5 mm : au réglage du joueur le jeu divise les images par deux (`patine_8`, contrat 7 h 10).
- `outils/suite.py` + `outils/lance.sh` : plusieurs étapes dans un seul Blender. Trois pièges trouvés : `atexit._run_exitfuncs()` à la fin de `construire.py` détruit le contexte de Blender (plantage à l'étape suivante) ; le fichier courant ne peut pas être relu comme bibliothèque ; relire un module en cours de route.
