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

Faits le 25/12/2026 sur le dépôt de 16 h 17, sauf mention contraire (formes et cartes de la même cuisson).

- Socle (`controle.tout`) : 38 205 triangles sur 40 000 ; aucune face à plus de quatre côtés, aucune face nulle ; aucune collision, au repos ni en mouvement ; `livraison.defauts` : aucun.
- Restent dans ce contrôle : 157 faces en double et 509 faces fines (petits triangles de couture entre nappes, même couleur), 2 arêtes à sens contraire. 320 rayons sur 11 363 touchent la casquette de dos : le socle regarde la coque seule. Avec les planches en place (`dos.py`), il en reste 7 au plus par œil.
- Jours (`trous.py`, six positions d'œil, 2,9 millions de rayons chacune) : 31 à 103 rayons passent, soit moins de 0,004 %.
- Pare-soleil (`visiere.py`, `visiere2.py`) : libres de 0 à 80 degrés vers le bas ; la butée est à 62.
- Croisements avec les autres zones, relues à 10 h 40 (`croise.py`) : volants 0, console 0. Voir plus bas pour les autres.
- Cartes : aucun pixel sans forme haute ; aucun recouvrement entre deux îlots différents, hors pièces en miroir qui partagent leur peinture exprès ; chaque face lit la couleur de sa finition (`teintes_vues.py`).
- Finesse : 1,43 à 1,53 pixel par mm pour les garnitures, le dessous de planche et la casquette ; 1,11 pour le plafond ; 0,74 pour la moquette ; 2,5 à 3 pour les petites pièces.
- Non fait : aucune vue dans le jeu de cette version.

## Teintes

Paroi basse beige (`TBM_PAROI_BASSE=claire`, le réglage commun avec la cabine et les portes) ; `sombre` change une seule ligne et demande une nouvelle cuisson.

## Choix faits sans source [E]

- Tout ce qu'aucune photo ne montre : cloison derrière les palonniers, fond des creux, envers de la casquette, dessous de la garniture de porte.
- Débattement des bouches d'air (18 degrés) et des pare-soleil (62 degrés) ; épaisseur des garnitures entre les cotes relevées.
- Pas des coutures et largeur des joints un peu forcés (2,1 mm) pour rester lisibles quand le jeu réduit l'image.

## Ce qui reste imparfait

- La ligne de joint du plafond est un peu dentelée vue de près.
- La moquette est deux fois moins fine que les garnitures.
- Un léger pli reste au-dessus des deux bouts du panneau supérieur.
- La patte gauche de la casquette traverse un peu `PP_CADRE` (contact large de 4 mm), et la garniture gauche touche `PLC_FOND` de la planche de côté (bande large de 4 mm) ; profondeurs non mesurées.
- Les masques à oxygène (`SIE_023`) entrent de 8 mm au plus dans le fond de leur creux, et le casque droit touche un bord : noté à `sieges`.
- Quelques pièces sont à moins de 0,3 mm l'une de l'autre (pied de la bosse, cuvettes de vis) : à surveiller en jeu, elles pourraient scintiller.

## Dépôt de 14 h 54 : montant et porte pilote

`joint_levre` est retiré. `COQ_PAROI_G` finit par une arête moulée nette de y 16 jusqu'au haut du cadre, avec une paroi claire de 16 mm vers la peau. En deçà, la bande claire en retrait est `PP_HABILLAGE_CLAIR`, à la porte refaite. Cotes pour la porte : `../POUR_LA_PORTE.md` et `bord_porte.json`.
À monter avec la porte refaite, pas avec celle de la 0.7.0.

## Dépôt de 16 h 17 : face du montant refaite

La face entre l'arête et la lèvre du pare-brise, et le raccord avec le plafond, sont une seule surface tendue (`montant_tendu` dans `travail/porte.py`), partagée entre `COQ_PAROI_G` et la nappe `pb_M` de `COQ_PLAFOND`. L'arête n'a pas bougé. Le montant droit garde l'ancienne forme, avec ses creux. Contrôle visuel : `images/etape7_montant.png`, `images/etape7_zebre.png`. Les feuilles des pare-soleil (`SUP_032_01`, `_02`) sont plus courtes de 10 mm au bout extérieur : la gauche touchait la nouvelle peau ; il reste 3,6 mm, et rien ne touche de 0 à 62 degrés. `coque_haut.blend` garde l'ancienne longueur (sans effet sur les cartes).
