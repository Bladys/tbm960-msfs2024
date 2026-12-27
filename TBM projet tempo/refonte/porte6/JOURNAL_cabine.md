# Journal : parois de cabine (26/12)
État (26/12, après le contrôle n° 2) : `src/pieces6_cabine.py` corrigé, `sortie/cabine_essai.blend` reconstruit (27 pièces, 48 754 triangles). Pas essayé en jeu, pas cuit, pas exporté. Versions d'avant : `src/travail/pieces6_cabine.v1.txt` et `.v2.txt`.

**Montage (coordinateur)**
1. `pieces_fus_cabine_parois.py` = `from pieces6_cabine import *` + `DECORS, LIGNES, FEUX, pieces` (modèle : `atelier_cabine/src/fuselage/`).
2. Modules `vitrage` et `cabine_meubles` : `L = C.retire("vitrage", L, DECORS)` (idem `cabine_meubles`), liste dans `RETIRE` et `RETIRE_DECORS`.
3. Meubles : `C.cale_meubles(module)` juste après l'import, avant `pieces()` : accoudoirs, prises, table, pochette suivent S.
4. Au poste d'enlever ce que COCKPIT_COQUE pose encore derrière a −151,6 (elle va jusqu'à a −161,7 et dépasse S de 12 mm), et de fournir `plafond_poste` (fait par l'équipe poste : `src/poste/coque/sortie/coque_plafond.blend`, objet COQ_PLAFOND ; il remplace TOUT l'ancien, ne plus le couper aux courbes). L'étiquette `cab_haut_parleur` (a −154,7) lui revient.

**Remplacé** : tout `TBM960_CABINE_PAROIS` de CABINE_MESH ; dans FUSELAGE_MESH seulement VITRE_HUBLOT_CADRE_FUS (les pièces du pare-brise restent).

**Commandes** : `bash refonte/porte6/src/travail/cab_construit.sh cabine_parois cale_meubles` ; `cab_mes.py` (joints, cordes), `cab_jours.py apres 0/1` puis `cab_trie.py`, `cab_perce2.py`, `cab_mouv.py`, `cab_vue.py`.

**Reste**
- Porte de cabine : garnitures de la porte et de l'encadrement gardées. En haut le joint suit la courbe ; devant et derrière, ma paroi passe SOUS le collet existant (70 mm), donc recouvrement et pas joint affleurant.
- Lampes : reporter `LUMINANCE` (220 cd/m²) dans LAMPES de exporter_fus.py, ligne 108, qui écrit encore 4000.
- Teinte : tout le module est en `z_sable`. `garniture_claire` reste dans des modules voisins (porte de cabine, encadrement) : à aligner au montage. Ombres : pas touchées.
- Corde à l'intérieur des panneaux : 0,2 mm au 99e centile, 0,4 au plus. Ébrasements en 5 rangs, plus de 4° par pan.
- Budget : 48 754 pour 30 000 (les mêmes pièces en faisaient 33 193 avant) : à trancher. Environ 9 700 ne sont vus d'aucune tête en cabine ; l'exporteur retire ses faces jamais vues, compte exporté pas mesuré.

## Corrections après le contrôle n° 1 (26/12, 14 h)
- **Plafond a −168,5 à −171** : fermé par le plafond neuf de l'équipe poste, qui finit sur `joint_plafond`. Rien ajouté chez moi, pour ne pas doubler. Vérifié : `cab_pl.py`.
- **Masques** : trou de la boîte du tuyau au vrai contour (la courbe commune est à 68 mm, COURBES_A_VOIR.md) ; cuves noires fermées ; joint et joue du montant arrêtés de part et d'autre de la coupe.
- **Trappes d'oxygène** : on voyait dehors en rasant leur joint ; le jonc remonte maintenant sous la garniture.
- **Contours** : `stations()` et `souple()` (points serrés dans les arrondis, pas qui regrandit dès leur sortie) remplacent `Courbe.stations`. Les bords cachés (joncs sous les panneaux, glace teintée sous son cordon, cuves) sont à 8 à 12°, exprès.
- **Copie d'essai privée** : `src/travail/cab_montage/` (copie de `essai_montage` avec les plafond et cabine neufs) : `bl monte.py`, `export.py`, `bl masques.py`, `jours_essai.py apres k/3`, `jours_plus.py apres k/3` (six têtes de plus en cabine), `vues_essai.py`. Images : `img/cabine/corr_vues.jpg`.

## Corrections après le contrôle n° 2 (26/12, 16 h)
- **Grain** : `detail=GARNITURE`, densité 1, sur VITRE_HUBLOT_CADRE_FUS, _R2 et CABINE_ARCHE (même matière que les parois). Cordons, gradins et pattes de réglage passent dans deux pièces neuves sans grain, HUBLOT_JOINTS_FUS et HUBLOT_JOINTS_R2 (elles portent les étiquettes `pave_*`). UV redressées (`K.detend`) : le grain serrait de 15 % au fond des ébrasements. Mesure : `bl cab_grain.py`.
- **Grain du plafond du poste** : 64,0 mm par carreau, comme les parois, SI l'échelle est recalculée au montage (`assemble.grain_de` : 58,19 ; le modèle monté a encore 43,23, juste pour l'ancienne planche).
- **À changer ensemble au montage** (hors de mes fichiers) : cote_mm GARNITURE 64 -> 44 dans `refonte/avion/src/fuselage/details.json` ET `refonte/commun/details/details.json` ; force 0,9 -> 0,45 dans `jeux_fus.DETAILS`.
- **Collerette des masques** : elle n'est pas à moi, c'est SIE_023_01/_02 (sièges du poste, 28 points). L'équipe poste l'a déjà refaite à 132 points : `src/poste/sieges/sortie/sieges_bas.blend`. À MONTER ; la copie d'essai la prend maintenant (`monte.py`).
- **Ronds** : aérateurs, anneaux, diffuseurs et lampes de soute à 92 points (3,9°) ; petite buse à 36 (10°, flèche 0,06 mm). Bord noir de la boîte du tuyau et vitres F1, R1 resserrés.
- **Trouvé en passant** : la paroi de soute perçait le plafond en dents de scie (|s| 9,4 à 10,5) : corrigé par `cale_meubles` ; bouts de l'arche ramenés à 1 mm du joint du plafond (coin noir de 3 à 6 mm).
- **Laissé exprès** : bords cachés des joncs (8 à 13°), bord de la vitre teintée sous son cordon (9°), glace extérieure inchangée (9°).
- Images : `img/cabine/corr2_vues.jpg`. Bords vus ou non d'une tête : `bl cab_montage/bords_vus.py`.
