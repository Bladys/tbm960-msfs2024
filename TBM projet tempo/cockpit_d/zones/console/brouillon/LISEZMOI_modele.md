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

@@CONTROLES@@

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

@@RESTE@@
