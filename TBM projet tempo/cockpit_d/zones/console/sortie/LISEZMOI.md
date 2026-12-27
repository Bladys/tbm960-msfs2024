# console : pylône central, manette, volets, compensateurs, sélecteur de réservoir, secours du train

Matière `CKP_CONSOLE`. Avion suivi : TBM 960 de 2025, disposition C. Aucune cote, image ni forme ne vient du TBM 930 du jeu.

## Ce qui est fait

- **Dessus** (`CONSOLE_DESSUS`, `CONSOLE_DOS`, `CONSOLE_CAISSE`) : couvercle arrondi, dos d'âne en arc de cercle, pan avant, joint sous le couvercle, gaine en simili avec sa couture basse, trappe à coins coupés sous le sélecteur, deux vis des joues, pied noir.
- **Manette unique** `CON_001` : pommeau à cuir cousu, tige, bras sous la toile ; gâchette d'inversion `CON_002`, bouton TO/GA `CON_003`, bouton AT DISC `CON_004` ; les deux lèvres de toile fixes et l'ouverture qui suit la tige (`CON_001_TOILE`) ; repères MAX, IDLE, REV des deux côtés.
- **Volets** `CON_005` : palette à creux du pouce, grille en zigzag, repères UP, TO, LDG ; sous la grille, la noix jaune du levier et la tôle verte qu'on voit sur la photo de F-HAHF.
- **Compensateurs** : volant de profondeur `CON_006` (NOSE DOWN / NOSE UP), basculeur d'ailerons `CON_007` (L / R). Direction : rien sur la console du 960, la commande est sur le volant (`VOL_002`).
- **GND FEATHER** : poussoir `CON_008`, mot ON ambre `CON_008_LUM`, garde à croisillon sur ressort `CON_009` et sa vitre `CON_009_VERRE`, encadrement `CONSOLE_PLUME`.
- **Sélecteur de réservoir** `CON_010` : bouton noir brillant, bague avec L, R, 553L / 146 us gal, secteur rouge PULL TO CLOSE et OFF.
- **Secours du train, au plancher** : trappe `SOL_001`, dans la moquette commune à la cabine (`outils/tapis.py`), sangle et son étiquette `SOL_002`, puits `CONSOLE_PUITS`, pompe `CONSOLE_POMPE`, tirette de dérivation `SOL_003`, levier de pompe `SOL_004`.
- Toutes les inscriptions (100 textes, filets et repères), mesurées sur les photos.

Sur nos photos du 960, le pylône n'a ni vide-poches ni prise : je n'en ai pas inventé. Les prises sont sous la planche (zone `planche_cotes`).

## Fichiers

- `console_bas.blend` (collection BAS), `console_haut.blend` (collection HAUT, noms `<nœud>__H`).
- `texture/CKP_CONSOLE_ALBD.png`, `_COMP.png`, `_NORM.png`, en 4096 × 4096.
- `mouvements.json`, `voyants.json`, `gravures.json`, `controle.json`, `images/`.
- `prises_console.json` : zones de clic proposées à `comportements`, qui décide.
- Pour tout refaire : `outils/exporte.py 0 1` (Python), puis `outils/construit.py -- cuit 4096` (Blender).

## Contrôles passés

| Contrôle | Résultat |
|---|---|
| Triangles de la forme basse | 26 641 pour un plafond de 30 000 ; 28 nœuds |
| Faces à plus de 4 côtés, retournées, en double, nulles | 0, 0, 0, 0 |
| Contrôle de livraison du socle | 0 défaut |
| Coordonnées de texture | hors du carré : 0 ; recouvrement : 0,000 % ; carré rempli à 46 % |
| Finesse des textures | en pixels par mm : dessus 6,2 ; pommeau 5,8 ; palette des volets 6,1 ; basculeur 6,2 ; moquette de la trappe 3,5 ; sélecteur 4,4 ; face avant 5,0 ; volant de profondeur 4,8 ; flancs 2,6 |
| Couleur (sRVB) | de 20 à 226, pour 18 à 235 demandés |
| Trajets réels des 18 mouvements (`outils/trajets.py`) | rien ne se touche |
| Forme basse contre forme haute (`outils/ecart_bas_haut.py`) | coins arrière resserrés le 25/12 ; la forme haute ne dépasse plus la distance de départ des rayons (0,8 mm) que sous le surplomb des joues, partie cachée, et sur 9 mm² de fil (`outils/depasse.py`) |

Le contrôle commun signale 4 contacts « en mouvement » (0 au repos). Ils viennent de sa façon de tester, pas de la forme :

- `CON_005` contre `CONSOLE_DESSUS` : il tourne le levier de volets sans l'écart de côté de la grille en zigzag (clé `suit`) ;
- `SOL_001` contre `CONSOLE_PUITS` : il fait glisser la trappe sans la lever d'abord de 12° ;
- `SOL_004` contre `SOL_001` et `SOL_002` : il lève le levier de pompe sous la trappe fermée. **Dans l'avion, la trappe ne doit se refermer que tirette `SOL_003` à 0 et levier `SOL_004` couché.**

Il signale aussi des faces de `CONSOLE_PUITS` « vues de dos » : le plancher de `coque` n'est pas dans ma scène, les rayons passent par le joint de 0,5 mm.

## Butées exactes (la forme livrée est à 0)

| Pièce | Positions |
|---|---|
| `CON_001` manette | REV −23,4° ; IDLE 0 ; MAX +30,9° |
| `CON_001_TOILE` toile | même angle que la manette, arrêtée à −8,2° (clé `suit`) |
| `CON_002` gâchette | relâchée 0 ; levée 6 mm |
| `CON_003` TO/GA, `CON_004` AT DISC | enfoncés 1 mm et 1,5 mm |
| `CON_005` volets | UP 0 ; TO 8,02° ; LDG 15,65° ; écart de côté 0 à 5,9 mm dans la grille (clé `suit`) |
| `CON_006` volant de profondeur | sans butée |
| `CON_007` ailerons | L −5° ; neutre 0 ; R +5° |
| `CON_008` / `CON_009` GND FEATHER | enfoncé 1,2 mm ; garde 0 à 95° |
| `CON_010` sélecteur | L 0 ; R 114° ; OFF 237° ; tiré 6 mm |
| `SOL_001` trappe | levée de 12°, glissée de 272 mm vers l'arrière, reposée à plat |
| `SOL_002` sangle, `SOL_003` tirette, `SOL_004` levier | 35° ; 22 mm ; 35° à 68° |

## D'où viennent les cotes

Quatre photos nettes et trois images de vidéo du vrai 960, calées en caméra (positions relevées de l'image, puis remises sur chaque pièce) : le contour calculé retombe sur le bord photographié. Croisées avec les figures 7.3.9, 7.5.2, 7.6.3 et 7.8.3 du manuel. Écart moyen du pommeau sur les trois photos nettes : 0,45 à 0,66 mm.

## Choix faits sans source sûre [E]

- Noix du levier de volets : couleur et étendue vues sur une seule photo ; sa largeur, son épaisseur et sa profondeur sous la tôle (7,5 mm) sont choisies.
- Courses : gâchette 6 mm, TO/GA 1 mm, AT DISC 1,5 mm, basculeur ±5°, poussoir 1,2 mm, garde 95°, sélecteur tiré de 6 mm.
- Sélecteur : L et R à ±57° de la verticale, à 3° près (mesuré sur quatre photos ; la figure du manuel les met à ±64°).
- Bouton AT DISC : place et taille d'après la seule figure 7.6.3 du manuel (il est caché sur nos photos).
- Puits du secours du train : disposition d'après la figure 7.5.2 ; dimensions, tuyaux, course de la tirette et angles du levier choisis.
- Trappe : la façon de l'ouvrir (lever l'arrière, tirer vers l'arrière, poser à plat) est choisie ; le manuel dit seulement de tirer la sangle.
- Le dessous de la toile (bras jaune verdâtre) est vu sur une seule photo ; sa longueur visible est choisie.
- Mot ON de GND FEATHER : ambre, d'après le chapitre 7.6 ; sa taille est choisie.

## Ce qui reste limité

- Couture du cuir, plis du cuir, trame de la toile et grain sont dans la carte de normales, pas dans la forme basse : de très près et de profil, le contour reste lisse. Le moletage du volant de profondeur, lui aussi, est dans la carte.
- Flancs, volant de profondeur et trappe du plancher ont des textures plus larges que les 8 pixels par mm visés (voir le tableau), pour laisser la place au dessus et aux commandes.
- Le bord du plancher et le bas de la planche dépendent des zones `coque` et `planche_cotes` : contre l'export d'`integration` du 25/12 à 9 h 36, aucun croisement au repos ni sur le trajet complet de la trappe (`outils/trappe_coque.py`) ; dans celui de 6 h 30, avec ma forme du 24, aucun croisement avec les zones voisines et aucun jour autour du pylône (3 yeux, 4 256 regards chacun, `outils/bords_avion.py`) ; à refaire si ces zones changent leurs bords.
- Rien n'a été essayé dans le jeu par moi.
