# Module `escalier` : escalier de cabine, main courante, marchepied du pilote. Cible 38 000 triangles, maximum 45 000

Trois mécanismes repliables, atlas `D`. Lis `faits_portes.txt` faits 47 à 69 et 86 à 90, et la fin (séquences, pivots conseillés). Conversion `F.de_portes`. L'utilisateur a demandé expressément chaque porte « avec son escalier respectif », animé.

## 1. Escalier de cabine (groupes ESCALIER, ESC_MARCHE_MI, ESC_MARCHE_BAS, ESC_BARRES)
Modélise-le DÉPLIÉ, puis ramène chaque pièce à l'état rangé par `F.ferme("ESCALIER", cabine=1)` (et la rotation propre des marches).
- Axe sur le seuil : `F.AXES["ESCALIER"]`, de biais de 8° : e_w = (−sin 8°, 0, −cos 8°) le long de l'axe vers l'arrière, e_u = (cos 8°, 0, −sin 8°) vers l'extérieur. Rotation de 135° entre rangé et déplié.
- **Limons** : deux barres rectangulaires d'aluminium poli de 1,2 in environ, coudées : axe (21,1 ; −16,3 ; −210,6 au milieu), coude (26,2 ; −15,7), bouts (38,2 ; −29,9 ; −204,7) à l'avant et (36,0 ; −31,1 ; −219,6) à l'arrière ; partie droite 0,46 m, 50 à 54° sous l'horizontale ; largeur hors tout 15,9 in. Goussets triangulaires et plaques rectangulaires arrondies sur le seuil (dessus de la tôle de seuil : y −17,0), paliers noirs à deux vis, bague laiton à l'arrière ; tampon rond blanc au bout du limon arrière.
- **Palier** haut noir strié (10 rainures ou plus), dessus y ≈ −15,8, bord avant au coude (x 26,2), face avant ; bord arrière échancré autour de la gâche et des charnières.
- **Marche intermédiaire** : nez de (35,4 ; −25,5 ; −203,6) à (34,2 ; −25,9 ; −217,2), 14 à 16 stries, nez brillant à 4 vis. **Marche basse** : coin noir épais, nez (45,3 ; −35,0 ; −205) → (43,4 ; −35,2 ; −218,3), profonde de 8 in, large de 13,1 ; axes de ses équerres noires (36,1 ; −32,9 ; −203) → (36,2 ; −33,4 ; −216,5).
- **Contremarche** noire à trois trous ronds Ø 2,9 in au pas de 4,2, trou milieu (33,2 ; −28,8 ; −211,1), bas (36,9 ; −31,5 ; −204,1) → (37 ; −31,9 ; −216,5), haut (37,8 ; −27,9 ; −203).
- **Barres** polies minces (Ø 0,55) reliant les coins avant des deux marches (parallélogramme).
- Repli : les deux marches basculent, nez vers le haut, d'environ 125° jusqu'à s'appliquer sur la face avant des limons ; rangé, leur dessous garni (`garniture_noire`) fait face à la cabine, avec une tirette chromée en haut du panneau supérieur, coin avant. Patte de verrouillage trapézoïdale et poignée escamotable sur le limon avant (figure 7.3.12).
- **Rangé, tout tient dans** : a −200,4 à −219,6 ; y −17,6 à 8,2 ; x de 16,6 à `F.x_escalier(y, a)`. Points rangés calculés : coude avant (17,1 ; −13,1 ; −202,6), bout avant (18,7 ; 5,4 ; −202,0), bout arrière (17,6 ; 6,2 ; −217,0), axe marche basse (22,7 ; 5,9 ; −201,1). Si une pièce dépasse, dis-le avec la valeur.
- Placard rond « une personne » sur la dernière marche (manuel page pdf 90), petit placard blanc au bout arrière de la face du palier.
- Chronologie : `F.chrono("cabine", t)` : clés `escalier` puis `marches`.

## 2. Main courante (groupe RAMPE et ses biellettes RAMPE_BIELLE, RAMPE_BARRE, RAMPE_BRAS)
- Dans le plan du montant avant (a ≈ −197). Pivot (23,1 ; 9,4 ; −197,2), bague laiton, bras noir en col de cygne ; tube poli Ø 0,77, racine (25,6 ; 8,8 ; −197,0), bout libre arrondi (41,1 ; −2,6 ; −196,7), 34 à 36° sous l'horizontale ; repliée : tournée de 70° vers le bas le long du montant, bout en (18,0 ; −11,6 ; −196,8). `F.AXES["RAMPE"]`.
- Vis à fente sur le tube en (30,6 ; 6,1), biellette noire en U de 4,49 in jusqu'au pivot laiton (26,9 ; 3,5), barre plate de 2,68 in jusqu'au pivot fixe (24,65 ; 2,07) sur une platine noire à 5 vis (FUSELAGE), bras intérieur (22,1 ; 0,7). Dépliées, biellette et barre sont presque alignées (genouillère). Calcule les angles par intersection de deux cercles pour toutes les positions.
- Place repliée : a −195,9 à −198,6, y −13 à 10,5, x 16,6 à 24,0.

## 3. Marchepied de la porte pilote (groupes MP_HAUT, MP_BAS)
- Platine sur le seuil de la porte pilote (dessus du seuil y −11,4, bord intérieur x 19,5). Section haute : deux longerons polis usinés avec âme évidée, traverse noire au tiers supérieur, axes à tête dorée ; section basse plus large, longerons à l'extérieur des premiers, barreau bas poli.
- **Déplié** (photo `dh_escalier`, `dh_pilote`, pixels relevés sur N960DH) : dans le plan x = 25 : barre haute y −10,6, a −119,6 à −124,0 ; première articulation y −19,7, a −119,3 à −123,6 ; barreau bas y −29,6, a −121,6 à −126,8 (dans le plan x = 23 : a −120,4 à −124,9 en haut, −122,5 à −127,7 en bas). Il pend presque verticalement contre le flanc (la peau est à x 25,4 à y −10, puis rentre).
- **Relevé** : debout dans le seuil : longerons à a −120,85 et −125,25, y −9,8 à 0,4, x 20,9 à 22 ; la section basse est repliée sur la haute. Volume libre réservé : a −119,8 à −126,4, y −11,3 à 1,0, x 19,0 à 22,6.
- Mouvement : la section haute bascule vers l'extérieur par-dessus le seuil (clé `marchepied`), puis la basse se déplie (clé `echelle`), porte pilote déjà ouverte.

## Photos à ouvrir
`W/fuselage/vues_fus/` : ho_escalier, dh_escalier, ho_cabine, dh_cabine, dh_pilote, ho_pilote. `W/fuselage/recherche/portes/` : hahf_esc.jpg, h_esc.png, r_esc.png, n330kt_zV_cab.jpg, n330kt_ml.jpg, n330kt_ml_pil.jpg, v910_esc.jpg, v910_cote_esc.jpg, v910_marche.jpg, v910_seuil.jpg, v910_jambe.jpg, v910_cote_jambe.jpg, t960s_marche.jpg, snf960_marches.jpg, fly006_marche.jpg, e656_marche.jpg, e656_bas.jpg, e656_gauche.jpg, e656_haut.jpg, n964bl_46_pilote.jpg, ej7_pilote.jpg, A_escalier.png, A_detail12.png, B_marchepied.png, pg_611.png, p980_648.png, t980_pilote_z.jpg, rampe_rangee.jpg. `W/fuselage/recherche/structure/img/` : p657_escalier.png, esc_ain.png, esc_ain2.png, aopa_850stairs.jpg. `W/fuselage/recherche/photos/vues/` : hahf_marches.png, n960dh_marches.png, marches_haut.png, marches_bas.png, n2pd_marches.png, n2pd_rampe.png, n2pd_pied.png.
Comparer avec : `photos=ho_escalier,ho_cabine,dh_escalier,dh_cabine,dh_pilote` ; étapes intermédiaires `etat=cabine:.6`, `.7`, `.8`, `.9`.
