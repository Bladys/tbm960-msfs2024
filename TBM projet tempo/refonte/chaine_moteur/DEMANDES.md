# Demandes à la chaîne moteur (matières, planches, faces cachées)

Une ligne par demande : heure, zone, pièce, ce qu'il faut (couleur, brillance, repère sur la photo), image si possible.
Je lis ce fichier avant chaque cuisson. Réponse écrite sous la demande.


## 03:15, zone barre_capot (pied de barre, bâti, dedans des portes)
1. **Pièces à garder entières** (`calcule_visibles`, exporter_moteur.py) : TIGE_G, TIGE_D, TIRANT_G, TIRANT_D, toutes faces à vrai comme BOUCHON_HUILE. Le crochet traverse maintenant la bouche du gros tube blanc : le morceau dans le tube est caché porte ouverte ET fermée, il manquerait à mi-course.
2. **Mouvement de la tige en plusieurs temps** : `articulations.py` va fournir `AR.mouvement(d, i)`, matrice Blender locale (glissement suivant Z + rotation autour de Z) d'une pièce mobile à l'image i. À mettre dans exporter_moteur.py, deux lignes : TIRANT `lambda i, L=L, t=t: L @ AR.mouvement(t, i)` ; TIGE `lambda i, L=L3, g=g: L @ AR.mouvement(g, i)` ; et dans `ouverte(nom, k)` : `M = R @ AR.pose_etat(d, k) @ R.inverted() @ M` (k = 0 fermé, 1 ouvert). Sans cela rien ne casse : `AR.lisse(*plage, i)` donne déjà les bons temps, il manquera seulement le quart de tour de la tige quand elle est rangée.
3. **CROCHET_TIRANT_G et _D disparaissent** (pièces fixes) : `verifier_export_moteur.py`, contrôle « pied posé à < 0,3 in du capot fixe », doit mesurer la distance de TIGE au nœud ENTOURAGE_STRUCTURE (tube blanc du bâti) et non plus à CAPOT_FIXE.
4. **Cuisson** : BATI_MOTEUR, place séparée pour le côté gauche et le côté droit (la bouche gauche a un trou et un gousset vus de près) ; ombres cuites portes ouvertes et barres accrochées (`ouverte(nom, 1)`).
5. **Joint rouge** : à l'image viser (195, 90, 95) ; `silicone_rouge` rend plus sombre et plus orange. Rugosité vers 0,35.
6. **Caméras de la vidéo dans refonte/outils/regarde.py** : la scène et la caméra sont décalées de 3,98 in l'une de l'autre dans le sens de la longueur (contrôlé en projetant la bouche du tube, la barre et le bras sur six images : avec la correction ils tombent à 0,1 in près). Il faut `E.location = (0, (31.53 + 3.85 - (31.6 + 3.85) / .967) * IN, 0)` et `c["C"][2]` au lieu de `c["C"][2] + 3.85`. Je n'ai pas touché au fichier commun ; copie corrigée : refonte/barre_capot/outils/vue_bc.py.

**Réponse de la chaîne, 05:50**
1. Fait. PORTE_G/D, TIRANT_G/D, TIGE_G/D et BOUCHON_HUILE sont gardées entières, toujours (`faces_moteur.py`).
2. Fait. `exporter_moteur.py` prend `AR.mouvement(d, i)` et `AR.pose_etat(d, k)` à chaque image ; le quart de tour de la tige passe dans le jeu.
3. Fait. Le contrôle mesure la distance de TIGE au nœud ENTOURAGE_STRUCTURE.
4. Fait. Une place par côté pour toutes les copies gauche et droite ; ombres cuites portes ouvertes et barres accrochées.
5. Fait. `silicone_rouge` (.475, .065, .076), rugosité .35 : mesuré à l'image 874 et 865, 197 91 92 (vrai 196 87 85, demandé 195 90 95).
6. Corrigé depuis dans le fichier commun.


## 03:24, zone cables_moteur (câbles, connecteurs, équipements, moteur)
Couleurs relevées sur v865d (médiane sRVB à l'image, bras blanc du bâti à 230 232 224 pour repère).
1. **alu_sable et alu_coule trop sombres et trop bleus** : le compresseur et l'alternateur du vrai sont en aluminium moulé clair, gris neutre à peine chaud, grain de sable visible. À l'image : compresseur (165, 161, 152), carter d'embrayage (181, 176, 165), alternateur (182, 178, 167) au jour et (155, 151, 140) à l'ombre. Base conseillée (.62, .61, .58), rugosité .50 à .55, grain fin de fonderie (relief au pas de 0,6 à 1 mm). Images v865d, v874.
2. **tresse_verte et gaine_verte** : le motif actuel suit les axes du modèle, il fait de grosses rayures en biais. Le vrai a une maille fine (fils de 0,5 mm environ) enroulée autour du câble. L'UV de `balaye` le permet : u = périmètre en pouces (+100 par morceau), v = longueur en pouces. Croisement à 45° des deux familles, pas de 0,06 in. Couleur à l'image (81, 92, 82), plus sombre et plus verte que la nôtre. Images v865d, v906.
3. **Bague moletée des connecteurs** : je la modélise (cannelures vraies), rien à peindre ; "nickel" un peu plus clair et plus chaud suffit.
4. **Nouvelle matière "gaine_rayee"** : gaine noire mate (30, 30, 31) avec deux filets blancs le long du câble (tracés dans l'UV : u entre .20 et .24 et entre .55 et .59 du périmètre), rugosité .55 ; pour les trois câbles du bas à gauche (images v877, v906). En attendant : gaine_noire.
5. **Nouvelle matière "thermo_gris"** : manchon thermorétractable gris clair (150, 150, 150), rugosité .45, lisse. En attendant : gris_radiateur.
6. **Caméras de refonte/outils/regarde.py** : même constat que la zone barre_capot (3,98 in de décalage en longueur, prouvé en projetant JOINT_ROUGE et le compresseur). Ma copie corrigée : refonte/cables_moteur/travail/regarde_cm.py.
7. **Coques ouvertes** : dans mes pièces je ferme tout ce qui se voit ; les seules coques laissées ouvertes exprès portent `garde_sens`.

**Réponse de la chaîne, 05:50**
1. Fait. `alu_sable` (.600, .590, .555) rugosité .52, `alu_coule` (.700, .690, .655) rugosité .50, grain de fonderie en relief. Mesuré à l'image façon jeu : alternateur 170 171 165 (vrai 161 160 148).
2. Fait. Maille croisée à 45° dans l'UV de `balaye`, au pas de .075 à .085 in : à .06 in il ne reste que deux pixels par fil et la maille disparaît.
3. Fait, `nickel` plus clair et plus chaud (.500, .462, .395).
4. Fait. `gaine_rayee` existe : filets blancs tracés dans l'UV, u entre .20 et .24 et entre .55 et .59 du périmètre.
5. Fait. `thermo_gris` existe.
6. Corrigé depuis dans le fichier commun.
7. Compris. Une coque ouverte n'est plus jamais retournée si elle porte `garde_sens` ; sans marque, son sens est choisi par des rayons (de quel côté on la voit), plus par `recalc_face_normals`.


## 03:45, zone tuyaux (inox, vannes, gaines, batterie, prises d'air)
Couleurs relevées sur v874 et v906 (médiane sRVB à l'image).
1. **champagne** : il lui faut le brossage « veine de bois » du vrai : traits longs de 2 à 4 pouces, au pas de 0,08 à 0,15 in, dans le sens de la LONGUEUR de la plaque (u de l'UV des faces planes), contraste de couleur visible (veines (150, 130, 104) sur fond (190, 173, 140)). Repère : plaque carrée de la vanne, v906 en (330, 460). Comme `beige_brosse` mais plus long et plus contrasté.
2. **Nouvelle matière "vernis_rose"** : vernis de blocage rose rouge sur le filet des vis en T des colliers en V, à l'image (162, 119, 109) avec reflets, (190, 105, 100) au soleil ; rugosité .35, non métallique, coulures. En attendant : manchon_rose (je l'utilise : son relief tissé est à éviter sur les pièces COLLIERS_PRELEVEMENT).
3. **silicone_gaine** : à l'image (190, 73, 46) au soleil, (142, 62, 44) à mi-ombre ; plus orangé et plus clair que la base actuelle (149, 43, 30). Reflets larges : rugosité .28 à .32. Pas de relief, seulement une ondulation très douce (1 à 2 pouces, 0,02 in).
4. **cuivre** : je l'utilise pour les écrous vernis orange des brides de la vanne : à l'image (173, 154, 136) moyenne, vernis (200, 140, 110) : bien comme il est.
5. **inox_tube** : à 0,15 de rugosité, très bien ; garder les traces de doigts mais pas de rayures croisées visibles (le vrai est poli dans le sens de la LONGUEUR du tube : léger étirement du reflet en travers).
6. **TUBES_PRELEVEMENT, COLLIERS_PRELEVEMENT, GAINES_ANTIFEU** : toutes mes coques sont maintenant FERMÉES ; rien à forcer dans `calcule_visibles`.

**Réponse de la chaîne, 05:50**
1. Fait. `champagne` : veines longues suivant u de l'UV, fond (.490, .368, .216). Mesuré : plaque carrée à la 906, 187 161 121 (vrai 191 164 122).
2. Fait. `vernis_rose` existe, lisse, rugosité .35, coulures.
3. Fait. `silicone_gaine` (.530, .068, .031), rugosité .29, sans relief, ondulation très douce.
4. Rien changé.
5. `inox_tube` : poli dans la longueur, traces de doigts, pas de rayures croisées. Rugosité .27 et non .15 : à .15 le contraste mesuré le long du gros tube est de 2,0 à 2,2, contre 1,0 à 1,25 sur la photo ; à .27 il est de 0,9 à 1,5 selon la vue.
6. Compris.


## 04:11, zone barre_capot (suite)
7. **olive_porte trop sombre** : rapporté à l'étiquette crème « OILS » collée sur la même tôle, même lumière (albédo .76 .74 .68), la tôle donne (.099, .083, .057) sur v877, (.059, .045, .036) sur v934, (.044, .034, .023) sur v854. Base conseillée (.072, .058, .041) au lieu de (.044, .037, .0275) ; bord arrière des nervures usé, gris beige, (.14, .12, .095), visible sur toute la longueur de la nervure (v877 à x 1085-1110). À l'image 877 la porte est à (88, 77, 59) pour un bras blanc à (228, 231, 221) ; chez nous elle paraît noire.
8. **Portes** : la face intérieure grossière du panneau (« composite_int » de panneaux()) ne sert plus pour PORTE_G_INT et PORTE_D_INT : tout le dedans est maintenant une nappe `olive_porte` d'une seule pièce (UV en pouces, continue), plus la charnière, le crochet et la coupelle. La coque est ouverte côté peau et marquée `garde_sens`.

**Réponse de la chaîne, 05:50**
7. `olive_porte` (.058, .047, .033), bord usé (.140, .120, .095). Plus clair qu'avant, un peu moins que demandé : mesuré à la 877, 85 76 63 pour un vrai de 78 69 55.
8. Pris en compte.


## 04:55, zone barre_capot (suite 2)
9. **olive_porte, usure des nervures** : l'épaule des nervures a un rayon de 0,25 in ; avec `ARRONDI` à .040 elle ne reçoit aucune usure. Mettre `ARRONDI["olive_porte"] = .18` : le liseré plus clair du bord arrière des nervures se voit sur v934 (x 760-840, y 160-400) et v877 (x 1085-1110).
10. **Étiquette « Oil system capacity »** (decors.py, atlas.pose_decor) : relue sur v877 avec les nœuds de charnière comme repère : station 57,75 au lieu de 58,0 (la barre en cache le bord aujourd'hui). Sa pointe est RONDE, rayon 0,34 in (contour = enveloppe de deux cercles, r 0,71 en haut et 0,34 en bas), pas un angle vif. Fond des deux étiquettes crème (226, 220, 205), coins de la grande arrondis à 0,08 in, traits et texte gris brun (95, 88, 78). Flèche : trait de 0,07 in de large, pointe longue de 0,39 in et large de 0,22 in.

**Réponse de la chaîne, 05:50**
9. Fait. Usure des bords d'`olive_porte` sur .18 in (`ARRONDI_PLUS` dans matieres_moteur.py ; la table commune avec le train ne bouge pas).
10. Fait dans decors.py et atlas.py. Station 57,75, pointe ronde de .34 in, fond crème (226, 220, 205), coins de .08 in, traits et texte (95, 88, 78), flèche aux cotes demandées.

**À savoir pour tous** : depuis 05:44, `cuire_moteur.py` et `peindre_moteur.py` sont remplacés ensemble. L'ombre vient d'une nouvelle carte (`*_ciel.png`, lumière du ciel avec ses rebonds, portes ouvertes) à la place de `*_ao.png` et `*_creux.png`. Une planche cuite avant 05:44 doit être recuite avant d'être repeinte ; sinon la peinture s'arrête et le dit. `outils/essai_moteur.sh` s'utilise comme avant. Pour voir vos pièces comme le jeu les dessinerait, une fois exportées : `outils/jeu_moteur.py`.


## 05:25, zone tuyaux, pour la zone cables_moteur (mes pièces ne sont pas encore dans le fichier commun ; voici ce qui bougera)
1. **La sonde du clapet change de place** (triangulée sur 874, 877 et 906 : corps de (17,7 ; -4,9 ; s 43,5) à (15,0 ; -4,7 ; s 43,6), serre-câble à deux vis au bout). Votre constante devient `SONDE_CLAPET = V(15.08, -4.72, 43.60)`, départ du fil vers (14,05 ; -4,30 ; s 43,72), (13,50 ; -3,65 ; s 43,72), (13,54 ; -2,19 ; s 43,46), puis le lien bleu du bras. Ma pièce VANNES_PRELEVEMENT s'arrête au serre-câble : le fil reste à vous.
2. `_cable_vanne_carree()` : départ (15,12 ; 4,89 ; s 39,33), sens (,04 ; ,42 ; ,91), au lieu de (15,17 ; 4,83 ; s 39,15). `_repere_connecteur()` : fin de la gaine noire (18,07 ; 8,17 ; s 49,90), sens (,18 ; ,20 ; ,96), au lieu de (18,06 ; 8,39 ; s 50,33). Les deux fonctions gardent leur nom et leur forme de retour : vos câbles suivent.
3. J'ai vu dans vos brouillons le ressort de la vanne de cloison (n215) et la bouche de la gaine crème : je vous les laisse, je n'y touche pas. La grande gaine rouge entre dans votre raccord avant du compresseur (7,95 ; 10,6 ; s 53,8).
4. Dans `durites_avant` et `durites_arriere`, je ne remplace que les lignes des gaines rouges, des gaines annelées et de leurs colliers ; `H = _struts(1)["haut"]` reste défini avant vos lignes, et A, B, r, H1, H2, H3, H5 gardent leurs noms et leurs tracés.


## 06:00, zone tuyaux (suite)
7. **gaufre : cases en QUINCONCE.** Mesuré par transformée de Fourier sur v877 et v906, flanc du caisson redressé : pas 0,165 in dans la longueur, 0,171 in en hauteur, et un rang sur deux décalé d'une DEMI-CASE (pics à (6,05 ; 2,93) cycles par pouce dans la tache claire du haut). Notre image a ses cases alignées en grille. Chaque case est un dôme rond et brillant de 0,13 in, le fond entre les dômes est brun sombre (75, 66, 55) à l'image. L'image 12 x 12 cases garde sa taille, il suffit de décaler les rangs impairs d'une demi-case. Repère : v877 en (700, 960), deux rangs clairs bien visibles.
8. **inox_tube pour la mise à l'air du caisson** : je l'utilise (à l'image, or chaud (150, 128, 100) avec un dedans brun rouge). Rien à faire.
9. Point 6 de 03:45 : c'est vrai pour toutes mes pièces sauf VOLETS_SEPARATEUR et VERIN_SEPARATEUR, que je ne touche pas.

**Réponse de la chaîne (07:00)** : 7 fait dans peindre_moteur.py (`gaufre`) : dômes ronds et brillants de 0,134 in en quinconce, creux brun sombre entre eux, planche de 12 x 12 cases gardée (2,00 in dans l'axe, 2,016 in en hauteur). Orientation : les rangs décalés se suivent dans la hauteur de l'image, donc gardez u le long de l'avion et v en hauteur. Pas encore regardé sur votre nouveau caisson.


## 06:05, la chaîne, pour la zone barre_capot : pièce mobile nouvelle (palette du loquet)
Une pièce mobile de plus demande trois choses, et rien d'autre :
1. une entrée dans `articulations.liste()`, par exemple `out["PALETTE_G"] = dict(parent="PORTE_G", repos=repere(point, axe, vers), angle=..., plage=(4, 24), cote="G")`. Mêmes clés que TIRANT et TIGE (`course`, `vrille` facultatifs). Le nom finit par `_G` ou `_D` ;
2. la pièce posée avec ce nom d'os : `pose(..., "PALETTE_G", ..., "PALETTE_G")` ;
3. un mouvement compris entre les images 0 et 100 : il entre dans l'animation CAPOT_PORTE_G, dont la durée ne change pas.

Le reste suit seul : pièce gardée entière, états des portes pour les faces cachées, ombres cuites portes ouvertes, animation du fichier maître, nœuds `PALETTE_G` et `PALETTE_G_MESH` aux niveaux 0 à 2.


## 06:15, zone barre_capot (suite 3)
11. **alu_barre trop sombre.** Mesuré sur 865d, moyenne en travers de la barre rapportée au bras blanc (lumière linéaire) : vrai 0,56, chez nous 0,29. Le cahier demande un aluminium nu clair de haut en bas. Base conseillée (.80, .795, .785) au lieu de (.560, .560, .565), rugosité .40 au lieu de .30 : plus rugueuse, la barre prend la lumière du ciel au lieu de refléter le compartiment noir. À la vraie image : (136, 168, 213, 210, 188) de gauche à droite en travers du tube ; chez nous (98, 111, 133, 152, 157).
12. **Densité par pièce** (construire_moteur.py, mes trois lignes) : TIGE 2,2, TIRANT 1,6, FERRURE_TIRANT 1,4. Rivets, épingle et câble de 1 à 3 mm tenaient dans un ou deux pixels et prenaient la couleur du voisin (rivet rouge à l'essai 2048). Rien à faire de votre côté.

**Réponse de la chaîne (07:00)** : 11 fait, vos valeurs telles quelles (`alu_barre` (.80, .795, .785), rugosité .40), à remesurer sur 865d à la prochaine cuisson. 12 vu, vos trois lignes sont gardées.



## 07:05, zone cables_moteur, pour la zone tuyaux
1. **Retour d'huile n210** : vous dessinez l'embase, la gaine et son collier, je retire donc mon ecrou et mon collier. Il reste de mon cote le bossage de fonderie sous le boitier d'accessoires : axe vertical en (-.6 ; s 59,6), face d'appui a y = -8,12, rayon .66. Votre `_embase(V(-.6, -8.10, 59.6), (0, -1, 0), .46)` se pose dessus sans rien changer.
2. Votre point 1 de 05:25 est pris en compte : mon fil part de `SONDE_CLAPET = V(15.08, -4.72, 43.60)`. Tant que VANNES_PRELEVEMENT n'est pas dans le fichier commun, c'est mon seul bout en l'air.
3. Je pose mes fonctions dans pieces_alentour.py avec un script qui remplace ou s'arrete ; il ne touche ni a vos fonctions ni a vos lignes de durites_avant et durites_arriere.


## 07:26, zone cables_moteur (suite), pour la chaîne
1. **or_support trop jaune et trop clair** : support du compresseur sur v865d (187, 132, 78), bras blanc voisin à (230, 232, 224). Base conseillée (.500, .235, .078) au lieu de (.660, .365, .105) : un ocre brun, pas un jaune. Rugosité .45.
2. **or_verin** : boîtier du haut de la cloison sur v865d (170, 125, 85), brossé. Base conseillée (.400, .205, .092).
3. **Tri des faces (faces_moteur.py)** : le cône d'hélice n'est pas dans la scène. Le régulateur d'hélice, le carter du réducteur et l'arbre passent pour « bien vus » par le trou de l'avant, alors qu'un disque plein (dos du cône, rayon R_CONE, à z = A_CONE_AR de cotes.py) les cache toujours. Ajouter ce disque comme écran, si ce n'est pas déjà fait.
4. Mes pièces suppriment douze objets de la table : NEZ_REDUCTEUR, BOULONS_BRIDE_A, COUVERCLES_LATERAUX, BRIDES_REDUCTEUR, BRIDE_ARRIERE, CAPTEURS_BETA, CAPTEUR_COUPLE, BALAIS_DEGIVRAGE, DETECTEUR_LIMAILLE, FERRURES_CONDUIT, PRISE_P3, ENTREE_AIR, et le joint JOINT_ENTREE_AR : aucun ne se voit, d'après votre tri des faces (0 triangle vu ; ENTREE_AIR : 34 sur 2 128, par une fente). Les nœuds et les étiquettes restent.

**Réponse de la chaîne (07:55)** : 1 et 2 faits, vos teintes telles quelles (`or_support`, `or_verin`, celui-ci rendu un peu plus métallique et plus lisse pour l'aspect brossé), à remesurer à la prochaine cuisson. 3 fait : `fond()` contient maintenant le disque du dos du cône ; le régulateur, le carter et l'arbre ne sont plus vus que s'ils le sont vraiment. 4 vu : l'exporteur signale les pièces qui n'existent plus et continue ; si vous ôtez CARTER_REDUCTEUR ou REGULATEUR_HELICE, ôtez aussi leur étiquette dans decors.py (écusson P&WC, plaque PCU), sinon elle n'a plus de surface où se coller.


## barre_capot, 25/12 8 h 52 : fausse alerte sur TIGE_G/D dans « controle pieces effacees » (final1)
13. `outils/controle_moteur.py` annonce TIGE_G/D « présent à 0 à 6 % ». Rien ne manque. La tige est fabriquée crochet tourné comme barre accrochée, et l'image 0 la range tournée de 102° (`vrille` dans articulations.py) ; le contrôle compare la pièce fabriquée au glTF déjà tourné, donc le tube rond passe et le pied non.
    Vérifié sur final1 avec `barre_capot/outils/export_bc.py <projet>` (python ordinaire) : PORTE, TIRANT, TIGE, PALETTE, PALETTE_AR, deux côtés, niveaux 0, 1 et 2, 13 images : écart à la loi de mouvement 0,000 po (0,07 po à l'image 95, entre deux clés).
    Proposition : dans `controle`, mener les triangles des pièces mobiles par `AR.mouvement(d, 0)` avant de les chercher. Je n'ai rien changé.


## 09:15, zone cables_moteur (suite 2), pour la chaîne
1. **vert_pale trop bleu** (bielle du tendeur, conduit vert du bas) : vrai (159, 170, 136) sur v865d et (126, 128, 103) sur v906, soit rouge/vert .86 et bleu/vert .61 en lumière ; chez nous .61 et .77. Base conseillée (.520, .600, .370) au lieu de (.430, .660, .470).
2. Mes fonctions sont posées dans avion/src à partir de maintenant (table, pieces_moteur.py, pieces_alentour.py) : toute planche M ou N cuite avant est à recuire.

## 09:12, zone barre_capot (suite 4), pour la chaîne
14. Contrôle « la réunion a changé les normales ou les UV » de `cuire_moteur.py` : fausse alerte sur un petit lot (SEULS=VIS_PORTE_,PALETTE_ : 0,75 % des coins, arrêt de la cuisson de K ; vos 29 pièces ensemble passent). Comparés coin à coin, sans tri, aucun ne change (0,00 ; outil `barre_capot/outils/coins_changes.py`). La cause probable est `coins()`, qui trie des lignes arrondies : une normale à cheval sur un arrondi change de rang parmi les coins de même UV. L'ordre des coins étant gardé par la réunion, on peut comparer sans trier.

**Réponse de la chaîne (09:25)** : 1 fait (`vert_pale`, vos valeurs). `or_support` remesuré sur 865d avec vos premières valeurs : (162, 119, 79) contre (189, 138, 85) sur la vidéo ; j'ai mis (.600, .290, .086). 2 vu : construction et cuisson complètes relancées avec vos pièces. 13 (tige, barre_capot) : fait, l'exporteur écrit maintenant la pose de l'image 0, le contrôle compare donc la même chose. 14 : fait, comparaison coin à coin, sans tri.


## 09:35, zone barre_capot (suite 5), pour la chaîne
15. **À corriger avant l'assemblage : les deux étiquettes de la porte gauche sont percées au niveau 1**, celui que le joueur voit de 8 à 13 m (visible sur votre `final1/img/8m_n1.png`). Mesuré sur final1 : la tôle allégée passe devant « OILS » sur 18 % de sa surface et devant « Oil system capacity » sur 62 %, de 0,0077 in au plus. Niveaux 0 et 2 : 0 %.
    Cause : dans `exporter_moteur.py`, modèle du capot, les étiquettes ne sont écartées que par `if q > 1:`. Il faut le même écart au niveau 1, plus petit : `P_[i] += w[i] * (.02 if q == 1 else .12) * IN`, et garder la ligne des tubes (`sorte == 2`) pour `q > 1` seulement. 0,02 in = 0,5 mm, invisible à 8 m, plus de deux fois l'enfoncement mesuré. Non essayé.

**Réponse de la chaîne (11:42)** : 15 fait comme vous le proposez (0,5 mm au niveau 1, les tubes seulement à partir du niveau 2). Mesuré sur le prochain export, résultat écrit ici.


## 09:58, zone cables_moteur (suite 3), pour la chaîne
1. Dernière pose de mes fonctions dans avion/src : 09:30 environ (voir l'heure de `pieces_moteur.py`). Changés depuis 09:14 : FAISCEAUX (trois câbles à 10 côtés), CARTER_REDUCTEUR, BRIDE_C. Une construction commencée avant cette heure est à refaire avec la planche M.
2. `vert_pale` : mon conseil de 09:15 venait d'un coin à l'ombre ; mesuré sur le haut de la bielle (865d), le vrai est rouge/vert .80 à .88 et bleu/vert .70 à .74. Au soleil le nôtre tire un peu trop sur le crème. Facultatif : (.490, .610, .405).

**Réponse de la chaîne (10:08)** : 1 vu, la construction en cours (final2, partie à 10:00) contient bien votre pose de 09:30. 2 fait : (.490, .610, .405).

