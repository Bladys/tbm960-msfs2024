# Queue et petits équipements : compte rendu
T = `H:/TBM 980/TBM 960/TBM projet tempo`, SF = `T/refonte/avion/src/fuselage`, ZONE = `T/refonte/empennage_equipements`. Détails : `JOURNAL.md`. Images : planche `avant_apres.jpg` (départ / maintenant / vrai avion). Départ : `avant/`.
## 1. Les 12 défauts du juge (images « après » `images/j1_*.png`, planche `avant_apres_juge.jpg`)
| | défaut | état |
|---|---|---|
| 1 | Emplanture sur le cône (bloquant) | **Corrigé** : cordon noir en creux, continu du congé au bout, .17 à .27 po, bouts qui s'éteignent. Vis : sur le congé seulement, pas de rangée ajoutée le long du cône. |
| 2 | Congés près du joint du cône | **Corrigé** : lignes refaites, plus d'étoile de reflets. |
| 3 | Bandes qui plongent | **Corrigé** à l'œil ; points enfouis H 210/8 622 → 67/11 286, N 64/2 250 → 95/3 960 (bouts sous le tablier et les quilles, voulus). |
| 4 | Fentes trop noires et larges | **Corrigé** : fonds couleur de peau, jeu du nez .25 → .17. Rainure gauche du tab gardée à .33 (débattement). |
| 5 | Encoches de charnière | **Corrigé** : tôle peinte derrière l'axe, fond peint. |
| 6 | Saumons et cornes | Boudin de corne fondu, cavité peinte : **corrigé**. « Double calotte » et noir sous le saumon : **réfuté**, N14NX a les deux (`images/preuve_saumon.jpg`). |
| 7 | Mèches | **Corrigé** : corps collé à la tôle. Embase de la mèche de direction « absente » : **réfuté**, elle est à droite (`images/preuve_meche.jpg`). |
| 8 | Vis en pastilles | **Corrigé** : relief seul, couleur de peau. Vis dorées gardées sur boudins, direction, arête. |
| 9 | Feu de queue | **Corrigé** : bague ronde, carte ronde, 4 diodes au centre, 2 rangées. |
| 10 | Guignols, GPS, COM | **Corrigé** : contours arrondis, vis en creux peintes. Petites pointes aux coins de la bouche du carénage : laissées. |
| 11 | Prises statiques | **Corrigé** : rondes (64 pans), bord poli. Texte KEEP CLEAN : non vérifié, exige le module peau. |
| 12 | Quilles | **Corrigé** : raccord et bord sans fente. |
## 2. Fichiers partagés changés
Installés dans SF, identiques à ma copie ZONE/src/fuselage. Changés après le juge : seulement les deux premiers ; version d'avant dans `avant_juge/`.
- `pieces_fus_empennage.py` : coin, collet, joint_cone, colle, toles, derive, saumon, direction, plan_fixe, profondeur, poches, ferrures, tablette, perditance, boudin(_corne), vis_*, plaque, antenne_nav, feu, guignol, quille. `pieces_fus_equipements.py` : semis, prise, contour_gps, vis.
- **`atlas.py`** (commun, ajouts seulement) : propriétés d'objet « miroir » et « rangement » = "image" ; fonctions `_masques`, `_essai`, `range_image`, `range_formes`. Les planches sans ces propriétés ne changent pas. Retour : `posee/atlas_avant_rangement.py`.
- `dessins_fus_equipements.py` : KEEP CLEAN à .270 po. `patine_fus.py` : fonction `empennage`. `msfs.py` : ligne de la glace des feux, changée depuis par le coordinateur.
## 3. Triangles
| | départ | avant le juge | maintenant | visé |
|---|---|---|---|---|
| Queue | 69 370 | 45 384 | 48 294 (Q 44 072, H 2 420, N 440, coutures 652, le reste vis et feu) | 50 000 + bandes 6 000 |
| Équipements | 58 786 | 13 356 | 15 316 (16 056 avec décors) | 15 000 : dépassé de 316 |

Queue, pièces changées (avant le juge → maintenant) : CHARNIERES 1 904 → 2 336, FEU 562 → 1 448, FEU_VERRE 308 → 680, FEU_DIODES 52 → 30, JOINTS 900 → 1 252, TOLE 958 → 1 254, TOLE_NOIRE 250 → 440, GUIGNOL ×2 664 → 840, PLAN ×2 1 556 → 1 604, NAV 1 412 → 1 460, CONGE ×2 984 → 936, PERDITANCE G et D 346 → 260, TOLE_PROFONDEUR ×2 216 → 312, TOLE_DIRECTION 180 → 232, VIS_VENTRE 60 → 148, VIS_PLAN ×2 280 → 212, VIS_DERIVE 188 → 164.
Inchangées : DIRECTION 4 140, PROFONDEUR ×2 3 652, CONE 2 852, BOUDIN_DERIVE 1 946, ARETE 1 546, OUIES 1 356, BOUDIN_PLAN ×2 1 244, DERIVE 1 084, SAUMON 1 002, TAB ×2 790, QUILLE ×2 686.
Équipements : GRILLE 1 793, STATIQUE ×2 278 → 910, COM1 et COM2 900, TAS ×2 672, COM3 672, ELT 584, GPS ×2 352 → 532, IRIDIUM 372 → 468, XPDR ×3 et DME 398. Tout le détail : `travail/v5.npz`, `w5.npz`.
## 4. Planche Q (TBM960_EMPENNAGE, 4096)
Essai j2 à 2048 : 83,2 % de pixels occupés (visé 75 %), 658 îlots, rien hors planche. Recouvrements : pièces jumelles voulues (XPDR du ventre, RADIOALT), 40 px au bord d'un tab, 3 px sur la lame de l'ailette. 24 px/po à 4096, calculé (.95 px/mm ; .47 si le jeu réduit de moitié). Cuisson 4096 non faite.
## 5. Contrôles
Essai final **j2**, 2048, construit avec les fichiers installés dans SF ; journal `T/refonte/essais/empennage_equipements/journaux/complet_j2.log`.
- `controle_fus` : queue conforme, équipements conforme (aucun trou, aucune arête à plus de deux faces).
- `collisions_fus`, gouvernes et tabs aux butées : 3 contacts, les mêmes qu'avant. Charnières/direction .98 po (écran voulu, caché) ; biellettes/profondeur .35 po à +30° (§ 7) ; direction/tablier .08 po à +35° (existait au départ).
- Films d'immatriculation (calcul sans Blender) : au-dessus de la tôle partout ; dérive .008 po au moins, gouverne .001 po au moins.
- Diodes : l'exporteur trie feu de position et éclats par hauteur. Deux diodes de position tombaient du mauvais côté après la refonte du feu : corrigé, marge .025 po (8 faces de position, 22 d'éclats, recalculé avec sa règle ; export non lancé).
- Aucun os ni pivot changé.
## 6. À faire par l'assembleur
1. Construire et cuire avec Q, H, N, U, E, L et la peau ; sans le module peau, « KEEP CLEAN » n'a pas de pièce porteuse et disparaît. Cuire toutes les lettres présentes, sinon `finaliser_fus` s'arrête. Le rangement de Q prend 5 à 8 min.
2. **Livrées : les UV de Q ont encore changé, repeindre toute la planche** (Raystudio N530VX et Noir intégral). Stabilisateurs, profondeurs et tabs gauche et droit partagent leurs UV : pas de texte dessus. Dérive et direction ne sont pas en miroir.
3. Noir intégral : repeindre fuselage_ext, ventre_ext, vis_peinte (les vis du congé, du cône, des antennes et de la grille sont maintenant sur H), et sur Q peinture_blanche ; garder les antennes blanches (N132, vrai 960 noir). Pieds d'antenne et embases de mèche prennent seuls la couleur de la peau.
4. `livree_rs/outils/noircir.py` choisit ses triangles dans le nœud FUSELAGE_MESH et `avion.py` (MODULES) ne connaît pas TBM960_EMPENNAGE : les adapter au modèle découpé.
5. Constat 15, carré de JACKING POINT : pas dans mes fichiers. `atelier/aile/dessins_aile_mecavolet.py` l. 29, mettre à 0 l'alpha sous 64 (aussi `plaque_bras`).
6. Trait blanc de l'arête (a −270 à −273) : `decoration.py`, zone « der ».
7. Lancer `compare_modeles.py`, puis l'essai en jeu.
## 7. Reste faux, estimé ou non contrôlé
- Gouverne : le film passe à .001 po (0,03 mm) de la tôle au plus près : risque de scintillement de loin.
- Un fil gris à peine visible prolonge le coin du joint du saumon à 25 cm (`t6_joint_saumon.png`).
- Non contrôlé : `compare_modeles.py` (animations et noms à l'export), la planche à 4096 cuite dans Blender, la queue avec la nouvelle peau dans l'image, le jeu.
- Biellettes de tab dans la peau du dessous de la profondeur, .35 po, seulement à +30° avec tab à −20° : nouveau, caché par le carénage.
- Bout intérieur du boudin du plan environ 1,4 po trop en avant sur la photo N961PG : non déplacé.
- Joint noir du cône contre le congé : continu, mais largeur un peu irrégulière sur 2 à 3 po, visible à 25 cm (`images/j1_g20b.png`). Cordon de mastic du dessous un peu irrégulier (`j1_g03.png`). Bord de fuite de COM2 ondulé près du pied (`j1_g22.png`), déjà là avant.
- Second texte autour de la prise statique illisible sur photo : non fait. Aucun évent, purge ni lettrage d'antenne inventé.
- Petits points verts au bord de la grille du condenseur : défaut de `regarde.py`, pas du modèle.
