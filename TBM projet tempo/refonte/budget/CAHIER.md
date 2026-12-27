# Budget, mémoire et règles MSFS 2024 pour la refonte du TBM 960 (25/12/2026)

T = H:/TBM 980/TBM 960/TBM projet tempo. D = https://docs.flightsimulator.com/msfs2024/retail/ . Mo = million d'octets, réductions comprises. « Niveau 0 » = le plus détaillé.
Mesuré dans le paquet installé `rays-aircraft-tbm960-cockpit` (lecture seule) et sa copie source `T/cockpit_d/integration/essai/paquet/PackageSources`. Tables complètes ici : `niveaux.txt`, `textures.txt`, `budget.txt`, `pire_vue.txt`.

**À retenir** : 1) sur la photo de la personne, le jeu montre notre niveau 1, pas notre niveau 0 : les portes y tombent de 186 540 à 22 617 triangles, avec des trous. 2) Le fuselage a deux fois trop de sommets. 3) La mémoire vidéo est la ressource serrée, pas le calcul. 4) La refonte tient dans 1,65 M de triangles et 900 Mo de textures : on enlève ce qui ne se voit jamais (faces cachées, vis en volume), le détail visible, lui, augmente. Les chiffres du tableau b sont des plafonds, pas des objectifs à remplir. 5) « Tout en 4K plein » ferait 1 495 Mo, une fois et demie l'alerte du jeu, pour un gain invisible sur des peaux lisses : déconseillé. La couleur reste en 4K partout où l'œil s'approche, et la normale aussi partout où il y a du relief. À dire à la personne, qui demande « PBR 4K ».

## a) Constats

| # | Constat | Preuve | Cause | Correction |
|---|---|---|---|---|
| 1 | À 13 m, fuselage, portes et cabine s'affichent au niveau 1 : 80 834 triangles au lieu de 514 085 | `niveaux_zoom.png` : le trou et la fente du haut de porte sont dans la photo et dans le niveau 1, pas dans le niveau 0 ; vis et étiquette de marche absentes des deux | 509 984 sommets pour une limite de 250 000 : le niveau 0 ne s'affiche qu'à moins de 10,1 m du centre (8,4 m au réglage Medium) | couper le module en quatre ; chaque module à 250 000 sommets au plus |
| 2 | Le niveau 1 a des trous | `trous_porte_cabine_ouvert.png` : 1 438 pixels faux (0,81 %) ; `trous_porte_pilote_ouvert.png` : 1 153 (1,22 %) ; queue : 0,03 % | niveau 1 coupé à 12 % pour les portes, 18 % pour la cabine | niveau 1 à 45-50 % du niveau 0, contrôlé portes ouvertes |
| 3 | 142 318 triangles du fuselage (29 %) et 56 m² sur 151 ne se voient jamais | `faces_bilan.py`, rayons portes ouvertes et fermées | doubles peaux et dos des garnitures (supposé) | les supprimer ; vérifier en jeu qu'aucune lumière ne passe |
| 4 | 15 890 morceaux de moins de 3 cm (vis, rivets) portent 490 830 triangles et 33 % des sommets dehors | `petites_pieces.py` | chaque vis est un volume, et le niveau 1 les efface | une décalcomanie de 2 triangles par vis, vue à tous les niveaux proches |
| 5 | 1,08 sommet par triangle (0,59 sans les coupures) | `sommets.py` | arêtes dures (x 1,6) et îlots de texture trop découpés (x 1,5) | chanfreins à normales pondérées, îlots plus grands : 0,75 au plus |
| 6 | Peaux lisses et satinées | `nous_930_peau.png`, `nous_vrai960_peau.png` ; relief sur 0,9 à 3,6 % des pixels des peaux ; aucune matière vernie | normales en 2048 : un pixel = 2,7 à 4,5 mm, un rivet n'y tient pas | vernis (ClearCoat), bandes de rivets et vis en décalcomanie, joints en normale 4K |
| 7 | Feuilles mal remplies : cabine 38 %, fuselage arrière 48 %, capot 54 % | `matieres.json` | îlots petits et espacés, faces cachées comprises | remplir à 80 % : fuselage arrière 0,44 → 0,75 px/mm, portes 0,58 → 0,92, cabine 0,36 → 0,67, sans un Mo de plus |
| 8 | 834,5 Mo de textures, et quatre jeux du poste installé (COQUE, PLAFOND, VOLANTS, CONSOLE) sont encore des bouche-trous de 256 pixels : ≈ 980 Mo avant toute refonte | en-têtes KTX2, `textures.txt` | jeux à moitié vides, groupe de parc sur trois feuilles 4K | tableau b |
| 9 | 79 matières au niveau 0, 61 au niveau 3, 44 au niveau 4 | `niveaux.json` ; limites 65, 20 et 20 | une matière par lampe, aucune fusion en bas | 61 visibles + 2 invisibles (collision, clic) ; niveaux 3 et suivants sur une seule feuille |
| 10 | 97,6 % des triangles portent une ombre, et une face ombrée compte jusqu'à cinq fois | `niveaux.json` ; D analyseur | option jamais coupée | pas d'ombre pour vis, décalcomanies, petites pièces et dedans du moteur |
| 11 | Aucun portail de lumière sur nos vitres | pas d'extension `ASOBO_sky_portal` dans fuselage, poste et aile | jamais posé | un par vitre, tourné vers le dedans (surtout pour l'éclairage des personnages) |

État par module (installé) : triangles par niveau ; sommets et appels de dessin du niveau 0 ; textures.

| Module | Triangles par niveau | Sommets | Appels | Mo (textures) |
|---|---|---|---|---|
| Fuselage | 514 085 / 80 834 / 27 231 / 13 691 / 7 663 | 509 984 | 117 | 165,0 (17) |
| Moteur | 325 361 / 116 718 / 46 461 / 16 142 / 4 415 / 82 | 345 630 | 19 | 91,1 (12) |
| Cockpit | 214 235 / 69 201 / 15 890 / 3 608 / 387 | 176 999 | 569 | 144,7 (25) |
| Train avant | 185 240 / 56 272 / 13 422 / 4 177 / 1 739 | 245 878 | 32 | 100,7 (9) |
| Ailes G / D | 148 532 et 135 339 / 59 087 et 55 184 / 21 670 et 19 958 | 168 381 et 155 412 | 59 et 55 | 106,3 (13, communes) |
| Capot | 120 835 / 40 918 / 11 805 / 2 249 / 990 | 118 743 | 15 | 67,1 (6) |
| Hélice et cône | 81 293 / 31 507 / 9 309 / 3 232 / 420 (14 os) | 71 459 | 5 | 58,7 (6) |
| Groupe de parc | 74 018 / 33 260 / 12 071 / 4 152 / 1 198 (20 os) | 93 292 | 50 | 83,9 (11) |
| Trains principaux, chacun | 66 951 / 24 967 / 8 282 / 2 556 / 1 012 (34 os) | 105 070 | 23 | avec l'aile |
| Cales x 3, tablette | 16 240 chacune ; 16 963 | 13 100 env. chacune ; 16 300 env. | 12 ; 9 | 16,8 (4) ; 0,3 (2) |
| **Total** | **1 998 785 / 608 185 / 196 797 / 69 010 / 24 153** | **2 152 500** | **994** | **834,5 (105)** |

108 os, 371 animations. La livrée pèse 293,6 Mo de plus sur le disque, mais remplace les feuilles de même nom (supposé). DA62 officiel : 1 133 429 triangles dans le modeleur, 704 450 affichés vus du saumon (D principes). TBM 930 d'Asobo : **non lisible** (archive protégée ; `COMPARAISON.md` ne donne aucun chiffre) : on ne juge que ses captures.

## b) Budget et liste des pièces

Écriture des jeux : couleur + COMP + normale, en milliers de pixels ; « HQ » = +QUALITYHIGH (deux fois plus lourd que sans pour couleur et COMP). Chaque zone décide de la forme ; ici, seulement le plafond.

| Pièce (module visé) | Action | Triangles auj. → visé | Jeu visé | Mo auj. → visés | Matières |
|---|---|---|---|---|---|
| Fuselage avant (FUSELAGE) | refaire | 47 010 → 45 000 | 4 HQ + 2 HQ + 4, vernis | 30,8 → 50,3 | 1 |
| Fuselage arrière (FUSELAGE) | refaire | 66 116 → 55 000 | 4 HQ + 2 HQ + 4, vernis | 30,8 → 50,3 | 1 |
| Vitrages, feux, étiquettes (FUSELAGE) | retoucher | 15 868 → 15 000 | étiquettes 4, une feuille pour tout l'avion | 28,0 → 22,4 | 9 |
| Empennage (EMPENNAGE, à créer) | retoucher | 125 722 → 65 000 | 4 HQ + 2 + 2, vernis | 30,8 → 30,8 | 1 |
| Portes, escalier, tranches, cadres (PORTES, à créer) | refaire | 186 540 → 175 000 | 4 HQ + 2 HQ + 4 | 30,8 → 50,3 | 1 |
| Cabine sans sièges (CABINE, à créer) | refaire | 59 301 → 70 000 | 4 + 2 + 4 | 19,6 → 36,4 | 1 |
| 4 sièges passagers (CABINE) | refaire | 13 528 env. → 100 000 | un seul siège déplié : 4 + 2 HQ + 4 | 0 → 39,1 | 1 |
| Cockpit et 2 sièges (COCKPIT) | garder, finir | 214 235 → 230 000 | 4 jeux 4 + 2 + 4 ; 3 jeux 4 + 2 + 2 ; gravures | 144,7 → 239,1 | 16 |
| Capot (CAPOT) | retoucher | 120 835 → 85 000 | dehors 4 HQ + 2 HQ + 4, vernis ; dedans 2 | 67,1 → 61,5 | 2 |
| Moteur (MOTEUR) | refaire | 325 361 → 225 000 | 2 jeux 4 + 2 + 4 | 91,1 → 74,3 | 4 |
| Hélice et cône (HELICE) | retoucher | 81 293 → 65 000 | pales 4 + 2 + 2 ; cône 2 HQ | 58,7 → 36,4 | 4 |
| Peaux des ailes (AILE_G, AILE_D) | retoucher | 116 344 → 95 000 | 2 jeux 4 HQ + 2 + 2, vernis | 61,5 → 61,5 | 4 |
| Volets et mécanismes (AILE_G, AILE_D) | retoucher | 135 077 → 85 000 | 4 + 2 + 2 | 19,6 → 19,6 | 1 |
| 3 jambes de train | retoucher | 197 960 → 150 000 | un jeu commun 4 + 2 + 4 | 64,3 → 36,4 | 2 |
| 3 roues | retoucher | 58 073 → 50 000 | 2 + 2 + 2 (3,5 millions de pixels utiles sur 4,2 : juste) | 11,2 → 11,2 | 1 |
| Logements et trappes de train | retoucher | 80 275 → 60 000 | 4 + 2 + 2 | 44,7 → 19,6 | 1 |
| Groupe de parc | retoucher | 74 018 → 50 000 | une feuille au lieu de trois | 83,9 → 25,9 | 6 |
| Cales x 3 | retoucher | 48 698 → 12 000 | 1 + 1 + 1 | 16,8 → 4,2 | 2 |
| Tablette | garder | 16 963 → 17 000 | 2 HQ + 1 + 1 | 0,3 → 7,7 | 2 |
| Commun : vis et rivets ; 4 cartes de détail (cuir, moquette, peau d'orange, métal brossé) | créer | 0 | 2 ; 1 | 0 → 22,4 | 1 |
| **Total** | | **1 983 217 → 1 649 000** | | **834,5 → 899** | **79 → 61 + 2 invisibles** |

- **Mémoire, pourquoi 900 Mo** : mesuré à 0 h 58 pendant qu'elle jouait : 10,2 à 10,35 Go pris sur 12,28 ; le jeu 6,3 Go, les autres programmes 3,9 Go (Blender 1,3, bureau 1,2, NVIDIA 1,0, Discord 0,8). Il reste ≈ 2 Go ; j'en garde 1 de réserve pour les aéroports chargés (choix prudent). Textures + géométrie, tous niveaux : 834 + 145 = 979 Mo aujourd'hui, 1 125 une fois le poste fini sans refonte, **899 + 92 = 991 visés**. La refonte ne demande donc presque rien de plus que l'avion qui tourne déjà, et reste sous 1 Go, première alerte de l'analyseur du jeu. C'est au-dessus des 600 Mo conseillés : à dire. Fermer Blender rend plus (1,3 Go) que toute économie de textures.
- **Réglages du jeu** : `UserCfg.opt` dit « Custom », objets à 0,5 (= Medium), textures à 2 : le jeu n'est **pas** tout en ultra. Même avion selon le réglage des textures : Ultra 899 Mo, High 533, Medium 225 (en High, normales et COMP passent à la moitié). Pour voir de vraies normales 4K, il faut Ultra. Avec les objets en Medium, à 13 m, la peau passera au niveau 0 mais les portes resteront au niveau 1 : ce niveau doit donc être beau (≈ 80 000 triangles au lieu de 22 617). Avec les objets à 100 %, elles passent au niveau 0 jusqu'à 14,9 m.
- **Calcul** : carte occupée à 57-62 % : il y a de la marge. Pire vue simulée (`pire_vue.py`) : 1,41 → 1,20 M capot fermé ; 1,85 → 1,49 M tout ouvert avec groupe et cales. La marge sous 1,5 M est mince : un auteur qui dépasse son plafond le dit avant de livrer. Vue médiane : 0,42 → 0,72 M au réglage Medium, car le niveau 0 se verra plus loin : portes jusqu'à 10,7 / 14,9 / 20,8 m (Medium / High / Ultra).
- **Si ça saccade**, dans l'ordre : normales du moteur, des jambes et de la cabine en 2048 (−67 Mo), une seule feuille pour les deux peaux d'aile (−31), fuselage arrière en normale 2048 (−17).
- **Économies qui ne se voient pas** : constats 3, 4, 5 et 7 ; jambes sur une feuille (11,6 millions de pixels utiles sur 16,8), logements et trappes sur une autre (10,9) ; 20 pièces de la queue, antennes surtout, prennent 35 782 triangles (jusqu'à 3 110 pour 25 cm) ; gaines et faisceaux du moteur : 64 362 triangles, 20 % du moteur ; livrée limitée aux feuilles vraiment repeintes (−95 Mo de disque chacune, `doublons.json`) ; la copie d'essai `-cockpit` répète 983 de ses 1 128 Mo de textures déjà présents dans la version principale `-nez` (disque seulement, seul l'avion chargé compte en mémoire : supposé).

## c) Ce que le vrai 960 montre et que nous n'avons pas

| Manque | Source |
|---|---|
| Vernis brillant : le ciel et l'herbe se reflètent dans le bas du capot de N330KT | photo du 9/4/2024, Wikimedia Commons ; `T/fuselage/recherche/photos/vues/c_N330KT.jpg` ; image `nous_vrai960_peau.png` (référence interne, ni livrée ni publiée) |
| Rangées de rivets noyés, ≈ 50 000 par avion, au pas de 15,7 à 29 mm, presque effacés sous 8 couches de peinture : à faire très faibles, pas comme sur le 930 | `T/fuselage/faits_structure.txt` l. 65 à 69 (mesure sur photo d'usine, estimation) |
| Joints de tôle en long et en travers, positions déjà relevées | même fichier, l. 45 et 57 à 63 |
| Vis apparentes, peu nombreuses et bien placées : 32 autour du panneau droit du nez, 8 au karman droit, 7 ou 8 sur le coin de porte cabine, 12 ou plus par côté au dégivreur de l'empennage, double rang de rivets au pare-brise. Nous en avons en volume, mais elles s'effacent au niveau 1 ; place de chacune non vérifiée ici | `T/fuselage/faits_photos.txt` l. 53, 69, 77, 83, 87, 127 |
| Sièges en cuir : ruban, surpiqûres serrées, empiècement perforé. Les nôtres : ≈ 3 400 triangles chacun, sans feuille à eux | `T/cockpit_d/cabine/sources.md` l. 13, 22, 23 (photos F-HAHF et Daher) |
| Rayures et traces de doigts sur les vitrages, salissures, micro-rayures, givre | non vues sur photo ; textures officielles prêtes : `C:/MSFS 2024 SDK/SharedAssets/texture` (Glass, Dirts, DetailMap) |

## d) Mécanismes et noms à garder exactement (durée en secondes)

- **Portes** : PORTE_CABINE 6,67 (PORTE_CABINE, ESCALIER, ESC_MARCHE_BAS, ESC_MARCHE_MI, ESC_BARRES, RAMPE…, os CABLE_CAB_AR_A/B et CABLE_CAB_AV_A/B) ; PORTE_PILOTE 5,33 (PORTE_PILOTE, MP_HAUT, MP_BAS, PP_LEVIER_EXT, PP_BOUTON, os PP_CORDON_A/B) ; PORTE_COFFRE 3,33 (PORTE_SOUTE, SOUTE_LOQUET_AR/AV, SOUTE_GACHETTE_AR/AV…) ; TRAPPE_GPU 2,00 (GPU_TRAPPE, GPU_LOQUET, GPU_GACHETTE) ; ISSUE_SECOURS 4,00 (ISSUE, ISSUE_CACHE, ISSUE_POIGNEE_EXT/INT) ; TRAPPE_OXYGENE 2,00 (KARMAN_PORTE_OXY). Côté poste : POR_013 5,33 suit PORTE_PILOTE ; tablette : TAB_PORTE 5,33.
- **Queue** : GOUVERNE_DIRECTION 3,33 (QUEUE_DIRECTION), COMPENSATEUR_DIRECTION (QUEUE_TAB_DIR), GOUVERNE_PROFONDEUR (QUEUE_PROFONDEUR_D/G), COMPENSATEUR_PROFONDEUR (QUEUE_BIELLES_PROF_D/G, QUEUE_TAB_PROF_D/G).
- **Ailes** : AILERON_G/D 3,33, COMPENSATEUR_AILERON_G 2,00, VOLET_G/D 11,33. **Capot** : CAPOT_PORTE_G/D 3,33 (PORTE_x, TIGE_x, TIRANT_x : la barre qui tient le capot). **Moteur** : MOTEUR_BOUCHON_HUILE 3,33 (BOUCHON_HUILE, ATTACH_POINT_Oil_Dipstick), COMPARTIMENT_MOTEUR, MOTEUR_PUITS. **Hélice** : PROPELLER_PITCH 12,00, PROP_DETAIL, PROP_ROTATION, CONE_HELICE.
- **Trains** : TRAIN_AVANT 13,33, TRAIN_AVANT_DIRECTION 12,00, TRAIN_AVANT_ROUE 0,27 (ROUE_DETAIL, ROUE_FLOUE), TRAIN_PRINCIPAL_x 6,67, AMORTISSEUR_PRINCIPAL_x 1,67, ROUE_PRINCIPALE_x 2,00 ; points CALES_POINT, COULISSE_G/D.
- **Groupe** : GPU_CABLE, GPU_APPROCHE 6,00, GPU_PORTE, GPU_ARRET_URGENCE, GPU_BOUTON_MARCHE, GPU_SECTIONNEUR, GPU_SELECTEUR, GPU_VENTILATEUR, GPU_SOL_*. **Tablette** : TAB_CORPS, TAB_GRIFFES 3,33. **Cockpit** : 332 animations, liste dans son modèle.
- **Noms lus par les réglages** : clics PORTE_CABINE_MESH, ESCALIER_MESH, PORTE_PILOTE_MESH, PORTE_SOUTE_MESH, GPU_TRAPPE_MESH, ISSUE_MESH, KARMAN_PORTE_OXY_MESH, PRISE_DE_PARC_MESH ; feux LUM_*, PP_PHARE_DIODES, QUEUE_FEU_DIODES, QUEUE_FEU_ECLATS, SOUTE_ECLAIRAGE, CABINE_PLAFONNIERS, SAUMON_LUMIERE_* ; volumes TBM960_COL_*. Si une pièce change de module, son comportement et ses feux (`systems.cfg`) la suivent.

## Règles officielles (limite = le jeu l'applique ; conseil = recommandation)

| Règle | Type | Page (après D) |
|---|---|---|
| Avion entier, tout compris : 1 500 000 triangles, 65 matières, 600 textures à 100 % d'écran ; 700 000 / 60 à 75 % ; 350 000 / 40 à 55 % ; 100 000 / 20 à 35 % ; 50 000 / 20 à 8 % ; 10 000 / 6 à 5 % ; 100 / 1 à 1 % | plafond | models-and-textures/modeling/aircraft/aircraft-modeling-general-principles/ |
| Sommets par fichier : 250 000 à 100 % d'écran ; un niveau trop lourd est sauté. Seuil réel = le plus grand entre minSize et la courbe ; mêmes sommets : x 1,4 en High, x 2 en Medium | limite | models-and-textures/modeling/lods/lod-selection-system/ |
| 7 niveaux au plus, chacun à 50 % au plus du précédent | conseil | models-and-textures/modeling/lods/lod-technical-information/ |
| Trains animés jusqu'au niveau 4 ; une seule texture aux niveaux 4 et 5 ; ne pas ôter le dos des trappes | conseil | …/aircraft/airframe/airframe-lods/ |
| Portes animées à tous les niveaux sauf le dernier ; dehors et dedans avec les mêmes images clés | conseil | …/aircraft/airframe/doors-hatches-and-canopies/ |
| Textures : 150 Mo (petit avion) à 600 Mo (gros), poste compris. En High : normales et COMP à la moitié | conseil | models-and-textures/textures/texturing-technical-information/ |
| Analyseur : orange à 1 Go de mémoire graphique, rouge à 2 ; orange à 450 matières ; faces d'ombre : orange à 10 M | seuils | devmode/menus/tools_info/the-simobject-statistics-profiler/ |
| Un petit avion tient en long sur 2 048 pixels (0,19 px/mm), le détail vient des décalcomanies. Nous : 0,44 à 0,73, soit 2 à 4 fois plus : ce n'est pas la taille des feuilles qui manque. La table des tailles s'arrête à 4096 | conseil | …/aircraft/airframe/airframe-textures-and-materials/ |
| Coordonnées de texture sur 16 bits : au-delà de 0,5, pas de 2 pixels en 4096, 4 en 8192 (vérifié dans nos fichiers) : 8192 n'apporte rien de net, pour 4 fois le poids. Souder, ôter les faces cachées ; appels de dessin ≈ objets x matières (aucun plafond trouvé) | conseil | models-and-textures/modeling/modeling-technical-information/ |
| Creux en normale, silhouette en volume, décalcomanies à 1 mm au plus de la peau ; un portail de lumière par vitre qui montre un intérieur | conseil | …/aircraft/airframe/airframe-details/ et exterior-lights/ |
| Vernis : matière ClearCoat sur peinture et décalcomanies ; six salissures, comptées dans les triangles | conseil | …/aircraft/airframe/clearcoat/ et dirt-and-grime/ |
| Textures communes : dossiers `fallback.N` de texture.cfg (déjà utilisé par l'aile droite) ; « Wear » et « Tire » sans effet aujourd'hui | fait | content-configuration/textures/ ; models-and-textures/textures/materials/ |

## Règles de fabrication pour tous (déjà éprouvées : `cockpit_d/CAHIER.md` ch. 5 à 7, `socle/MODE_D_EMPLOI.md`, `atelier/commun/msfs.py`)

1. **Noms** : sans accent, espace ni `$`. Pièce fixe en `_MESH`, `_FIXE`, `_VERRE`, `_LUM` ; origine d'une pièce mobile **sur son axe** ; une matière par jeu ; pas de matière nouvelle sans accord. Échelle 1, mètres.
2. **Maille** : quadrangles qui suivent les arêtes, chanfrein de 0,3 à 1 mm, normales pondérées, tout soudé. Un rond vu à 25 cm : 0,15 mm d'écart au plus. Ni trou, ni face retournée, ni double, ni pièce qui flotte, butées comprises. Aucun point isolé : la sphère du module en dépend. Couleur de sommet blanche ; son alpha dose les cartes de détail.
3. **Niveaux** : 100 / 45-50 / 16-20 / 5 / dernier à 500 sommets et une texture ; 250 000, 140 000, 75 000, 30 000 sommets au plus. minSize écrits : 25 / 20 / 7 / 2,5 / 0 (la courbe des sommets décide presque toujours), sauf au niveau 0 : moteur 80, ailes 70, train avant 60, trains principaux 45, groupe 40 ; ce sont les seuils de la simulation. Mêmes noms, origines et animations. La sphère du **dernier** niveau (`avion/src/plein_format.py`) et la boîte au repos des pièces à os (`champ_peaux.py`) décident de l'affichage. Réduire sans toucher aux bords d'ouverture (portes, hublots, trappes) ni à la silhouette.
4. **Textures** : `_ALBD` (sRGB), `_COMP` (rouge occlusion, vert rugosité, bleu métal, linéaire), `_NORM` (**DirectX**), PNG ; COMP et normales en 16 bits. Couleur entre 18 et 235. Îlots espacés de 8 pixels, marges remplies, feuille remplie à 80 %, coupure à chaque arête dure. Petits textes dans le quart haut gauche de l'image (coordonnées sous 0,5 : deux fois plus précis). Occlusion : dedans des portes et trappes cuit ouvert, dehors cuit fermé, jamais noire sur une pièce mobile. Densité : 8 px/mm commandes et textes, 4 sièges, 0,7 à 1 peaux. Pas de miroir là où une livrée ou un texte passe.
5. **Vernis** : `msfs_clearcoat`. La carte vernis est **obligatoire** : RGB blanc = transparent, alpha = rugosité (schéma du SDK et page D ; l'étiquette de l'exporteur dit « R, G » : suivre le schéma) ; une petite image unie suffit (supposé). « Use Uniform Roughness » : la rugosité de COMP devient celle du vernis, la livrée garde donc la main. Peau d'orange en normale répétée. Essayer d'abord sur le capot seul, sous la pluie, avec les films d'immatriculation.
6. **Décalcomanies** : `msfs_decal`, BLEND, tous les mélanges à 0 sauf la normale à 1 pour vis et rivets, sans ombre, maille très simple. Vis en volume seulement si on la voit à moins de 30 cm (tranches de porte, poste). **Verre** : pièces à part ; `msfs_windshield` pour pare-brise et hublots, `msfs_glass` pour les feux.
7. **Drapeaux** : +QUALITYHIGH sur couleur peinte et COMP des peaux vernies ; +NOREDUCTION (mot des fichiers du SDK ; l'exporteur écrit +NOREDUCE, à essayer) sur gravures et étiquettes. Dans les fichiers compilés, les normales des sommets sont sur 8 bits (mesuré) : resserrer la maille là où le vernis brille.
8. **Pièges payés** : `ASOBO_unique_id` sur chaque nœud ; ne jamais ouvrir le SimObject Editor ; clics perdus sur une pièce attachée à une pièce attachée, donc attacher les nouveaux modules à la racine (comme la tablette) ; image source plus vieille que la dernière compilation ignorée sans `-Tout` ; film d'immatriculation à garder devant la peau au niveau 2 ; os : 4 influences au plus, seulement pour câbles, flexibles et pales.

## e) Ordre de travail et points à vérifier

1. Couper FUSELAGE en FUSELAGE, EMPENNAGE, PORTES, CABINE avec les pièces actuelles, ôter faces cachées, refaire les niveaux 1 et 2. Gain visible tout de suite, sans rien remodeler. Essayer clics, feux et sons des portes en jeu.
2. Matière vernie, planche de vis et rivets, quatre cartes de détail : une seule fois, avant les zones.
3. Portes, puis peaux, sièges et cabine, moteur ; ensuite capot, trains, ailes ; groupe, cales, hélice en dernier.
4. À chaque livraison : `mesure_modeles.py`, `sommets.py`, `petites_pieces.py`, `mesure_textures.py`, `trous_niveau1.py` (0,1 % au plus), `avion/src/verifier_trous.py`, `avion/src/budget_triangles.py` (y ajouter Ultra et Medium).
5. En jeu, elle ou nous : analyseur du SimObject (mémoire, matières, ombres), images par seconde avant et après, fuites de lumière, même photo à 13 m.

Non vérifié : sens de « textures à 2 » ; si livrée et base sont chargées ensemble ; si les textures du moteur caché se déchargent ; aucune page trouvée sur une taille maximale, « SharedTextures » ou le « virtual texturing ».
