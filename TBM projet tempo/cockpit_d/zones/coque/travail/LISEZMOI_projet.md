# coque : parois, plafond, plancher, casquette et petits équipements du poste

Matière `CKP_COQUE`, plus `CKP_COQUE__CUIR`, `__GARNITURE`, `__CIEL` et `__MOQUETTE` (mêmes trois cartes, avec le grain commun de la cabine).

## Ce qui est fait

- Garniture droite et gauche, tour des vitres, montants, plafond et son panneau, flancs, dessous de planche, cloison avant, plancher et moquette avec les rainures des sièges.
- Casquette, bosse de la boussole, capot noir du montant central, toile noire au pied du pare-brise.
- Pare-soleil (`SUP_032_01`, `_02`), bouches d'air (`GAU_034`, `DRO_011`), prise (`DIV_002`), extincteur (`DIV_004`) et son collier.
- `COQ_ARRIERE_PROVISOIRE` : volume simple qui ferme la vue vers l'arrière, à enlever quand la nouvelle cabine est là. Le bord arrière de la garniture est net et droit (a = -152,4 po).
- La porte pilote n'est plus ici : c'est `refonte/porte_pilote`. Il ne reste que l'axe `POR_013` (qui porte `GAU_034`). `POR_010`, `POR_011`, `POR_012` et `DIV_001` ont disparu pour cette raison.

## Fichiers

- `coque_bas.blend` (collection BAS), `coque_haut.blend` (collection HAUT, noms `<nœud>__H`).
- `texture/CKP_COQUE_ALBD.png`, `_COMP.png`, `_NORM.png`, en 4096 × 4096 (relief à la mode DirectX).
- `mouvements.json`, `gravures.json`, `voyants.json` (vide : aucun voyant ici), `controle.json`, `images/`.
- Tout se refait depuis `travail/` : `exporte.py` (forme), puis `textures.py -- uv cuire final` dans Blender.

## Pièces de l'extérieur

- À retirer : toutes les `CABINE_*` du poste, `VITRE_PB_CADRE_INT`, `VITRE_PB_MONTANT_INT`, `VITRE_DROITE_CADRE_INT`, `VITRE_DROITE_AERATEUR`.
- À garder : la porte entière avec sa vitre, son aérateur et son levier, `PP_CADRE`, `PP_CADRE_JOINT`, gâches, ferrures, `PP_SEUIL`, `PP_HABILLAGE_CLAIR`, `PP_HABILLAGE_GRIS`, `VITRE_PB_DEGIVRAGE`, `VITRE_PILOTE_AERATEUR`.

## Contrôles

@CONTROLES@

## Teintes

Paroi basse beige (`TBM_PAROI_BASSE=claire`, le réglage commun avec la cabine et les portes) ; `sombre` change une seule ligne et demande une nouvelle cuisson.

## Choix faits sans source [E]

- Tout ce qu'aucune photo ne montre : cloison derrière les palonniers, fond des creux, envers de la casquette, dessous de la garniture de porte.
- Débattement des bouches d'air (18 degrés) et des pare-soleil (62 degrés) ; épaisseur des garnitures entre les cotes relevées.
- Pas des coutures et largeur des joints un peu forcés (2,1 mm) pour rester lisibles quand le jeu réduit l'image.

## Ce qui reste imparfait

@RESTE@
