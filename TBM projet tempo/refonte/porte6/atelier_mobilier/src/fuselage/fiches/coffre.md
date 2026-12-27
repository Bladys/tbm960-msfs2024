# Module `coffre` : coffre avant et sa porte, prise de parc (GPU) et sa trappe, panneau du filtre à carburant. Cible 42 000 triangles, maximum 50 000

Atlas `D` ; intérieur du compartiment `densite` 0,5 à 0,7. Lis `faits_trappes.txt` faits 5 à 41 (coffre, panneau droit, filtre, GPU), 77 et la fin (mouvements), et `faits_manuel.txt` (placards 5 et 17).

## 1. Porte du coffre (groupe PORTE_SOUTE)
- Tôle `F.panneau("soute")`, `fuselage_ext`, sans vis ni ouïe apparente. Charnière à piano en haut : baguette de (24,79 ; 8,25 ; −79,69) à (25,41 ; 7,95 ; −89,88), haute de 0,4 in ; axe `F.AXES["PORTE_SOUTE"]`, ouverture 115° vers le haut.
- **Deux loquets affleurants** en métal vif, horizontaux, en miroir : avant a −76,95 à −79,0, y −8,9 à −9,5 ; arrière a −88,26 à −90,25, y −9,2 à −9,9 ; levier long côté bord de porte, gâchette courte côté intérieur ; mouvement : la gâchette s'enfonce, le levier pivote de 70° autour de son bout extérieur (groupes SOUTE_LOQUET_AV, SOUTE_LOQUET_AR, étape `loquets`). Barillet de clé saillant (25,59 ; −9,46 ; −87,19), Ø 0,79.
- Face intérieure : doublure plate noire feutrée (`feutre` ou `moquette`), joint boudin gris tout autour, deux pênes sortant des chants, étiquette blanche de quatre lignes près de la charnière (51 × 17 mm, texte illisible sur les photos : dessine quatre lignes grises sans texte inventé et dis-le).
- **Compas à gaz** noir côté AVANT : rotule haute sur la porte à 80 mm du bord avant et 60 mm de la charnière (support en tôle claire), rotule basse juste derrière la lèvre avant du cadre, 0,30 m sous le bord haut ; entraxe 0,23 m fermé, 0,32 m ouvert ; corps Ø 0,63 en haut, tige Ø 0,24 en bas. Groupes SOUTE_VERIN_CORPS (porte), SOUTE_VERIN_TIGE (cadre), `F.vise`.

## 2. Compartiment (groupe FUSELAGE), de a −75,8 (cloison pare-feu) à −94,4 (cloison étanche)
- **Cadre d'ouverture** : lèvre épaisse claire et arrondie (`cadre_porte_gris`), passage libre 0,37 × 0,51 m ; feuillure ; éclairage rectangulaire 3,5 × 0,7 in sous le haut du cadre à 47 % de la largeur (atlas `L` pour le diffuseur, `FEUX`), petit poussoir sombre à 76 %.
- Parois garnies de moquette gris moucheté ; plafond : tablette de tôle claire à deux zones perforées et ouvertures sombres, connecteurs blancs visibles au-dessus (coffret électrique) ; paroi arrière blanche avec bande de feutre et panneau noir à tamis (version ancienne : à ton choix, sobre) ; coffret vertical crème à étiquette noire sur la paroi avant.
- Plancher au-dessus du **caisson du puits de train** (|x| ≤ 7,6, y ≤ −8,8, a −73 à −92,2) : bosse centrale carénée, côtés plus bas (y ≈ −12,4), anneaux d'arrimage et deux sangles.
- Rangé dedans : **barre de remorquage rouge** en travers de la paroi avant (fourche à axes, goupille en T avec cordelette), housses rouges pliées au fond, verrou de commandes.
- Côté droit : paroi opaque derrière le panneau vissé (peau `panneau_droit`), à x ≈ −20.
- Placard 5 (50 kg – 110 lbs) sur le cadre : texte exact page pdf 83.

## 3. Prise de parc (sur le CAPOT, flanc gauche bas, a −68,5 à −73,1)
- Contour de la trappe sur la peau du capot : a −68,5 à −73,05, du bord haut (y ≈ −17,9) jusqu'à 6,6 in plus bas le long de la peau (elle tourne vers le ventre), coins hauts arrondis de 0,7 in ; **charnière sur le bord BAS** (près de la ligne de ventre), s'ouvre vers le dehors et pend, ≈ 180°. La peau du capot : `pieces_capot.py` (`pt(s, l, c, d)`, `ny`, `normale`, `s = −3,85 − a`) ; à a −73,15 elle rejoint la surface S. Attention : l'épaisseur de tôle du capot est 0,14 in. Écris `GPU_TROU` = liste de points (x, y, a) du contour + 0,035 : l'intégrateur percera le capot.
- Repères relevés : loquet vertical brillant centré près du bord haut (a −71,2 ; y −19,8) ; plaque 17 sur le capot juste au-dessus : a −69,1 à −73,6, y −16,8 à −18,5 (cinq lignes, fait 35, blanc sur fond noir) ; étiquette de 80 mm sous le loquet.
- Groupes GPU_TRAPPE, GPU_LOQUET (étapes `loquet`, `porte` de `gpu`). Face intérieure sombre, boîtier de loquet clair, étiquette, bande orange-brun.
- Baie : tôlerie, support, **prise MS3506** : embase 38,1 × 114,3 × 12,7 mm, deux broches Ø 11,1 × 49 mm et une Ø 7,9 × 19 mm au pas de 25,4 mm, corps olive ovale en haut arrière de la baie, tourné vers l'extérieur et le bas ; connecteur du chargeur avec son capuchon à chaînette ; attention au caisson du train et à la jambe : reste à |x| > 9.
- **Câble de parc branché** (objets `GPU_CABLE_…`, groupe FUSELAGE, affichés seulement quand le GPU est connecté) : fiche caoutchouc olive à poignée rouge, câble noir Ø 1,1 qui descend en courbe jusqu'au sol (y ≈ −53) et s'éloigne de 40 in vers la gauche et l'avant.

## 4. Filtre à carburant (ventre gauche, juste sous le coffre)
- Panneau a −81 à −93,5, sous le joint y −15,3 : six vis brillantes affleurantes au bord haut (pas 2,1 in), 3 à 4 devant, 1 à 2 derrière (joint en `LIGNES`, vis réelles). Dedans une petite porte miroir en forme de maison (2,4 × 4 in, haut triangulaire) avec sa fixation papillon noire en sablier, l'anneau de purge sombre juste dessous, et un poussoir rond.

## Photos à ouvrir
`W/fuselage/vues_fus/` : hf_av, kt_av, ho_soute. `W/fuselage/recherche/trappes/ph/` : bas1_door.jpg, bas20_comp.jpg, bas20_door.jpg, bas20_latch.jpg, bas20_strut.jpg, bas14_latch.jpg, bas21_gpu.jpg, f1_strut.jpg, f1_top.jpg, g_f1.jpg, g_door_top.jpg, g_door_bot.jpg, g_900air_door.jpg, g_gpu651.jpg, g_gpu900.jpg, g_850_gpu.jpg, eb554_bag.jpg, eb554_gpu.jpg, eb651_bag.jpg, eb651_gpu.jpg, g_fuel900.jpg, kt_bagdoor.jpg, lc_kt_bag.png, icelight.jpg. `W/fuselage/recherche/structure/img/` : ms3506_1.png, ms3506_2.png, f_gpu.png, tbm900_porte_nue.jpg. `W/fuselage/recherche/photos/vues/` : gpu.png, gpu2.png, hahf_soute.png. `W/fuselage/recherche/videos/stills/` : LVYd.jpg, LVY1.jpg, g_LVYd_bag.jpg, sh_bag_main.jpg, sh_main_bag.jpg.
Comparer avec : `photos=hf_av,kt_av` (fermé), vue libre du coffre ouvert sous l'angle de LVYd.jpg, `etat=soute:1,gpu:1`.
