# planche_centre : écrans, bandeau, pilote automatique, logement de la tablette

Avion copié : 2025, après MOD70-0800-00, disposition C. Les pièces « avant » (`CEN-003`, `CEN-004`, `CEN-007`, étiquette à x 3,18) ne sont pas construites.

## Ce qui est livré

- **Structure** : tôle des écrans et sa nervure basse, jusqu'à x = ±19,30 et y = 9,11, avec un retour caché de 5 mm derrière le bord ; bandeau et son retour. Les coins hauts de la structure sont coupés 4 mm sous la casquette.
- **Trois écrans GDU 1250W** : cadre, languette GARMIN en relief, douze touches mobiles chacun, deux fentes de carte (une carte de données dans celle du haut de l'écran central, comme sur 01a et 01c), puits de vis, cellules de lumière. La vitre est à part : `GAU_009_VERRE`, `CEN_029_VERRE`, `DRO_001_VERRE`, matières `TBM960_ECRAN_G`, `_C`, `_D`.
- **GMC 711** : quatorze touches, cinq boutons qui tournent et s'enfoncent, couronne FMS / MAN, molette DN / UP, barres lumineuses, flèches de XFR, anneaux de nuit (`CEN_GMC711_LUM`).
- **MD302** : cadre encastré, quatre vis, molette, deux vitres sur une seule page `TBM960_ECRAN_SEC` (moitié gauche `GAU_007_01_VERRE`, moitié droite `GAU_007_02_VERRE`).
- **MASTER WARNING, MASTER CAUTION, LVL, HOMESAFE** (plaque, bouton dans son puits, anneau, pictogramme), étiquette HOMESAFE, plaque d'immatriculation, micro.
- **Logement de la tablette** au-dessus de l'écran droit : bourrelet, parois, fond avec sa fente, fourreau, à la place et aux cotes de `tablette/sortie/config/logement.json`.

## Contrôles

Passage de 23 h 04 à 23 h 10, celui des fichiers livrés.

| Contrôle | Résultat |
|---|---|
| Budget | 28 213 triangles sur 45 000, 166 nœuds |
| Maillage (socle) | aucune face de plus de 4 côtés, retournée, double ou nulle ; 467 faces fines |
| Textures (socle) | recouvrement 0,000 %, planche remplie à 47 %, densité médiane 8,6 px/mm (cadres 7,2 ; touches 9,6 à 10,3 ; tôles 5,7 à 7,1) |
| Collisions (socle) | aucune, au repos et dans les 68 mouvements |
| Vues de dos (socle) | 8 rayons sur 4 793, sur le fourreau de la tablette, parce que la casquette n'est pas là dans ce contrôle |
| Cuisson 4096 | aucun pixel sans forme haute en face |
| Tablette | rangée et sur 21 instants de sa sortie : aucun croisement ; 0,13 mm entre son fourreau et mon logement |
| Gravures | toutes entre 0,05 et 0,09 mm au-dessus de leur surface ; aucune ne se recouvre |
| Casquette | la doublure de `coque` (23 h 06) touche la structure aux deux coins hauts, sur 1,9 mm au plus, dans l'angle caché ; signalé à `coque` |
| Photos | arêtes et textes projetés sur 01a, 01b, 01c et 04a : bandeau, écrans, GMC, MD302, HOMESAFE et leurs textes tombent en place |

Pas encore passés sur ces fichiers : le contrôle de livraison du socle et celui des facettes. Les vitres n'ont été relues que hors Blender : planes, 261 × 164 mm, coordonnées de 0 à 1, face au pilote.

## Choix à confirmer [E]

- **Immatriculation N530VX** : valeur par défaut, la personne n'a pas choisi. Elle se change dans `src/textes.py` (`IMMATRICULATION`).
- Hauteurs que les photos donnent mal : plateau des cadres d'écran 1,5 mm ; biseau des fenêtres du MD302 ; profondeur du puits HOMESAFE ; bouton SPD 27,4 mm (à 1,5 mm près) ; bloc d'immatriculation 4,8 mm ; bas des touches d'écran incliné de 1,4 mm ; profil des collerettes et des joues de la molette, stries de la molette.
- Anneau HOMESAFE de 24 mm et pictogramme de 15 mm, mesurés sur 01a et 04c (le relevé des faits donne 26 et 20).
- FD sans barre lumineuse : aucune photo n'en montre.

## Écarts connus

- **Corrigé dans les sources, pas encore dans ces fichiers** (pause du 24/12 à 23 h 41) : la plaque d'immatriculation est ici noire à biseau gris, alors que la vraie est en plexiglas transparent sur fond gris (04a, 04b) ; il manque le petit anneau clair au milieu du bouton HOMESAFE ; les coins du logement de la tablette sont un peu anguleux.
- MASTER WARNING est caché à 79 % par la casquette depuis l'œil du pilote (mesure du socle) ; la place du voyant est bonne, la correction est chez `coque`.
- La vraie dalle des écrans semble 2,7 mm plus en arrière et la rangée de touches 0,65 mm plus bas : je n'ai pas bougé le plan, qui est la frontière avec `planche_cotes`.
- Le fond du logement est adapté à la tablette : le vrai montre deux renfoncements et une partie ronde d'environ 10 mm.
- La page du MD302 vient de `g3000`. La couronne est livrée sur FMS (0°), MAN est à 50°. La molette DN / UP a trois positions dans `mouvements.json` ; `comportements` peut la faire tourner sans fin.
- Les arêtes libres sont des pieds de pièces posés contre une tôle ou des joints cachés. Les « confondues » de `controle.json` sont des faces voisines qui partagent un coin. Les faces fines qui restent sont des chanfreins et des fonds de joints.
- Rien n'a encore été vu dans le simulateur : petits voyants et lisibilité des gravures de nuit sont à vérifier en jeu.

## Fichiers

`planche_centre_bas.blend`, `planche_centre_haut.blend`, `texture/` (trois cartes de 4096), `mouvements.json`, `gravures.json`, `voyants.json` (avec ce qui allume chaque voyant), `noms_kit.json` (nos nœuds et les noms attendus par le kit), `contours.json` (bord du bandeau et de la plaque HOMESAFE, pour la casquette), `controle.json`, `images/`. Les scripts sont dans `src/` ; `construit.py` refait tout.
