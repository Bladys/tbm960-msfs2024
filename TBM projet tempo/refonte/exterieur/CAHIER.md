# Peau extérieure du TBM 960 : constats et cahier de reprise (25/12/2026, 3 h)

T = H:/TBM 980/TBM 960/TBM projet tempo. Images : ce dossier (nous à gauche, le vrai 960 à droite). Positions : repère du jeu en mètres (x gauche, y haut, z nez) ; a = pouces des scripts (a = 43,25 − bras).
**Mesuré** = calculé sur le modèle ou sur une photo calée ; **vu** = vu sur une image ; **supposé** = à confirmer. Les lignes de code citées sont les mêmes dans `T/avion`, `T/atelier` et leurs copies de `T/refonte` (fichiers patine_fus, patine_aile, cotes_aile comparés : identiques).

**À retenir**
1. **Les formes sont justes à 2 ou 3 cm près, ne pas les redessiner.** Posées sur trois photos de vrais 960 : côté gauche 8 mm d'écart moyen (19 au plus), queue 18 au plus, aile droite 13 au plus (`03`, `15`). La place des hublots n'est connue qu'à 3 cm près : ne pas les bouger sans une meilleure photo.
2. Ce qui fait pauvre : un relief presque invisible, des reflets cassés par endroits, des salissures fausses, des petites pièces restées blanches dans la livrée noire, et le dégivrage du pare-brise perdu avec le poste détaillé.
3. Un seul vrai défaut de forme : un pli de 10 cm à l'avant des deux karmans (carénages d'aile).
4. Ne pas copier les rivets du 930 : sur le vrai 960 la tôle est mastiquée et peinte, aucun rivet visible même en renforçant la photo (`13`).
5. 27 % des triangles du fuselage et la moitié de la planche arrière vont à des faces que personne ne voit jamais.

## a) Constats

**Les points à éclaircir de user_1 et user_2** (`01`, `02`)

| Ce qu'on voit | Réponse |
|---|---|
| Pointillés au sol vers (815, 615) | Aucune de nos pièces à cet endroit, à aucun niveau (mesuré). Sans doute le grain d'ombre du jeu (supposé). |
| Trait clair en haut de dérive (1527, 170) | Normal : soleil sur le nez arrondi du bec de direction (QUEUE_DIRECTION_MESH) ; même trait sur N14NX. |
| Trait blanc sous la gouverne de direction | Normal : le ciel, par le jour entre gouverne et fuselage. |
| Petite pièce blanche (885, 463) | **Défaut de livrée** : embase de la mèche antistatique du milieu, ailerette gauche (matière MECANISME_AILE jamais repeinte). Voir constat 4. |
| Barres rouges et blanches de l'ailerette, absentes en jeu | Normal : étiquette « TBM 960 » (AILE_ETIQUETTES), rendue transparente dans la livrée Raystudio. |
| Forme blanche au pied du pare-brise (user_2) | Pas un trou : une **pale d'hélice** au soleil (contour calé à 3,9 pixels). Forme normale, face arrière trop brillante (rugosité 0,42) : à voir par la zone hélice, 0,85 proposé, non vérifié sur photo. |
| Trait au-dessus de « DIO » ; dents claires sous le ventre | Normal : baguette de la porte du coffre (N330KT l'a) ; charnières de la trappe de train avant. |

**Défauts** (« loin » = visible à 10 m, « près » = 1 à 2 m, « fin » = moins de 50 cm)

| N° | Constat et preuve | Cause | Correction | Vu |
|---|---|---|---|---|
| 1 | **Relief absent** (`16`). COMP et relief en 2048 : 0,36 px/mm à l'avant, 0,22 à l'arrière, 0,31 à la queue, 0,46 à l'aile. Une vis de 5 mm fait 1 à 2 pixels, un joint de 1 mm moins d'un demi. Nos joints et rivets existent (`pieces_fus_peau.py`, `LIGNES()`, pas réels) mais ne se voient pas. | `peindre_fus.py` l. 5 : « peinture lisse : rien ne se perd » | Ne pas agrandir les planches : poser joints, vis et mastics en bandes et pastilles (planches R et U), aux mêmes places (partie e) | loin |
| 2 | **Nuages gris sur les boudins de dégivrage de l'aile**, dans toutes les livrées (`06`). Vrai (N961PG, N4MD, F-HAHF) : noir uni, brillant comme un miroir, bord net, petites vis claires. | `atelier/aile/patine_aile.py`, lignes `F.est("degivreur")` : bruits 413 et 414 | Noir uni, rugosité 0,15 à 0,25 (estimé), plus brillant que la peinture satinée ; garder les vis | loin |
| 3 | **Pli de 10 cm à l'avant des karmans** : x ±0,63, y −0,36, z −3,25, près de la 2e vis du nez ; petit cran dans le joint au même endroit (`07`) | Raccord entre l'éventail `_NEZ` et la nappe du haut, `pieces_fus_karman.py` l. 67 (supposé) | Refaire le karman en une seule nappe de rangs réguliers ; contrôler aux rayures de reflet | près |
| 4 | **Petites pièces restées claires en livrée noire** (`10`) : embases des mèches ; trait devant l'aérofrein (x 4,43 à 4,50, z −4,19) ; anneau du radar (x 4,67, z −3,28) ; coin du boudin (x 4,67, z −3,36) ; bande près du compensateur (x 5,90 à 6,01, z −4,51) ; pied des antennes | MECANISME_AILE_ALBD de Raystudio a la couleur de base (médiane 178, 177, 171) ; joints d'antenne non repeints | Teinter ces pièces comme la peau voisine, dans Raystudio et Noir intégral (l'embase de N960AH est peinte comme l'ailerette) | loin |
| 5 | **Traînées en veines de bois** sous le ventre et la trappe avant, nuages bruns à l'avant (`11`). Vrai N132 : dessous uni. | `patine_fus.py` l. 14 et 15 (bruit étiré) | Partir des sources vraies (échappements, purges, évents), trois à quatre fois plus faible | près |
| 6 | **Glace des feux de bout d'aile laiteuse** en jeu (`09`) ; vrai : baie sombre, diodes nettes | Teinte (0,90 0,92 0,94), alpha 0,14 dans `msfs.py` l. 123 (deux copies) et `atelier/aile/famille.py` l. 62 | Teinte sombre et neutre comme le verre du poste (0,010 0,011 0,013), alpha 0,04 à 0,06 ; à voir en jeu | près |
| 7 | **Pare-brise appauvri dans la copie au poste détaillé** (`12`, `17`) : les borniers et barres claires du dégivrage électrique ont disparu, l'habillage clair du montant central aussi ; au pied du verre on voit plancher, ciel et apprêt vert. Dans la 0.7.0 ces pièces étaient là et il n'y avait pas de jour, comme sur le vrai F-HAHF | `cockpit_d/integration/outils/cabine.py` coupe CABINE_MESH devant a −152,4 (il allait jusqu'à z −2,42 dans la 0.7.0, il s'arrête à z −3,87 dans la copie) ; ces pièces (`pieces_fus_vitrage.py` l. 328 à 330, planche C) partent avec | Remettre VITRE_PB_DEGIVRAGE, rattaché aux vitres et plus à la cabine, sinon la prochaine intégration l'ôtera encore ; casquette noire jusqu'au verre. Encadrement et montant : à la zone poste, la coque neuve a déjà son contour clair en haut et sur les côtés (ne pas doubler) | près |
| 8 | **Reflets cassés** (`08`) : marches au-dessus de la porte du coffre et au pied du pare-brise, cassure au joint capot-fuselage (z −1,88), S sur les portes du capot, karmans. Écart à la surface lisse, courant / au pire : devant le pare-brise 1,3 / 3,0 mm, porte de capot 0,6 / 1,5, flanc avant 0,4 / 0,9, toit et aile 0,2 / 0,6 | Rangs espacés jusqu'à 75 mm ; normales tirées des facettes | Rangs tous les 25 à 35 mm, normales calculées sur la surface lisse, tangence à z −1,88 | près |
| 9 | **Facettes** : angle entre faces voisines (9 sur 10 en dessous) : bord d'attaque du stabilisateur 21°, dérive 16°, direction et profondeur 13°, boudins d'aile 12°, karmans 11 à 15° ; fuselage 3,5° (bon) | Bords d'attaque trop peu divisés, karmans triangulés au hasard | 4° au plus sur les peaux, 6° sur les bords d'attaque | près |
| 10 | **Tour du pare-brise** (`04`) : triangles en éventail très fins ; vis trop claires et cerclées ; filet trop large. Vrai N330KT : vis aux mêmes places, mais tête noyée dans la peinture, seul le creux de 4 à 5 mm se voit ; filet de 2 à 3 mm | Croix et cernes peints en clair | Couronne de rangs parallèles au verre ; vis en relief seul ; filet fin | près |
| 11 | **Hublots** (`05`) : cerclage noir et large bord crème en Raystudio ; vrai : deux filets clairs très fins, dedans sombre, horizon reflété | Livrée ; verre HUBLOTS sur une image de 64 pixels | Deux filets de métal clair, bord intérieur plus sombre ; places et contours inchangés | près |
| 12 | **Fente de volet claire** vue de dessous, volets rentrés (`10`, `11`) : la fente (4 à 8 mm) est juste, mais on voit un panneau clair derrière | Paroi MECANISME_AILE à y −0,39, bielles 2 et 3 | Fond presque noir | près |
| 13 | **Bout intérieur du boudin** : il s'arrête à x 0,780 et laisse 27 mm de peau peinte ; sur N961PG il va jusqu'au joint du karman | `cotes_aile.py` l. 74 : BOUDINS commence à 30,7 in ; le mastic finit à 29,66 | 29,7 in, des deux côtés | près |
| 14 | **Fil rouge et tirets blancs** au joint de la trappe avant, train rentré (`11`) : x 0,16, y −0,41, z −2,05 à −1,34 | On voit la paroi rouge du puits et les charnières (SOUTE) | Zone trains : fond du joint sombre, après avoir vérifié la couleur vue de dehors sur un vrai | près |
| 15 | **Étiquettes** : « N°0000 » à l'arrière gauche (N14NX porte « N°1588 ») ; carré visible autour de la marque jaune du carénage de volet (`10`) | Image de la livrée Raystudio | Numéro à faire choisir ; bord transparent | fin |
| 16 | **Dessous et dessus d'aile nus** : trappes de visite = rond de points sans bord de tôle (`11`) | Densité trop faible pour les traits | Joint fin et vis peintes en bandes | près |
| 17 | Vis du stabilisateur à 12 côtés visibles ; creux à bord dur au cône de queue (x 0,07, y 0,43, z −9,80), non vérifié sur un vrai | — | Pastilles ; adoucir après vérification | fin |
| 18 | Déjà signalés avant moi, non remesurés : toit 8 à 11 mm trop bas vers a −190 à −227, joint du cône de queue (a −365 à −368 au lieu de −363,6), bande centrale du capot trop large (8,3 à 8,6 in au lieu de 6,7), trait blanc sur l'arête dorsale (a −270 à −273) | `T/fuselage/a_integrer.md` | À traiter avec la peau | près |

**Vérifié et correct, ne pas y toucher** : aucune face à l'envers sur une trentaine de vues, volets rentrés ou sortis, train sorti ou rentré ; prise d'air sous l'échappement (ouverte, avec ses lames ; l'entrée NACA n'existe qu'à gauche) ; loquets du capot et leur filet rouge ; vis dorées de la dérive dans leur rondelle claire (N14NX) ; deux trous ronds sous le nez (sorties du séparateur) ; boudins d'aile continus (la coupure de N330KT est un reflet) ; grille du condenseur, ouïes, RAM AIR, bande antidérapante.

## b) Pièces, triangles et planches

**Où sont les 504 326 triangles du module FUSELAGE** (508 634 moins le câble de parc, 4 280, et une zone de clic, 28) : jamais visibles 134 137 (27 %) ; visibles seulement portes ouvertes 101 998 (20 %) ; seulement du dedans 5 524 (1 %) ; dehors, morceaux de moins de 3 cm 74 471 (15 %) ; de 3 à 30 cm 75 833 (15 %) ; **grandes peaux visibles 112 363 (22 %)**. Inutiles : dos de la peau avant 15 107, de la peau arrière 16 515, des karmans 9 040, cadres et tranches 31 628, cabine 22 096. Capot : 11 % jamais vus ; ailes : 14 %. Gros mangeurs : antennes et petits équipements, 49 141 triangles pour 0,8 m² (grille du condenseur 6 208, deux antennes à 3 110, un disque de 7 cm à 1 872) ; 209 vis de queue de 56 à 128 triangles.

| Pièce | Action | Triangles auj. → visé | Planche |
|---|---|---|---|
| Peau avant (PEAU_AV_*, panneau droit) | refaire le maillage | 47 010 → 32 000 | A |
| Peau de cabine et arrière (PEAU_MI_*, PEAU_AR_*) | refaire le maillage | 33 566 → 28 000 | F, B |
| Karmans | refaire | 32 550 → 20 000 | B |
| Dérive, direction, compensateur | retoucher (bords d'attaque) | 20 132 → 17 000 | Q |
| Stabilisateur, profondeurs, compensateurs | retoucher | 32 487 → 22 000 | Q, droite = miroir |
| Cône de queue | retoucher | 8 748 → 4 500 | Q |
| Quilles, ouïes, dessous arrière | retoucher | 15 214 → 6 500 | Q |
| Antennes, grille, prises, petits équipements | alléger, formes gardées | 49 141 → 15 000 | Q |
| Cadres et tranches fixes (OUVRANTS) | zone portes | 76 319 → 40 000 | P, T |
| Pare-brise, hublots, vitres | refaire bord et verre | 2 266 → 6 000 | V |
| Étiquettes ; films d'immatriculation | retoucher ; garder | 3 978 → 4 000 ; 3 680 | E ; I, J |
| Bandes et pastilles de la peau | créer | 0 → 25 000 | R, U |
| Capot, peau ; capot, dedans (zone moteur) | retoucher | 92 983 → 62 000 ; 26 952 → 18 000 | K ; I |
| Peau d'aile, gauche et droite | retoucher | 31 805 et 32 440 → 29 000 chacune | W |
| Volets, ailerons, aérofreins, ailerettes, radar, carénages | retoucher | 30 654 et 21 445 → 21 500 et 15 500 | Y |
| Mécanisme d'aile | alléger, assombrir le fond | 69 824 et 65 253 → 42 500 chacun | X |
| Glaces des feux de bout | retoucher la matière | 764 chacune → 764 | — |

**Planches 4K.** Le découpage déjà posé dans `T/refonte` (A, F, B, Q, D) convient : je le garde, avec la finesse que donnent les surfaces vraiment vues, faces cachées ôtées et planche remplie à 80 % (mesuré, `travail/planches_neuves.py`).

| Planche | Surface vue | px/mm auj. → possible | Miroir |
|---|---|---|---|
| A avant ; F cabine sans karmans ; B arrière et karmans | 7,9 ; 10,6 ; 10,6 m² | 0,73 → 1,30 ; 0,44 → 1,13 ; 0,44 → 1,13 | non : livrée et textes |
| Q queue | 21,7 m² ; 16,0 avec miroir | 0,62 → 0,79 ; 0,92 | **stabilisateur seul** (uni dans les deux livrées regardées) ; jamais la dérive (logo, immatriculation) |
| D dehors des portes | 4,1 m² | 0,58 → 1,8 | non |
| K capot | 7,6 m² | 1,00 → 1,33 | non |
| W ; Y ; X (une aile) | 12,7 ; 5,5 ; 2,5 m² | 0,92 → 1,03 ; 1,06 → 1,57 ; 0,77 → 2,3 (ou 1,15 en 2048) | déjà fait : droite = gauche ; textes à part |

Un joint de 1 mm demande 6 px/mm : aucune planche de peau n'y arrivera, les bandes R (6 à 16 px/mm) et U (16) si. COMP et relief des peaux peuvent donc rester en 2048, sauf A et K. Toute nouvelle découpe oblige à repeindre les cinq livrées (texture, BLANC_NEUTRE, CONE_NOIR, NOIR_INTEGRAL, RAYSTUDIO_N530VX) : d'où l'intérêt de bandes communes à toutes.

## c) Ce que le vrai 960 montre et que nous n'avons pas (ou qui ne se voit pas)

| Le vrai 960 | Source |
|---|---|
| Peinture brillante comme un miroir, reflets nets et un peu ondulés | N14NX `T/fuselage/recherche/empennage/photos/aero25_833_960.jpg` ; N330KT `T/ailes/recherche/photos_videos/…_6000.jpg` |
| Noir satiné avec boudins plus brillants, cerclages de hublots clairs, vis claires au karman, antennes et support de radar restés blancs : la meilleure référence pour Raystudio | N132, `T/ailes/recherche/photos_videos/TBM960_N132_*.jpg` |
| Bande grise tout autour du pare-brise, dans le verre (tranche du vitrage) | N961PG, même dossier |
| Filet de mastic de 2 à 3 mm et vis à peine marquées autour du pare-brise | N330KT |
| Embouts distincts aux deux bouts du boudin de dérive, vis cuivrées | N14NX, haut de dérive |
| Joint sombre autour de l'emplanture du stabilisateur, avec ses vis | N14NX |
| Raccords du boudin d'aile à 2,80, 4,35 et 5,86 m de l'axe, lisibles comme un trait | N961PG, N4MD (les nôtres existent, cachés par les nuages) |
| Dessus du nez : une seule prise ronde (RAM AIR, présente chez nous). Le manuel (p. 322) parle aussi de deux grilles rectangulaires : **aucune sur F-HAHF, ne pas les ajouter** | `T/fuselage/recherche/antennes/img/z_960_dessus.jpg` |
| Joints : deux transversaux seulement (a −146,1 et −170,5), un sur chaque épaule du toit (x ±0,335), un en bas de flanc ; rivets de 4 mm au pas de 15,7 à 29 mm, noyés | `cotes_fuselage.py` l. 73, `T/fuselage/faits_structure.txt` l. 57 à 69 : déjà posés chez nous, trop fins pour nos planches |
| Gouvernes de profondeur qui pendent à l'arrêt | N14NX au salon : idée pour l'état « moteur coupé » |

Rien à inventer en plus : dessus d'aile et ventre du vrai sont sobres (F-HAHF vu du dessus, N132 vu de dessous).

## d) Mécanismes et animations à garder (noms exacts, durée en secondes)

- **FUSELAGE** : GOUVERNE_DIRECTION 3,33 (QUEUE_DIRECTION) ; COMPENSATEUR_DIRECTION 3,33 (QUEUE_TAB_DIR) ; GOUVERNE_PROFONDEUR 3,33 (QUEUE_PROFONDEUR_G, _D) ; COMPENSATEUR_PROFONDEUR 3,33 (QUEUE_BIELLES_PROF_G, _D, QUEUE_TAB_PROF_G, _D) ; TRAPPE_OXYGENE 2,00 (KARMAN_PORTE_OXY, dans le karman droit à refaire) ; TRAPPE_GPU 2,00 (GPU_TRAPPE, GPU_GACHETTE, GPU_LOQUET) ; ISSUE_SECOURS 4,00 (ISSUE, ISSUE_CACHE, ISSUE_POIGNEE_EXT, _INT). Portes : PORTE_CABINE 6,67, PORTE_PILOTE 5,33, PORTE_COFFRE 3,33 (zone portes).
- **CAPOT** : CAPOT_PORTE_G et CAPOT_PORTE_D 3,33 (PORTE_x, TIGE_x, TIRANT_x).
- **AILE_GAUCHE, AILE_DROITE** : AILERON_G, _D 3,33 (AILERON_x, AILERON_JOINT_x, COMMANDE_*) ; COMPENSATEUR_AILERON_G 2,00 (TAB_G, TAB_TIGE_1_G, TAB_TIGE_2_G), **à gauche seulement** ; VOLET_G, _D 11,33 (VOLET_x, ARBRE_E/I, BIELLE_0 à 4, ECROU_E/I, GALET_C/E1/E2/I1/I2, VERIN_VOLET_E/I, VIS_E/I).
- **Feux et films** : QUEUE_FEU_DIODES, QUEUE_FEU_ECLATS, QUEUE_FEU_VERRE ; SAUMON_LUMIERE_ECLAT, NAV_ROUGE (gauche) ou NAV_VERTE (droite), PHARE, RECONNAISSANCE, ROULAGE ; IMMAT_G, _D, IMMAT_DERIVE_G, _D, IMMAT_GOUVERNE_G, _D (immatriculation choisie dans le jeu : si la peau bouge, les films suivent à la même distance).
- Clic : ISSUE_BAIE_MESH, GPU_TRAPPE_MESH, KARMAN_PORTE_OXY_MESH, PRISE_DE_PARC_MESH. Ne pas renommer, ne pas déplacer les origines.

## e) Ordre de travail et points à vérifier

1. **Réglages seuls, sans rien remodeler, gain visible tout de suite** : constats 2, 4, 5, 6, 12, 13, 15 (une ligne de code ou une couleur chacun). C'est ce qui saute aux yeux sur les photos. Juste après, avec la zone poste : dégivrage et pied du pare-brise (constat 7).
2. **Bandes à ajouter à R et U** (relief seul, couleur de la livrée conservée) : `joint_tole` (creux de 1,3 mm) ; `mastic_peint` (2 à 3 mm) ; `vis_peinte` de 4,5 et 8,5 mm (tête noyée, seul le creux se voit) ; `rivets_peau` de 4 mm, au pas de 15,7, 18, 19, 27 et 29 mm, à peine marqués ; `joint_noir` de 4 mm. Les poser d'abord sur la seule peau avant, et regarder dans le jeu : une étiquette avec relief n'y a encore jamais été essayée.
3. **Karmans**, puis peau avant, capot (joint z −1,88), cabine et arrière, tour du pare-brise, hublots.
4. Queue, puis ailes : bords d'attaque, équipements allégés, fonds sombres.
5. Repeindre les cinq livrées, puis refaire les niveaux : de 13 m le jeu montre le niveau 1 (cahier budget), donc bandes gardées aux niveaux 1 et 2.

**Contrôles** (dossier `travail`) : `vues.py karman_av,pb_avant,capot_g modes=jeu,zebre0,maille` (reflets et maillage), `replis.py` (plis), `vraie.py` avec `cam_kt3.npy`, `cam_nx4.npy`, `cam_n961_tout.npy` (notre avion sous la caméra des trois photos ; écart de forme à garder sous 2 cm, 3 pour les hublots).

**Non vérifié** : origine des pointillés au sol ; teinte de la glace des feux et de la fente de volet dans le jeu ; rugosité des boudins ; largeur de la bande grise du pare-brise ; creux du cône de queue ; couleur du joint de la trappe avant vue de dehors ; place des hublots (caméra calée sans eux, `hub_cale.py` : 26 à 32 mm trop en avant à gauche sur N330KT ; à droite, de 10 mm trop en arrière pour le premier à 29 mm trop en avant pour le dernier sur N961PG ; le relevé de N90KJ dit l'inverse pour ce dernier). **À faire choisir** : antennes et support de radar blancs (comme N132) ou noirs, numéro de série.
