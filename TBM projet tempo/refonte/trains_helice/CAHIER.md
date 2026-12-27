# Cahier de reprise : trains, roues, logements, hélice, cône, cales, tablette (version 2, 25/12/2026)

T = `H:/TBM 980/TBM 960/TBM projet tempo`. Images et outils dans `T/refonte/trains_helice/` (mesures dans `travail/`). x > 0 = gauche, en mètres.
« Mesuré » = calculé sur nos fichiers. « Vu » = vu sur un rendu fait avec nos vraies textures, livrée Raystudio N530VX. « Supposé » = pas prouvé. **Je n'ai rien essayé dans le jeu** ; ma seule preuve en jeu est la capture du joueur (`T/pause_2412/retour_2512/user_1.png`).

## En bref
- **À 13 m, le joueur voit notre train avant en version allégée, et cette version est cassée** (n° 23). À corriger en premier : de près, le même train est très détaillé.
- **Les formes sont bonnes : on ne repart pas de zéro.** Vus avec le même appareil photo que la photo officielle Daher (12 repères, 1,3 pixel d'écart au plus), pneu, jante, compas, durite, vérin et portes du train principal tombent à 1 cm près (`cmp_principal_meme_camera.jpg`, `p15_melange.png`).
- De près, ce qui fait « faux » est surtout la **peinture** : traînée brune, hachures, nuages gris, jantes trop claires, trappe avant trop brillante, logements flous, liseré blanc.
- Face au 930 du jeu (`cmp_jeu_930.jpg`, pour le niveau de détail seulement) : hélice, cône et train principal sont à égalité ; seul le train avant paraît moins net, à cause du n° 23.
- Le module **HELICE_INTERNE (48 962 triangles) ne sert à rien dans le jeu** : il peut disparaître (détail en fin de partie b).
- Triangles dans le jeu : 489 574 → 349 000 environ (−29 %), en ajoutant du détail là où on regarde et en retirant ce qu'on ne voit jamais.

**Pour qui travaille déjà avec la version 1 :** les numéros 1 à 22 n'ont pas changé. Nouveau : n° 23, 24, 25. Complétés : n° 1 (meilleure correction), 10 (bout de fourche), 15 (gravure), 16 (cause). Corrigé : la planche du cône est assez fine (2,6 pixels par mm, pas 1,35), on n'y touche pas. Tailles de planches et triangles visés alignés sur `T/refonte/CAHIER_REFONTE.md` et sur le budget.

## a) Constats
| N° | Pièce | Constat | Preuve | Cause | Correction | Gravité, certitude |
|---|---|---|---|---|---|---|
| **23** | Train avant, au-delà de 7 m | La capture du joueur montre notre niveau de détail 2 : trou dans le flanc du pneu, écrou d'essieu en étoile, bras à galet et compas brisés. Le 930 reste net à peu près à la même distance | `cmp_jeu_niveaux.jpg`, `cmp_jeu_930.jpg` ; `trous_img.py` : 0,70 % de pixels faux (jambe 9 %, compas haut 20 %, bras à galet droit 79 %) ; le budget en permet 0,1. Niveau 1 : 0,01 %, bon. Principal, niveau 2 : 0,47 % | Niveau 2 coupé à 7 % des triangles, et 245 878 points (1,33 par triangle) : objets en Medium, le niveau 0 ne se voit qu'à moins de 2,1 m et le niveau 1 à moins de 6,7 m | Niveau 2 à 16-20 %, sans trou. Niveau 1 : 44 000 triangles et 33 000 points au plus, seuil 19, donc vu jusqu'à 13,8 m (plus lourd, il partirait dès 10 m). Niveau 0 : 100 000 points au plus, seuil 60, vu jusqu'à 4,5 m | de loin, mesuré |
| 1 | Trappe avant, dehors | Restée brillante dans la livrée noire satinée : rugosité 0,12 à gauche et 0,15 à droite, contre 0,31 pour le ventre et le capot | `p25_rugosite_trappe.jpg` | La livrée a satiné CAPOT, FUSELAGE et AILE, pas SOUTE | Mettre le dehors des deux portes sur la planche du ventre, comme les portes principales sur celle de l'aile ; à défaut 0,31 dans `texture.RAYSTUDIO_N530VX/TBM960_SOUTE_COMP` | de loin, mesuré |
| 2 | Fût, compas haut, porte de jambe | Traînée brune toute droite, à hauteur constante, qui traverse les trois pièces | `cmp_principal_meme_camera.jpg`, `p27_trou_pire_vue.png` | `atelier/aile/patine_aile.py` l. 60 : graisse posée selon la hauteur, sans limite de distance | La limiter à 70 mm de l'axe de la jambe | de loin, vu |
| 3 | Tour intérieur des portes principales | Bande hachurée en zigzag, visible jusque sur la capture (double trait gris) ; la vraie a un bord arrondi, lisse et brillant | `cmp_frein.jpg`, `cmp_roue_principale.jpg` | `atelier/aile/famille.py` l. 60 : grain « maille » du fini `nid_blanc` | Fini lisse sur le biseau (déjà modelé, `pieces_aile_puits.py` l. 350) ; tissage très fin, en relief seul, sur la porte basse | de près, vu |
| 4 | Porte de jambe, dedans | Un triangle manque (96 × 117 × 118 mm), des deux côtés, sur les quatre premiers niveaux ; le panneau en relief en cache l'essentiel, il reste un jour de 10 × 12 mm | `p27_trou_pire_vue.png`, `trou_exact.py` ; à (±2,107 ; −0,833 ; −4,124) | Sans doute le tri des faces cachées, `atelier/commun/exporter.py` (supposé) | Refermer, contrôler avec `trous_niv.py` | de près, mesuré |
| 5 | Porte de jambe, chant | Peau et panneau ne se touchent pas : fente de 2,4 mm sur 2,24 m de tour | `fente.py`, `p27_trou_pire_vue.png` à gauche | Chant non modelé | Ajouter une bande de chant | fine, mesuré |
| 6 | Portes principales fermées | Liseré blanc autour des portes et de la poche de roue ; sur le vrai 960 le joint est une ligne sombre à peine visible | `cmp_portes_fermees.jpg` ; en jeu, bord blanc en haut de la porte basse, `cmp_jeu_930.jpg` | Tranche de peau et intérieur restés blancs dans la livrée noire | Tranche de la couleur du dessous d'aile, fond du joint sombre ; garder la largeur (2 mm) | de près, vu |
| 7 | Jantes, fourche, portes | Nuages gris, taches brunes visibles même sur la peinture noire | `cmp_roue_principale.jpg`, `p06_portes_principales_fermees.png` | `patine_aile.py` l. 46, 63 à 66, 78 à 80 | Avion propre : forces divisées par quatre, saleté dans les creux seulement | de près, vu |
| 8 | Frein principal | Fonderie tachée noir et blanc ; la vraie est gris clair uni, boulons dorés, lettres coulées en relief | `cmp_frein.jpg`, `p14_frein.png` | `patine_aile.py` l. 80 (suie) | Gris uni, boulons dorés, lettres en relief | de près, vu |
| 9 | Jante principale | Environ trois fois trop claire : 1,1 à 1,2 fois la clarté de la porte blanche voisine, contre 0,4 sur la photo ; matière « à moitié métal » (0,54 à 0,66) | `cmp_principal_meme_camera.jpg` (éclairages différents : ordre de grandeur) | `atelier/commun/finitions.py` l. 80, `jante_argent`, métal 0,55 | Peinture gris brun satinée (métal 0, rugosité 0,4 à 0,5), lèvre claire, ouvertures sombres | de près, mesuré |
| 10 | Jante avant, bout de fourche | Même matière à moitié métal, couronne environ 1,5 fois trop claire ; la vraie a une couronne conique gravée, un creux plus sombre, des ouvertures en haricot, une pièce couleur laiton dans l'axe. Le bout de la fourche est coupé plat, le nôtre est rond | `cmp_roue_avant.jpg` | Profil de `avion/src/pieces_train_roue.py` l. 122 et 322 | Reprendre la jante et le bout de fourche, garder le pneu | de près, vu |
| 11 | Pneu avant | Flanc trop brillant : rugosité 0,46, contre 0,68 pour les pneus principaux | `rugo.py` | Deux valeurs pour le même caoutchouc : `avion/src/finitions.py` l. 96, `atelier/commun/finitions.py` l. 81 | 0,72 partout | de près, mesuré |
| 25 | Lettres des roues | Lettres en volume : environ 8 000 triangles sur la roue avant, dont 343 morceaux de moins de 6 mm sur la jante. Dès le niveau 1 elles partent et laissent des lettres noires | `lettres_poids.py`, `travail/roue_ao.png`, `cmp_jeu_niveaux.jpg` | Ombre cuite sous les lettres | Textes de la jante et petits textes du pneu dans le relief de la planche ; cuire l'ombre sans les grandes lettres gardées en volume | de près, mesuré |
| 12 | Logements principaux | Flous : 0,71 pixel par mm ; COMP et NORM du train principal en 2048 | `densites.py`, `travail/uv_atlas.txt` | Les logements n'ont que 11 % d'une planche remplie à 47 % | Planche 4K à part, PUITS_PRINCIPAL | de près, mesuré |
| 13 | Collier avant, à gauche | Il manque le tableau imprimé de pression du pneu (un titre, deux lignes) | `cmp_collier_gauche.jpg` | Seule l'étiquette de droite existe, `avion/src/pieces_train_bas.py` l. 302 | Créer l'étiquette ; chiffres illisibles sur le film : les prendre dans le manuel de vol, ne rien inventer | de près, vu |
| 14 | Phare avant | Optiques en peignes noirs et blancs ; les vraies sont un verre clair à facettes, gris bleu | `cmp_phare.jpg`, `cmp_collier_face.jpg` | `avion/src/pieces_train_phare.py` l. 107 à 145 : `phare_filet` très clair contre `phare_facette` presque noir | Facettes en relief d'une seule matière claire ; à juger dans le jeu, mon outil ne dessine pas la glace | de près, vu |
| 15 | Bras à galet avant | Contour en pans droits ; le vrai est une courbe douce à pied arrondi. Gravure noire « SU4624 22553-000-00 » reprise d'un TBM 700 ; le bras du film de 2025 est lisse | `cmp_collier_gauche.jpg` | Trop peu de points ; `avion/src/pieces_train_corps.py` l. 880 | Contour en arcs ; gravure en relief peint seulement, ou rien | de près, vu |
| 16 | Compas principaux | Arêtes vives, facettes sur l'âme du compas haut ; la vraie pièce est épaisse, à grands congés | `cmp_compas_principal.jpg` | Pas de congés, arêtes dures presque à chaque face : 2,6 et 2,1 points par triangle (`travail/sommets_zone.txt`) | Congés de 2 ou 3 segments, normales lissées | de près, vu |
| 24 | Porte basse, dehors | Quatre têtes de vis claires sur la peinture noire ; la photo officielle n'en montre pas à cet endroit | `travail/vis_porte_basse.png`, `daher_trappe_basse_c.jpg` | `atelier/aile/cotes_aile.py` l. 379, relevées sur un TBM 940 | Même peinture que la porte, relief seul | de près, vu |
| 17 | Fourche et collier avant | Petits points sombres trop nombreux (les vrais éclats existent, plus rares) | `cmp_collier_face.jpg`, `cmp_avant_face.jpg` | `avion/src/patine.py` l. 159 et 160 | En garder un sur trois | fine, vu |
| 18 | Étiquette de pression droite | Lignes grises fantômes derrière le texte | `p23_etiquette_gauche_droite.jpg` | Ombres calculées avec les étiquettes en place | Recalculer sans elles | fine, vu |
| 19 | Cône et pales | Brillant du cône un peu moucheté, rectangle très pâle autour de l'emblème, découpes un peu claires dedans | `p01_cone.png`, `cmp_pale.jpg`, `cmp_decoupe_cone.jpg` | Ancien marquage mal effacé, `livree_rs/outils/pales.py` (supposé) | Unifier la rugosité ; **ne pas toucher à l'emblème ni au trait jaune** | fine, vu |
| 20 | Tablette | Texture 512 × 256 en aplats, sans relief (0,3 à 0,6 pixel par mm) ; deux trous de 6 × 3 mm aux coins du dos ; 114 pièces minuscules (2 409 triangles) | `p17_tablette_coin.png`, `trous_tablette.py` | Une couleur par pièce, sans vrai dépliage | Vrai jeu 2K avec relief (3,8 pixels par mm), refermer, petits trous dans le relief, coins plus ronds | de près, mesuré |
| 21 | Cales | Très bon niveau ; la bande orange couvre toute la longueur au lieu des deux tiers environ | `cmp_cales.jpg` | Dessin | Raccourcir la bande ; alléger la corde (12 400 triangles sur 16 200) | fine, vu |
| 22 | Triangles cachés, points en trop | Jamais vus : train avant 54 704 sur 180 920 (30 %), jambe principale 15 233 sur 66 779 (23 %), moyeu d'hélice 31 762 sur 54 313 (58 %). Points par triangle : 1,33 à l'avant, 1,57 au principal, pour 0,75 demandé | `bilan_fin.py` : 49, 39 et 44 points de vue, capot ouvert compris ; `sommets_zone.py` | Détails modelés derrière d'autres pièces ; arêtes dures d'abord, coupures de texture ensuite | Les retirer, refaire le bilan ; chanfreins à normales lissées | poids, mesuré |

**Durites (calculé, bout par bout).** Avant : 47 tubes, aucun bout dans le vide (3,5 mm d'écart au plus). Jambe principale : 17 tubes, trois positions du train ; durites de frein et de vérin à 0,4 mm au plus de leur raccord, les autres à 5 mm au plus. Logement d'aile : un tube de 8,6 mm s'arrête à 13 mm de la nervure (0,972 ; −0,440 ; −4,234), caché : l'allonger. Côté droit = miroir du gauche. Deux triangles perdus de 0,5 mm par durite de frein, à 0,3 m d'elle, invisibles : les effacer.

**Déjà « très détaillé », à garder.** Jambe avant (fonderie, mastic, repères rouges, joint rouge des portes, câbles), mécanisme et logement avant, corps du phare, pneus à lettres en relief, jambe principale, durites à bagues de couleur, vérin, boulons et valve de roue, étiquettes (11,5 pixels par mm), pales (calage juste à 0,3° près aux trois positions, bord nickelé, dégivreurs, pied de pale), cône, plateau arrière, cales. **Tubes d'amortisseur et de vérin : vrai chrome** (métal, rugosité médiane 0,07 à 0,10, `chrome.py`). La plaquette ocre pendue à un fil sur la jambe principale est vraie. Les portes sont plates sur le vrai avion : pas de bosse à ajouter. **La trappe avant garde sa longueur (1,221 m), demandée par la personne.**

## b) Liste des pièces
Visés = plafonds : triangles vus + détail à ajouter + marge. G et D = chaque côté. Par groupe : trois jambes 150 000, trois roues 47 000, logements et trappes 58 400.
| Pièce (nœud) | Action | Actuels | Visés | Jeu de textures |
|---|---|---|---|---|
| TRAIN_JAMBE_MESH | retoucher (bras à galet, points) | 33 372 | 26 500 | TRAIN |
| TRAIN_PUITS_MESH | alléger | 35 385 | 20 000 | SOUTE |
| ROUE_DETAIL ; ROUE_FLOUE | jante à refaire, lettres en relief de planche ; garder | 25 369 ; 3 680 | 20 000 ; 3 000 | ROUE |
| TRAIN_TOURNANT_MESH | tableau gauche à créer, alléger | 11 003 | 7 000 | TRAIN |
| TRAIN_COULISSANT_MESH | retoucher (bout de fourche) | 10 213 | 9 000 | TRAIN |
| TRAIN_PORTE_G_MESH ; TRAIN_PORTE_D_MESH | peinture à refaire | 8 030 ; 7 919 | 7 500 ; 7 500 | SOUTE, dehors avec le ventre |
| TRAIN_COMPAS_HAUT_MESH ; TRAIN_COMPAS_BAS_MESH | garder, alléger un peu | 6 350 ; 5 290 | 5 700 ; 4 900 | TRAIN |
| TRAIN_VERIN_CORPS_MESH ; TRAIN_VERIN_TIGE_MESH | alléger | 6 583 ; 1 442 | 3 000 ; 900 | TRAIN |
| TRAIN_LEVIER_GALET_D_MESH ; _G_MESH ; TRAIN_LEVIER_RELAIS_MESH | alléger | 5 011 ; 4 367 ; 1 988 | 1 500 ; 1 800 ; 500 | TRAIN |
| PHARE_TRAIN_DIODES ; PHARE_TRAIN_GLACE | optiques à refaire ; garder | 3 664 ; 480 | 4 000 ; 480 | LIGHTS ; verre |
| TRAIN_ARBRE_PORTES_MESH ; TRAIN_BIELLE_PORTE_G_MESH et _D_MESH | garder, alléger | 3 055 ; 864 chacune | 2 000 ; 700 chacune | SOUTE |
| TRAIN_BIELLE_RESSORT_MESH ; _LIAISON_MESH ; _DIRECTION_MESH | garder, alléger | 2 953 ; 2 567 ; 2 221 | 1 900 ; 1 800 ; 1 200 | TRAIN |
| TRAIN_FIXE_MESH ; TRAIN_AMORT_CORPS_MESH ; TRAIN_AMORT_TIGE_MESH | alléger | 1 218 ; 735 ; 457 | 300 ; 300 ; 300 | TRAIN |
| **Module TRAIN** (avec ROUE_COLLISION, 60) | | **185 140** | **132 540** | 2 jeux 4K, 1 jeu 2K |
| JAMBE_G_MESH | retoucher | 12 925 | 10 300 | TRAIN_PRINCIPAL |
| COULISSE_G_MESH (fourche, porte basse, frein) | peinture à refaire, lettres du frein | 16 798 | 12 000 | TRAIN_PRINCIPAL, VOILURE |
| ROUE_G_MESH | jante à repeindre, pneu gardé | 14 548 | 12 000 | TRAIN_PRINCIPAL |
| PORTE_JAMBE_G_MESH | trou, chant, bord lisse | 6 359 | 5 900 | TRAIN_PRINCIPAL, VOILURE |
| COMPAS_H_G_MESH ; COMPAS_B_G_MESH | congés | 3 254 ; 2 805 | 3 200 ; 2 700 | TRAIN_PRINCIPAL |
| VERIN_CORPS_G_MESH ; VERIN_TIGE_G_MESH | alléger ; garder | 5 838 ; 933 | 4 000 ; 800 | TRAIN_PRINCIPAL |
| Durites de frein et de vérin, bielle de porte, ferrures | garder | 1 442 ; 389 ; 840 ; 648 | 1 440 ; 390 ; 700 ; 270 | TRAIN_PRINCIPAL |
| **TRAIN_GAUCHE, puis TRAIN_DROIT par miroir** | | **66 779 ; 66 783** | **53 700 chacun** | 1 jeu 4K commun |
| Logements (AILES_G_MESH, AILES_D_MESH) | formes gardées, texture à refaire | 12 077 ; 12 081 | 10 000 chacun | nouveau PUITS_PRINCIPAL, 4K |
| PROP_DETAIL_MESH ; CONE_HELICE | alléger le moyeu ; garder | 54 313 ; 15 760 | 28 000 ; 14 000 | HELICE ; CONE |
| PROP_ROTATION_MESH ; CONE_OMBRE | garder | 9 840 ; 1 140 | 9 840 ; 1 140 | HELICE ; CONE |
| **Module HELICE** | | **81 053** | **52 980** | 1 jeu 4K et 1 jeu 2K |
| HELICE_INTERNE | **supprimer** | 48 962 | 0 | aucun |
| CALES_AVANT ; CALES_GAUCHE ; CALES_DROITE | alléger la corde | 16 218 ; 16 240 ; 16 240 | 8 000 chacun | CALES |
| TABLETTE | texture à refaire, trous | 16 963 | 12 000 | TABLETTE |

**Textures.** Net à 70 cm sur un écran de 1440 lignes = 1,8 pixel par mm (calcul, champ de 60°). Finesse mesurée sur les faces vues ; proposée = faces cachées retirées, planche remplie à 80 %. « 4 + 2 + 2 » = couleur, COMP, relief, en milliers de pixels.
| Jeu | Aujourd'hui, pixels par mm (part de la planche utile) | Proposé |
|---|---|---|
| TRAIN | 4 + 4 + 4 : 2,1 (33 %) | 4 + 2 + 2 : 3,8 |
| TRAIN_PRINCIPAL | 4 + 2 + 2 : jambe 1,4, roue 1,3, logement 0,7 (37 %) | 4 + 2 + 2, sans les logements : 2,5 |
| PUITS_PRINCIPAL | n'existe pas | 4 + 2 + 2 : 2,4 |
| SOUTE | 4 + 4 + 4 : 1,25 (43 %) | 4 + 2 + 2 : 2,1 |
| ROUE | 2 + 2 + 2 : 2,1 (37 %) | 2 + 2 + 2 : 3,2 |
| HELICE | 4 + 4 + 4 : 3,9 (42 %) | 4 + 2 + 2 : 3,9 en couleur |
| CONE | 2 + 2 + 2 : 2,6 (25 %) | inchangé |
| CALES | 2 + 2 + 2 : 1,3 | 1 + 1 + 1 : 0,7, net debout, doux accroupi ; couleur en 2 = 2 Mo de plus |
| TABLETTE | 512 × 256, sans relief : 0,3 à 0,6 | 2 + 1 + 1 : 3,8 |

Mémoire vidéo de près : 196 Mo aujourd'hui, environ 135 avec ce plan (poids par image mesurés par le budget). S'il en reste : relief des jambes en 4096, +17 Mo par jeu.
**HELICE_INTERNE.** C'est le mécanisme de calage caché dans le moyeu. Son nom n'apparaît dans aucun .cfg ni .xml de `cockpit_d/integration/essai/paquet/PackageSources`, ni dans `stable_070` ; son fichier n'y est pas et aucun des 13 modules attachés ne l'appelle. Il ne reste que dans `integration/projet/model` et dans des scripts : `avion/src/exporter.py` l. 309 et 369, `comportements.py` l. 198, `msfs.py` l. 60, `budget_triangles.py` l. 35, `cockpit_d/integration/controle.py` l. 25. Ses îlots occupent encore 5 % de la planche HELICE : les retirer aussi.

## c) Ce que le vrai 960 montre et que nous n'avons pas
- Tableau de pression sur le collier avant gauche ; bras à galet lisse et en courbe : film d'un 960 de 2025, `T/refs/train/video/g1086.5_1850_960_440.jpg`.
- Jante avant à couronne conique, creux sombre, pièce laiton dans l'axe ; bout de fourche plat : même film, `g1088_1640_1690_586.jpg`.
- Optiques de phare en verre clair à facettes : photo AOPA d'un 960 de 2024, `T/train/aopa/06_qu84w6.jpg`.
- Joints de portes fermées sombres et fins : photo officielle du 960, `T/ailes/recherche/train_puits/images/officiel_TBM960_Sirocco_dessous_avant_1920.jpg`.
- Bords de portes lisses, jante principale gris brun : film d'un 960 gris, même dossier, `video_TBM960_gris_train_droit_a.jpg` ; photo officielle `T/ailes/recherche/train_jambe/photos/daher_trappe_basse_b.jpg` (version non écrite).
- Frein gris uni à boulons dorés, compas à grands congés, porte basse sans vis claires : photos officielles `daher_trappe_basse_c.jpg` et `_e.jpg`. Lettres en relief vues seulement sur un frein plus ancien (TBM 700 C2) : à confirmer.
- Bande orange des cales sur les deux tiers : 960 N960SA, `T/cales/recherche/vues_tbm/crops/F_n960sa_nez_x14.png`.

## d) Mécanismes et animations à préserver (noms exacts)
Garder aussi les origines et les axes des nœuds ; ne changer que le maillage dessous. Contrôle : `T/refonte/outils/compare_modeles.py`.
- **TRAIN** : `TRAIN_AVANT` (0 s rentré, 6,67 sorti détendu, 13,33 comprimé), `TRAIN_AVANT_DIRECTION` (0 à 12 s), `TRAIN_AVANT_ROUE` (0 à 0,27 s ; ROUE_DETAIL et ROUE_FLOUE échangées à 400 tr/min). Commandes : TRAIN_AVANT_RELEVAGE, TRAIN_AVANT_ORIENTATION, TRAIN_AVANT_ROUES, TRAIN_AVANT_PHARE.
- Nœuds avant : TBM960_TRAIN > TRAIN_MECANISME > TRAIN_JAMBE > TRAIN_TOURNANT > TRAIN_COULISSANT > TRAIN_ROUE ; TRAIN_COMPAS_HAUT, TRAIN_COMPAS_BAS, TRAIN_AMORT_CORPS, TRAIN_AMORT_TIGE, TRAIN_VERIN_CORPS, TRAIN_VERIN_TIGE, TRAIN_ARBRE_PORTES, TRAIN_BIELLE_DIRECTION, TRAIN_BIELLE_LIAISON, TRAIN_BIELLE_RESSORT, TRAIN_BIELLE_PORTE_G et _D, TRAIN_LEVIER_GALET_G et _D, TRAIN_LEVIER_RELAIS, TRAIN_PORTE_G et _D, PHARE_TRAIN_DIODES, _GLACE et _LUMIERE, ROUE_COLLISION, CALES_POINT.
- **TRAIN_GAUCHE** (mêmes noms en _D) : `TRAIN_PRINCIPAL_G` (0 s sorti, 6,67 rentré), `AMORTISSEUR_PRINCIPAL_G` (0 à 1,67 s, course 165 mm), `ROUE_PRINCIPALE_G` (0 à 2 s). Nœuds JAMBE_G, COULISSE_G, ROUE_G, COMPAS_H_G, COMPAS_B_G, PORTE_JAMBE_G, BIELLE_PORTE_G, VERIN_CORPS_G, VERIN_TIGE_G ; os FLEXIBLE_FREIN_00 à 23_G et FLEXIBLE_VERIN_00 à 09_G.
- **HELICE** : `PROPELLER_PITCH` (0 à 12 s : drapeau 0,13, petit pas 2,35, inverse 3,31), qui fait pivoter les pales au démarrage ; PROP_DETAIL et PROP_ROTATION échangés à 20 tr/min ; CONE_HELICE, CONE_OMBRE ; os HEL_FIXE, HEL_BETA, HEL_FOURCHE, HEL_PALE_1 à 5, HELR_FIXE, HELR_PALE_1 à 5 ; accroche TBM960_AXE_HELICE.
- **CALES** : CALES_DE_ROUE_MESH, CALES_POSER, CALES_RETIRER. **TABLETTE** : animations `TAB_PORTE` (5,33 s), `TAB_CORPS` et `TAB_GRIFFES` (3,33 s) ; TAB_SUPPORT, TAB_LOGEMENT, TBM960_ECRAN_T, TAB_ZONE_PINCE_H, TAB_ZONE_PINCE_B, TAB_ZONE_BOUTON, TAB_ZONE_LOGEMENT.
- Formes de collision invisibles ajoutées au paquet, à recalculer : TBM960_COL_TRAIN_COULISSANT, _JAMBE, _PORTE_D, _PORTE_G, _TOURNANT ; TBM960_COL_COULISSE_G, JAMBE_G, PORTE_JAMBE_G, VERIN_CORPS_G, VERIN_TIGE_G (et _D) ; TBM960_COL_CONE_HELICE.
- Seuils de niveaux écrits aujourd'hui : train avant 93/28/8/2,6/0 ; principal 45/17/6,5/2,2/0 ; hélice 60/25/8/2/0 ; cales 34/12/4/1,2/0 ; tablette 18/6/2/0. À changer pour le seul train avant : 60, puis 19 (n° 23).

## e) Ordre de travail et points à vérifier
Sources : copies de travail `T/refonte/avion/src` (train avant, hélice), `T/refonte/atelier/aile` et `cales`, `T/refonte/tablette/src` ; essais avec `outils/essai_train.sh` et `outils/essai_atelier.sh`. Les numéros de ligne du tableau sont ceux des sources de départ (`T/avion/src`, `T/atelier`), à ne pas modifier.
1. **Niveaux 1 et 2 du train avant** (n° 23), puis niveau 2 du train principal : c'est ce que le joueur a sous les yeux.
2. Livrée : trappe avant (n° 1), tranches et joints des portes (n° 6), vis de la porte basse (n° 24).
3. Graisse, nuages, hachures (n° 2, 3, 7, 8) ; puis jantes et caoutchouc (n° 9, 11).
4. Porte de jambe : trou et chant, sur tous les niveaux (n° 4, 5). Nouvelle planche PUITS_PRINCIPAL (n° 12).
5. Train avant : jante, lettres, tableau, optiques, bras, points (n° 10, 13 à 15, 17, 18, 25). Compas principaux (n° 16).
6. Retirer les triangles cachés (n° 22), moyeu d'hélice d'abord ; retirer HELICE_INTERNE.
7. Cône et pales (n° 19), tablette (n° 20), cales (n° 21).
8. Refaire tous les niveaux et les collisions, puis **régénérer la livrée** pour toute planche re-rangée (ALBD et COMP de SOUTE, TRAIN_PRINCIPAL, HELICE, CONE, VOILURE), avec `T/livree_rs/outils`.

À vérifier avant de livrer : noms et durées avec `noeuds.py` et `compare_modeles.py` ; niveaux 1 et 2 avec `trous_img.py` (0,1 % au plus) et `trous_niv.py` ; durites avec `durites.py`, train rentré, à mi-course, sorti, comprimé ; triangles cachés avec `vus_fin.py` et `bilan_fin.py`.
À regarder dans le jeu : la même vue à 13 m, phare allumé et éteint, joints des portes en vol, trappe avant au soleil, pales au démarrage, fluidité près du train.
À mesurer encore : haut de la porte de jambe, qui paraît 2 cm plus petit que sur la photo ; largeur du bord nickelé (13 mm chez nous, peut-être 18 sur le vrai).
