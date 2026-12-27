# Module `porte_pilote` : porte d'accès du pilote, encadrement, mécanisme. Cible 40 000 triangles, maximum 45 000

Côté gauche, devant l'aile ; s'ouvre vers l'avant de 119° sur deux charnières en col de cygne. Atlas `D` (extérieur, mécanisme), garniture `C`. Lis `faits_portes.txt` faits 70 à 86, 93, 98 et la fin (séquences). Conversion `F.de_portes`.

## 1. Porte (groupe PORTE_PILOTE)
- Tôle `F.panneau("pilote")` avec le trou `F.trou("vitre_pilote")` (la glace, son joint et ses cadres : module `vitrage`), finition `fuselage_ext`. Le contour tombe au pixel près sur la photo : ne le change pas.
- Chant noir avec une dizaine de fixations dorées, joint tubulaire gris clair sur la porte, épaisseur de porte 1,6 à 2,4 in.
- Garniture : haut clair, bas foncé ; long accoudoir ondulé avec tirette chromée dans une poche ; bouche d'air ronde à l'avant ; grille de haut-parleur ronde ; plaque de protection argentée en bas à l'avant ; poignée de maintien sur le montant oblique. Positions sur la porte (a ; y) : axe de poignée (−132,3 ; 6,0), bouton de déverrouillage (−124,4 ; 6,0), bouche d'air (−118,0 ; 5,6), accoudoir de (−118,8 ; 5,5) à (−140,6 ; −0,2), poche jusqu'à y −2,7, poignée de maintien (−124,8 ; 22,5) à (−129,1 ; 18,8), plaque (−118,0 ; 0,3) à (−125,1 ; −3,9).
- **Poignée extérieure** : cuvette polie en stade, a −131,7 à −139,5, y 4,9 à 6,9 ; levier poli, pivot à l'avant (arc PUSH), bout carré à a −137,8 ; serrure ronde (a −138,6) ; arc TURN TO OPEN à a −139,7, flèche vers le BAS : le levier tourne d'environ 104° vers le bas.
- **Poignée intérieure** : lame plate à bouts arrondis, face polie miroir, corps noir, bouton rond noir dans une cuvette ; arcs rouges PULL & TURN et HOLD TO UNLOCK.
- Quatre voyants : (a ; y) (−144,9 ; 24,0), (−130,2 ; 24,9), (−116,6 ; 15,6) Ø 0,63 in, et (−135,7 ; 4,8) Ø 1 in, repère vert.
- Anneau brillant au bord bas arrière (22,3 ; −2,5 ; −141,1) = raccord d'air, et son vis-à-vis sur le cadre.
- **Phare de givre** (éclaire le bord d'attaque de l'aile) dans la moitié basse de la porte : centre (26,0 ; −5,40 ; −128,43), 1,3 × 1,5 in, cuvette, verre (`verre_feu`, atlas V), lampe ; à déclarer dans `FEUX` (dir ≈ (0,75 ; −0,1 ; −0,65)).

## 2. Encadrement et charnières (groupe FUSELAGE sauf mention)
- **Charnières** : deux poches rectangulaires affleurantes dans la peau juste devant la porte. Haute : a −112,4 à −114,9, y 6,6 à 7,9, vis en (y ; a) 8,47/−112,71, 8,61/−114,11, 5,87/−113,03, 6,06/−114,43. Basse : a −113,45 à −115,8, y −3,6 à −4,8, vis −3,00/−113,75, −2,89/−115,13, −5,57/−113,91, −5,42/−115,28. Plaquette, fente sombre à l'avant, quatre vis affleurantes ; bras noirs en col de cygne (PORTE_PILOTE) qui entrent dans les poches. Axe `F.AXES["PORTE_PILOTE"]` : penché, le bord arrière descend de 4,7 in à l'ouverture. Les poches percent la peau : `trous_fus_porte_pilote.py` (carte theta0 = 85), en respectant ≥ 0,25 in de tôle entre la poche et le trou de porte ; si c'est impossible, fais-les en surépaisseur de 0,01 in posée sur la peau et dis-le.
- **Feuillure** : la baie nue est de 0 à 1,35 in à l'intérieur du contour de porte ; joint noir à lèvres multiples ; montants ; plaque triangulaire dorée à 4 vis, fente et axe sur le montant oblique ; réceptacles de pênes en (22,1 ; 25,8 ; −129,3) et (24,0 ; 18,1 ; −118,6), fente de pêne arrière (21,3 ; 23,1 ; −146,6), ferrure noire à 4 vis (24,4 ; 11,9 ; −146,1) ; petit voyant vert dans l'habillage du montant ; cordon vert tressé (retenue) de la fente du montant noir au chant de la porte (`F.etire` ou corde fixe si trop complexe : dis-le).
- Seuil plat à y −11,4, bord intérieur x 19,5, tôle vive ; il reçoit le marchepied (module `escalier`), volume libre a −119,8 à −126,4, y −11,3 à 1,0, x 19,0 à 22,6 : la garniture de porte doit laisser ce volume (x > 22,8 là).
- Collerette intérieure (contrat, section 7).

## 3. Mouvement
Groupes PP_LEVIER_EXT, PP_LEVIER_INT, PP_PENES ; chronologie `F.chrono("pilote", t)` : `poignee`, `porte`. Vérifie sur `dh_pilote`, `ho_pilote` que la porte ouverte tombe sur la photo : points calculés ouverts (26,8 ; 8,7 ; −112,0), arrière (55,9 ; 8,3 ; −98,2), bas (35,3 ; −13,0 ; −109,3), et que le bord avant ne traverse jamais la peau (à 0,05, 0,1, 0,2… de l'ouverture).

## Photos à ouvrir
`W/fuselage/vues_fus/` : hf_pilote, kt_pilote, ho_pilote, dh_pilote, us_avant. `W/fuselage/recherche/portes/` : hahf_pilote.jpg, n330kt_XF.jpg, n330kt_XF_grand.jpg, n330kt_ml_pil.jpg, n330kt_RX.jpg, n964bl_46_pilote.jpg, B_pilote_exterieur.png, B_pilote_ouverte.png, p980_648.png, usine_pil.jpg, t980_pilote_z.jpg, ej10_pilote.jpg, ej7_pilote.jpg, e656_vert.jpg, e656_haut.jpg, plac_087.png, plac_088.png, off_pil.jpg. `W/fuselage/recherche/structure/img/` : hls_vyb.png, hls_vyb_d.png, hls_vyb_g.png, poignee_porte_pilote.png, v_pilote_7tc.png, v_pilote_ain.png. `W/fuselage/recherche/photos/vues/` : hahf_pilote.png, n960dh_pilote.png. `W/fuselage/recherche/trappes/ph/` : icelight.jpg.
Comparer avec : `photos=hf_pilote,kt_pilote` (fermée), `ho_pilote,dh_pilote` (ouverte), `us_avant` (baie nue).
