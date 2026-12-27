# Zone `volants` : les deux volants et les palonniers

Écrit le 25/12/2026 à 09 h 36. Matière `CKP_VOLANTS`, plus les inscriptions dans `CKP_GRAVURES`.

## Ce qui est fait

- **Deux volants en miroir** : colonne, bague de guidage derrière la planche, collier, moyeu avec l'écusson TBM, deux cornes gainées de cuir à deux rangs de coutures. Les textes et l'écusson ne sont pas retournés à droite.
- **Commandes de chaque volant** : compensateurs électriques à quatre voies avec leur poussoir (`VOL_002`, `VOL_013`), AP / TRIM DISC rouge (`VOL_003`, `VOL_014`), CWS (`VOL_004`, `VOL_015`), alternat (`VOL_005`, `VOL_016`), COM 2 (`VOL_006`, `VOL_017`), CHECK (`VOL_007`, `VOL_018`), IDENT (`VOL_009`, `VOL_020`), TIMER (`VOL_010`, `VOL_021`), pince à cartes (`VOL_011`, `VOL_022`).
- **Palonniers des deux places** : quatre pédales striées, semelle haute qui bascule au frein, vérin et soufflet derrière, caisson central avec ses fentes à lèvres de caoutchouc, poignées de réglage dans les creux de la coque (`PAL_005`, `PAL_010`).

## Comptes

| | Triangles |
|---|---|
| Volants et leurs commandes | 29 416 |
| Palonniers | 5 244 |
| Total avec les inscriptions | **34 896** (budget 35 000) |

Forme haute : 2,5 millions de triangles. Textures : trois cartes 4096 × 4096, 7,9 px/mm en densité médiane, carte remplie à 70 %.

## Contrôles passés

- Faces à plus de quatre côtés : 0 ; retournées : 0 ; doubles : 0 ; nulles : 0 ; fines (chanfreins longs et étroits) : 184.
- Textures superposées : 0,000 % ; hors du carré : 0.
- Mouvements : 34. Croisements entre les pièces de la zone pendant un mouvement : 0.
- Croisements avec les zones voisines (planche, console, coque, sièges au repos et tout en avant), butées combinées : 0.
- Fente des pédales : fermée, vérifiée sur les images au repos et palonnier et freins enfoncés ; aucun rayon parti de l'œil du pilote ne passe entre les deux semelles, dans 12 positions.

## Refait le 25/12

- **Cuir des poignées**, remesuré à plat sur onze vues de photos calées : couture à sa vraie place (l'ancienne s'en écartait jusqu'à 8 mm à mi-hauteur), points tous les 3,0 mm (2,45 avant), deux rangs à 3,0 mm de l'axe, pince du coude, laçage côté nez au pas de 5,2 mm. Grain à petits points (cellules d'environ 2 mm, même échelle que le cuir commun de la cabine), avec quelques plis au coude.
- **Fil** plus clair que le cuir, comme sur les photos 08a et 09a (avion à garniture beige). Sur F-HAHF, à garniture noire, il est noir : une seule ligne à changer (`fil_poignee` dans `src/construit.py`).
- **Platines des boutons** d'un noir brillant uni.
- **Pédales** : stries plus fines, côtes plus claires que la plaque, bords usés, traces sombres de semelles au-dessus de la lèvre (photo 09a) ; celles du haut, sous la bande striée, se voient à peine sur nos images.

## Limites connues

- Vu de très près (33 cm), le contour des têtes des cornes montre encore des facettes de 0,3 mm (0,9 mm au pire). Un affinage de 900 triangles a été essayé : il ne gagne que 0,02 mm, il n'est pas retenu.
- La ligne de couture varie de ± 0,7 mm d'une photo à l'autre ; la forme prend la moyenne.
- **Grain du cuir posé après la cuisson** : la première version cuite était trop fripée par rapport à la photo 01b. `src/grain_doux.py` l'a corrigée dans les passes de relief et d'ombre (plis ramenés à 15 %, grain à petits points, coutures et bords inchangés). `volants_haut.blend` garde donc l'ancien grain. **Après toute nouvelle cuisson, relancer `grain_doux.py ecrit`, puis `cuire.py finit`** (supprimer d'abord `travail/cuisson_2512_plis`, qui garde les passes d'origine de ce jour).
- Sur l'arête haute du patin strié des pédales, l'usure laisse quelques petites marques carrées, visibles à 40 cm, pas depuis le siège.

## Contrôle des croisements avec les zones voisines (25/12, 9 h)

- Aucun croisement avec planche, console, coque et sièges, butées combinées comprises.
- Le contrôle a été éprouvé avec trois déplacements faux exprès : il voit le volant trop avancé et la pédale trop écartée ; la pédale reculée de 150 mm ne rencontre aucune pièce, elle ne prouve rien.

## Courses

| Mouvement | Course |
|---|---|
| Tangage | 132 mm tiré, 36 mm poussé (repos à 78,6 % de la course) |
| Roulis | 75° de chaque côté, libre partout dans la course du tangage |
| Palonniers | 16° en avant et en arrière |
| Frein au pied | 15° |

La poussée est de 36 mm et non 56 comme dans l'ancien poste : au-delà de 40 mm environ, volant tourné, le moyeu touche la commande de PARK BRAKE.

## Précision

- **Boutons des cornes** : placés d'après cinq photos des deux volants, à **1 mm près environ** (10 à 19 mm avant).
- **Têtes des cornes** : 0,5 mm d'écart en moyenne quadratique avec 1 047 points de contour relevés sur les photos.
- **Ouvertures dans la planche** : Ø 56 mm, centre (±12,55 ; 7,55 ; −114,25), mesuré sur trois photos.

## Choix faits faute de preuve [E]

- Angle de la pince à cartes (12°), débattement des compensateurs (±7°), mot PTT sur l'alternat, forme et angle (20°) de la poignée de réglage.
- L'arrière des pédales (vérin, soufflet, axe) ne se voit sur aucune photo : forme simple et plausible.
- Pas de repose-pieds : la photo du vrai avion montre la moquette nue.
- Pas construits : `VOL_008` et `VOL_019` (remplacés par CHECK sur cet avion), `VOL_023` (blocage des commandes, rangé en soute) et `VOL_024` (vibreur, caché : les volants tremblent, rien à voir).
- Les inscriptions des volants ne s'éclairent pas la nuit.

## Pour l'intégration

- `reperes_vr.json` : les six repères `HANDLING_Yoke_1_…`, `HANDLING_Yoke_2_…` et les deux enveloppes de collision pour la réalité virtuelle.
- `VOL_012` et les pédales jumelles sont de vraies mailles retournées qui reprennent les pixels de l'original (propriété `miroir`).
- `voyants.json` est vide : aucun voyant dans cette zone.
