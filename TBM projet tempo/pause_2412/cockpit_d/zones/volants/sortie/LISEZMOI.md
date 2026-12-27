# Zone `volants` : les deux volants et les palonniers

Écrit le 24/12/2026 à 23 h 43. Matière `CKP_VOLANTS`, plus les inscriptions dans `CKP_GRAVURES`.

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

Forme haute : 1,9 million de triangles. Textures : trois cartes 4096 × 4096, 7,9 px/mm en densité médiane, carte remplie à 70 %.

## Contrôles passés

- Faces à plus de quatre côtés : 0 ; retournées : 0 ; doubles : 0 ; nulles : 0 ; fines (chanfreins longs et étroits) : 184.
- Textures superposées : 0,000 % ; hors du carré : 0.
- Mouvements : 34. Croisements entre les pièces de la zone pendant un mouvement : 0.
- Croisements avec les zones voisines (planche, console, coque, sièges au repos et tout en avant), butées combinées : 0.
- Le contrôle avec les voisins n'a duré que 3 secondes : à confirmer à la reprise par un essai volontairement faux.
- Fente des pédales : fermée, vérifiée sur les images au repos et palonnier et freins enfoncés ; aucun rayon parti de l'œil du pilote ne passe entre les deux semelles, dans 12 positions.

## Défauts connus de ce dépôt (24/12, 23 h 36), à corriger à la reprise

- Une petite tache claire au milieu de chaque semelle haute : la cuisson voit la ferrure du vérin à travers la tôle.
- Reflets marbrés sur les platines CWS et TIMER : trop de salissure sur le noir brillant.
- Usure des stries trop discrète, et rainures un peu trop larges par rapport à la photo.
- Vu de très près (33 cm), le contour des têtes des cornes montre encore quelques facettes (0,6 à 0,75 mm au plus). De l'œil du pilote l'écart moyen est de 0,08 mm.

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
