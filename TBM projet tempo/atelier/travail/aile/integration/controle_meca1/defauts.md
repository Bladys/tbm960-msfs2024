## 1. [moyen] puits
**Quoi** : PORTE_BASSE_CAISSON et PORTE_BASSE_PANNEAU sont confondus sur tout le tour de la porte basse, face intérieure : les deux finitions (nid_blanc et train_blanc) vont scintiller. Boîte (81,51 ; -56,22 ; -171,44) à (82,72 ; -39,99 ; -151,80). Mesuré seulement : un rendu Blender ne montre pas ce défaut.
**Preuve** : Échantillonnage de 338 698 points : 4,42 in² à moins de 0,2 mm avec des faces quasi parallèles, dont 4,09 in² vus du dehors, train sorti. Première mesure à critère plus serré : 3,2 in² à gauche, 3,4 à droite, écart médian 0,0026 in (0,07 mm).
**Remède** : pieces_aile_puits.py, _BANDE_B (l. 350) : le caisson part à 0,083 in de profondeur (.075 + recul) alors que le dedans du panneau est à 0,088, puis il le traverse en pente douce. Le faire traverser d'un coup : pchip([0, .050, .055, .50, .60, 1.16, 1.27], [.055, .060, .110, .125, .165, .555, .58]), avec un échantillon de la bande à .050 et à .055. Dans portes_basse(), l. 371, plancher .075 + recul(P) -> .055 + recul(P). Contrôle : moins de 0,3 in² à moins de 0,2 mm.

## 2. [moyen] gauchissement
**Quoi** : SPOILER_LANGUETTE et SPOILER_PLAQUE ont leur dessus dans le même plan sur 1,5 mm de recouvrement : scintillement sur l'extrados, x 158,04 à 159,47 ; y -4,16 à -4,01 ; a -166,17 à -166,10. Mesuré seulement.
**Preuve** : Écart 0,0000 in ; 0,088 in² à gauche, 0,12 in² à droite ; deux finitions (vis_peinte et fuselage_ext) ; visible sous 27 directions sur 27.
**Remède** : pieces_aile_gauchissement.py, spoiler(), l. 297 : arrêter le dessus de la languette avant la plaque et la faire plonger dessous. L = [(f, .0), (-.5, .0), (1.2, .4), (1.2, 2.2), (f + 4.6, 2.2), (f + 2.0, 1.9), (f, .7)] (en mm).

## 3. [moyen] saumon
**Quoi** : Quatre coupelles de vis sont à cheval sur un joint, avec le vide sous une partie du bord. SAUMON_VIS_JOINT à (236,67 ; 6,58 ; -143,09), (237,49 ; 1,28 ; -143,09) et la grande à (238,37 ; 5,28 ; -157,14) mordent sur le trait noir ; SAUMON_VIS_COUPELLES à (239,76 ; 6,77 ; -138,64) est posée sur le joint du cadre de la glace. Images vues/v5/coup_a.png, coup_a2.png, coup_b.png, coup_c.png, vues/v4/visj.png.
**Preuve** : Vide sous le bord : 0,072, 0,070 et 0,069 in pour les trois premières, contre 0,016 au plus pour les autres (limite 0,06). Pour la quatrième, 10 points sur 32 portent sur le winglet, 18 sur le cadre et 4 sur rien. Du bord de la coupelle à la peau de l'aile : 0,010 et 0,011 in aux deux vis de a -143,09, 0,040 à la grande du dessus, 0,090 à 0,119 aux autres petites (une à 0,96).
**Remède** : pieces_aile_saumon.py, vis_joint(), l. 354 : le décalage + .35 est fait suivant q alors que le joint est oblique à l'avant. Décaler perpendiculairement à LIM_H et LIM_B, centre à 0,39 in de la peau de l'aile : cela revient à +0,10 in pour les deux vis de a -143,09 et +0,06 in pour la grande de a -157,14. VIS_GLACE, 3e valeur (239.93, -5.8) : reculer le centre à 0,33 in au moins du contour COUV, côté cadre.

## 4. [moyen] puits
**Quoi** : Le col de cygne arrière ne touche pas la porte de jambe : la patte de PORTE_COL_AR s'arrête en l'air (x 81,80 ; y -22,05 à -20,18 ; a -162,09 à -161,09). Le jour et l'ombre se voient sur vues/v1/col_ar_b.png, vues/v3/col_c.png, vues/v6/col_e.png et col_f.png. Le col avant, lui, est bien pris dans la porte.
**Preuve** : 40 rayons vers la porte : jeu de 0,175 à 0,252 in de y -21,75 à -20,74, 0,32 à y -20,48, 0,51 à y -20,23. La face du caisson est à x 81,97 à 82,29. Le col avant entre dans la porte jusqu'à 0,25 in.
**Remède** : pieces_aile_puits.py, p_col() : le pied prisme(..., X_PL, X_PL + .46, .05) sert aux deux cols. Mettre la profondeur de patte en clé de COLS : .46 à l'avant, 1.02 à l'arrière (x 82,36) ; borne x de fonte() 82.0 -> 82.45. Essayé en mémoire à x 82,35 : contact sur toute la patte, enfoncement 0,38 in au plus, et 0,30 in de reste avant le dedans du panneau extérieur.

## 5. [moyen] peau
**Quoi** : Touche SPOILER_PLAQUE. Spoiler levé, vu de l'avant à 19 ou 20 degrés au-dessus, on voit sous la plaque le dos de AILE_LOGEMENT sur presque toute la longueur (x 150 à 195). Le simulateur ne dessine pas ce dos : on verra le nez du volet à travers. Images vues/pc4/y_sp1.png, vues/pc1/sp_av1.png (dos en rouge), vues/p10.jpg.
**Preuve** : Bande de 0,20 à 0,24 in de haut à +15 (0,10 à x 174), de (y -7,10 à -6,99 ; a -173,02 à -172,82) à x 152 jusqu'à (y -2,34 à -2,21 ; a -170,39 à -170,13) à x 195. Aire 6,3 in² à +5, 3,6 in² sur une vue de 30 in à +15. Rien à 43 degrés d'élévation.
**Remède** : pieces_aile_peau.py, pièce AILE_LOGEMENT (l. 412) ou AILE_FOND_SPOILER : ajouter une paroi arrière tournée vers l'avant, 0,03 in devant AILE_LOGEMENT, x 149,4 à 195,6, haute de 0,4 in autour de la bande ci-dessus, en soute_gris. Une nappe retournée des mêmes sommets suffit (environ 40 triangles).

## 6. [moyen] puits
**Quoi** : 9 rivets sur 48 de PUITS_RIVETS sont retournés, donc absents dans le simulateur : (51,5 ; -15,10), (52,85 ; -14,96), (54,2 ; -14,82), (55,55 ; -14,68), (56,9 ; -14,55) et x 53,7 à y -21,8, -20,55, -19,3 et -18,05, tous à a -166,79 à -166,57. Images vues/pc3/z_rivet.png, vues/p9.jpg.
**Preuve** : Normale moyenne vers l'arrière pour ces 9, vers l'avant pour les 39 autres ; 1582 px de dos sur la vue d'un seul rivet. Celui de (62,5 ; -16,41 ; -166,38) flotte en plus de 0,025 in.
**Remède** : pieces_aile_puits.py, p_rivets(), l. 214 : return garde_sens(rivets(q, UA)). Contrôler ensuite que les 48 normales regardent vers l'avant (a croissant), et poser celui de x 62,5 à 0,025 in plus près de la paroi.

## 7. [moyen] saumon
**Quoi** : Jour vers le ciel à la jonction aile, bout d'aile et aileron, vu de dessous par la fente de l'aileron : entre AILE_DOUBLURE_HAUTE (finit à x 238,40) et SAUMON_NERVURE (commence à x 238,50), a -161,2 à -162,0. Le ruban noir de SAUMON_JOINTS ne regarde que vers le haut. Images vues/pc4/y_jonc.png, y_jonc15.png, vues/pc1/jonc_2.png, vues/p4.jpg. Réponse au point a : ce dos-là se voit de l'extérieur.
**Preuve** : Rayons verticaux à +15 : 0,07 in de ciel à a -161,4 et à a -161,8, rien de a -162,2 à -165,4. Aire selon la vue : 0,015 à 0,041 in² au repos, 0,056 à 0,087 in² à +15.
**Remède** : pieces_aile_saumon.py, fonds_joints(), l. 265 : ajouter sous le ruban lh le même ruban retourné vers le bas (profondeur -.070, demi-largeur .14, normales opposées) de a -160,8 à -162,4. Ou prolonger AILE_DOUBLURE_HAUTE de x 238,40 à 238,52 sur la même longueur.

## 8. [moyen] peau
**Quoi** : Case des poulies COMMANDE_*, entre AILE_NERVURE_E (x 196,2) et AILE_PAROI_E (x 200) : le dos de l'extrados se voit avec le ciel derrière, autour de (198,25 ; 0,32 ; -162,85), quand on regarde de l'arrière par-dessous. Images vues/pc4/y_paroi_ev.png, vues/pc2/ai_1.png.
**Preuve** : 0,47 in² volets sortis et aileron +15 ; 0,175 in² volets rentrés et aileron +15. Le relevé par rayons montre le trou de la doublure : x 197,3 à 199,7, a -162,2 à -163,9 ; elle est continue de a -164 à -170,5.
**Remède** : pieces_aile_peau.py, AILE_DOUBLURE_HAUTE (l. 423) : ajouter un panneau de x 197,2 à 199,8, a -162,2 à -164,0, au même retrait sous l'extrados que la doublure voisine.

## 9. [mineur] gauchissement
**Quoi** : Deux fixations sont noyées dans la peau au bout extérieur de l'aileron gauche. Celle de TAB_FIXATIONS à (238,91 ; 1,68 ; -175,35) ne montre qu'une demi-lune ; celle de AILERON_FIXATIONS à (238,47 ; 1,86 ; -174,33) paraît plus petite que ses voisines. Images vues/v6/tabh.png, vues/v6/fixh.png, vues/p14.jpg.
**Preuve** : Dessus recouvert à 79 % par TAB_CORPS, saillie au plus 0,0003 in ; et à 39 % par AILERON_CORPS_G, saillie au plus 0,0023 in. Les dix autres sont recouvertes à 1 ou 2 %, saillie 0,010 à 0,015 in.
**Remède** : pieces_aile_gauchissement.py, l. 170 et 171 : dans sur(..., "h", .002), passer .002 à .017 pour x 238.9 (TAB) et à .014 pour le disque x 238,46 (AILERON) ; ou poser les disques par un rayon sur la peau finie au lieu de la surface théorique.

## 10. [mineur] puits
**Quoi** : La patte du bras de PORTE_FERRURE et son boulon jaune ne tiennent à rien : (79,45 à 79,70 ; -39,59 ; -158,18). Images vues/v2/fer_c.png, vues/v3/fer_e.png.
**Preuve** : 0,167 in d'air jusqu'à la face de JAMBE_BLOC_COMPAS_BAS (x 79,283) ; l'axe du compas s'arrête à x 78,16.
**Remède** : pieces_aile_puits.py, p_ferrure(), l. 521 et 522 : x 79.50 -> 79.33 (deux premiers points de H et disque tra(79.50, 0, 0)), 79.64 -> 79.52, boulon 79.55 -> 79.38. Essayé en mémoire : contact à 0,001 in avec le bloc du compas ; collier du flexible à 0,216 in, fourche à 0,254, flexible à 0,450.

## 11. [mineur] puits
**Quoi** : Point c. Un filet jaune du primaire de AILE_LONGERON_AR paraît au pied de la paroi arrière du puits, x 61,4 à 66 ; y -21,45 à -20,9 ; a -166,5 à -166,35. Visible de l'extérieur. Images vues/v4/olive_a.png, vues/v3/tr_a.png.
**Preuve** : 0,32 in² vus du dehors, jusqu'à 14 % des directions ; trace visible du croisement avec PUITS_TRANCHEE : 4,22 in au repos, 1,20 in train rentré. La paroi claire est 0,030 in devant l'âme, mais au ras de son bord bas (y -21,5 à x 61, -20,9 à x 66) le pied du longeron repasse devant.
**Remède** : Le plus sûr : finir en aile_int_blanc les faces primaire_jaune de AILE_LONGERON_AR de x 38 à 92. Sinon, pieces_aile_puits.py, p_tranchee(), l. 166 et 167 : avancer de 0,04 in la rangée basse de la paroi pour x 61 à 66,5, puis recontrôler avec AILE_BORD_TRAIN (a -166,48 à -166,50 à cet endroit).

## 12. [mineur] commun
**Quoi** : Les flancs de l'empreinte en croix sont retournés dans les vis de vis_fraisee : PORTE_BASSE_VIS (8 vis), AILERON_TRAPPE_VIS (8), AILERON_CARTER_VIS (3). Dans le simulateur le creux n'aura pas de parois. Même défaut sur EQ_RADOME_VIS et EQ_RADAR_VIS. Images vues/pc3/z_vispb.png, vues/pc3/z_trap.png.
**Preuve** : 100 % des flancs regardent hors du creux : 0,066 in², 0,290 in² et 0,109 in². PORTE_BASSE_VIS est vue de dos sous 94 % des directions.
**Remède** : commun/tolerie.py, vis_fraisee() (l. 305 et suivantes) : dans les parois, (o1 + i, o1 + j, o4 + j, o4 + i) -> (o1 + j, o1 + i, o4 + i, o4 + j), avec les coordonnées de texture dans le même ordre. Recontrôler ensuite VOLET_VIS, dont le sens est bon aujourd'hui.

## 13. [mineur] commun
**Quoi** : Vis, joint de trappe et étiquettes sont posés à moins de 0,2 mm de leur support et visibles du dehors : risque de scintillement de loin. Mesuré seulement.
**Preuve** : SAUMON_VIS_JOINT 1,03 in² à 0,0062 in ; AILERON_TRAPPE_JOINT 0,70 à 0,0061 ; AILERON_TRAPPE_VIS 0,36 à 0,0043 ; AILERON_CARTER_VIS 0,18 à 0,0034 ; PORTE_BASSE_VIS 0,15 à 0,0045 ; PORTE_JAMBE_JOINT 0,14 à 0,0036 ; logos du winglet 0,8 et 0,5 à 0,0066 et 0,0073 ; plaque du vérin 0,95 à 0,0062.
**Remède** : commun/tolerie.py : vis_fraisee(h=.004) -> h=.012 par défaut (0,30 mm). Même hauteur de pose, 0,012 in, pour les coupelles du joint, le joint de trappe, le joint de la porte de jambe et les étiquettes. La limite de 0,06 in reste loin.

## 14. [mineur] puits
**Quoi** : Point e. Train rentré, une tache sombre triangulaire d'environ 0,25 x 0,2 in au bout arrière du joint des deux portes, (50,1 ; -22,9 ; -164,3), avec un petit cran clair à côté : la bande grise s'arrête avant le bord. Le même arrêt net se voit au bout avant, (50,3 ; -22,9 ; -152,3). Visible de l'extérieur. Images vues/v4/pe_z.png, pe_z3.png, vues/v6/pe_ar.png, pe_av.png.
**Preuve** : 0,068 in² de sombre dans la boîte x 49,70 à 50,28, a -164,80 à -164,14 (fentes normales comprises). Derrière, l'axe et le corps du vérin ; aucun rayon n'atteint le ciel.
**Remède** : pieces_aile_puits.py, bande grise de PORTE_BASSE_JOINT : _marche(.047, 15, -164.05, -151.80) -> _marche(.047, 15, -164.40, -151.45), bouts coupés le long de l'arrondi de l'ouverture.

## 15. [mineur] saumon
**Quoi** : Dessous, le trait noir du joint du bout d'aile perd presque la moitié de sa largeur d'un coup à a -159,63, jusqu'à a -161,2 : la nervure blanche passe devant le ruban noir. Images vues/v4/jl_z.png, vues/v3/jl_a.png.
**Preuve** : 0,050 in de noir avant a -159,63 ; ensuite 0,030 in de noir et 0,025 de SAUMON_NERVURE blanche. Dessus, 0,045 à 0,050 partout.
**Remède** : pieces_aile_saumon.py, nervure() : remplacer yb + of par yb + np.where(a > -161.2, .085, of), pour que le bord bas passe au-dessus du ruban noir (profondeur .066).

## 16. [mineur] roue_princ
**Quoi** : Les deux ROUEP_BOUCHONS_FREIN sont enfoncés de travers dans les lobes de l'étrier, (80,2 ; -55,29 ; -160,1) et (80,2 ; -55,29 ; -162,0) : il n'en sort qu'un croissant. Images vues/v5/bouch2.png, vues/v5/bouch3.png.
**Preuve** : Collerette noyée à 77 % et à 90 %.
**Remède** : pieces_aile_roue_princ.py, bouchons_frein(), l. 611 : remplacer l'axe fixe (0, -1, 0) par la normale locale du lobe en (s * 1.0, -4.15, -.58) et sortir le bouchon de 0,07 in ; ou ajouter à l'étrier un bossage plat de rayon 0,24 in.

## 17. [mineur] saumon
**Quoi** : SAUMON_NERVURE affleure la peau du winglet : (239,39 à 239,63 ; 2,05 à 2,56 ; -174,17 à -171,79). Deux finitions, donc scintillement possible. Mesuré seulement.
**Preuve** : 0,068 in² à un écart de 0 à 0,0076 in, visible sous 15 directions sur 27.
**Remède** : pieces_aile_saumon.py, nervure() : of = np.minimum(.022, .18 * (yh - yb)) -> retrait de .032 au moins de a -171,5 à -174,5.

## 18. [mineur] saumon
**Quoi** : Le dos de SAUMON_BORD_FUITE se voit tout le long du bord de fuite du winglet, bande de 0,012 à 0,019 in. Effet limité : dans le simulateur, une silhouette plus courte de 0,3 mm. Image vues/pc3/z_bf2.png.
**Preuve** : 0,28 in², vu sous 47 % des directions au plus.
**Remède** : pieces_aile_saumon.py, bord_fuite(), l. 236 : A - .012 * t et B - .012 * t -> A + .002 * t et B + .002 * t, pour que le chant passe derrière les deux tranches, comme le dit le commentaire de la fonction.

## 19. [mineur] puits
**Quoi** : Deux bagues ouvertes montrent leur dos par l'intérieur : PUITS_PALIERS_VIS à (75,14 ; -15,36 ; -165,08), et JAMBE_VERIN_CORPS autour de la tige à (66,66 ; -20,41 ; -165,04), qui est du module jambe. Images vues/pc3/z_palier.png, vues/pc3/z_verin2.png.
**Preuve** : 0,017 in² et 0,009 in² de dos, visibles de près seulement.
**Remède** : Fermer chaque bague par une couronne plate, du rayon intérieur jusqu'à l'axe (palier) et jusqu'à la tige (vérin), normale vers l'extérieur.

## 20. [mineur] gauchissement
**Quoi** : Aile droite seulement : un triangle retourné sur AILERON_BANDE à (216,55 ; -2,03 ; -180,6). Mesuré seulement.
**Preuve** : 0,023 in² de dos vu du dehors ; perce.py donne aussi 1 px à cet endroit, côté droit.
**Remède** : pieces_aile_gauchissement.py, l. 237 (p = coulee(S, PEINT, ...)) : supprimer le point double du coin de la première section, ou retourner ce triangle.

## bon
- Ensemble contrôlé : travail/aile/controle1/ens0.blend, inchangé pendant le contrôle (md5 fa17248154245aa9187c9e2d5ad2ed4c).
- controle.py conforme pour les cinq modules. Triangles : jambe 39 911 sur 40 000, roue_princ 26 650 sur 27 000, puits 29 657 sur 30 500, gauchissement 34 032 sur 36 000, saumon 17 886 sur 19 000.
- croise.py etats=tout fixes=1, 46 états, deux côtés : aucun couple de portes PORTE_*, la roue ne coupe que le raccord de son propre flexible (86 couples), les huit paires JAMBE sont des assemblages et leurs nombres sont ceux annoncés, TAB_CHARNIERE x TAB_CORPS 74 couples comme annoncé.
- Mouvement fin, 148 états intermédiaires à gauche (train par 0,02, amortisseur et roue par 0,05, aileron par 2,5 degrés avec tab -14, 0 et +14) : aucune paire nouvelle, seulement des vis, des charnières, des câbles sur leurs poulies et des flexibles dans leurs colliers.
- perce.py vues=toutes, deux côtés, six états plus volet .294 : pour mes modules, des points isolés de 1 à 5 px, aucun panneau de puits, de porte ou de jambe vu de dos dans les vues générales.
- Point a : SAUMON_NERVURE ne montre aucun dos (0 px sur cinq vues rapprochées, aucun état). AILE_LEVRE_SPOILER ne montre qu'une ligne de 0,01 in sur le bord de l'encoche, avec la même pièce derrière : sans effet visible. La jonction peau, bout d'aile, aileron et SAUMON_JOINTS, elle, se voit (défaut signalé).
- Point b, passe-fils : les nervures sont pleines dans les quatre passe-fils, mais le câble remplit l'alésage. Trace visible du dehors : 0,00 in pour NERVURE_E sur cinq états ; pour PAROI_E, 0,13 in sous 0,25 % des directions et 0,35 à 0,42 in avec les câbles, en vue rasante. Sans effet.
- Point b, joints du bout d'aile : AILE_EXTRADOS et AILE_INTRADOS avec SAUMON_JOINTS, 29,3 et 26,3 in de trace, visibles seulement comme le trait noir au fond de la fente. C'est voulu.
- Point c, longeron avec les pièces du puits : trace visible 0,00 in avec BOSSAGE, COLLIERS, RAIDISSEURS et NERVURES, et 0,00 in pour SEMELLES et BORD_TRAIN avec TRANCHEE. Seul LONGERON_AR x TRANCHEE se voit (défaut signalé).
- Point d, dos de PUITS_TRANCHEE, 1706 px : faux aujourd'hui. Ces pixels viennent d'un ensemble plus ancien (integration/ailerons2, 17 h 54), vue TRAIN_INT, (50,55 ; -16,63 ; -151,5). Dans l'ensemble figé, le même outil donne 1 px ; douze vues rapprochées dans le puits et trois vues sur (50,55 ; -18,32 ; -151,31) donnent 0 px.
- Point f, AILERON_JOINT_NOIR : 71 positions de -20 à +15 par demi-degré, deux côtés, aucun croisement. Jeu le plus petit 0,0114 in à +7,5. Il reste toujours à 0,12 in au moins sous la peau théorique.
- Point f, SPOILER_JOINT_NOIR : mêmes 71 positions, aucun croisement, jeu le plus petit 0,0040 in à -4,5. Au repos son dessus est 0,011 in plus bas que le bord de la plaque et dépasse de 0,01 à 0,02 in derrière elle (le trait noir voulu) ; à -20 il est 0,012 in sous la peau, à +4,5 0,028 in dessous. Rien ne ressort sur vues/v2/spj_a.png et spj_b.png.
- Point 7, porte basse : coin avant à y -55,641 (rapport -55,63) ; plus de bande noire, le bord montre un filet gris de 0,10 in ; panneau à -0,012 in de la peau théorique en médiane, jamais au-dessus. Porte de jambe : 0,000 à -0,012 in.
- Point 7, jeux train rentré : 0,084 in entre les deux portes et 0,086 in au bord arrière à x 65 (rapport 0,079 à 0,080).
- Point 7, fourche : épaule en pente de 30 à 32 degrés de x 79,1 à 80,7 (rapport 30).
- Point 7, flexible de frein : rayon le plus serré 1,36 in sur 13 enfoncements (demande 1,2 au moins), longueur 11,99 à 12,00 in.
- Point 7, aileron : fente devant l'aileron 0,29 à 0,31 in à cinq stations de x 205 à 235 (rapport 0,29) ; jour du compensateur 0,0598 in (rapport 0,0595 à 0,0600).
- Point 7, spoiler au repos : bord arrière à 0,183 in au-dessus de la peau, des deux côtés (rapport 0,184) ; au ras de la peau à -20.
- Point 7, glace du phare : une seule coque ; contour de l'ouverture en 140 sommets, 9,8 degrés au plus entre deux segments. Il paraît lisse sur vues/v6/feu_g.png et vues/v7/feu_bas.png.
- Jour vertical entre l'aileron et le bout d'aile 0,24 à 0,26 in, 0,195 in au plus serré, sans contact sur toute la course.
- Le flottement de COMMANDE_EQUERRES (0,082 in) ne se voit pas : 0,04 in² sous moins de 1 % des directions. PORTE_SUPPORT_AV et AR sont bien posés sur la face intérieure. Le repère ROUEP_REPERE_PNEU suit le pneu à -0,020 à +0,014 in.
- Dates : cotes_aile.py, mouv_aile_jambe.py et mouv_aile_gauchissement.py n'ont pas changé pendant le contrôle.
## non_verifie
- Mécanisme et logement des volets (points 3 et 6) : écartés par la consigne.
- mouv_aile_mecavolet.py a changé deux fois pendant le contrôle (18:08:52, puis 18:36:53). Mes états avec volets sortis datent en partie d'avant ; cela ne touche que le mécanisme des volets et la vue par la case des poulies.
- croise.py n'a pas été passé à l'état volet .294 (perce.py l'a été).
- Le scintillement est jugé sur la distance entre les faces (0,2 mm) et sur leur visibilité, pas dans le simulateur : son ouverture était interdite.
- Les vues rapprochées et les 148 états intermédiaires n'ont été faits qu'à gauche. À droite : croise, perce, dos, faces confondues, joints et bord du spoiler.
- Les remèdes n'ont pas été appliqués. Seules les cotes du col arrière et de la patte de PORTE_FERRURE ont été essayées en mémoire. Les nouveaux points de _BANDE_B et de la languette sont calculés, pas construits.
- Non remesurés parmi les corrections annoncées : contour de la trappe d'aileron et largeur de 1,35 in des biseaux intérieurs des portes.
- La maille de la glace n'a que 70 sommets de bord, avec un angle de 23,2 degrés à (245,08 ; 4,46 ; -142,98). Je n'ai pas vérifié que le cadre cache ce bord partout ; rien ne se voit sur mes vues.
- Hors périmètre, seulement aperçu : une ligne sombre ondulée sur la paroi du bout extérieur du logement du spoiler, (195,6 ; -1,2 ; -166,8), aileron à +10 et plus, vues/v3/spd_a.png et spd_b.png. À confier au contrôle de la peau.
- Deux vues sur PUITS_TRANCHEE à mi-course du train étaient bouchées par la porte : elles ne comptent pas dans le résultat du point d.
## images
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v1/col_ar_b.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v3/col_c.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v6/col_e.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v6/col_f.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v5/coup_a.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v5/coup_a2.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v5/coup_b.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v5/coup_c.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v4/visj.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/pc4/y_sp1.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/pc1/sp_av1.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/pc3/z_rivet.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/pc4/y_jonc.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/pc4/y_jonc15.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/pc1/jonc_2.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/pc4/y_paroi_ev.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/pc2/ai_1.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v6/tabh.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v6/fixh.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v2/fer_c.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v3/fer_e.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v4/olive_a.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v3/tr_a.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/pc3/z_vispb.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/pc3/z_trap.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v4/pe_z.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v4/pe_z3.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v6/pe_ar.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v6/pe_av.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v4/jl_z.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v3/jl_a.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v5/bouch2.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v5/bouch3.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/pc3/z_bf2.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/pc3/z_palier.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/pc3/z_verin2.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/v3/spd_a.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/p1.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/p4.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/p9.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/p10.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/p14.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/p15.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/controle_mecanique/vues/p16.jpg