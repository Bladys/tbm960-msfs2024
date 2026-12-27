# Journal, part « porte » (26/12, 12 h 40)
État : module écrit et construit dans Blender. **Pas assemblé, pas compilé, pas vu en jeu.**

## Fichiers
- `src/pieces6_porte.py` : pieces(), mailles(), DECORS, LIGNES, FEUX, REMPLACE, REMPLACE_COQUE.
- `sortie/pieces6_porte.blend` (28 pièces et 4 inscriptions). Images : `img/porte/porte_photos.jpg` (caméras 16, 17, 20, 21 à côté des photos), `porte_pres.jpg`, `porte_zebre.jpg`.
- `src/travail_porte/` : `mes.py` (mailles, $PY), `porte_essai.py` (bl, .blend), `controles.py` ($PY), `rayons.py` (bl, jours porte + mécanisme), `voisinage.py` ($PY), `rendu_photos.py` puis `planche.py`, `img.py` (zèbre).

## Ce que la part remplace
- Module `pieces_fus_porte_pilote` (nœud PORTE_PILOTE_MESH ; PP_LEVIER_INT, PP_BOUTON et PP_REPERES sur leur propre nœud), matières TBM960_PORTES_INT, _GARNITURE, _CUIR, COUTURES, BANDES, ETIQUETTES pour ces pièces : la liste REMPLACE, plus les décors pp_limites_h, pp_limites_b, pp_pull_turn, pp_hold_to_unlock (mêmes noms). PP_BORDS_EMBRASURE et PP_COUTURE_ACC disparaissent sans remplaçant (compris dans la garniture haute et dans l'accoudoir).
- PP_HABILLAGE_CLAIR et _GRIS (PORTES_MESH) sont au module du mécanisme ; leur partie vue porte fermée est maintenant couverte par PP6_MONTANT_G et PP6_PAROI_BASSE_G.
- COCKPIT_COQUE : COQ_PAROI_G et COQ_PAROI_D en entier (CKP_COQUE, __GARNITURE, __CUIR). COQ_PLAFOND : à découper aux courbes plafond_g et plafond_d ; retirer ce qui est dehors (plafond latéral, tour latéral du pare-brise), garder le milieu. Le milieu n'est pas refait ici (`PP6=plafond` ajoute PP6_PLAFOND_POSTE, jamais essayé).

## Où elle s'arrête
Arrière : montant_arriere_g/_d, joint de 1,5 mm compris. Haut : plafond_g/_d, joint compris. Avant : avant_g/_d (a −111,8), sous la planche. Bas : bas_paroi_g/_d. Pare-brise : retour et joint noir jusqu'à la casquette et jusqu'à |s| 13,5 ; montant central non fait. Autour de la porte : chants, retombée 10 mm (4 mm dans le renfoncement du marchepied, demandé par le mécanisme).

## Pour les voisins
- Lèvre noire du jeu : PP6_JOINT_PORTE, groupe FUSELAGE, dessus à 3 mm, dessous à 4,9 mm, bord à 0,85 mm du chant de la porte ; absente au droit du marchepied (217 mm).
- Teintes : z_sable (haut), z_cuir_paroi (bas). Le mécanisme emploie garniture_claire et z_moule_paroi pour la tranche : à accorder.
- Ouvertures à droite : coffret des disjoncteurs, niche de l'extincteur DIV_004, DRO_011. Des deux côtés, encoche au bord avant pour les poignées PAL_005 et PAL_010.

## Reste
- Budget : la porte mobile dépasse 56 000 triangles (ma part 42 844, mécanisme environ 21 900, plus les pièces anciennes gardées). Côtés fixes : 70 570.
- Zèbre : lignes encore dentelées sur le retour arrière du creux et sur le bossage de la bouche d'air ; petits trous (voyants, prise, fente, bouche d'air) à 7,5° par segment et bords roulés à 30° par rang.
- TAB_SUPPORT entre de 7 à 14 mm dans l'appui de la glace (6 sommets), comme caché.
- Grain, cuisson des ombres, `jours.py` sur l'avion monté, niveaux de détail : pas faits.

## Prise de main (26/12, après la correction de l'utilisateur : creux vers la VITRE) — VERSION 1, REMPLACÉE par la section suivante
État : faite et reconstruite dans `sortie/pieces6_porte.blend`. **Pas assemblée, pas compilée, pas vue en jeu.** Images : `img/prise/planche.jpg` (photo de l'utilisateur à gauche, la nôtre à droite), `a` à `d.jpg`, `e_zebre.jpg` (zèbre de a et c).
- **Fichiers** : `src/pieces6_prise.py` (ebrasement(), etiquette_prise(), dessine(), mesures()). Dans `pieces6_porte.py` : `prise()` supprimée, `K.ebrasement("vitre_porte6")` remplacé par `PR.ebrasement()`, un DECOR ajouté. Version d'avant : `src/travail_prise/pieces6_porte.avant_prise.txt`.
- **Commandes** : `LIMITE=1500 bl "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/construit.py"` (porte_essai.py avec l'image de l'étiquette et le nom PP_ETIQUETTE_PRISE), puis `bl …/images.py a,b,c,d,za,zc 1400`, puis `$PY …/planche.py`. Coupes en travers du montant : `$PY …/coupes.py 360,414,468`. **Reconstruire avec `porte_essai.py` seul donne une étiquette sans image, nommée ETIQUETTE_PP_ETIQUETTE_PRISE.**
- **Place** : 56,5 à 57 mm entre la face cabine (S) et la face intérieure de la glace sur tout le bossage. Avec vitre_poignee() seule, la face du bossage était d'équerre à la glace, donc invisible du dehors : la face cabine est prolongée de 23,5 mm vers la vitre en suivant S (écart 0,07 mm au plus) et la face côté glace est inclinée à 47°. Pas d'épaississement vers la cabine.
- **Mesuré** : creux 120 × 35 mm (au milieu de l'arrondi du bord, par construction), 20,2 mm de profondeur, fond en demi-ellipse, dépouille 5°, bord arrondi 2,5 mm, contour à 4° par segment ; lèvre 8,6 mm jusqu'au départ de l'arrondi, environ 9,9 au milieu ; 10,3 mm de matière sous la face cabine ; 16 mm jusqu'à la glace ; mécanisme le plus proche du creux à 30,7 mm (PP_FERRURES_PORTE, 15,6 du bossage) ; tablette (griffes) à 42 mm du bossage.
- **Silhouette** : même dessin et même milieu que vitre_poignee(), mais plus grande : bord libre à 33 mm devant le bord de la glace (l'ancienne saillie était de 28 mm sur la paroi), environ 14 mm de plus en longueur à mi-hauteur. À faire juger par l'utilisateur.
- **Triangles** : PP_GARNITURE_HAUT 12 955 → 15 137 (+2 182). Aucune face retournée ni nulle ; ébrasement fermé (seuls ses deux bords sont ouverts) ; UV 0,93 à 1,07 (centiles 2 et 98).
- **Étiquette** : plaque 43 × 26 mm plus une pointe de 6,5 mm, au-dessus du creux, sur la paroi d'embrasure, posée à 0,25 mm (valeur fixe de pose_decor, pas 0,3). 43 et non 45 : la paroi n'a pas plus de place à cet endroit.

### À l'assemblage
- Mettre `sortie/decors/pp_etiquette_prise.png` (ou `pieces6_prise.dessine(dossier)`) avec les autres décors : l'image n'est PAS dans `refonte/avion/travail_fus/decors`. pose_decor nommera l'objet decor_pp_etiquette_prise ; PP_ETIQUETTE_PRISE est donné par construit.py.
- Relancer après toute retouche de vitre_poignee(), de la glace ou de K.ebrasement : le module s'appuie dessus.

### Reste
- Grain, ombres cuites, niveaux de détail, `jours.py`, essai en jeu : pas faits. La tôle, la glace et le ciel des images sont un décor d'essai (`travail_prise/decor_scene.py`).
- Zèbre : lignes serrées et un peu ondulées aux deux bouts du bossage (fondu court), face cabine sans défaut.

## Prise de main, VERSION 2 (26/12, 14 h 05) : « Adouci et largement moins volumineux »
État : refaite et reconstruite dans `sortie/pieces6_porte.blend`. **Pas assemblée, pas compilée, pas vue en jeu, pas encore jugée par l'utilisateur.** Images : `img/prise/planche.jpg` (trois colonnes : photo, version 1, version 2), `a` à `d.jpg`, `e_zebre.jpg` ; celles d'avant en `*_v1.jpg`.
- **Fichiers** : `src/pieces6_prise.py` (mêmes entrées : ebrasement(), etiquette_prise(), dessine(), mesures() ; nouveau : coupe(), volume()). Avant : `src/pieces6_prise_v1.py`, qui ne marche plus qu'avec l'ancienne vitre_poignee() (`travail_prise/pieces6_porte.avant_v2.txt`, chargée par `mesv1.py`). Dans `pieces6_porte.py`, seule `vitre_poignee()` change : c'est la courbe commune vitre_porte telle quelle, donc bord du montant droit.
- **Forme** : ébrasement ordinaire + silhouette(x) × écart(v). Bossage né 10,2 mm derrière la face cabine, longue pente en haut (103 mm sur 201, départ à fin), 76 mm de montée fondue en bas, bord libre à 18,6 mm derrière la face cabine. Réglages en tête du fichier : T_BORD (saillie), BAS et HAUT_ (bouts), LONG, LARG, B0 (lèvre).

| mm | version 1 | version 2 |
|---|---|---|
| dépassement de la silhouette, caméra c | 48,6 | 13,9 |
| dépassement de la silhouette, œil du pilote (0,32 ; 0,566 ; −3,62) | 11,8 | 0 |
| bord libre devant le bord de la glace | 32,9 | 3,4 |
| épaisseur ajoutée au plus, sur l'ébrasement à bord droit | 44,1 | 12,8 |
| volume plein, creux bouché, sur l'ébrasement à bord droit | 163 cm³ | 28,4 cm³ (÷ 5,7) |
| longueur à 5 % / à mi-hauteur | 170 / 142 | 168 / 111 |
| creux, longueur × largeur × profondeur | 120 × 35 × 20,2 | 100 × 21 × 16,0 |
| lèvre (v1 : jusqu'au départ de l'arrondi, v2 : jusqu'à son milieu) | 8,6 | 6,6 au milieu, 5,6 en bas |
| matière sous la face cabine / paroi la plus mince | 10,3 / non mesurée | 24,4 / 7,1 |
| creux à la face intérieure de la glace | 16,2 | 8,0 |
| mécanisme le plus proche (PP_FERRURES_PORTE) : creux / bossage | 30,7 / 15,6 | 29,8 / 23,4 |
| tablette (griffes, sommets) au bossage | 41,9 | 72,1 |
| triangles de PP_GARNITURE_HAUT | 15 137 | 14 015 (+1 060 sur les 12 955 d'origine) |

- **Écarts aux cotes demandées** : creux large de 21 mm et non 24 à 28 (à 24 il arrivait sous le joint de la glace ; 22 aussi, vu sur les rendus) ; la lèvre s'amincit sous 6 mm vers les bouts et se fond dans le montant au bout haut, où il n'y a plus de bord libre.
- **Contrôles** (`$PY …/travail_prise/verif.py`) : aucune face retournée, aucune arête en double, deux bords ouverts seulement ; bord côté cabine = les 166 stations du panneau à 0,0014 mm ; silhouette à 2,5° par segment, contour du creux à 3,9° ; UV 0,95 à 1,03 (centiles 2 et 98).
- **Étiquette** : même place, même dessin, à l'endroit ; 0,25 mm devant la surface, 0,12 mm au plus près (facettes de la paroi courbe ; 0,10 dans la version 1).
- **Commandes** : `bl …/construit.py`, `bl …/images.py a,b,c,d,za,zc 1400`, `$PY …/planche.py` ; mesures : `$PY …/mesv2.py`, `mesv1.py` (avant et après), `verif.py`, `bl …/etiq.py`.
- **Pour le montage** : `essai_montage/fige/` a été figé à 13 h 37, au milieu de mon travail : il contient un BROUILLON inachevé de la version 2 et l'ancienne vitre_poignee(). Ne pas s'en servir ; recopier pieces6_prise.py ET pieces6_porte.py ensemble. `travail_porte/mailles.pkl` n'a pas été refait (`mes.py`), `controles.py` non relancé.
- **Reste** : zèbre un peu ondulé à la naissance du bout haut (raccord du congé), invisible en teinte normale sur les rendus ; grain, ombres cuites, niveaux de détail, `jours.py`, essai en jeu : pas faits.

## Corrections après le contrôle indépendant (26/12, 14 h 50)
Avant : `src/travail_porte/pieces6_porte.avant_corrections_14h.txt`. Travail et scène d'essai recopiée : `src/travail_porte/corr/` (`edite.py` refait le module depuis cette copie ; `essai/` = monte, export, mesures, jours, vues). Planche : `img/porte/porte_corrections.jpg` (fond fuchsia = dehors).

### Ce que l'assemblage doit faire en plus
1. `REMPLACE_VITRAGE` : ne plus prendre VITRE_PILOTE_CADRE_INT, VITRE_PILOTE_AERATEUR, VITRE_DROITE_CADRE_INT, VITRE_DROITE_AERATEUR (module vitrage ; JOINT et VIS restent). `retire_vitrage(L)` le fait et coupe aussi VITRE_PB_CADRE_INT là où PP6_PARE_BRISE_G/_D le couvre (892 triangles sur 2 160).
2. Prendre COQ_PLAFOND dans `src/poste/coque/sortie/coque_plafond.blend` (part « poste ») : c'est lui qui ferme la fente du plafond. PP6_PLAFOND_POSTE n'est pas utilisé.
3. Appeler `retouche_casquette(o)` sur COQ_CASQUETTE dans Blender (7 124 → 7 428 triangles ; exemple : `sortie/casquette_porte.blend`). À refaire si le poste change sa casquette.
4. Grain : `GRAIN` du module. Mettre force 0,45 dans jeux_fus.DETAILS (GARNITURE, 0,9 aujourd'hui) et cote_mm 44 dans `refonte/avion/src/fuselage/details.json` (64 aujourd'hui), puis réexporter. PAS FAIT ici (hors de mes fichiers), donc pas vu en image.
5. L'ancienne bouche d'air intérieure (BOUCHE) s'enlève à l'assemblage, comme prévu par les autres modules.
6. Copier `sortie/decors/pp_etiquette_prise.png`.

### Mesures (prise version 2)
| point | avant | après |
|---|---|---|
| joint de porte, tous les 10 mm hors marchepied (246) : médiane / hors 4 ± 0,5 mm / marche la plus forte / sans noir | 4,30 / 9 / 8,98 mm / 5 | 4,30 / 3 / 1,19 mm / 0 |
| dont le croisement avec le joint de ceinture (l 1 360) | 14,7 mm | 5,7 mm, marche 1,19 |
| fentes du plafond, a −130 à −155 | 17 à 28 mm, jusqu'à 564 mm de long | aucune |
| jours relevés, toutes têtes (dont hors vitres, a −152 à −104) | 143 (72) | 81 (19 : baies des masques, que jours.py enlève — 4 rayons essayés avec les masques, tous arrêtés par eux —, ou vues vers l'arrière ; aucune sur la porte ni sur le plafond du poste) |
| TAB_SUPPORT dans la porte | 67 + 12 paires | 0 |
| casquette devant la porte | 102 + 84 paires, jusqu'à 11,6 mm devant S | 0 à moins de 12 mm du tour |
| ma part, triangles mobiles | 43 904 | 35 860 |
| porte mobile entière dans l'essai | 75427 triangles | 67 256 triangles, pour 56 000 |

- Les 2 autres stations hors tolérance (l 2 140 et 2 610) sont les deux bords du renfoncement du marchepied.
- Buse GAU_034 : les 348 paires avec PP_BOUCHE_AIR sont la boule dans sa bague. À l'ouverture elle suit la porte (GAU_034_CADRE est sous POR_013, même courbe que PORTE_PILOTE) : pas de traversée.
- Marchepied : pas de cache ajouté. Sur l'avion réel (refs 04 et 15), les bouts métalliques de l'échelle repliée se voient sous le panneau, dans un creux noir ; le creux est maintenant noir et l'armature reste visible.
- Lèvre du joint : le bord de porte y appuie de 0,4 mm au tout début de l'ouverture (t 0,0015). Dégagement le plus faible ailleurs : 0,44 mm.

### Reste
- Budget : 11 256 triangles de trop avec la prise version 2 (le mécanisme en porte environ 21 900).
- Le joint reste à 5,7 mm sur une station (croisement de deux joints à coins arrondis de 3,7 mm).
- `sortie/pieces6_porte.blend` reconstruit à 14 h 45 avec `pieces6_prise.py` de 14 h 44, encore en cours de travail (version 3) : 15 198 triangles en haut au lieu de 13 129 ; ni mesuré ni rendu. À reconstruire quand la prise sera finie (`bl …/travail_prise/construit.py`).
- PP_CORDON / PP_CADRE et PP_CORDON_BAS / PP_FERRURES_CADRE se touchent (22 et 113 paires) : part du mécanisme.
- UV de PP_JOINT_GLACE jusqu'à 1,34 et de PP_PLACARD dès 0,64 (centiles 2 et 98) ; PP_PLACARD a 20 triangles nuls.
- Ombres cuites, niveaux de détail, essai en jeu : pas faits.
- Croisements inchangés, cachés ou voulus, non corrigés : pare-soleil SUP_032 avec PP6_PARE_BRISE et PP6_MONTANT (200 paires, le pied dans la garniture), côtés de planche avec PP6_MONTANT et PP6_PAROI_BASSE (le bord avant passe sous la planche).

## Prise de main, VERSION 3 (26/12, 15 h 05) : cotes de 14 h 15 et défauts du contrôle indépendant
État : `src/pieces6_prise.py` corrigé, construit et rendu À PART. **Pas dans `sortie/pieces6_porte.blend` (encore la version 2), pas assemblé, pas compilé, pas vu en jeu, pas jugé par l'utilisateur.** Images : `img/prise/planche.jpg` (photo, version 2, version 3), `a` à `d.jpg`, `f.jpg`, `e_zebre.jpg` ; version 2 en `*_v2.jpg`, source en `src/pieces6_prise_v2.py`.
- **Forme** : coussin né 10,2 mm derrière la face cabine, bord libre à 21 mm de profondeur, facette inclinée de 28° vers la glace (plan du creux 26,6°) ; c'est elle qui cache le creux de l'intérieur.

| mesuré sur la version 3 | version 2 | version 3 |
|---|---|---|
| creux vu, œil du pilote / porte ouverte haute / basse / cabine de face (pixels rouges) | 1983 / 223 / 3803 / 0 (1400 px) | 0 / 0 / 0 / 0 (1100 px) |
| ouverture, 90 = de côté | 96° | 116,6° |
| saillie, normale à l'ébrasement | 12,7 mm | 16,9 mm |
| longueur à 5 % / mi-hauteur | 166 / 112 mm | 198 / 142 mm |
| bout bas / bout haut (5 à 95 %) | 46 / 64 mm | 34 / 72 mm |
| volume plein (version 1 : 163) | 28,4 cm³ | 40,8 cm³ (÷ 4) |
| au-delà du joint noir, siège, porte ouverte à 55 % | non mesuré | 13 mm, 20 % du montant vu |
| au-delà du joint noir, cabine de face | 0 | 4,3 mm |
| creux, longueur × largeur × profondeur | 100 × 21 × 16 | 90 × 18,5 × 15,5 |
| creux au joint noir / étiquette à la garniture | 3,3 / 0,11 mm mini | 7,5 / 0,31 mm mini |

- **Place** : milieu du creux descendu de 24 mm (XC 414 → 390), étiquette avec (X_ET 531 → 515). Vue calée (`v3/pose.py`, `pose1.py`) : N279SF x 398 à 411 (calage à 6 px), F-HAHF, le vrai 960, x 358 à 390 (calage médiocre, 10 à 25 px). Moyenne 388.
- **Limites** : porte fermée, depuis l'œil du pilote, le bossage ne dépasse pas du joint noir : il faudrait environ 45 mm de largeur au bord libre contre 33,6, donc bien plus de 18 mm de saillie. Même chose sur la vue « ouverte haute » du contrôleur. Creux volontairement plus court et plus étroit : c'est ce qui le cache. Depuis la deuxième rangée, côté gauche (1 m derrière l'œil du pilote), le creux reste visible, siège non compté.
- **À L'ASSEMBLAGE** : après pose_decor, appeler `pieces6_prise.decolle(etiquette, garniture)` (Blender), sinon l'étiquette est à 0,25 mm au mieux ; image inchangée. pieces6_prise.py marche avec le pieces6_porte.py en cours de correction (appui_pattes) au 26/12 14 h 50.
- **Commandes** : `bash …/src/travail_prise/v3/tout.sh` (construit, vues du contrôleur, images) puis `$PY …/travail_prise/planche.py` ; `v3/prep.py` avant si la forme change ; `v3/e6.py` (creux vu ou non depuis 20 yeux) ; `verif.py` ; `v3/ctl/mesures.py`, `silh.py` (outils du contrôleur sur le nouveau maillage). Modèle : `v3/pieces6_porte_v3.blend`.
- **Reste** : zèbre un peu dentelé entre le creux et le haut du bossage, invisible en teinte normale ; grain, ombres cuites, niveaux de détail, `jours.py`, jeu : pas faits.

## Prise de main, VERSION 4 (26/12, 16 h 20) : six défauts du second contrôle indépendant
État : `src/pieces6_prise.py` corrigé, construit par le chemin ordinaire, remesuré. `sortie/pieces6_porte.blend` (16 h 16) contient cette version : garniture identique à 0,0 mm près à `travail_prise/v4/ctl/gele_pieces6_porte.blend`. **Pas assemblé dans l'avion, pas compilé, pas vu en jeu, pas jugé par l'utilisateur.** Images : `img/prise/planche.jpg` (photo, version 3, version 4), `a` à `d.jpg`, `f.jpg`, `e_zebre.jpg`, `g_rasant_bas/haut.jpg` ; version 3 en `*_v3.jpg`, source en `src/pieces6_prise_v3.py`.

| mêmes outils que le contrôleur | version 3 | version 4 |
|---|---|---|
| étiquette à la garniture, sans appel à decolle() dans le script : mini / médiane | −0,039 / 0,219 mm | 0,32 / 0,37 mm |
| creux, longueur × largeur × profondeur | 91,8 × 20,4 × 15,4 | 100,3 × 21,1 × 16,3 |
| ouverture (90 = de côté) | 116,6° | 122,5° (cote 110 à 120 : dépassée de 2,5°, c'est ce qui cache le creux) |
| creux vu à 0,7 m, à 30 / 35 / 40 / 55° vers la glace | 0,5 / 7,0 / 11,9 / 25,3 % | 0,0 / 3,8 / 9,6 / 24,1 % |
| œil du pilote / 8 cm à gauche / 15 cm en arrière / cabine bas arrière | 0 / 2,6 / 2,7 / 4,6 % | 0 / 0,5 / 0,5 / 0,9 % |
| deuxième rangée gauche, sièges non comptés | 26,6 % | 25,3 % |
| bossage au-delà du bord, pilote, porte à 0 / 55 / 100 % | 1 / 17 / 0 % | 2 / 18 / 0 % |
| idem, vue liée à la porte, −15 à −30° | 17 à 18 % | 18 à 19 % |
| saillie / volume plein / longueur à mi-hauteur | 16,9 mm / 40,8 cm³ / 141 mm | 17,6 mm / 40,5 cm³ / 137 mm |
| pli le plus serré aux bouts, bossage à 15-35 % puis 35-60 % de sa hauteur | rayon 13 / 8 mm | 31 / 15 mm |
| angle entre deux faces du bossage, à plus de 10 mm sous la face : maxi | 21° | 14,5° (99 % sous 10,5°) |
| triangles de l'ébrasement | 9 147 | 9 799 |

- **Étiquette** : etiquette_prise() branche `_branche()` sur atlas.pose_decor ; decolle() passe donc tout seul pour cette étiquette, dans construire_fus.py comme dans porte_essai.py. **Seul cas non couvert** : construire_fus.py avec des modules REPRIS (RANGES), où pieces6_prise n'est pas importé : appeler alors `pieces6_prise._branche()` avant la boucle des décors.
- **Bouts** : la coupe passe à une coupe lissée quand le bossage s'efface (LISSE, FOND) ; lecture cubique des tables ; table des abscisses élargie (225 à 605 au lieu de 280 à 560 : elle était prolongée hors de ses bornes sous le bout bas).
- **Reste** : 20 à 25 % du montant vus du siège n'est pas atteint (18 %, 19 % au mieux) et rien ne se voit porte fermée ni à 100 % : avec 18 mm de saillie au plus, la géométrie ne le permet pas ; à arbitrer. Au-delà de 30° vers la glace le creux se voit encore un peu. Cuvette au bout bas adoucie mais encore lisible en lumière rasante. Arrondi du bord libre un peu plus serré que dans la version 3 (rayon 5 mm contre 6). Quelques angles de 12 à 14,5° entre faces autour du creux, au-delà des 4° du cahier. Passages contre les pièces fixes, porte en mouvement (`pass.py`) : pas relancé (0,7 mm de saillie en plus, 78 mm de marge mesurés sur la version 3). Grain, ombres cuites, niveaux de détail, `jours.py`, jeu : pas faits.
- **Commandes** : `bash …/src/travail_prise/v4/tout.sh` (tout, 10 min ; `vite` : sans les images), puis `$PY …/v4/planche.py` ; `bl …/v4/vis.py "[dict(FACETTE=2.1)]"` (creux vu selon l'angle, sans construire la porte) ; `v4/courb.py`, `ang.py`, `verif.py` ; `bl …/v4/sortie.py` (sortie/ contre v4, étiquette).

## Corrections après le second contrôle indépendant, hors prise de main (26/12, 16 h 30)
Avant : `src/travail_porte/pieces6_porte.avant_corrections_16h.txt` ; `src/travail_porte/corr2/edite.py` refait le module depuis cette copie. `sortie/pieces6_porte.blend` (16 h 16) contient ces corrections ET la prise version 4. **Pas assemblé dans l'avion, pas compilé, pas vu en jeu.** Images : `img/porte/porte_controle2_corrige.jpg`, `img/porte/grain_avant_apres.jpg`.

| défaut | fait | mesuré |
|---|---|---|
| tiges noires dans le pare-brise | joint_bord() : le joint de plafond s'arrête au bord de la garniture du pare-brise (a −128,1), les joints de ceinture à 2,2 mm de l'axe du jeu de porte (ils entraient dedans) | dépassement 138 mm → 0,7 mm (posé sur le joint noir du pare-brise) |
| pare-soleil dans la garniture, éclat gris | retouche_pare_soleil(o) : plaque teintée raccourcie de 29 mm au bout extérieur ; retouche_pied_soleil(o) : platine et vis à plat sur le plafond | plaque × garnitures : 200 paires → 0 ; éclat disparu |
| voyants | lentille bombée, liseré de métal (pièce neuve PP_VOYANTS_BAGUES), 7 bandes au lieu de 5, disque à 2,4 mm au lieu de 1,4 ; diamètres 16, 16, 16 et 25 mm | diamètres par construction |
| budget | stations des contours au plus juste (sobre()) : mêmes flèche et angle | parties fixes 67 444 → 52 285 ; PP_GARNITURE_BAS 12 663 → 10 665 ; porte mobile 69 293 → 67 866, pour 56 000 |
| joint à l 1 360 | c'est le croisement des deux joints : la mesure du contrôleur (2,3 mm, « marche » 1,61) prend pour face le fond du joint de ceinture, à 1,6 mm. Bout de joint qui dépassait dans le jeu : retiré | jeu vrai 5,9 mm à cette station (coins arrondis de 3,7 mm), 3,95 à 4,5 partout ailleurs |
| grain | ecrit_grain(), essayé sur des copies | contraste calculé à 200 mm de large : 5,6 → 2,2 % |
| marchepied | pas de cache : voir ci-dessous | — |

### À faire à l'assemblage, en plus de la liste de 14 h 50
1. Prendre SUP_032_01, SUP_032_02, SUP_032_01_FIXE et SUP_032_02_FIXE dans `coque_plafond.blend` et appeler `retouche_pare_soleil(o)` sur les deux premiers, `retouche_pied_soleil(o)` sur les deux autres (exemple : `corr2/essai/monte.py`).
2. Grain : `$PY refonte/porte6/src/pieces6_porte.py grain <jeux_fus.py> <details.json> [autres details.json]`, sur `refonte/avion/src/fuselage/` et `refonte/commun/details/`, puis réexporter. grains.py lit les mêmes tables. **Sans cette commande, le grain du jeu ne change pas.**
3. Facultatif : `habille_marchepied(L)` sur les pièces du module escalier (acier satiné plus sombre).
4. PP_VOYANTS_BAGUES est une pièce neuve, à prévoir dans les listes de pièces.

### Marchepied : pourquoi pas de cache
Comparé côte à côte (planche, 2e rangée) : sur le vrai TBM 900 (refs/15) l'échelle repliée, en métal nu, se dresse entière devant une niche noire, sous l'accoudoir ; sur le vrai 960 N964BL (refs/04, floue) on devine du métal au même endroit ; F-HAHF (refs/01), porte ouverte, montre la même échelle en métal clair. Un cache fixe couperait la baie porte ouverte ; un cache porté par la porte traverserait l'échelle en s'ouvrant. À trancher par le coordinateur s'il en veut un malgré tout. Le dessus de seuil en alu clair (PP_SEUIL, mécanisme) accroche plus l'œil que l'échelle : le noir y irait mieux (refs/15).

### Mesures
- `corr2/controles.py` : jeu de porte 3,95 à 4,5 mm hors croisement (médiane 4,01, 244 stations), marche au plus 1,14 mm au croisement ; lèvre noire à 3 mm ; dégagement mini à l'ouverture 0,45 mm (PP_GARNITURE_HAUT, t 0,006) ; aucune face retournée ni nulle.
- `essai/mes.py` (outil du contrôleur) : médiane 4,5 mm, noir à 3 mm ou moins sur 234 stations sur 239, aucune percée ; aucun croisement nouveau à 0, 10, 30, 60 et 100 %.
- `jours.py` : 56 zones (1 975 cm²) contre 57 (2 067 cm²) au contrôle, toutes aux mêmes endroits que les siennes (vitres, et 3 cm² derrière la planche).
- Commandes : `bash …/corr2/tout.sh` (construit, monte, exporte, croisements) puis `bash …/corr2/fin2.sh` (mesures, vues). La vue c18 a bloqué rayons.exe : retirée.

### Reste
- Budget de la porte mobile : 11 866 triangles de trop (module porte 36 162, dont l'ébrasement avec la prise 9 799 ; mécanisme 23 482 ; pièces anciennes gardées 8 222).
- Côtés de planche : 394 croisements avec les garnitures, voulus : elles passent sous la joue ; les arrêter avant ouvrirait une fente. Aucune sortie visible sur la vue rapprochée.
- Croisement du joint : le noir y est plus large (5,9 mm) ; moins demanderait des coins presque vifs.
- Au marchepied, le noir reste à 34 mm sous la face.
- PP_GARNITURE_BAS : angles jusqu'à 25° et plus entre face et normale sur 137 triangles, UV de 0,80 à 1,18 (comme avant). Ombres cuites, niveaux de détail, jeu : pas faits.

## Prise de main, VERSION 5 : pincement, fond du creux, joint de la glace (26/12, 17 h 45)
Dernière retouche, étroite. `src/pieces6_prise.py` et `src/pieces6_porte.py` remplacés ; avant : `src/pieces6_prise_v4.py`, `src/travail_prise/v5/pieces6_porte_avant.txt`. **`sortie/pieces6_porte.blend` n'est PAS reconstruit (il contient encore la version 4) ; pas assemblé, pas compilé, pas vu en jeu.** Images : `img/prise/planche.jpg` (photo, v4, v5 ; l'ancienne en `planche_v4.jpg`).

| défaut | cause | fait | mesuré (v4 → v5) |
|---|---|---|---|
| pincement au bout bas | pas un pli : de l'œil du pilote l'ébrasement n'est vu qu'à 17-21° d'incidence, la descente du bossage passait derrière son propre contour, qui finissait en pointe | bout bas tendu comme une plaque souple (NAPPE, CHARGE), descente plus longue, dos un peu bombé près de la glace : le contour rejoint le bord de la glace | plus de nez ni de petit pli horizontal ; **atténué, pas effacé** : une ligne sombre oblique, douce, reste au pied du bossage en gros plan et en lumière rasante ; le zèbre n'a plus de boucle mais ses bandes y restent serrées |
| ergots au fond du creux | longs triangles entre points intérieurs | fond en anneaux réguliers jusqu'à l'axe, anneau régulier autour du bord (COLLET) | normale livrée / maillage au fond : 25,3° → 3,8° ; tout le creux : 16,1° → 4,2° ; plus petit triangle 0,0015 → 0,15 mm² |
| crans du joint noir | PATTES : cordon aplati au droit des languettes de TAB_SUPPORT, qui disparaît quand la tablette est rangée | PATTES et appui_pattes() supprimés ; cordon constant, bombé de 2,3 mm au lieu de 3,6 | régulier ; les languettes passent par-dessus |
| gorge sombre au-dessus | face avant trop droite | face inclinée de 8° au lieu de 1°, congé de 12 mm au lieu de 10 | plus fondue |

- **Cotes** : saillie 17,6 → 16,4 mm ; volume 40,5 → 38,6 cm³ ; creux 100,3 × 21,1 × 16,4 mm ; creux vu de l'œil du pilote : 0 pixel sur la garniture construite ; bord côté cabine à 0,0014 mm des stations du panneau ; étiquette à 0,31 mm au moins ; ébrasement 9 799 → 10 112 triangles, PP_GARNITURE_HAUT 14 294 → 14 607.
- **Raccord** : hors du bossage, l'ébrasement est celui d'avant ; à la couture du nouveau bout bas (x 201 à 225) la surface recalculée s'en écarte de 0,016 mm, un peu plus que les 0,01 mm demandés (bout haut, comme en v4 : jusqu'à 0,02) ; maillage cousu, sans fente (`bouts.py`).
- **Creux vu hors de l'axe** : œil du pilote décalé de 8 cm à gauche ou de 15 cm en arrière, 0,5 → 1,0 et 0,9 %. Le rouge de la vue e est un reflet sur le joint et l'ébrasement (538 → 745 pixels), pas le creux.
- **Joint** : celui de la glace de porte est maintenant plus plat (2,3 mm) que ceux des autres vitres (3,6).
- **Interne** : creux() rend 4 valeurs au lieu de 7 ; aucun appel hors des scripts d'essai.
- **Reste** : longueur à mi-hauteur 137 → 163 mm (le prix de la descente douce). Au bout haut, petit coude du bord du joint toujours là vu du siège, un peu plus faible que dans la v4. Hors du creux, quelques angles de 12 à 20° entre faces près de ses extrémités, invisibles sur les images.
- **Languettes** : à l 1446, le bout de la languette entre encore de 0,26 mm au plus dans le cordon (5 % de sa surface) et dépasse de 0,9 mm le bord de la glace, sous l'ébrasement que rien ne recule plus : caché par la languette elle-même sur les vues faites. Monter le support de 1 mm supprime les deux (réglage MONTE de `cockpit_d/integration/outils/tablette.py`, non touché) ; cet outil peut signaler un croisement à cet endroit.
- **Attention** : `src/travail_porte/corr2/edite.py` refait pieces6_porte.py depuis une copie d'avant et effacerait la correction du joint ; la remettre avec `$PY src/travail_prise/v5/edporte.py <entrée> <sortie>`.
- **Pas refait** : passages contre les pièces fixes, porte en mouvement (`pass.py`).
- **Outils** (`src/travail_prise/v5/`, toujours par `run.py` ; ils lisent `v5/src`, copie identique de `src/` à cette heure, ou le dossier donné par V5SRC) : `oeil.py` et `vu.py` (sans Blender), `nrmc.py` (normales), `ctl3/av.py` (cadrages du contrôle, v4 contre v5), `images_joint.py`, `tab.py`.
- **Reconstruire** : `cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; LIMITE=1500 bl "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/construit.py"`
