# Examen de l'intérieur (hors porte pilote, montants, plafonds, parois et panneaux de hublots), 26/12/2026

Modèle examiné : `cockpit_d/integration/final/projet/model` (COCKPIT, CABINE, PORTES, TABLETTE, FUSELAGE), LOD0. Lecture seule.
Rendus hors jeu, sans ombres portées, sans les cartes de grain (« detail map ») et avec les écrans noirs.
Images : `img/examen/` (planche des 8 pires : `img/examen/planche.jpg`). Mesures et scripts : `img/examen/travail/`.
Repères modèle en mètres (x > 0 à gauche, y en haut, z vers le nez).

## Gêne FORTE

### F1. Ceintures ventrales des 4 sièges passagers invisibles : à retoucher (petit travail, gros effet)
- **Nœud, matière** : `CABINE_MESH` / `TBM960_BANDES`.
- **Où** : sangle entre la boucle et le côté de l'assise. Siège arrière gauche : x 0,18 à 0,45 ; y −0,09 à −0,01 ; z −5,89 à −5,80.
- **Preuve** : `c05_piece.jpg` (sangles en magenta = vues de dos), `c05_jeu.jpg` (il ne reste que la couture, un fil pointillé sur le cuir). Sur ce morceau (170 cm²), 94 % de l'aire regarde vers le bas et la matière n'a qu'une face. En vue c05, 5353 pixels sont dans ce cas.
- **Vrai 960** : sangle noire visible sur l'assise (`cockpit_d/cabine/images/20_aopa_siege_arriere_porte.jpg`).
- **Correction** : retourner la sangle (sens des triangles et normales), lui donner 2 mm d'épaisseur, poser la couture 0,5 mm au-dessus. Vérifier les quatre.

### F2. Plancher du poste : aplat uni, sans moquette : matière à refaire
- **Nœud, matière** : `COCKPIT_COQUE` et `SOL_001` / `CKP_COQUE__MOQUETTE` (1,45 m²).
- **Preuve** : `p02_jeu.jpg`, `p15_jeu.jpg`. Écart type de la couleur 0,6 sur 255 (moquette de cabine : 12,8) ; 0,73 px/mm. Le plancher change aussi d'aspect en passant à la cabine.
- **Vrai 960** : moquette à poils brun-gris foncé (`cockpit/recherche/photos/images/13a_plancher_sangle_secours_train.png`, `01d_planche_guide2025_beige.png`).
- **Correction** : la même moquette que la cabine (une fois F3 faite), même échelle en mm, avec une ombre douce sous les sièges et la console.
- **Réserve** : une carte de grain (tuile 96 mm) existe et mon rendu ne la montre pas. En jeu il peut y avoir un peu de relief, mais la couleur reste unie.

### F3. Moquette de cabine creusée comme un parquet : à retoucher
- **Nœud, matière** : `CABINE_MESH` / `TBM960_MOQUETTE`.
- **Preuve** : `f1_jeu.jpg`, `c08_jeu` (dans `travail/`). Géométrie relevée : 10 rainures de 3 mm, creusées d'environ 5 mm, tous les 93 mm (x = ±0,046 ; ±0,139 ; ±0,232 ; ±0,325 ; ±0,418), plus les bords. Le motif de la texture fait en plus « cailloux » plutôt que poils.
- **Vrai 960** : tapis ras et uni ; `faits_cabine.md` ligne 215 ne prévoit de joints qu'au droit des rails (`04_n960mr_vers_avant.jpg`, `13a…`).
- **Correction** : sol lisse, au plus 2 à 4 joints fins au droit des rails, sans creux. Texture de fibre serrée, brun-gris.

### F4. Bretelles des sièges passagers coupées au renvoi d'épaule : morceau à créer
- **Nœud, matière** : `CABINE_MESH` / `TBM960_BANDES`.
- **Preuve** : `c13_jeu.jpg`, `c09_jeu.jpg`. La bretelle va de y 0,45 à 0,32 et s'arrête à l'anneau ; rien ne descend jusqu'à la boucle (y ≈ −0,05), soit environ 37 cm manquants. C'est aussi un ruban plat et raide.
- **Vrai 960** : la sangle descend le long du dossier jusqu'à la languette (`11_daher_sieges_arriere_filet.jpg` ; ceinture trois points, `faits_cabine.md` §2).
- **Correction** : brin descendant souple (léger galbe sur le flanc du dossier), avec épaisseur et languette.

## Gêne MOYENNE

### M1. Harnais des sièges avant beige pâle, plats, droits : à retoucher
- **Nœuds** : `SIE_013_01_HARNAIS`, `SIE_013_02_HARNAIS` / `CKP_SIEGES`.
- **Preuve** : `p08_jeu.jpg` ; couleur moyenne (155, 149, 139).
- **Vrai 960** : sangles noires, épaisses, boucles chromées (`10a_sieges_avant_housses.jpg`, `12c_plafond_equipage.png`).
- **Correction** : teinte noire ou gris très foncé, trame fine, 2 à 3 mm d'épaisseur, un peu de galbe sur les épaules.

### M2. Jonction assise et dossier des sièges passagers : à retoucher
- **Nœud, matière** : `CABINE_MESH` / `TBM960_SIEGES_CUIR`.
- **Preuve** : `z_jonction.jpg` (siège isolé), `c12_jeu.jpg`. Le boudin latéral de l'assise traverse le dossier avec un bord cassé ; rangée de plis verticaux réguliers au bas du dos, comme un tissu froncé.
- **Vrai 960** : bourrelet lombaire lisse, assise nettement séparée du dossier (photo AOPA).
- **Correction** : reculer ou raccourcir l'arrière de l'assise, adoucir fortement les plis (géométrie et relief cuit).

### M3. Escalier replié : grande plaque noire « écran éteint » : à retoucher (matières, puis forme)
- **Nœuds** : `ESCALIER_MESH`, `ESC_MARCHE_BAS_MESH`, `ESC_MARCHE_MI_MESH`.
- **Preuve** : `pc_fermee.jpg`. Cuir des marches (40, 40, 41) contre (160, 146, 129) pour le cuir des meubles à côté ; marches à 0,80 px/mm.
- **Vrai 960** : dessous d'escalier garni de cuir de la teinte du bas de paroi, entre deux limons chromés, poignée escamotable (`21_guide_london.jpg`, `faits_cabine.md` ligne 213).
- **Correction** : reprendre le cuir bas de paroi, montrer les deux limons chromés, les coutures et la poignée.

### M4. Aucune lampe au plafond de cabine : à créer (à coordonner avec l'équipe plafond)
- **Nœud** : `CABINE_PLAFONNIERS` / `TBM960_LAMPE_CABINE` : seulement deux petits disques en bas au fond (z −6,52 ; y 0,40 à 0,46).
- **Preuve** : `c11_jeu.jpg`, `c01_jeu.jpg`.
- **Vrai 960** : deux plafonniers ronds à l'avant, anneaux-liseuses autour des bouches d'air, un ruban lumineux de chaque côté du panneau central (`05_n960mr_vers_arriere.jpg`, `faits_cabine.md` lignes 98, 135, 138).
- **Correction** : ajouter les trois, avec matière émissive liée aux touches CABIN et ACCESS.

### M5. Palonniers gris clair « alu » : à retoucher
- **Nœuds** : `PAL_001` à `PAL_010` / `CKP_VOLANTS` (albédo moyen 73 sur 255, dessus clairs).
- **Preuve** : `k1_jeu.jpg`, `p02_jeu.jpg`.
- **Vrai 960** : pédales et caissons noirs mats, stries discrètes (`09a_palonniers_gauche.png`, `13a…`).
- **Correction** : assombrir à environ 30 sur 255, rugosité forte, sans métal.

## Gêne LÉGÈRE

- **L1. Accoudoir central arrière** (`CABINE_MESH` / `SIEGES_CUIR`) : lame de 60 mm de large (x ±0,03), bas à y 0,03, au-dessus des assises, sans attache visible (`z_accoudoir.jpg` ; les dents à droite de cette image viennent de mon découpage, pas du modèle). Vrai : console rembourrée qui comble l'espace de 90 mm et descend entre les assises. **À retoucher.**
- **L2. Caisson sous les sièges avant** (`SIE_005_01`, `SIE_005_02`) : boîte gris-brun sans détail, 0,22 des 0,24 m² sous 1 px/mm (`z_base_pilote.jpg`). Vrai : coque noire avec grille ronde (`10b_siege_pilote_sans_housse…`). **À retoucher.**
- **L3. Fond des pieds** (`COCKPIT_COQUE` / `CKP_COQUE`, 1,8 m²) : 0,22 px/mm (un texel = 4,5 mm), noir sans détail derrière les palonniers. **À retoucher** (dépliage ou grain).
- **L4. Meubles noirs de cabine** (`TBM960_CABINE_MEUBLES`, 1,7 m²) : 0,31 px/mm (un texel = 3 mm), aspect plastique lisse. **À retoucher.**
- **L5. Masques à oxygène** (`SIE_023_01/02`) : bien détaillés, mais le pourtour noir du logement est un polygone à segments droits visibles en levant la tête (`m1_jeu.jpg`). **À retoucher** (plus de segments).

## À signaler à d'autres, non classé
- **Équipe porte** : en bas à gauche, près des palonniers, une armature métallique claire en échelle (`PORTE_PILOTE_MESH` / `PORTES_MESH`, x 0,52 à 0,59 ; z −3,06 à −3,21) se voit beaucoup (`k1_jeu.jpg`). Je ne l'ai pas comparée au vrai.
- **Tablette** : à la place par défaut, elle couvre le bas gauche de la vue pilote (`p01_jeu.jpg`). C'est le montage voulu ; à lui demander seulement si cela gêne.

## Ce qui est bon et ne doit PAS bouger
- Planche de bord, cadres d'écrans, bandeau, casquette, gravures (18 px/mm, lisibles : `t1_jeu.jpg`).
- Volants TBM, console (manette, trim, volets, sélecteur), disjoncteurs, extincteur, flanc droit à accoudoir sculpté (`d1_jeu.jpg`, conforme à `05b_flanc_droit.png`).
- Panneau d'interrupteurs du plafond, pare-soleil et leurs bras.
- Silhouette des sièges (dossier en trois panneaux, appuie-tête, boudins), cuir crème à ruban bleu.
- **Le ruban bleu qui s'arrête au bas du dos en se recourbant est JUSTE** : le vrai 960 fait la même chose, avec un ruban d'assise séparé (photo AOPA). Ne pas le « réparer ».
- Taille du grain cohérente entre poste et cabine (tuile cuir 128 mm, garniture 64 mm). Les zones à grain trois fois plus gros sur les sièges sont surtout dessous, cachées.
- Jonc bois et carbone, tablette fixe, écran de confort, porte-gobelet, pochette, filet de soute.

## Non vérifié
- Rien n'a été essayé dans le jeu : reflets, ombres, cartes de grain, éclairage de nuit, contenu des écrans.
- Animations (volant, manette, table, escalier en mouvement), niveaux de détail 1 à 4, zones de clic.
- L'escalier déployé vu de dedans (seuil seulement entrevu).
- Jours et interpénétrations : contrôle à l'œil sur une trentaine de vues, pas de mesure systématique.
- Faces à l'envers : comptées sur sept vues (c03, c05, c09, p02, p05, p08, p13). Dans ma part, seule la sangle ventrale est d'étendue notable.
- Couleurs : comparées à des photos sous d'autres éclairages ; les métaux bleutés de mes rendus sont le reflet du ciel simulé.

## Piège d'outil
`rendu.py` : si `choix=` ne laisse aucun triangle dans une catégorie (décalcomanies, verres), `rayons.exe` tourne sans fin en gardant sa place. Passer `etiquettes=False, verres=False`.
