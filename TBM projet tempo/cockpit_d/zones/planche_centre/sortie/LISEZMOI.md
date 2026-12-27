# planche_centre : écrans, bandeau, pilote automatique, logement de la tablette

Avion copié : 2025, après MOD70-0800-00, disposition C. Les pièces « avant » (`CEN-003`, `CEN-004`, `CEN-007`, étiquette à x 3,18) ne sont pas construites.

## Ce qui est livré

- **Structure** : tôle des écrans et sa nervure basse, jusqu'à x = ±19,30 et y = 9,11, avec un retour caché de 5 mm derrière le bord ; bandeau et son retour. Les coins hauts de la structure sont coupés 4 mm sous la casquette. Un repli noir (nœud `PLANCHE_DESSOUS_JOINTS`) et un fond noir derrière les deux coins ferment le jour entre le bandeau et la casquette ; il ne se voit que sur les images faites sans la casquette.
- **Trois écrans GDU 1250W** : cadre, languette GARMIN en relief, douze touches mobiles chacun, deux fentes de carte (une carte de données dans celle du haut de l'écran central, comme sur 01a et 01c), puits de vis, cellules de lumière. La vitre est à part : `GAU_009_VERRE`, `CEN_029_VERRE`, `DRO_001_VERRE`, matières `TBM960_ECRAN_G`, `_C`, `_D`.
- **GMC 711** : quatorze touches, cinq boutons qui tournent et s'enfoncent, couronne FMS / MAN, molette DN / UP, barres lumineuses, flèches de XFR, anneaux de nuit (`CEN_GMC711_LUM`).
- **MD302** : cadre encastré, quatre vis, molette, deux vitres sur une seule page `TBM960_ECRAN_SEC` (moitié gauche `GAU_007_01_VERRE`, moitié droite `GAU_007_02_VERRE`).
- **MASTER WARNING, MASTER CAUTION, LVL, HOMESAFE** (plaque, bouton dans son puits, anneau, pictogramme), étiquette HOMESAFE, plaque d'immatriculation en plexiglas transparent sur le gris de la tôle, **vide**, micro.
- **Immatriculation du joueur** : nœud fixe `CEN_006_IMMAT`, matière `TBM960_IMMAT_POSTE`. Le jeu y écrit le numéro entré dans son menu ; rien n'est gravé ni peint.
- **Logement de la tablette** au-dessus de l'écran droit : bourrelet, parois, plancher nervuré au pas de 6,2 mm, fond avec sa fente, fourreau, à la place et aux cotes de `tablette/sortie/config/logement.json`.

## Contrôles

Passage du 25/12, de 8 h 30 à 9 h 06, celui des fichiers livrés.

| Contrôle | Résultat |
|---|---|
| Budget | 29 107 triangles sur 45 000, 168 nœuds (contrôle repassé à 10 h 00 avec le film d'immatriculation) |
| Maillage (socle) | aucune face de plus de 4 côtés, retournée, double ou nulle ; 465 faces fines |
| Textures (socle) | recouvrement 0,000 %, planche remplie à 47 %, densité médiane 8,3 px/mm (cadres 7,2 ; touches 9,6 à 10,3 ; tôles 5,7 à 7,1) |
| Collisions (socle) | aucune, au repos et dans les 68 mouvements |
| Vues de dos (socle) | aucune |
| Livraison (socle, `livraison.py`) | 0 défaut |
| Vitres, relues dans le `.blend` livré | cinq quadrilatères plats ; écrans 261,00 × 164,00 mm, MD302 48,80 × 36,60 mm ; coordonnées de 0 à 1 (MD302 : 0 à 0,5 et 0,5 à 1), à l'endroit, face au pilote |
| Noms de `noms_kit.json` et `voyants.json` | tous présents dans le `.blend` |
| Facettes (socle) | 18,6 m d'arêtes signalées. Celles que j'ai relues sont des arrondis de 0,3 à 2 mm, où la lumière tourne vraiment ; rien vu sur les tôles des six images |
| Cuisson 4096 | aucun pixel sans forme haute en face |
| Tablette | rangée et sur 21 instants de sa sortie : aucun croisement ; 0,13 mm entre son fourreau et mon logement |
| Gravures | toutes entre 0,05 et 0,09 mm au-dessus de leur surface ; aucune ne se recouvre |
| Jour sous la casquette | contre la surface de `coque` du 25/12 à 8 h 54, faces vues de dos écartées : 0 à 4 mm de bord ouvert selon l'œil, fente de 0,2 mm (678 mm avant, depuis l'œil baissé) |
| Voisins | aucun croisement avec `planche_cotes`, `volants`, `console`, `plafond` ; `PLANCHE_STRUCTURE` et `PLANCHE_DESSOUS_JOINTS` touchent la doublure de `coque` sur 1 à 3 mm, derrière le bord, sans rien de visible |
| Photos | arêtes et textes projetés sur 01a, 01b, 01c et 04a : bandeau, écrans, GMC, MD302, HOMESAFE et leurs textes tombent en place |

La tablette, les gravures, le jour et les voisins sont calculés hors Blender sur les mêmes sources. Les photos ont été superposées le 24/12 ; aucune des pièces mesurées n'a bougé depuis.

## Choix à confirmer [E]

- **Place du texte dans l'image du jeu** (2048 × 512) : je suppose, comme pour le film du fuselage, des capitales sur 78 % de la hauteur (400 pixels), centrées, sur 91,5 % de la largeur au plus. Le film de 36 × 9 mm donne alors des lettres de 7,0 mm. Si la page du jeu fait autrement, changer `IMMAT_L` et `IMMAT_H` dans `src/bandeau.py` et relancer `src/immat.py` (sans cuisson).
- Hauteurs que les photos donnent mal : plateau des cadres d'écran 1,5 mm ; biseau des fenêtres du MD302 ; profondeur du puits HOMESAFE ; bouton SPD 27,4 mm (à 1,5 mm près) ; bloc d'immatriculation 4,8 mm ; bas des touches d'écran incliné de 1,4 mm ; profil des collerettes et des joues de la molette, stries de la molette.
- Anneau HOMESAFE de 24 mm et pictogramme de 15 mm, mesurés sur 01a et 04c (le relevé des faits donne 26 et 20).
- FD sans barre lumineuse : aucune photo n'en montre.

## Écarts connus

- MASTER WARNING n'est plus masqué par la casquette depuis l'œil du pilote, d'après `coque` (25/12, 7 h 15).
- Alarmes grises une fois éteintes (vu en jeu avec la copie 2) : `comportements` cache maintenant la face lumineuse éteinte et `socle` a passé sa rugosité à 0,6. Pas encore revu en jeu.
- La vraie dalle des écrans semble 2,7 mm plus en arrière et la rangée de touches 0,65 mm plus bas : je n'ai pas bougé le plan, qui est la frontière avec `planche_cotes`.
- Le fond du logement est adapté à la tablette : le vrai montre deux renfoncements et une partie ronde d'environ 10 mm.
- La page du MD302 vient de `g3000`. La couronne est livrée sur FMS (0°), MAN est à 50°. La molette DN / UP a trois positions dans `mouvements.json` ; `comportements` peut la faire tourner sans fin.
- Les arêtes libres sont des pieds de pièces posés contre une tôle ou des joints cachés. Les « confondues » de `controle.json` sont des faces voisines qui partagent un coin. Les faces fines qui restent sont des chanfreins et des fonds de joints.
- Cette version n'a pas encore été vue dans le simulateur. À regarder : alarmes éteintes, petits voyants, et les petits textes (PUSH SYNC, PUSH DIR), car le jeu réduit les images de moitié au réglage du joueur.

## Fichiers

`planche_centre_bas.blend`, `planche_centre_haut.blend`, `texture/` (trois cartes de 4096), `mouvements.json`, `gravures.json`, `voyants.json` (avec ce qui allume chaque voyant), `noms_kit.json` (nos nœuds et les noms attendus par le kit), `contours.json` (bord du bandeau et de la plaque HOMESAFE, pour la casquette), `controle.json`, `images/` (vues, et paires `avant_apres_*` : 24/12 en haut, 25/12 en bas ; `alarmes`, `lvl` et `touches` datent du 24/12, ces pièces n'ont pas changé). Les scripts sont dans `src/` ; `construit.py` refait tout.
