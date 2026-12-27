# DEFAUTS

## 1. [mecavolet, grave] 
- **quoi** : Les trois carénages MOBILES des volets sont ouverts à l'arrière : de derrière on voit un trou noir avec le rail dedans, alors que l'avion a une poupe fermée et arrondie. Bouts arrière de MVOLET_CARENAGE_MOBILE_I (x 31,0 à 35,3, a -195,9), _C (x 110,1 à 114,5, a -189,9), _E (x 197,3 à 201,6, a -182,2). Se voit sur cc/cc_q_n2pd_cul.jpg (moitié droite), cc/cc_r_n2pd_rac.jpg (rendu, px 730-890 x 1150-1390), vues/S_railc_v34.png et vues/S_raile_v34.png. Toutes les images citées dans ce rapport sont dans C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/.
- **preuve** : Photo N2PD prise exactement de l'arrière (zoom/f_n2pd_cul6.png, zoom/f_cul_i.jpg) : surface claire continue, les deux flancs se rejoignent sur une arête verticale arrondie d'environ 0,35 in, le dessus du débord est fermé et éclairé, aucun trou. TBM 960 N961PG et TBM 700 XO125 (zoom/f_plan_carenages.jpg) : la poupe renvoie un bandeau blanc continu de 1,3 à 1,4 in vu de côté. Mesure : tirs vers l'avant depuis l'arrière, 63 sur 81 (I), 59 sur 81 (C) et 50 sur 81 (E) traversent le carénage sans rien toucher.
- **remede** : Fermer chaque moitié mobile par une poupe : sur les 2,5 derniers pouces (±0,7) les deux flancs convergent en plan (demi-ellipse) vers un bord arrière arrondi de 0,35 in de large. Garder le bord oblique (relevé F-HAHF : 1,8 à 2,2 in d'avancée sur 3,2 in de haut), coins R 0,3 à 0,5 in, et fermer le dessus du débord derrière le bord de fuite. La bouche AVANT reste ouverte (photo XI/103). Contrôle : 0 tir traversant.

## 2. [peau, grave] 
- **quoi** : Bande antidérapante AILE_MARCHE trouée d'une tache blanche : la peau de l'extrados passe au travers sur environ 10 in2, x 30,9 à 37,6, a -134,8 à -133,0. Se voit sur vues/g_marche.png px (232-509, 456-618), vues/DESSUS.png px (78-120, 705-717), vues/S_voletH_v34.png px (1055-1098, 268-273) et cc/cc_p_dga_g.jpg.
- **preuve** : Tirs verticaux au pas de 0,25 in : AILE_EXTRADOS est au-dessus de la bande en 164 points sur 3 088, débord maximal 0,026 in, alors que la hauteur médiane de la bande n'est que de 0,028 in. Photo DGA1372 (zoom/dga_marche.jpg) : noir uniforme.
- **remede** : Tirer la bande des faces mêmes de l'extrados, décalées de 0,03 in suivant la normale, avec des rangées de 0,75 in au plus entre a -132,5 et -137. Contrôle : 0 point où la peau dépasse.

## 3. [mecavolet, moyen] 
- **quoi** : Les six demi-carénages sont à pans : sections en ligne brisée, nez des moitiés fixes coupé par un méplat, lèvre épaisse d'environ 0,2 in et coin bas à angle vif. x 34,5, 113,7 et 201,2, a -156 à -196. Se voit sur cc/cc_q_n2pd_cul.jpg, cc/cc_r_n2pd_rac.jpg, cc/cc_q_n755_e.jpg, vues/r_plfix_e.png px (425-450, 330-365), vues/g_jack.png.
- **preuve** : Coupes mesurées, angle entre pans : MOBILE_C à a -182, 39/33/32/27/18 degrés ; MOBILE_I à a -188, 43/34/31/26 ; MOBILE_E à a -175, 39/36/26/22 ; FIXE_C à a -169, 34/33/33/31. Photos N2PD, N755JG, F-HAHF, F-HEGM et capot démonté T700A5755078001 (recherche/volets_documents/caches_charniere_centrale.jpg) : surface lisse, nez en pointe arrondie, tranche d'environ 0,1 in.
- **remede** : 24 à 32 segments par section (8 degrés par pan au plus), normales lissées ; nez resserré sur 4 à 5 anneaux jusqu'à une pointe R 0,2 à 0,3 in ; tranche 0,08 à 0,10 in ; coins R 0,5 à 0,8 in.

## 4. [volet, moyen] 
- **quoi** : Volets rentrés, jour noir triangulaire entre le bout intérieur du volet et le karman : 0,6 à 1 in vers a -185, nul au bord de fuite, avec un trou noir dans la joue. x 29,7 à 31, a -182 à -196. Se voit sur cc/cc_r_n2pd_rac.jpg (rendu, px 905-990 x 975-1165), cc/cc_q_dga_rac.jpg px (905-1060, 800-950), vues/g_vint.png px (795-1060, 325-950), vues/S_dessous_t1.png px (22-34, 610-725).
- **preuve** : Photo N2PD (cc/cc_r_n2pd_rac.jpg, haut) : le volet affleure le karman avec un simple trait fin, et un joint de corde le coupe à environ 3,2 in du karman (x 33,5). Le modèle a le jour mais pas ce joint. Peut-être déjà entre les mains du correcteur « volets » (karman.npz).
- **remede** : Prolonger le bout du volet jusqu'à 0,08 à 0,12 in du karman sur toute la corde, joue pleine, et tracer le joint de tôle à x 33,5 (±0,3).

## 5. [puits, moyen] 
- **quoi** : Avion posé (amorti 0,8), la porte basse et ses attaches sont environ 1 in trop bas sur la fourche : elle dépasse trop sous la porte de jambe et sa lèvre haute s'arrête sous l'épaule de la fourche au lieu de la rejoindre. PORTE_BASSE_*, PORTE_ATTACHES, PORTE_FERRURE, x 82, a -153 à -171. Se voit sur cc/cc_retro2.jpg, cc/cc_r_n2pd_jam.jpg (rendu, px 1250-1325 x 695-1320), cc/cc_q_eb_porte.jpg, cc/cc_retro3.jpg.
- **preuve** : Photo officielle Daher retrofit_trappe_basse_2, caméra recalculée sur 10 à 13 points communs de la jambe et de la roue (écart moyen 5 à 7 px, 35 px par pouce) : les six points de la porte tombent 23 à 38 px trop bas ; trois calages donnent +0,76, +0,84 et +0,84 in (coin bas avant 1,1, lèvre haute 1,0, attaches 0,7). N2PD, rapporté à l'étiquette de la fourche : lèvre haute 37 px, soit 1,0 in trop bas. F-HAHF EB237554 : 1,7 in de dépassement sous la porte de jambe contre 3,4. Relevé D-FBNV jambe détendue : coin bas avant à y -55,8, modèle -56,9 ; le coin arrière (-56,7) y est juste.
- **remede** : Remonter porte basse, joint, vis, attaches et ferrure de 0,9 in (±0,2) sur la fourche, plutôt plus à l'avant (coin avant à y -55,8 jambe détendue) qu'à l'arrière. Train rentré, le bord droit passe alors de x 34,35/37,0 à environ 35,2/37,9 (photos : 35,0 à 36,5, à ±0,6 à 1 in) et le col glisse sous la porte de jambe, qui recouvre bien la basse sur l'avion : revérifier ensuite le croissant et le joint.

## 6. [jambe, moyen] 
- **quoi** : Épaule de la fourche trop carrée : le dessus est plat jusqu'au coin extérieur puis tombe d'un coup, alors que la vraie épaule descend en biais depuis le collier. JAMBE_FOURCHE, x 77 à 81, a -163 à -157, y -38,2 jambe détendue. Se voit sur zoom/f_epaule.jpg (colonne de droite, px 1235-1560 x 60-170 et px 1075-1300 x 980-1020), cc/cc_r_n2pd_jam.jpg et cc/cc_dahere.jpg.
- **preuve** : Mesure : dessus à y -38,21 de x 76 à 78, puis seulement -38,88 à x 80,5, soit 0,67 in de chute. Photo N2PD avec la même caméra : arête en pente de 28 à 33 degrés contre 13 au rendu, coin extérieur 43 px (1,1 in) plus bas que celui du modèle. Photo officielle Daher de la trappe basse (train droit, vue non calibrée) : même pente, environ 40 degrés contre 6.
- **remede** : Faire descendre le dessus en biais de (x 77,6, y -38,2) à (x 80,9, y -40,2) (±0,3), soit environ 30 degrés, avec des raccords R 0,4 à 0,5 in aux deux bouts ; dessous et flancs inchangés. Reposer dessus la bride du flexible (JAMBE_FLEXIBLE_FOURCHE).

## 7. [volet, moyen] 
- **quoi** : Déperditeur du volet réduit à un bout de tube noir à face plate, qui ne dépasse pas du bord de fuite : VOLET_MECHE, x 192,0 à 192,4, a -179,9 à -182,4, long de 2,5 in, diamètre 0,24 in. Aucune pointe dorée visible, bien que la matière jaune_vif soit dans l'objet (pointe sans doute retournée dans le tube). Se voit sur vues/q_meche_v.png, vues/S_raile_v34.png px (315-385, 505-585), cc/cc_q_eb_care.jpg (rendu, px 1213-1300 x 838-875).
- **preuve** : faits_equipements.txt l. 58-59 : Chelton 2-5SCY des volets, 165 mm avec embase. F-HAHF EB237554 px (2245-2277, 1284-1304) et N961PG (zoom/pl_divers.jpg) : fouet fin noir à pointe claire qui dépasse derrière le volet. La mèche d'aileron du modèle (6,3 in, pointe dorée) est juste.
- **remede** : Reprendre celle de l'aileron : 6,5 in en tout, fouet diamètre 0,10 à 0,12 in, pointe dorée 0,3 in, embase dessous à 0,4 in devant le bord de fuite, 5 à 5,5 in dehors, x 191,3.

## 8. [puits, moyen] 
- **quoi** : Bande noire de 0,35 à 0,4 in tout le long du bord haut de la porte basse, sur la face extérieure peinte. Se voit sur vues/r_porteb_n.png px (735-882, 322-372), vues/g_porteb2.png px (757-822, 350-372), cc/cc_q_eb_porte.jpg (rendu, px 1675-1717 x 625-640), cc/cc_r_n2pd_jam.jpg (rendu, px 1272-1315 x 695-730).
- **preuve** : PORTE_BASSE_JOINT (matière joint_noir) passe 0,012 in devant le panneau : à a -168, y -40,55 à -40,90, x 81,62 contre 81,61. Photos F-HAHF, N2PD et retro3 : la couleur de la porte va jusqu'au bord.
- **remede** : Ne garder le joint que sur la tranche (0,06 in visible au plus), ou le rentrer d'au moins 0,03 in derrière la face extérieure.

## 9. [peau, moyen] 
- **quoi** : Train rentré, la découpe de l'intrados autour des portes est en gros pans alors que la porte est arrondie finement : coins noirs jusqu'à 0,2 à 0,3 in. Se voit sur vues/q_ferme_h.png px (120-220, 115-245) et (570-630, 190-275), vues/q_ferme_b.png px (72-85, 320-410) et (250-290, 60-92), vues/S_puits_t1.png px (915-935, 222-245), (1000-1015, 210-225), (145-205, 465-512).
- **preuve** : Mesure des contours : coins de la peau en 4 ou 5 segments de 1,7 à 2,2 in, 25 à 35 degrés chacun ; portes à 7 à 14 degrés par segment. Photos XO125 au RIAT et Sirocco (zoom/pl_puits_ferme.jpg) : coins ronds, trait d'épaisseur régulière.
- **remede** : Découper l'ouverture avec le contour même des portes, décalé de 0,06 à 0,08 in, à 8 à 10 degrés par segment au plus.

## 10. [saumon, moyen] 
- **quoi** : Contour de la glace des feux en amande anguleuse : bout extérieur pointu (x 245,1, y 4,7, a -143,3) et coin vif en bas côté intérieur (x 234,8 à 236,3, y 1,8 à 2,6, a -133,5 à -136,8). Se voit sur vues/g_lent_face.png px (155, 668) et (1080, 420), vues/D_feux.png px (335, 668) et (1232, 440), cc/cc_lent43.jpg.
- **preuve** : Mesure : 31 degrés en un seul sommet au bout extérieur, rayon environ 0,85 in ; sommets de 16 à 23 degrés au coin bas ; 67 sommets en tout. Photos F-HAHF et N961PG (zoom/pl_lampes.jpg) : œuf lisse, bout extérieur rond en D.
- **remede** : Rayon environ 1,6 in au bout extérieur, au moins 1 in au coin bas intérieur, 8 degrés par sommet au plus (110 sommets ou davantage) ; refaire ensemble SAUMON_CADRE, SAUMON_GLACE et le compartiment.

## 11. [equipement, moyen] 
- **quoi** : Silhouette du radôme à pans sur le ciel : cassures visibles sur l'ogive, a -113,9 à -116,3 dessus et -114,6 à -116,0 dessous (x 178). Se voit sur vues/g_radome.png, cc/cc_p_hegm.jpg, cc/cc_p_n850.jpg.
- **preuve** : Mesure : 48 segments autour (7,5 degrés par pan) et cassures de 11 à 14 degrés dans le profil en long. Photo F-HEGM (zoom/hegm_radome.jpg) : contour parfaitement lisse.
- **remede** : Au moins 24 anneaux en répartition cosinus sur l'ogive (5 degrés par pan au plus), 64 segments autour, normales lissées.

## 12. [equipement, moyen] 
- **quoi** : Purges de carburant plates : EQ_PURGE_EXT (x 81,7 à 84,3, a -162,3 à -164,9) et EQ_PURGE_INT (x 31,0 à 33,5, a -139,2 à -141,8) n'ont qu'un centre bronze à croix qui affleure un gros disque noir. Se voit sur vues/q_ferme_h.png px (578-646, 50-118), cc/cc_retro3.jpg (rendu, px 1450-1528 x 155-188), cc/cc_dahere.jpg (rendu, px 765-840 x 205-230).
- **preuve** : Hauteur totale mesurée 0,37 à 0,41 in, pente de la peau comprise. Photos officielles Daher zoom/dahere_portes.jpg px (45-125, 230-262) et zoom/retro3_portes.jpg px (585-625, 100-125) : corps hexagonal bronze qui sort de 0,4 à 0,5 in sous un disque mince ; aucun texte lisible à côté, alors que le modèle porte FUEL DRAIN.
- **remede** : Ajouter un six-pans bronze de 1,1 à 1,3 in sur plats, saillie 0,45 in, sous un disque de 2,5 in épais de 0,05 in environ ; supprimer l'étiquette ou la rendre très discrète.

## 13. [gauchissement, mineur] 
- **quoi** : Ailerons au neutre, le spoiler est presque affleurant : on ne voit qu'un trait pâle de 2 px là où la photo montre une bande sombre. SPOILER_PLAQUE, bord arrière x 148,7 à 196,4, a -167,6 à -169,8. Se voit sur cc/cc_dga_spoiler3.jpg (photo en haut à gauche, neutre à droite, aileron +3 et +5 dessous) et cc/cc_q_dga_spo.jpg.
- **preuve** : Bord arrière mesuré à +0,117 à +0,127 in au-dessus de la peau. Photo DGA1372 : ouverture sombre d'environ 0,35 à 0,45 in ; le modèle l'imite entre aileron +2 (0,22 in de plus) et +3 degrés (0,43 in). Manuel TBM 960 p. 318 : au neutre les spoilers sont légèrement sortis, sans valeur. Réserve : l'angle d'aileron de cette photo n'est pas connu.
- **remede** : Porter le bord arrière à 0,25 in (±0,08) au neutre, soit environ 2,5 à 3 degrés sur une corde de 3,1 in, avec tranche et dessous gris foncé.

## 14. [gauchissement, mineur] 
- **quoi** : Joint avant de l'aileron sur l'extrados trop fin et trop pâle, x 201 à 240, a -165 à -167. Se voit sur cc/cc_dga_spoiler3.jpg, cc/cc_q_dga_spo.jpg et vues/q_ail_j.png.
- **preuve** : Jour mesuré 0,14 à 0,18 in, marche -0,11 in, fond blanc. Photo DGA1372 : trait noir net d'environ 3 px, deux à trois fois plus épais qu'au rendu à la même échelle, soit environ 0,3 in.
- **remede** : Jour de 0,28 à 0,32 in, nez d'aileron et fond de fente en gris très foncé.

## 15. [saumon, mineur] 
- **quoi** : Verre des feux sans reflet : la glace se lit comme un trou noir. Se voit sur cc/cc_lent43.jpg, vues/q_lent43.png et vues/D_bout.png.
- **preuve** : La matière verre_feu a un Alpha de 0,16 dans le Principled, qui réduit aussi le reflet à 16 %. Photo F-HAHF EB237554 (zoom/eb554_lent.jpg) : large reflet laiteux sur la moitié intérieure.
- **remede** : Transmission 1 avec indice 1,5, ou mélange de Fresnel qui garde le reflet entier ; rugosité 0,02 à 0,04 ; dans le jeu, matière verre avec réflexion.

## 16. [mecavolet, mineur] 
- **quoi** : Autocollant JACKING POINT : plaque beige opaque bien visible et pictogramme trop petit, corps séparé des jambes. ETIQUETTE_MV_JACKING_POINT, x 113, y -15,3 à -17,4, a -167,3 à -169,7. Se voit sur vues/g_jack.png, cc/cc_q_eb_care.jpg (rendu, px 140-210 x 1022-1082) et cc/cc_p_hegm.jpg.
- **preuve** : Mesure : plaque 2,33 x 2,04 in, pictogramme 1,33 in. Capot réel T700A5755078001 (recherche/volets_documents/caches_charniere_centrale.jpg) : film transparent de 63 x 70 mm au contour à peine visible, symbole jaune-orangé plein et d'un seul tenant de 47 x 52 mm. F-HEGM (zoom/hegm_jack.jpg) et F-HAHF : aucun fond visible.
- **remede** : Fond transparent, pictogramme d'un seul tenant de 1,85 x 2,05 in, jaune-orangé (environ #C8901E), texte fin et discret.

## 17. [mecavolet, mineur] 
- **quoi** : Vis des carénages de volet blanches à petite croix noire, donc presque invisibles de loin ; leur position est juste. Six demi-carénages. Se voit sur vues/r_plfix_e.png, cc/cc_r_n2pd_rac.jpg (rendu, px 612-700 x 1160-1185) et cc/cc_q_eb_care.jpg.
- **preuve** : N961PG et XI/103 (zoom/f_plan_carenages.jpg), F-HAHF (cc/cc_q_eb_care.jpg, photo px (437, 335), (542, 335), (725, 335)) : disques gris-brun sombres d'environ 0,6 in. Capot démonté : cuvette de 17 mm, trou de 11 mm.
- **remede** : Cuvette ronde diamètre 0,6 à 0,67 in gris-brun foncé, tête diamètre 0,36 à 0,40 in bronze sombre légèrement en creux.

## 18. [peau, mineur] 
- **quoi** : Vis des boudins et des trappes rondes mal dessinées : coupelles de boudin presque blanches, bombées, à 12 pans ; vis des trappes rondes à 7 pans et cercle de trappe en segments de 0,65 in. Se voit sur vues/g_marche.png, vues/g_boud_h.png, cc/cc_p_hegm.jpg et vues/r_plaque.png px (700-1095, 30-335).
- **preuve** : Photo F-HEGM (zoom/hegm_boudin.jpg) : coupelle gris mat foncé avec tête bronze encastrée. Sur vues/r_plaque.png, les heptagones et les cassures d'environ 10 degrés du cercle se comptent à l'œil.
- **remede** : Boudins : coupelle concave diamètre 15 mm, albédo 0,20 à 0,25, tête bronze diamètre 8 mm, au moins 20 segments. Trappes rondes : cercle à 72 segments ou plus, vis à 12 pans ou plus.

## 19. [peau, mineur] 
- **quoi** : Il manque le contour du panneau fixe arrière au bout extérieur du spoiler : marche de tôle de (x 196,3, a -163,8) à (199,3, -163,1) puis jusqu'à (200,4, -167,4), à ±0,5 in. Se voit sur cc/cc_dga_spoiler3.jpg (photo, px 500-690 x 228-495 ; rien au rendu).
- **preuve** : Photo DGA1372, cc/cc_q_dga_spo.jpg px (185-245, 365-432) et zoom/pl_spoiler2.jpg : arête claire continue du spoiler jusqu'au coin de l'aileron.
- **remede** : Ajouter une marche de tôle ou un joint de 0,03 à 0,04 in suivant ces trois points.

## 20. [peau, mineur] 
- **quoi** : Logement du spoiler blanc pur quand le spoiler est levé : AILE_FOND_SPOILER, AILE_JOUE_SPOILER_I et _E, AILE_LEVRE_SPOILER, x 146,6 à 196,5, a -163,8 à -172,3. Se voit sur vues/q_ouie_b.png px (95-960, 425-470), vues/g_ouie15.png et vues/S_ail_p15.png.
- **preuve** : Les quatre objets portent la matière aile_int_blanc. Photo N2PD spoiler levé (zoom/pl_spoiler2.jpg) : bande gris sombre ; N101NX : métal terni à rivets.
- **remede** : Apprêt gris ou aluminium terni, albédo 0,15 à 0,25, un peu plus sombre au fond.

## 21. [gauchissement, mineur] 
- **quoi** : La trappe sous l'aileron gauche s'enfonce dans la peau du côté extérieur : son contour disparaît sur tout un bord et ses vis se confondent avec le blanc. AILERON_TRAPPE, x 201,6 à 207,3, a -164,4 à -170,3, bord vers x 207. Se voit sur vues/r_opercule.png, entre px (550, 125) et (845, 490), et vues/S_ailb_p15.png px (880-1025, 590-705).
- **preuve** : Rendu rapproché vues/r_opercule.png : trois côtés nets, le quatrième effacé. Photo XO125 (recherche/volets_photos/avions/g_XO125_externe.png) : contour et vis sombres visibles tout autour.
- **remede** : Tirer la trappe des faces de l'aileron, décalées de 0,02 in suivant la normale sur les quatre côtés ; vis en gris-bronze, diamètre 0,3 in environ.

## 22. [puits, mineur] 
- **quoi** : Bourrelets intérieurs des deux portes trop plats : simple bande à peine visible le long du bord avant, là où l'avion a un gros bord rembourré. Se voit sur cc/cc_retro2.jpg (rendu, px 1290-1480 x 75-1115 et 1215-1365 x 700-1245).
- **preuve** : Photo officielle Daher (cc/cc_retro2.jpg, gauche, 34 px par pouce) : bourrelet arrondi de 1,3 à 1,4 in de large le long de tout le bord avant des deux portes et chanfrein en bas ; faits_train_puits.txt l. 29 donne 40 à 50 mm.
- **remede** : Relief de 0,25 à 0,3 in, largeur 1,35 in (jusqu'à 1,6 sur la porte de jambe), bords R 0,15 in, chanfrein sur le bord bas.

## 23. [puits, mineur] 
- **quoi** : Finitions de la porte basse : ses huit vis sont enfoncées de travers, seuls des croissants sortent ; et le col arrière rentre en encoche au lieu de partir en biais. Se voit sur vues/q_ferme_b.png px (258, 295), (398, 342), (255, 370), (385, 420), vues/g_roue_bas.png, vues/r_porteb_n.png px (855-895, 460-600), cc/cc_q_eb_porte.jpg (rendu, px 1708-1720 x 625-725).
- **preuve** : Saillie mesurée des vis : -0,050 à +0,007 in. Relevé D-FBNV : quatre paires nettes. Photo F-HAHF : bord oblique vers l'arrière puis épaulement d'environ 0,8 in puis rond, px (718, 548) à (740, 665).
- **remede** : Orienter chaque vis sur la normale locale, saillie constante 0,005 à 0,01 in. Redessiner le col suivant F-HAHF (biais, épaulement 0,8 in, rond), à 8 degrés par segment au plus, en accord avec l'encoche de la peau.

## 24. [gauchissement, mineur] 
- **quoi** : Ligne de charnière du compensateur en escalier et de teinte changeante sur le dessus, x 201 à 240, a -175 à -178. Se voit sur vues/q_tab_h.png px (0-420, 550-618) et vues/g_meche.png px (0-1200, 135-170).
- **preuve** : Sur vues/q_tab_h.png le trait change d'épaisseur et de couleur à chaque division d'envergure. Photo DGA1372 et faits_ailerons.txt l. 24 : trait fin, sombre et continu.
- **remede** : Mêmes divisions en envergure pour l'aileron et le compensateur, jour constant de 0,05 à 0,06 in, fond sombre.

## 25. [jambe, mineur] 
- **quoi** : Flexible de frein plié en V à angle vif au bas de sa boucle quand l'amortisseur s'enfonce à 0,95, devant la fourche. Se voit sur cc/cc_dahere.jpg (rendu, px 990 x 685) et zoom/f_epaule.jpg px (1420, 1310). À l'amorti normal de l'avion posé (0,8) la courbe est bonne.
- **preuve** : Comparaison des deux états : vues/r_dahere.png (0,95) montre l'angle vif, vues/q_dahere.png (0,8) une courbe douce conforme à la photo officielle (cc/cc_retro2.jpg).
- **remede** : Garder un rayon d'au moins 1,2 in entre 0,8 et 1 : un os ou un point de courbe de plus au bas de la boucle, qui s'écarte vers l'avant au lieu de descendre.

# bon
- Forme en plan, joints, encoche en L du spoiler, bouchon, cloison, nacelle et marche aux mêmes places que sur DGA1372 (cc/cc_p_dga_g.jpg).
- Nacelle radar, cloison et bouts de boudin en accord avec F-HEGM et N850BN (cc/cc_p_hegm.jpg, cc/cc_p_n850.jpg), hors facettes signalées.
- Volets à 34 degrés : angle du volet, plaque de rail percée, écart des demi-carénages et place des vis en accord avec N755JG (cc/cc_q_n755_e.jpg) ; décrochement du volet à l'emplanture comme sur DGA1372.
- Winglet en accord avec N694PB ; bloc de feux avec sa barrette striée, rouge à gauche et vert à droite ; logo TBM 960 ; déperditeurs de winglet et d'aileron justes (6,3 in, pointe dorée).
- Train principal face à la photo officielle Daher (cc/cc_retro2.jpg, amorti 0,8) : fût, compas, boucle du flexible avec son collier blanc, embout bleu et jaune, bielle de porte, chrome, roue avec repère rouge et bouchon de valve jaune, quatre rainures du pneu.
- Porte de jambe : contour, courbe en S et décrochement à mi-hauteur comme sur F-HAHF et retro3. Portes fermées : croissant ouvert côté fuselage comme sur Sirocco et OE-EKZ, ce n'est pas un défaut.
- Pitot, anneau d'arrimage, sonde de température, mises à l'air, drains et quatorze trappes rondes présents et à leur place ; plaque de l'avertisseur de décrochage de bonne forme.
- Spoiler levé : bras de charnière, découpe noire et trous comme sur N2PD. Le rectangle noir au milieu du dessous existe sur l'avion.
- Aile droite : pas de nacelle, plaque de l'avertisseur, bande fixe rivetée sur l'aileron, feu vert.
- Mouvements regardés à +15 et -20 d'aileron, compensateur 14, volets 10 et 34, train à mi-course et rentré : aucune pièce qui flotte. Calcul des états essayé sur 180 couples aileron et compensateur : aucune erreur.
- Écarté après vérification, ne pas corriger : trait noir sous la bande du carénage externe (existe sur N755JG), fente entre les deux portes, bosse en haut de la glace (existe sur N961PG).
- Limites du contrôle : la caméra N2PD est imprécise en position absolue près de l'emplanture, je ne m'en sers que pour des écarts entre pièces voisines ; la photo Daher de la trappe basse montre le train droit et n'est pas calibrée ; le fuselage de avion.blend est un simple décor. Aucun fichier source n'a été modifié.

# images
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_q_n2pd_cul.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_r_n2pd_rac.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/zoom/f_n2pd_cul6.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/zoom/f_cul_i.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/zoom/f_plan_carenages.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/vues/g_marche.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/zoom/dga_marche.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_p_dga_g.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_q_dga_rac.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/vues/g_vint.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_retro2.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_r_n2pd_jam.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_dahere.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_retro3.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_q_eb_porte.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/zoom/f_epaule.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/vues/r_porteb_n.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/vues/q_meche_v.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/zoom/pl_divers.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/vues/q_ferme_h.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/vues/q_ferme_b.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/vues/S_puits_t1.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/zoom/pl_puits_ferme.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_lent43.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/vues/D_feux.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/zoom/pl_lampes.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/vues/g_radome.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_p_hegm.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/zoom/dahere_portes.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_dga_spoiler3.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_q_dga_spo.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/zoom/hegm_jack.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_q_eb_care.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/vues/r_plfix_e.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/vues/r_plaque.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/vues/r_opercule.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/vues/q_ouie_b.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/zoom/pl_spoiler2.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/vues/q_tab_h.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/critique/cc/cc_q_n755_e.jpg