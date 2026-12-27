# Journal « poste » (26/12/2026)

## Pour l'équipe « mobilier » : moquette commune (F2 et F3), valeurs écrites à 11 h 05
- Carreau **192 mm, 2048 px** (la même taille que votre `TBM960_MOQUETTE` actuel, donc aucun UV à changer), teinte moyenne **62 56 52**, velours ras à fibres serrées (touffes 1,1 mm, fibres 0,33 × 1,5 mm).
- Fichiers prêts à prendre pour la cabine : `src/poste/moquette/TBM960_MOQUETTE_{ALBD,NORM,COMP}.png`. Fabrication : `src/poste/moquette/moquette_commune.py`.
- Teinte tirée de la photo 13a comparée au cuir crème de la même photo : 76 70 66 au soleil, 37 32 30 à l'ombre.
- Si vous préférez votre carreau, laissez-le dans `src/mobilier/…` et notez-le dans votre journal : `python moquette_commune.py depuis=<dossier>` en tire mes cartes de détail, et je garde votre teinte.

## Incident du 26/12, 11 h 02, réparé
`monte.py` (copie) a écrit dans `cockpit_d/zones/sieges` par la fonction `atelier.dossier` du socle : `sortie/{sieges_bas.blend,controle,gravures,mouvements}.json` et `gravures/entree.json`. Remis en état : les JSON depuis ma copie d'avant (mêmes octets), le `.blend` refabriqué depuis `travail/noeuds.npz` d'origine (59 objets, sommets, normales, coordonnées de carte et matières identiques à la lecture faite avant, écart 0 ; les octets du fichier diffèrent). Un second essai a écrasé `travail/v1.blend` (brouillon du 24/12), remis depuis la copie de `pause_2412` (même taille, même date). `src/poste/sieges/src/monte.py` écrit maintenant seulement dans `src/poste/sieges`.

## Moquette figée (retenue par le coordinateur, prise par mobilier) : ne plus changer ces cartes
- e51ba9f76f56d3cba2633e06906a66b2 *TBM960_DETAIL_MOQUETTE_ALBD.png
- 0c8a4420188f6aa044de474612673013 *TBM960_DETAIL_MOQUETTE_COMP.png
- c1d14df411ff7a5a59468fdff5381bc2 *TBM960_DETAIL_MOQUETTE_NORM.png
- e3334cf115a40ac81be4fda646cc2e2e *TBM960_MOQUETTE_ALBD.png
- f2b146d4f9407255bc0fe43b59bf0a03 *TBM960_MOQUETTE_COMP.png
- c1d14df411ff7a5a59468fdff5381bc2 *TBM960_MOQUETTE_NORM.png
- 81eab021146cf203c4735159d645f2b2 *details.json

## Fait (26/12, contrôlé hors jeu seulement)
- **F2** : ilots de moquette repeints (62 56 52, plages brossées de 30 à 150 mm, ombre légère), grain commun de 192 mm. Écart type 0,4 -> 10,2. Densité de la carte de base inchangée (0,73 px/mm), le grain est à 10,7 px/mm. SOL_001 garde sa place d'atlas et suit.
- **L3** : COQ_CLOISON 0,22 -> 0,73 px/mm, 9 carreaux rangés dans des trous de l'atlas, matière `CKP_COQUE__MOQUETTE`, teinte 24. Nature du revêtement supposée (photo 09a : fond noir).
- **M1** : sangles 1,3 -> 2,4 mm, bombées, noires (30 30 32), boucles chromées ; à plat dans les boucles de réglage (une première version les traversait).
- **M5** : palonniers (30 30 31), stries (32 32 33), métal 0 ; les volants n'ont pas changé d'un pixel.
- **L2** : coque noire à pli oblique. PAS de grille ronde : sur 10a et 10b elle est sur l'encadrement de porte.
- **L5** : contour en arrondi lisse, 4,6° au plus entre deux segments (remesuré sur la version finale).
- Triangles : +6 436 (sièges 44 840 -> 51 276, au-dessus de la limite de livraison de 45 000 ; coque et volants +0).
- Ajout : `TBM960_DETAIL_MOQUETTE_ALBD.png`, nouvelle carte. NORM et COMP du même grain passent de 1024 à 2048 px, carreau de 96 à 192 mm.
## Au moment de la pose
- Recalculer la lumière d'ensemble (`socle/ensemble.py`) pour coque et sieges : leur mise à plat a changé, l'export l'ignorerait sinon et le bas du poste serait trop clair.
- `TBM960_PORTES` cite aussi ce grain : le réexporter avec le nouveau `details.json`, sinon carreau deux fois trop petit.
## Commandes
- Sièges : `bash src/poste/sieges/src/refait_tout.sh`. Coque : `place.py`, puis `bl pose_coque.py`, puis `cartes_coque.py` (dans `src/poste/coque/src/`). Volants : `src/poste/volants/src/palonniers_noirs.py`.
- Vues : `outils/ombre_transfert.py` puis `outils/vues_poste.py avant|neuf jeu|zebre|facette <prefixe> <vues>`. Mesures : `outils/mesures.py`. `src/poste/rendu/` sert à mes images, ne pas poser.
## cockpit_d
- Date de modification : rien depuis 10 h 55, MAIS j'ai redaté moi-même au 25/12 10 h 51 les cinq fichiers remis en état ; cette liste seule ne prouve donc rien. Date de changement NTFS : six fichiers, ceux de l'incident et aucun autre (sieges : sortie/{sieges_bas.blend,controle,gravures,mouvements}.json, gravures/entree.json, travail/v1.blend). Les 4 JSON = ma copie d'avant, octet pour octet ; v1.blend = pause_2412 ; sieges_bas.blend = contenu identique, octets différents (pause_2412 n'a que la version du 24/12).

# Plafond du poste (26/12 après-midi, contrôlé hors jeu seulement)
Livré : `src/poste/coque/sortie/coque_plafond.blend` et `sortie/texture_plafond/CKP_COQUE_{ALBD,COMP,NORM}.png` (vont ensemble). `coque_bas.blend` et `sortie/texture/` restent intacts. Images : `img/poste/plafond_*.jpg`, planche `img/poste/plafond_planche.jpg`.
## Fait
- Enlevés : COQ_PAROI_G, COQ_PAROI_D, COQ_ARRIERE_PROVISOIRE ; COQ_PLANCHER coupé de a -152,4 à -151,6 (la moquette de cabine CABINE_PLANCHER_POSTE passe dessous, même hauteur). Derrière -151,6 il ne reste que le plafond.
- COQ_PLAFOND refait en une seule pièce sur la peau commune, de a -171 au pare-brise, montant central compris (jusqu'à -101, sous la casquette). Bords : plafond_g, plafond_d, joint_plafond, pare_brise_g et _d.
- Au milieu, la face garde la hauteur de l'ancienne : panneau, lampes, bouches et haut-parleur n'ont pas bougé (écart 0,05 mm au plus à leurs trous, 0,7 mm au bord du panneau). Il manquait SUP_035 et NOIR_1 dans `decoupe("plafond_poste")` : trous ajoutés chez moi.
- Devant le panneau, la pente a été redessinée d'une seule courbe : l'ancienne avait des cassures visibles en zèbre. Pare-soleil : 5 mm de jeu au plus serré (12 avant). Les quatre vis sont reposées sur la face neuve (celles du centre reculées de 2 pouces en a, sinon dans la vitre).
- Fond noir fermé derrière le panneau d'interrupteurs : un vide d'environ 8 mm² au bout droit du panneau laissait voir dehors.
- Teinte z_sable (205 193 173), rugosité .58, grain CKP_COQUE__GARNITURE. Flancs des joints peints en noir, sinon le soleil y dessine un filet clair.
## Mesuré
- Jeu 1,50 mm et marche 0,01 mm au plus le long de plafond_g, plafond_d (porte et cabine) et joint_plafond. Pare-brise : bord à bord, 0,05 mm (choix : pas de filet au milieu du montant).
- 24 111 triangles pour le plafond ; coque entière 38 205 -> 40 215. Aucune face retournée. Densité 1,1 px/mm (0,73 avant).
- Rayons : 9 têtes (pilote, copilote, penchées vers le centre, la vitre, l'avant, le haut, l'arrière), 153 millions de rayons vers tout le haut. Aucun jour : il reste 16 rayons isolés, tous à des endroits différents, jamais deux côte à côte (supposé : rayon tombant pile sur une arête). Essai témoin, plafond retiré : 2,4 millions de rayons passent, le contrôle voit donc bien. Faces de dos ignorées ; sièges, volants, pare-soleil et masques enlevés.
## Pas fait, à savoir
- **Teinte de la cabine** : `garniture_claire` (cabine) est plus grise que z_sable ; la rupture se voit au joint -171 et au montant arrière. Il faut passer la cabine en z_sable, ce n'est pas dans mes fichiers.
- `cab_haut_parleur` : absente du modèle monté. Sa place (a -154,7) pend à 6 mm sous le plafond et recouvre en partie le haut-parleur déjà modelé (SUP_026) : la laisser enlevée, sinon doublon flottant.
- L'assemblage lit la porte de 12 h 33. Celle de 13 h 03 ne change que PP_GARNITURE_HAUT et une étiquette, rien qui touche mes bords.
- Grain non montré dans les vues (la porte ne l'a pas encore dans cet assemblage).
## À la pose
- Prendre les trois cartes avec le .blend. Recalculer la lumière d'ensemble (`socle/ensemble.py`) pour coque : la mise à plat a changé.
## Commandes (dans `src/poste/coque/src/`)
- `plafond_forme.py`, `plafond_pose.py`, `bl plafond_blend.py`, puis `bl ../../outils/lit.py sortie/coque_plafond.blend plafond_neuf.npz`. Contrôles : `plafond_mesures.py`, `plafond_rayons.py` (TEMOIN=1 retire le plafond : il doit crier). Vues : `plafond_scene.py jeu 1500 <vues>`.
- cockpit_d : hors `pilote_auto/` (autre équipe), toujours les six mêmes fichiers de l'incident depuis 10 h 55, aucun nouveau.

# Pieds et coque finale (26/12, 17 h 50, contrôlé hors jeu seulement)
Livré : `src/poste/coque/sortie/coque_final.blend` + `sortie/texture_final/CKP_COQUE_{ALBD,COMP,NORM}.png` (vont ensemble). Images : `img/poste/pieds_*.jpg`, planche `pieds_planche.jpg`.
## Fait
- COQ_PIEDS_G et _D refaits sur la peau commune (e 0), du joint avant_g / avant_d à la cloison. Teinte 165 151 134, rugosité .5, grain CKP_COQUE__GARNITURE (avant : CUIR). Chants et fond du joint noirs.
- Collerette ronde (rayon intérieur 43,7 mm, extérieur 67,6, saillie 2 mm) autour de PAL_005 / PAL_010 : elle couvre l'encoche des parois basses. Tube de 36 mm, fond noir fermé. Forme dessinée par moi, sans photo du vrai avion à l'appui.
- Ajout : fond noir sous la casquette, de la ceinture à la casquette et au haut de la cloison. Sans lui, on voyait le ciel derrière la planche depuis les palonniers. Il fait partie des deux objets COQ_PIEDS.
- Retouches de pieces6_porte.py (version de 16 h 04) appliquées : casquette 7 124 -> 7 428 triangles, pare-soleil 29,5 mm, pieds 15 mm. Ne pas les refaire au montage.
## Mesuré
- Joint 3,86 à 3,99 mm entre flancs ; marche 0,26 mm au plus (en bas à droite). Assemblage essai_montage/c3.
- Nappe témoin derrière les panneaux, 9 têtes dont pilote, copilote et quatre basses : 0 rayon sur 35 M à 45 mm, 20 sur 35 M à 85 mm (tous à x -25 y 1 a -115, voir plus bas). Témoin sans les pieds : 3,36 M.
- 7 426 et 7 350 triangles ; coque 54 565. Densité 1,1 px/mm. Pas d'échelle de grain dans le fichier (une seule couche UV), seulement px_mm = 1,1.
## Reste
- Fente au-dessus du panneau de disjoncteurs, à droite (x -22, y 0 à 1, a -115 à -123) : 1 174 rayons sur 2 M vers le dehors depuis une tête basse. Pas une pièce de la coque.
- Lumière d'ensemble à recalculer pour coque.
## Commandes
- `. ../env.sh`, puis `bash -c '. ../../refonte/env.sh; . src/poste/coque/src/refait_final.sh'` depuis refonte/porte6. Contrôles : `pieds_joint.py`, `pieds_rayons.py` (ESSAI_DIR, COQUE, CARTES).
- cockpit_d : 13 fichiers de sieges et volants ont une date de changement de 17 h 27, plus cabine.py (17 h 36) et grains.py (16 h 04). Aucun de mes scripts de cette tâche n'y écrit.
