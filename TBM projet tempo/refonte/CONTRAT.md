# Refonte du TBM 960 : consignes communes à tous les auteurs

But, avec les mots du joueur (nuit du 25/12/2026) : « refaire le fuselage et tous les modèles 3D adaptés MSFS 2024 en PBR 4K » ; « tous les objets 3D doivent atteindre un niveau très détaillé » ; pour le moteur « le tuyau sert à maintenir la barre, évite les tuyaux qui ne servent à rien » ; pour les sièges « la qualité, pas forcément la couleur » de la photo `pause_2412/retour_2512/cible_10_qualite_des_sieges.png`.
Il juge en jeu, de près, portes et capots ouverts, à côté du TBM 930 d'Asobo (`pause_2412/retour_2512/930_*.png`). **Notre avion est un 960** : la forme vient du manuel et des photos du vrai 960 ; le 930 ne sert qu'à juger la richesse et la finesse.

## 0. À savoir avant de commencer
- La **forme** de nos pièces au niveau 0 est déjà bonne (vérifié avec les caméras des photos). On **part du fichier existant de la pièce et on l'enrichit ou la refait là où le cahier d'examen le dit** ; on ne jette pas une forme mesurée. Ce qui manque : matières fines, joints, ferrures, chanfreins, coutures, vraies épaisseurs, petites pièces utiles ; et des pièces fausses à corriger.
- Ce que le joueur avait sous les yeux à 13 m était le **niveau 1**, troué aux portes. Le découpage du fuselage en quatre modules retarde ce niveau, mais à 13 m il restera souvent affiché : il doit donc être beau et sans trou par lui-même (section 5).
- **À lire en premier : le chapitre 9 de ce fichier (corrections de 5 h 45), pour ta zone.**
- À lire : le cahier d'examen de ta zone (`T/refonte/<zone>/CAHIER.md`), les règles de `T/refonte/budget/CAHIER.md` (partie « Règles de fabrication »), ce fichier, puis l'ancien contrat `T/refonte/avion/src/fuselage/CONTRAT.md` (repère, bibliothèque, limites entre modules, mouvements : toujours valable) ou `T/refonte/avion/src/CONTRAT.md` (moteur, train).

## 1. Dossiers
`T = H:/TBM 980/TBM 960/TBM projet tempo`. Première ligne de chaque commande bash :
`cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh` ; dernière : `cd "/h/TBM 980/TBM 960"`.
`env.sh` donne `$R` refonte, `$A` refonte/avion, `$S` src, `$SF` src/fuselage, `$J` projet, `$TF` travail_fus, `$TM` travail_m (chemins Windows sans espace), `$RP`, `$AP` (les mêmes pour bash), `$PY`, et `bl <script> <args>` (Blender 5.2 sans fenêtre).
- Tu écris **seulement** les fichiers de tes modules (`pieces_fus_<module>.py`, `mouv_…`, `trous_…`, `dessins_…`, ou `pieces_….py` du moteur et des trains que ton texte de mission nomme), et ton dossier `T/refonte/<zone>/` (essais, images, compte rendu). Un changement utile dans un fichier commun : dis-le, ne le fais pas.
- Jamais : `T/avion` (version stable 0.7.0), `T/stable_*`, `T/cockpit_d`, le dossier Community, `T/refonte/avion/reference_model`. Aucun autre dossier de `H:/TBM 980` que `H:/TBM 980/TBM 960`.
- Garde une copie de l'état de départ de chaque fichier que tu changes : `T/refonte/<zone>/avant/`.

## 2. Planches et matières (`$SF/jeux_fus.py` est la table de référence)
| Lettre | Pour | Finesse visée |
|---|---|---|
| A, **F**, B, Q | peaux avant, **de cabine** (F = `TBM960_FUSELAGE_MI`, pièces PEAU_MI_*), arrière, empennage (peinture : la livrée est appliquée ensuite, finition `fuselage_ext`) | 22 à 24 px/pouce, toutes proches : la livrée passe d'une planche à l'autre |
| D | dehors des ouvrants (tôle peinte par la livrée) et bords de tôle ; **rien d'autre** : tout ce qui est dedans part sur P ou T, c'est ce qui rend la peinture des portes assez fine | 1,5 px/mm |
| **P** `TBM960_PORTES_INT` | dedans des deux portes, cadres fixes, mécanismes, chants (porte cabine et porte pilote se partagent la planche) | 2 px/mm une fois réunies : `densite` 1,5 à 2 pour ce qui porte un texte, un cadran ou un petit mécanisme vu de près ; 1 pour les habillages (le grain répété fait le reste) ; .5 pour ce qu'on devine à peine |
| **T** `TBM960_ESCALIER_COFFRE` | escalier, marchepied, dedans du coffre avant, prise de parc, dedans de l'issue de secours | 2 px/mm |
| **C** `TBM960_CABINE_PAROIS` | cabine : garnitures hautes, plafond, arche, cadres de hublot (module `cabine_parois`, et les cadres intérieurs de `vitrage`) | 1,5 à 2 px/mm |
| **G** `TBM960_CABINE_MEUBLES` | cabine : paroi basse, tablettes, table, meubles, écran, prises, soute (module `cabine_meubles`) | 1,5 à 3 px/mm |
| K `TBM960_CABINE` | **figée** : poste de pilotage simple, provisoire (module `cabine`) ; ne pas y ajouter ni y changer une pièce | — |
| **S** `TBM960_SIEGES` | un siège déplié, les autres jumeaux | 3 à 3,5 px/mm |
| E étiquettes, V vitres, L lumières, I et J immatriculation | comme avant | |
| **R** `TBM960_BANDES` | bandes opaques raccordables | 6 à 16 px/mm |
| **U** `TBM960_COUTURES` | décalcomanies : coutures, rivets, têtes de vis | 16 px/mm |
| **H** `TBM960_TOLE`, **N** `TBM960_TOLE_NOIRE` | relief des tôles peintes, en décalcomanie : joints, mastic, vis et rivets noyés sous la peinture. H ne porte que le relief et l'ombre : la couleur, le brillant et le métal restent ceux de la peinture dessous, donc de la livrée ; N porte sa couleur (joint noir) | 16 px/mm |
| **M** moquette, **X** carbone | matières répétées, ombre dans la couleur des sommets : UV de la pièce en **pouces**, maille de 2 à 4 in au moins là où l'ombre d'un meuble tombe | nette de tout près |

Pour le moteur et les trains : planches de `S/construire_moteur.py` (M, N, I, K, W, G) et `S/construire_train.py` (T, S, R).
- Tailles : couleur 4096 partout où l'œil s'approche ; COMP 2048 ; relief 4096 pour A, D, P, T, S et le moteur, 2048 ailleurs (mémoire du jeu). La table `jeux_fus.JEUX` fait foi.
- **Faces jamais vues** : elles ne prennent plus de place, `outils/faces_vues.py` les retire à la réunion (états fermé, ouvert, entrouvert). Ce qu'on ne devine que par une fente, ou seulement de l'intérieur sur une planche de peinture, reste en place mais prend dix fois moins de pixels (attribut de face `place` = 0,3, lu par `atlas.range_atlas`). Ne t'en occupe pas, mais ne modélise pas exprès ce que personne ne verra.
- **Grain fin** : `detail="CUIR" | "CUIR_PERFORE" | "GARNITURE" | "CIEL" | "PEINTURE" | "COMPOSITE" | "MOQUETTE"` dans le dictionnaire de la pièce : même planche, plus un carreau répété (force réglée une fois pour toutes dans `jeux_fus.DETAILS`). Toutes les pièces d'une même lettre et d'un même grain ont la même `densite`. Le cuir répété a été refait le 25/12 à 2 h 15 (sillons de 0,5 à 0,7 mm, au contraste de la photo cible). Ne dessine donc pas le grain dans la planche : la planche porte couleur, usure, plis de plus de 5 mm, ombres.
- **Bandes** (`rubans.py`, lis son en-tête) : `lisere` (ruban de 5 mm entre deux rangs de points), `couture_lisere`, `couture_claire`, `couture_claire_double`, `couture_sombre`, `rivets`, `vis_doree`, `vis_inox` (planche U) ; `sangle_sombre`, `sangle_claire`, `joint_perfore` (joint gonflable gris à trous), `joint_lisse`, `charniere` (charnière à piano), `passepoil_sombre`, `passepoil_clair`, `metal_brosse`, `antiderapant`, `bord_moquette`, `tresse` (planche R). `RB.ruban(P, N, "joint_perfore", RB.demi_rond(.52), ferme=True)`, `RB.pastille([(p, n), …], "vis_doree")`, `RB.sur_maillage(objet, P, pas=.3)`, `RB.dict_ruban(nom, groupe, piece, bande, libelle)`. Il manque une bande ? Demande-la avec ses cotes.
- **Tôles peintes** (planche `commun/tole.py`, mêmes fonctions de `rubans.py`) : `joint_tole` (gorge de 1,3 mm), `mastic_peint` (cordon de 2,6 mm), `vis_peinte_4` (tête de 4,5 mm au pas de 32), `vis_peinte_8` (8,5 mm au pas de 64), `rivets_peau_16`, `_19`, `_28` (4 mm) : lettre H ; `joint_noir` (4 mm) : lettre N. `RB.dict_ruban` choisit seul la lettre. Poser sur la peau construite : `Q, N = RB.sur_maillage(objet, P, pas=1.2)` puis `RB.ruban(Q, N, bande, leve=.006)` ; `RB.pastille([(p, n), …], "vis_peinte_8", leve=.006)` pour une vis isolée. Pas de 1,2 in sur une peau douce, .4 in dans les arrondis serrés : la bande ne doit jamais plonger sous la peau (écart de corde < .003 in). Essai réussi : `refonte/essais/tole/{pose.py, pres.png, large.png}`. `regarde.py` montre le relief sur la vraie peinture. Les ailes ont les mêmes bandes : lettres H et N, `rubans.py` dans `refonte/atelier/commun`.
- **Jumeaux** : `jumeau="NOM_DU_MODELE"` : même topologie et mêmes UV qu'une pièce déjà dépliée (sièges, poulies, vérins…), aucune place sur la planche. Pas de jumeau là où passe un texte ou une ombre différente.
- Le modèle CABINE du jeu reçoit les modules `cabine`, `sieges`, `cabine_parois`, `cabine_meubles` ; `dedans=1` y envoie en plus une pièce fixe d'un autre module.
- Les trois modules `sieges`, `cabine_parois`, `cabine_meubles` partent des pièces de la 0.7.0, lues dans `pieces_fus_cabine.py` (`CA.part(...)`) : on les remplace une à une dans le nouveau fichier, sans modifier `pieces_fus_cabine.py`.
- Couleur entre 18 et 235 sur 255, jamais de noir ni de blanc purs. Pas de photo recopiée dans une texture : tout est dessiné ou calculé.

## 3. Géométrie : ce que « très détaillé » veut dire
1. **Silhouette et épaisseur vraies** : tôles, cadres, garnitures ont une épaisseur visible, un retour, un jeu réel (1 à 3 mm) avec la pièce voisine. Pas de plan découpé à plat.
2. **Chanfrein ou arrondi** de 0,3 à 1 mm sur toute arête vue de près, normales pondérées (déjà fait par `construire_fus.py`) ; pas d'arête dure inutile : chaque arête dure et chaque bord d'îlot double les sommets. Vise 0,75 sommet par triangle.
3. **Ronds** : écart de corde au plus 0,15 mm pour ce qu'on voit à 25 cm, 0,5 mm à 1 m. 40 à 48 côtés au-delà de 50 mm, 24 à 32 de 25 à 50 mm, 12 à 16 en dessous de 10 mm.
4. **Vis, rivets, points de couture** : têtes en décalcomanie (`pastille`, `vis_doree`, `vis_inox`, `rivets`) ; en volume seulement si on les voit à moins de 30 cm et qu'elles dépassent vraiment (chants de porte, gâches, poignées). Les 15 890 pièces de moins de 3 cm coûtaient un quart de l'avion.
5. **Chaque pièce a un rôle** et tient à quelque chose : pas de tuyau qui finit dans le vide, pas de boîte flottante, pas de pièce ajoutée « pour remplir ». Une pièce est justifiée par une photo du vrai 960, le manuel, ou sa fonction expliquée.
6. Coques fermées, normales vers l'extérieur, aucun trou, aucune face double ; pièces voisines : 0,25 mm d'écart ou 0,5 mm de recouvrement. Ce qui n'est jamais vu (dos des garnitures, intérieur des caissons) n'est pas modélisé ou porte peu de faces.
7. Usure discrète et crédible : avion neuf ou presque ; traces là où la main et le pied passent.

## 4. Noms, mouvements
Aucun nom de nœud, d'os ou d'animation ne change (liste dans l'examen budget, partie d ; vérifiée par `refonte/outils/compare_modeles.py`). Une pièce nouvelle appartient à un groupe existant (`os_`), et suit le nommage de son module. Un mouvement nouveau utile (loquet, crochet, levier) : propose-le, ajouté dans `mouv_…` avec la même commande (`cle`) que l'ouvrant, sans changer la durée de l'animation. Aucune pièce n'en traverse une autre à 0, .1, .25, .5, .75, 1.

## 5. Niveaux de détail
Le niveau 1 garde 45 à 50 % des triangles, le 2 de 16 à 20 %, le 3 environ 5 %, le dernier presque rien. Réglages par pièce : `niv` (premier niveau sans elle ; 5 = partout), `part1`…`part3` (part gardée au moins), `petit1`…, `garde`, `coutures`. Une pièce qui bouche une ouverture (peau, cadre, garniture, plancher) garde `part1` ≥ .6 et ses bords. Les petites pièces invisibles à 6 m ont `niv=1` ou `2`.

## 6. Commandes
```bash
bash refonte/outils/essai_module.sh <zone> porte_cabine,escalier PT 1024          # dessine, construit, cuit, peint, finit ces seuls modules (1 à 2 min en 1024 ; 2048 pour juger la matière) -> refonte/essais/<zone>/projet/TBM960_FUSELAGE.blend
bash refonte/outils/essai_module.sh <zone> porte_cabine P 1024 dc                 # seulement dessiner et construire ; lettres d'étapes : d c u p f
bl "$R/outils/regarde.py" "$R/essais/<zone>/projet/TBM960_FUSELAGE.blend" "$R/<zone>/images/a.png" centre=26,12,-218 dir=1,.2,.1 large=40 etat=cabine:1 passes=32 "contexte=$J/TBM960_FUSELAGE.blend" remplace=porte_cabine,escalier        # vue libre, matières finies, dans l'avion complet ; plusieurs vues : "vue2=<image>;centre;dir;large"
bl "$R/outils/regarde.py" <blend> "$R/<zone>/images/x.png" photos=ho_cabine,hf_cabine passes=32 …        # mêmes caméras que les photos du vrai avion (et état des portes de la photo) -> r_ho_cabine.png
"$PY" -X utf8 -B "$R/outils/cote.py" "$R/<zone>/images/c.jpg" ho_cabine "$R/<zone>/images/r_ho_cabine.png"        # photo et rendu côte à côte ; accepte aussi des chemins d'images et cadre=x0,y0,x1,y1
bl "$SF/controle_fus.py" "$R/essais/<zone>/fus1.blend" <module>                    # défauts de maillage et budget
bl "$SF/collisions_fus.py" "$R/essais/<zone>/fus1.blend" module=<module> min=.04 etats=cabine
```
Intérieur (cabine, portes fermées) : ajoute `expo=.5 "lampes=0,31,-185,14;0,31,-215,14;0,31,-245,14"`, sinon l'image est noire ; `focale=20` pour une vue large.
Moteur ouvert : `bl "$R/outils/regarde.py" <blend du moteur> "$R/<zone>/images/x.png" video=854,877,874 etat=capot_g:1 passes=32` rend sous les caméras de la vidéo du vrai 960 (854, 877, 874, 876, 865d, 865g, 873, 906, 846, 934), puis `cote.py <sortie.jpg> v854 <r_v854.png>`.
Moteur, entourage, capot :
```bash
bl "$R/outils/forme_moteur.py" "$R/essais/<zone>/forme.blend" fonction=tubes_prelevement,bati_moteur,tirant_porte:1     # FORME en 6 secondes : seulement ces fonctions, couleurs des finitions, sans texture ; affiche la ligne remplace=
bl "$R/outils/regarde.py" "$R/essais/<zone>/forme.blend" "$R/<zone>/images/x.png" "contexte=<TBM960_MOTEUR.blend complet>" remplace=TUBES_PRELEVEMENT,BATI_MOTEUR,... video=865d,874 etat=capot_g:1 passes=24        # dans le compartiment complet, sous les caméras de la vidéo ; les pièces mobiles suivent la porte
bash refonte/outils/essai_moteur.sh <zone> N 1024 [dcupf] [PIECE1,PIECE2]     # avec des pièces en cinquième argument : 30 s, seules ces pièces sont cuites ; sans : essai complet avec textures ; lettres N entourage et tuyaux, M moteur, I dedans du capot, K capot, W inox gaufré, G tamis -> refonte/essais/<zone>/projet/TBM960_MOTEUR.blend ; 2048 pour juger la matière
bl "$R/outils/vues_moteur.py" "$R/essais/<zone>/projet/TBM960_MOTEUR.blend" - pieces=TRESSES,BATI_MOTEUR          # part des triangles que personne ne peut voir, capot ouvert ou fermé
```
Contexte complet de départ : `$AP/projet/TBM960_MOTEUR.blend` (ou ton dernier essai complet).
Train avant : `bash refonte/outils/essai_train.sh <zone> [modules|tous] [TSR] [1024] [dcupf]`, puis `voir_train.py`. Ailes, train principal, cales : `bash refonte/outils/essai_atelier.sh <zone> <aile|cales> [modules|tous] [WYJX] [1024] [dcupef]`, puis `voir.py` ; sources dans `T/refonte/atelier` (jamais `T/atelier`). En-têtes des deux scripts à lire. Donne toujours des chemins complets (`$R/...`) à Blender.
Images de travail : ouvre-les avec Read et décris ce que tu vois **avant** de corriger. Une image que tu n'as pas ouverte ne prouve rien.

## 7. Machine partagée
Le joueur s'en sert, d'autres auteurs aussi. Commandes d'une minute environ ; plus long : en arrière-plan avec un journal, et fais autre chose pendant ce temps ; lance ensemble ce qui est indépendant, sans jamais retirer un contrôle. Au plus **deux Blender à toi** en même temps ; mémoire libre d'au moins 4 Go avant d'en lancer un. Jamais `read_factory_settings`, `read_homefile`, `save_userpref`. N'arrête que tes processus. Pas de navigateur, pas de téléchargement, pas d'outils `mcp__blender__*`, pas de l'outil advisor, pas de sous-agent. Si un fichier contient un identifiant SimBrief, ne le recopie nulle part.

- Si le fichier `T/refonte/PAUSE_JEU` existe, le coordinateur essaie l'avion dans le jeu : `bl` attend tout seul (10 à 20 min). Ne lance alors aucun Blender ni calcul par un autre chemin, et écris la suite pendant ce temps ; une commande coupée par son délai se relance ensuite telle quelle.

## 8. Méthode et rendu
1. Lis, ouvre les photos, écris dans `T/refonte/<zone>/JOURNAL.md` la liste des écarts à corriger (le vrai avion, le 930, le nôtre), par importance pour l'œil.
2. Une première version complète, puis **au moins trois tours** « même angle que la photo, je regarde, je corrige ». Vues obligatoires : les angles des images du joueur pour ta zone, à la distance d'un joueur debout (1 à 2 m), puis un gros plan à 30 cm.
3. Contrôles : maillage, collisions, noms, budget de triangles, pièces sans rôle.
4. Garde dans `T/refonte/<zone>/images/` : `avant_*.png` et `apres_*.png` aux mêmes angles, plus une planche `avant_apres.jpg` lisible par quelqu'un qui n'est pas du métier.
5. `COMPTE_RENDU.md` : ce qui est fait, triangles avant et après par pièce, ce qui est estimé `[E]`, ce qui reste faux ou douteux, ce que l'intégrateur doit faire (ordre des étapes, planches à cuire). Tiens `JOURNAL.md` à jour : un autre doit pouvoir reprendre à ta place.
Honnêteté : « vérifié » seulement pour ce qui l'est ; un défaut signalé vaut mieux qu'un défaut caché.

## 9. Corrections de 5 h 45, zone par zone (elles passent avant les anciens cahiers)

**Toutes les zones**
- Deux contre-examens indépendants ont repris l'examen de départ : `T/refonte/contre_examen_1/CAHIER.md` (moteur, portes, extérieur) et `contre_examen_2/CAHIER.md` (trains, hélice, sièges, cabine). Ce qu'ils corrigent est reporté ici ; en cas de désaccord avec un ancien cahier, **c'est ce chapitre qui vaut**.
- Le joueur regarde souvent de 8 à 13 m, là où le jeu montre le niveau 1 : une pièce doit être belle et sans trou à ce niveau aussi. Juge à 8, 10 et 13 m en plus des gros plans.
- De vraies captures du jeu existent : `T/essai_2312/jeu_2412` et `T/pause_2412/retour_2512`. Regarde-les avant de juger un rendu.
- La force du grain (`detailNormalTexture.scale`) est perdue par l'exporteur officiel : une étape après l'export la remet, rien à faire dans les pièces.

**porte_cabine**
- **Bord de porte : la bande grise est LARGE sur le 960** (au moins 19 mm sur F-HAHF, un peu plus sur N960DH ; image `contre_examen_1/levre_porte.png`). Les 6 à 7 mm venaient d'un TBM 910, et « ne pas copier la bande large du 930 » est faux. Donc : bande gris moyen (105 à 116 sur 255 au même éclairage que F-HAHF), finement striée dans sa longueur, 16 à 20 mm, plus le filet clair de 2 mm.
- **Pointe de carénage portée par la porte** : `noir_mat` (métal 0, rugosité 0,65 à 0,75) dessous et sur ses retours, pas `composite_noir` : le coin blanc vu par le joueur est un reflet du soleil (calculé), il faut du mat autant que du noir.
- **Coin arrière bas** : sur les deux vrais 960, un pan d'environ 12 cm sur 7 descend derrière le dernier crochet ; chez nous il est coupé court, en biais vers le haut. À refaire (même image).

**porte_pilote**
- Baie vitrée : il reste du noir et un double filet blanc en bas de la vitre ; sur N330KT le bord est noir. Deux pointes noires percent encore le joint clair.
- Voyants des verrous : fenêtres à huit pans, repère sous sa fenêtre (constat 6 du contre-examen 1).

**escalier_coffre**
- Renfoncement de l'escalier : un point blanc reste visible dans le coin depuis dehors, dans le jeu (constat 19) : aucun jour.
- Noms de clic à ne jamais perdre : ESCALIER_MESH, PORTE_SOUTE_MESH, ISSUE_MESH, ISSUE_BAIE_MESH, GPU_TRAPPE_MESH, PRISE_DE_PARC_MESH, GPU_CABLE.

**barre_capot**
- **Pièce oubliée : la palette du loquet extérieur.** Porte de capot ouverte, une palette claire à petit crochet se dresse au-dessus du bord de la porte, à la place du loquet avant (vraie : vidéo à 934 s, et image 930_7 ; `contre_examen_1/oublis_visibles.png`). À créer des deux côtés, enfant de PORTE_G et PORTE_D, aluminium clair, 400 triangles chacune ; couchée porte fermée, dressée porte ouverte (elle se lève avant que la porte parte ; mouvement supposé, à dire).
- Dedans des portes : un seul brun, nervures douces ; joint rouge plus clair (rose-rouge à 934 s).
- Barre rangée contre la PORTE, pas contre le berceau ; le crochet fait partie de la barre et le trou est dans le tube blanc : ta version est la bonne, le plan général était faux.

**tuyaux**
- **Batterie (CAISSON_ISOLE) trop pâle et trop régulière** : c'est la plus grande surface visible à gauche. Le vrai est un aluminium gaufré à grands plis, avec des creux et des reflets durs (854, 877, 906, 934 s ; `contre_examen_1/oublis_visibles.png`). Pas de sangle ni de fermoirs : ils ne sont sur aucune image.
- Les filets blancs de 1 mm (n171, 172, 174, 175, 177, 178) restent en volume (334 triangles) : peints, ils seraient flous.
- Avant d'ôter n155 à n158, mener les câbles aux bornes ; n123 (très visible à droite, sur aucune photo) part en premier.
- Les caméras `video=` de `refonte/outils/regarde.py` ont été remises en place à 3 h 33 (elles étaient décalées de 3,98 pouces en longueur).

**cables_moteur**
- Raccorder aussi, vus en l'air : n82, 145, 152, 153, 163, 168, 170, 179, 199, 201, 210, 211, 212, et les câbles d'allumeurs n94 et n37 (jour entre câble et manchon).

**train_avant**
- Niveaux : l'écrou en étoile, les bras et le compas sont brisés, et le trou du pneu fait un point blanc, à 13 m chez le joueur. Viser un premier seuil de 15 à 16 **et** un niveau 2 sans trou.
- `TBM960_SOUTE_COMP` : dehors de la trappe avant à la rugosité des peaux voisines (0,31), aussi dans la livrée.

**train_principal**
- Portes fermées, le bas de la poche resté découvert est gris bordé de blanc chez nous, noir sur Sirocco et OE-EKZ : c'est la paroi du logement (AILES_G_MESH, matière TBM960_TRAIN_PRINCIPAL), à assombrir. Le filet blanc autour des deux portes doit disparaître.
- Frein : pas de lettres coulées (vues sur un TBM 700 seulement). Bras à galet : enlever le texte d'un TBM 700. Compas : adoucir les arêtes sans changer la forme. Vis de la porte basse : garder les quatre têtes, peintes comme la porte.
- Trappe de jambe : même ton que l'aile, noire sur la livrée noire (N132) ; sur la capture elle paraît gris-bleu et unie.
- Noms à garder : SPOILER_G, SPOILER_JOINT_G, SPOILER_D, SPOILER_JOINT_D, COULISSE_G_MESH, PORTE_JAMBE_G_MESH, AILES_G_MESH, TRAIN_PUITS_MESH.

**helice_cales_tablette**
- La pale blanche de la capture est un reflet du soleil (prouvé) : rugosité 0,78 à 0,85 sur la face arrière, 0,60 ne suffit pas.
- Noms à garder : PROP_DETAIL, PROP_ROTATION, HEL_PALE_1 à 5, HELR_PALE_1 à 5, HEL_BETA, HEL_FOURCHE, HEL_FIXE, HELR_FIXE, l'animation PROPELLER_PITCH ; CALES_*_POSER et CALES_*_RETIRER (module CALES_ZONES), CALES_DE_ROUE_MESH ; TAB_ZONE_LOGEMENT, TAB_ZONE_BOUTON, TAB_ZONE_PINCE_H, TAB_ZONE_PINCE_B, TBM960_ECRAN_T.

**peaux_vitrages**
- Vis et joints sont DÉJÀ peints dans la couleur : un relief posé à côté se verrait en double (un pixel de peinture vaut 1,4 à 2,3 mm). Caler chaque bande H ou N exactement sur la marque peinte, ou ôter la marque peinte.
- Vitres : un voile très léger de poussière et de micro-rayures (930_4, 930_5) ; aujourd'hui le verre est parfait.
- Ne noircis pas antennes ni support de radar dans la planche de base : ils sont blancs sur N132, un vrai 960 noir. La livrée du joueur s'en occupe.

**empennage_equipements**
- **Boudin de la dérive** : noir brillant à bord net, comme ceux de l'aile (N330KT) ; chez nous il a le même satin que la peinture (`contre_examen_1/oublis_visibles.png`). Planche Q.
- Même remarque que pour les peaux : bandes de vis et de joints exactement sur les marques peintes, sinon elles se voient en double.

**ailes**
- Boudins de bord d'attaque : noir uni brillant, sans nuages gris.
- Ailette gauche : un fin trait gris reste à la place du marquage effacé (capture du joueur, de 823 ; 423 à 854 ; 396) : sans doute l'étiquette voisine qui déborde. À trouver et à supprimer.
- Noms à garder : SPOILER_G, SPOILER_JOINT_G, SPOILER_D, SPOILER_JOINT_D (ils bougent dans AILERON_G et AILERON_D).

**sieges**
- Tout est dans `T/refonte/CONSIGNES_CABINE.md`, corrigé à 5 h 45 : ruban des passagers 6 à 7 mm (rangs à 16 à 18 mm), caisson sous les sièges arrière à garder et à arrondir avec ses glissières à rainures, aucun rail visible.

**cabine_parois**
- Tout est dans `T/refonte/CONSIGNES_CABINE.md`, corrigé à 5 h 45 : les gradins des hublots sont vrais (gris clair, trait sombre au bord du verre) ; la fente au-dessus de l'accoudoir arrière droit se voit de dehors à 13 m.

**cabine_meubles**
- Tout est dans `T/refonte/CONSIGNES_CABINE.md`, corrigé à 5 h 45 : aucun rail visible au sol (joints de moquette cousus à la place), pochette à documents en volume, écran de confort visible sur trois photos, paroi basse claire ou sombre en une ligne.

## 25/12, 7 h 10 : ce que le jeu a montré (planche d'essai, soleil à 34°)
Ces résultats priment sur les anciens cahiers.
- **Grain des cuirs, garnitures, ciel, cuir perforé, moquette** : la carte de détail marche, sans rien ajouter aux sommets. Un alpha de sommet à 0 efface le grain à cet endroit. La force est lue : à 1,0 le grain du cuir est un peu gros à 30 cm ; viser 0,5 à 0,7 pour un cuir fin comme sur la photo cible, avec les plis peints dans le relief.
- **Vernis** : abandonné. Il rend le noir gris et pâlit le rouge. Garder la peinture standard, rugosité 0,12.
- **Bandes H et N, vis, joints, étiquettes** : elles marchent, sans rectangle autour. Sur du blanc, les vis restent discrètes : ne pas compter sur le relief seul pour une vis qui doit se voir à 2 m.
- **Glace des feux** : la couleur du verre teinte ce qu'on voit au travers. Une couleur sombre éteint le feu. `verre_feu` est maintenant clair (.93 .95 .97, alpha .04) dans `msfs.py`. Même règle pour tout verre de feu, de lampe ou d'instrument.
- **Boudins de dégivrage** : rugosité 0,20.
- **Ombre peinte par la couleur des sommets** : elle marche.
- **Taille des images** : au réglage de textures du joueur, le jeu réduit chaque image de moitié, quoi qu'on écrive dans la fiche. Un détail d'un pixel disparaît : une gravure, une lettre ou une couture doit faire au moins deux pixels de large, trois si elle doit se lire.
- **Rubans et lampes de cabine** : 500 cd/m² éblouit déjà la nuit ; viser 150 à 300, avec une couleur chaude, et laisser l'intensité suivre le bouton.

## 25/12, 7 h 35 : la découpe est livrée, ce que chaque zone doit respecter
- **PORTES : 214 000 sommets au plus au niveau 0**, toutes zones réunies (porte_cabine, porte_pilote, escalier, coffre, issue) ; un essai avec dix modules refaits en compte déjà 195 063. Sommet n'est pas triangle : chaque îlot d'image et chaque arête vive en ajoute. Viser au plus 1,0 sommet par triangle : moins d'îlots, coutures posées sur les arêtes vives. Les pires aujourd'hui : `MP_HAUT_MESH` 1,23, `ESCALIER_MESH` 1,13, `PORTES_MESH` 1,09. Donner les deux nombres dans le compte rendu.
- **Soute avant (coffre)** : dans l'essai d'ensemble, on voit au travers, au niveau 0 aussi. À trouver et fermer (face manquante ou tournée à l'envers).
- L'exporteur ignore les réglages par pièce `niv`, `part1` à `part3`, `petit1`, `garde` et `coutures` : ne pas compter dessus.

## 25/12, 8 h 35 : attendre sans fatiguer le PC (tous les agents)
Les boucles d'attente prenaient la moitié du processeur : 50 petits programmes lancés par seconde. Règles :
- une boucle qui guette un journal dort **20 s au moins** entre deux regards (`sleep 20`), avec un seul `grep` par tour ; jamais deux boucles sur le même fichier ;
- mieux : lancer le calcul long en arrière-plan et attendre sa notification, sans boucle ;
- ne jamais relancer un calcul déjà en file.

## 25/12, 11 h 50 : priorités
D'abord porte, fuselage, cockpit, séquence de démarrage ; mode économe (voir la fin de chaque JOURNAL.md). Moteur, trains, hélice, cabine passagers et Guinault : en pause, à reprendre ensuite.
