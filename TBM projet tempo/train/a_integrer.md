# A appliquer aux fichiers communs du train quand les 9 modeleurs ont fini
## roue (fini 13:19)
- cotes_train MOYEU entretoise_x (2.24,2.75) -> (1.90,2.26)
- jeu haut du pneu / tete de fourche .86 au lieu de .33-.5 : tete_y 7.8 -> 7.45-7.55 a verifier
- finitions : ajouter plomb, feutre ; collisions_train : sauter le test de parite si ouvert=1
- capot : BOITIER_ALLUMAGE et CALCULATEUR_EEC au-dessus de y -8.3 ; VIROLE_AR ouverte au centre
- pieces_train_roue : 64 -> 96-112 segments lignes 98, 269, 272 ; monter le budget
- cameras.json : ia07gt a recaler
## phare (fini 13:51)
- cotes_train NERVURE_PHARE trous_y=(18.12,16.52) au lieu de (17.92,16.40), trous_z=2.70 au lieu de 2.60
- pieces_train_corps ligne 162 : supprimer le second bossage pave(repere((.66, 17.85, 1.98)...)
- msfs.py TBM960_GLACE_PHARE : (.60,.64,.66) opacite .16 -> (.02,.02,.025) opacite .12
- finitions : phare_platine (.150,.143,.172) rugosite .40 metal .15
- donner une texture lumineuse aux optiques (LIGHTS) en plus des diodes
- eclaboussures rouges sur la nervure a cote des grandes rondelles (module corps)
- nervure du phare X -.22..+.17 (K : +-.21)

## soute (fini 15:20, rapport index 2 ; 22 objets, 25 740 triangles, conforme)
- DIRECTION : graisseur de DIR_TUBE_RESSORT + bossage opposé de a -90,95 a a -88,5 (variable zg de tube_ressort()), sinon il traverse passe-cloison et paroi arriere de +6 a +12 deg.
- COTES : A_PUITS_AR mesuré -92,9…-93,3 (K -91,80) -> reculer A_PUITS_AR et la paroi arriere de K.CAISSON d'autant (~1,2 in) ; le module suit (verifier budget 26 000, le relever).
- COTES : DECOUPE_CLOISON cran droit : (-6,34 ; -16,62) (capot prend (-6,42 ; -16,62)). Ouverture reelle jusqu'a y -14, a gauche jusqu'a x 7,1 entre y -13,9 et -18,5.
- PATTE_A gauche (5,65 ; -14,80 ; -72,10) occupe la place de la gaine orange (diam 5, centre (4,0 ; -15,5) a a -73) : si on la deplace, mettre G_X = 4,0 et G_R = 2,5 dans pieces_train_soute.
- VERIN : oeil arriere vu (-3,7 ; -16,0 ; -79,9) contre K (-4,35 ; -19,5 ; -79,4). TRAPPES : arbre vu y -14,5 contre -15,6 ; cornieres de charniere a bout arrondi a -72,6, trous pas 1,65 ; bande rouge sombre au-dessus de la poutre droite.
- CAPOT : trous (6,62 ; -10,84) r .41 et (-6,50 ; -10,74) r .30 dans la cloison ; seuil a -45,03…-44,48, y -23,76…-22,62, |x| <= 5,75 ; mat de drainage a -69,7.
- FUSELAGE : portillon hexagonal (prise de parc) sommets (x ; a) (12,63 ; -88,54) (15,02 ; -88,54) (16,21 ; -89,4) (15,15 ; -91,0) (12,94 ; -90,84), loquet (16,4 ; -89,5)-(15,2 ; -90,15).
- PATINE : creux marqués sur PUITS_JOINT_LACE ; paroi arriere plus grise (soute_gris).
- OUTIL : train/travail/soute/outils/croise.py (triangle contre triangle, etats=tout puis etats=braq) a utiliser sur tout l'ensemble.

## verin (index 3 ; 17 objets, 29 938 triangles, conforme)
- cotes_train.py : BIELLE_PORTE[-1]['u'] 2.0 -> 3.2 (ou u = 3.0 avec MANIVELLE_X[-1] = -1.25) : train rentre, TRAPPE_BIELLE_D entre de .20 in dans VERIN_CORPS_FUT en (-3.8, -21.2, -68.3). A reverifier avec trappes.
- bague de direction reelle : axe a 2.15 in de l'axe de l'anneau au lieu de 2.50 (T X 6.8, Z -.40 au lieu de 7.20, -.75), longueur avec collerettes 3.72 au lieu de 3.86.
- bouts reels PATTE_B (24.0, -14.9, -73.8), PATTE_C (10.1, -6.1, -40.5) +-.2 : garder PATTE_B actuelle (radiateur d'huile, caisson).
- DECOUPE_CLOISON : encoche droite de y -17.30 a -16.60 entre x -6.3 et -4.5 si on la refait.
- direction : moyeu du levier haut a .053 in du bout de K.DIR_DOUILLE : relever de .08 in.
- finitions : or_verin trop orange -> or plus jaune. Tous modules : Mesh.set_sharp_from_angle choisit mal si le maillage porte deja des normales (custom_normal de fonte.coule) : enlever l'attribut avant.
- contact voulu : ATTACHE_FERRURES (oreille de la patte C soudee au bati) / BATI_MOTEUR .27 in : le bras "sol" est maintenant plus fin (r .55), a revoir.
- faibles : pattes B et C trop courtes, contacts du verin tournes vers le haut/exterieur alors qu'une photo TBM 900 les montre plutot vers le bas.

## capot (index 4)
- FUSION FAITE dans compartiment/src (9 fichiers : pieces_capot, pieces_alentour, pieces_moteur, decors, construire_moteur, exporter_moteur, verifier_trous, visionneur_donnees, cuire_moteur). Recuire K, I, N, M.
- comportements.py : visibilite de COMPARTIMENT_MOTEUR : ajouter (A:GEAR CENTER POSITION, percent) 0 > or.
- direction : DIR_BIELLE traverse CAPOT_INF a +20 et +28 deg : relever l'axe de >= .3 in ou reduire ce qui depasse dessous a .45 in.
- direction : A_CLOISON -74.1 alors que la face avant de la cloison est a -74.85 (boitier d'appui ajoute dans CLOISON_PAREFEU : a enlever si l'appui recule a -74.85).
- cotes_train : OUIES (-49.9;-52.3) (-54.5;-57.0) (-59.1;-61.7), |x| 7.7 a 11.9/12.1/12.3 ; OVALE -> trou rond |x| 11.4, a -68.35, r 2.42 ; JOINT_AV_VENTRE s 35.35 axe, 35.08 a |x| 5.1, 34.32 a 10, 33.93 a 12, 33.1 a 15.5 ; quarts de tour a -45.45, -53.3, -61.7, -70.2 ; GOULOTTE droite x -10.37, a -47.25, r 1.22 ; JOINT_LONG |x| 12.3 a a -39, 12.75 a -45, 13.2 a -52.6, 13.7 a -60, 14.1 a -68.4, 14.25 a -77.3.
- DECOUPE_CLOISON -> (6.95,-22.60) (4.50,-22.60) (4.50,-8.80) (-4.50,-8.80) (-4.50,-16.62) (-6.42,-16.62) (-6.42,-22.80) (-7.35,-22.80).
- galets de direction : montent a y -15.03 (pas -15.5). trappes : equerres de coin doublent TRAPPE_EQUERRE : n'en garder qu'une.
- verifier_trous.py et verifier_assemblage.py a lancer. Coques lointaines sans l'ouverture (coque_lointaine.py).

## direction (index 5 ; 25 objets, 29 992 triangles, conforme)
- INCIDENT a dire a l'utilisateur : essai.py a appele bpy.ops.wm.read_factory_settings a 12 h 37 -> paquets Python des extensions Blender de l'utilisateur vides, reinstalles tout seuls a 13 h 06-13 h 07 ; verifie en lecture seule a 17 h 30 : 49/49 paquets de higgsfield_blender presents, preferences inchangees (18/12) ; extension non essayee.
- K : Y_BRIDE = 28.85 ; AMORT = dict(fixe=(1.77, 30.36, 1.94), mobile=(-1.25, 31.01, .26)) ; corps : deplacer sa bride (contour cb, pieces_train_corps.py l. 281-282, dessus Y 29,15) de -.38 en X et -.01 en Z, l'abaisser a 28.85 (supprime le contact came / socle .18 in a -24, -28).
- K + trappes : DIR_LIAISON y mesure sur les pieces 24.77 (K 25.55 ; photo officielle plutot 25.2-25.3) : a 25.0 seul contact nouveau TRAPPE_EQUERRE_D .18 : avancer l'equerre droite de .4 in ou abaisser son coin arriere sous y -23.2.
- cotes reelles du levier en V : DIR_V2 = dict(bras=4.80, angle=118.3, y=27.27) (seules : contacts nouveaux .10 et .07).
- mouvement : braquage limite a +-24 deg supprimerait les contacts chapes / leviers bas (.11 a -28, .10 a +28). Officiel : 28 deg.
- capot et soute : DECOUPE_CLOISON a droite jusqu'a x -8.0 pour y -25.6 a -22.4.
- geo.six_pans : 12 sommets inutilises ; fonte.maille : trou possible quand un triangle d'aire nulle est retire.
- finitions : blanc creme (235, 230, 224) pour les pieces de direction peintes.

## trappes (index 6, 19:33 ; 24 objets + 1 decor, 27 958 triangles / 28 000, conforme)
- K.BIELLE_PORTE : u = 2.4, v = 1.25 pour LES DEUX portes et MANIVELLE_X[-1] = -0.90 (essaye par l'atelier : supprime le contact de 0,20 in avec le verin a sortie 0 ; reste BIELLE_G/FERRURE_G 0,05). Remplace la proposition de l'atelier verin (u 3.2).
- K.FENTE_PORTE 1.80 -> 1.1 ; K.CHARNIERES -> ((0, .059), (.429, .501), (.880, .952)).
- K.x_charniere arriere 6.0 a 6.4 au lieu de 6.70 (coin bas arriere des portes 0,5 a 1,2 in trop bas, panneau plie 15 a 18 % trop haut).
- ferrure de bielle reelle vers a -64/-65, u 2.0, v .7-.8 (K : -69.3 / 1.8).
- phare/RENTREE : manque .15-.20 in de place a gauche, rentre.
- soute/capot : encoches dans le bord replie du puits pour les noeuds des charnieres (platine arriere jusqu'a a -85.87).
- placard de remorquage 2,75 x 2,05 in mesure sur la photo (tranche la question de la taille).
- camera 3l95vt a tourner de 2,8 / 1,6 / -1,4 deg ; images puits_ar_* et porte_g_ext_1820 etirees de 1,4237 en hauteur.
- rejouer les collisions avec bas et corps (modifies pendant son dernier calcul).
- Faiblesses a dire : coin arriere, bossages de ferrure trop hauts, relief du nid moins contraste, mastic trop net.
