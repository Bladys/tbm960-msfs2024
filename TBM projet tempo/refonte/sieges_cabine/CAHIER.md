# Sièges et cabine du TBM 960 : constats et cahier de reprise (25/12/2026)

T = H:/TBM 980/TBM 960/TBM projet tempo. Images citées : dossier `images/` à côté de ce fichier. t = triangles. « mm » de la cible : échelle SUPPOSÉE de 2,1 px/mm.
Mes rendus utilisent un éclairage simple écrit pour comparer à lumière égale (`src/lumiere.py`), pas le moteur du jeu : à confirmer en jeu.

**En bref.** La cible est le siège de cabine du TBM 930 d'Asobo (`cible_et_930_cabine.png`) : ce niveau est donc possible dans le même jeu. Les sièges du poste ont la bonne construction, mais leur grain est invisible, le ruban et les coutures sont deux fois trop gros et les coussins trop plats. Les sièges passagers et la cabine sont à refaire : une seule planche couvre 41 m² (0,36 px/mm). La clé : un grain et des coutures dans de petites images répétées (8 à 16 px/mm), pas dans une planche plus grande.

## 1. La cible, et ce qui nous en sépare (image `comp_siege_noir_cible.png`, gros plan `comp_grain_noir_cible.png`)

| Point | Cible, mesuré | Nous (poste), mesuré | Réglage à faire |
|---|---|---|---|
| Grain | rides de 3 à 4 px, soit 1,5 à 2 mm ; contraste local 8,5 % sur le flanc, 5,7 à 8,2 % dessus, 13,6 % là où la lumière frise | flanc : 2,7 % (teinté en noir), 1,1 % (beige) ; pente du relief 3° | tuile répétée de 128 mm (1024 px) : sillons de 0,5 à 0,7 mm de large tous les 1,5 à 2 mm, creux 0,3 mm, pente 13°, dessin allongé (rides, pas grains ronds) |
| Plis de tension | petits plis de 5 à 20 mm, en travers de la couture, sur toute sa longueur | plis seulement près des coins avant | `relief.py` : plis de 0,15 à 0,35 mm de haut tous les 1 à 3 points de couture ; fronces en volume (2 à 6 mm) aux coins avant et aux reins |
| Coutures | un seul rang ; pas 11,75 px (5,5 mm), point 6,3 px (3 mm), fil 1,5 à 1,75 px (0,8 mm), 1,7 à 3 fois plus clair que le cuir | deux rangs ; pas 8,5 mm, point 5,8 mm, fil 1,1 mm | tailles du vrai 960 (constat 2), avec la bande commune `lisere` (16 px/mm) |
| Jonc | dossier : jonc sombre de 5 à 6 px (2 à 2,5 mm), puis bord replié qui porte les points ; au bas du flanc, seconde couture au ras de la coque | pas de jonc ; ruban de 11 mm entre deux creux ; rien au bas du flanc | le vrai 960 a un ruban, pas de jonc : ruban de 4 à 6 mm en léger relief, pli net de chaque côté ; bord bas roulé |
| Reflet | varie beaucoup : épaule du bourrelet 53, face 24, creux 15 (sur 255) | rugosité 0,48 ± 0,03, presque uniforme | 0,40 sur les crêtes tendues, 0,55 dans les creux, nuages de ± 0,07 sur 10 à 60 mm |
| Panneau du milieu | bourrelets en travers tous les 95 à 107 mm ; trous de 2 à 3 px, en rangs espacés d'environ 25 px (10 à 15 mm, vue fuyante : ordre de grandeur) | trous de 1,1 mm tous les 4,85 mm : plats, sans bord | garder le dessin du 960 (sablier perforé serré, PAS les bourrelets du 930) ; bord des trous arrondi, creux de 0,6 mm |
| Gonflant | flanc bombé, pli profond entre bourrelet et dossier | bombé de 3 à 4,5 mm, flanc presque plan | bombé de 8 à 12 mm, bas du flanc roulé de 6 à 8 mm |
| Ombres de contact | noir net sous le coussin et contre la coque (12 à 23 sur 255) | dégradés courts, socle clair sans ombre | ombre calculée avec coussins, sangles et socle ensemble ; plancher 0,16 abaissé à 0,08 dans les joints |
| Coque, moquette | coque mate un peu marbrée (2 %), moquette tissée (7 %) | socle uni avec des taches | grain de peinture fin sur la coque, tuile de moquette |

Attention : le vrai cuir du 960 est plus lisse que la cible (photos 11c, 12 et 20 : satiné, grain très fin, gros plis souples). Il faut les deux : grain fin un peu exagéré et grands plis.

## 2. Carte de détail (matières MSFS 2024) : comment l'écrire

```json
"extensions": { "ASOBO_material_detail_map": {
  "detailNormalTexture": { "index": 30, "scale": 1.0 },
  "detailMetalRoughAOTexture": { "index": 31 },
  "UVScale": 8.4, "blendThreshold": 0.001 } }
```
plus `"ASOBO_material_detail_map"` dans `extensionsUsed` (pas dans `extensionsRequired`). Les index sont ceux du fichier.
- Sources : schéma `C:/MSFS 2024 SDK/Schemas/ASOBO_material_detail_map/` ; exporteur officiel `.../io_scene_gltf2_msfs_2024/io/com/extensions/material/asobo_material_detail_map.py` ; exemple officiel (UVScale 10, seuil 0,25, force 0,4) : https://docs.flightsimulator.com/msfs2024/retail/models-and-textures/plugins/gltf-schemas/ ; effet de chaque image : https://docs.flightsimulator.com/msfs2024/retail/models-and-textures/textures/materials/flightsim-material-textures/
- Bornes : UVScale 0,01 à 100 ; force de la normale 0 à 1 ; seuil 0,001 à 1. Une seule échelle par matière. Or la planche du poste a plusieurs densités (mesuré, `src/densite_cuir.py`) : 3,8 px/mm dessus, 3 à 3,4 à l'appuie-tête, 2,7 au dos, 2,3 à 2,5 sur les flancs et le nez. Donc trois matières jumelles (mêmes images, UVScale 8,4, 11 et 13), ou une planche refaite à densité égale (déjà la règle du contrat pour les sièges passagers).
- Sans masque (`blendMaskTexture`), le détail s'AJOUTE à la planche : 128 = neutre pour ombre, rugosité, métal et couleur. L'alpha des sommets (COLOR_0) dose l'effet : 0 sur le métal et les sangles. Nos modèles n'ont pas de COLOR_0 et la documentation ne dit pas ce qui se passe alors : écrire l'alpha partout.
- Fiches des images : `<BitmapSlot>MTL_BITMAP_DETAILNORMAL</BitmapSlot>` ; `<BitmapSlot>MTL_BITMAP_DETAIL_METAL_ROUGH_AO</BitmapSlot><ForceNoAlpha>true</ForceNoAlpha>` ; `<UserFlags Type="_DEFAULT">+QUALITYHIGH+NOREDUCTION</UserFlags>` garde le grain net aux réglages bas. Une image de détail ne peut pas servir ailleurs (compression spéciale).
- Risque connu : un message du 14/12/2025, sans réponse, dit que l'image de détail ombre/rugosité ne s'affiche pas (https://devsupport.flightsimulator.com/t/detail-comp-texture-not-showing/17169). Compter d'abord sur la normale.
- Taille : UVScale = 4096 / (densité en px/mm × 128 mm). Parois à 1,3 px/mm : 25. Tuiles communes à 0,9 m : perforé 6,7° (bon, à garder), garniture 1,1° et ciel 2,0° (paroi lisse à cette distance, acceptable).
- **À corriger tout de suite, la tuile de cuir commune** (`refonte/commun/details/TBM960_DETAIL_CUIR_NORM.png`) : elle reprend mon troisième essai, que j'ai mesuré ensuite trop fin. Ses sillons de 0,3 mm s'effacent quand le jeu réduit l'image : pente 8,8° à plein, 3,4° à 0,9 m. Contraste du flanc : 3,7 % en noir, 2,8 % en beige. Version corrigée, même format (2048 px pour 128 mm, sillons de 0,5 à 0,7 mm) : 9,3 % et 5,6 %, pour une cible à 8,5 (`essai_cuir_commun.png`, `tuiles_cuir_distance.png`). À reprendre : la fonction `cuir()` de `src/details_corrige.py` (image prête dans `details_corrige/details/`). Garder l'image CUIR_PERFORE actuelle ; si on la refait, grain × 0,45, sinon les trous se perdent. À 0,3 m elle est un peu forte : régler la force entre 0,7 et 1 dans le jeu.
- Conditions de l'essai : image réduite comme à 0,9 m, décor sombre à hublots clairs, simulation maison. **Jamais essayé dans le jeu.** Un cuir clair montre le même relief environ deux fois moins qu'un noir. Autres pièges vus : ombre trop forte, cuir craquelé (`essai_detail_beige.png`) ; grande ride dans la tuile, tache qui se répète (`essai_detail2_beige.png`).
- Plan de secours si rien ne s'affiche : peindre le même grain dans la normale 4096 des sièges (`relief.py`, fonction `cuir_nu` : 0,060 mm → 0,30 ; cellules de 1,35 → 1,75 mm), avec des flancs remontés à 3 px/mm au moins. Impossible pour les parois (1,3 px/mm).

## a) Constats

| N° | Pièce | Constat et preuve | Cause | Correction |
|---|---|---|---|---|
| 1 | Cuir du poste | grain invisible : 1,1 à 2,7 % sur le flanc contre 8,5 % (`essai_grain.png`, `comp_grain_noir_cible.png`) | relief de 0,06 mm seulement ; flancs à 2,3 à 2,5 px/mm | chapitre 2 |
| 2 | Ruban et coutures du poste | deux fois trop gros. Nous : ruban 11 mm, pas 8,5, écart des rangs 34, flanc 131. Vrai F-HAHF, photo 11c calée sur la porte et la vitre (± 10 %) : 4, 4,2, 12 à 13, 100. Rapport ruban / flanc, qui ne dépend pas de l'échelle : 4 % sur le vrai, 8,4 % chez nous. Photo 20 : pas 4,2 à 5,1, point = 70 à 75 % du pas (`comp_siege_pilote_vrai960.png`) | taille lue sur l'épaule du dossier, tout près de l'objectif (photo 01d) : supposé | ruban 4 à 6 mm, écart 12 à 17, pas 4,5, point 3,3, fil 0,85 ; recontrôler sur l'avion beige de 2025 |
| 3 | Coussins du poste | flanc plat, bas coupé droit, arrière de l'assise tranché avec un vide devant la charnière (`nous_siege_charniere.png`) | volume bâti par bandes, sans retour de cuir | roulé en bas, cuir qui tourne à l'arrière, bombé plus fort |
| 4 | Sièges du poste | une version plus aboutie est prête mais pas livrée (sangles refaites, épaule arrondie, 43 normales et 10 textes corrigés, 44 612 t) ; les planches 4K n'ont jamais été vues dans le jeu | pause du 24/12 à 23 h 40 | partir de celle-là (chapitre e) |
| 5 | Toute la cabine | flou général : 40,6 m² sur une planche de 4096 à 0,36 px/mm ; relief et ombre en 2048, soit 5,5 mm par pixel : une couture y est impossible | une seule matière pour tout | trois planches 4K et des tuiles (chapitre b) |
| 6 | Sièges passagers | facettes visibles, ni trous, ni coutures, ni fronces ; ruban fait de deux arêtes sans couleur (`comp_cabine_porte_vrai960.png`, `jours_allee_ar.png`) | dossier de 1 900 t aux mailles irrégulières | refaire avec le procédé des sièges du poste et les cotes de `faits_cabine.md` 1.3 |
| 7 | Dos et accoudoirs des sièges intermédiaires | grands pavés nus, accoudoirs en prisme, au premier plan depuis le poste (`comp_cabine_allee_vrai960.png`) | face jugée cachée | dos cousu avec ruban, accoudoir galbé de 900 t |
| 8 | Appuie-tête passagers | 203 mm de large au lieu de 228, sans double couture (mesuré) | place estimée à l'époque | 228 × 160 mm, bas arrondi, double couture |
| 9 | Ceintures passagers | bandes blanches qui se plient en segments droits, sans tissage (`comp_cabine_porte_vrai960.png`) | 216 t pour la sangle de hanche, 72 pour la bretelle, sans relief | sangle souple tissée, boucle, renvoi d'épaule chromé |
| 10 | Pieds et flasques | plaque gris mat, pivot simple, cales beiges (`jeu_porte_ouverte_x5.png`) ; vrai : alu poli, platine à trois vis, jambes noires | dessin simplifié | refaire (photos 20 et 02) |
| 11 | Couleurs | poste et cabine ne vont pas ensemble : cuir 221 211 198 contre 182 167 145 (LIGHT SAND officiel : 205 193 173), sol 106 88 71 contre 61 59 58, paroi basse 198 183 162 contre 40 40 40 (couleurs peintes, mesurées) ; rupture nette au sol à z -3,87 (`cabine_allee_av.png`) | deux équipes, deux palettes | une seule palette : `faits_cabine.md` 4.4 |
| 12 | Paroi basse et boiseries | presque noires avec du bois brun (vu dans le jeu : `jeu_porte_ouverte_x5.png`) ; notre avion de référence a BEIGE GRAY et du carbone | peinte à 40 40 41 dans la planche | #A59786 et carbone #302F31 |
| 13 | Table, paroi droite | un panneau de bois (z -5,53 à -4,99) à la place de la pochette en carbone ; la vraie table à deux battants manque (`cabine_table.png`) | pochette prise pour une table repliée | `faits_cabine.md` 1.4 et 5.2 |
| 14 | Plafond | panneau central trop large (x ± 14,7 au lieu de ± 9,4 pouces), pas de rubans lumineux, liseuses sans anneau, troisième paire de bouches au lieu des porte-casques | relevé d'un autre avion | places de `faits_cabine.md` 1.4 et 1.5 |
| 15 | Hublots | anneau gris foncé en gradins (94 96 98) entre la garniture et le verre, pas de jonc poli (`cabine_allee_av.png`) ; commandes de teinte bien dessinées mais 25 à 32 mm trop loin du verre | cadre peint en gris | ébrasement clair et lisse, jonc fin poli, commande avancée vers le verre |
| 16 | Sol et rails | aplat gris-bleu à taches, 118 t, 0,27 px/mm ; trous des rails peints en vague (`seuil_porte.png`) | pas de tuile | tuile de moquette, bande de rail répétée (pas 25,4 mm) |
| 17 | Niveaux de détail | la cabine suit ceux du fuselage : 56 423 t jusqu'à 10,1 m du centre, puis 11 408 ; au niveau 2 (dès 29,6 m) des jours clairs s'ouvrent autour des hublots et du seuil (`niveaux_cabine.png` ; distances : T/refonte/budget/niveaux.txt) | un seul module pour tout | module CABINE à part, avec ses niveaux ; cadres soudés à la paroi jusqu'au niveau 2 |
| 18 | Raccords | l'apprêt vert de la coque se voit par quatre fentes : coin du plafond entre poste et cabine (75 × 15 mm, des deux côtés, z -4,21), joint sous l'issue de secours (0,49 m), haut de l'accoudoir de paroi arrière droit (0,13 m) (`peau_visible.png`) | panneaux posés bord à bord | faire se recouvrir les panneaux de 5 mm, doublure sombre derrière |
| 19 | Petits équipements | écran de confort noir et vide, prises et interrupteurs chauffants sans signes (`equipements_1.png`) ; les étiquettes, elles, sont nettes et complètes (`etiquettes_cabine.png`, 9 px/mm) | formes posées, pas de dessin | dessins et signes ; garder les étiquettes |
| 20 | Volume général | sain : portes fermées, on ne voit dehors par aucun trou dans 6 vues, aucune face retournée dans 5 vues | - | garder places, volumes et ouvertures |

Face au 930 (`comp_cabine_930.png`) : nos volumes et nos places sont justes et propres au 960. Ce qui manque, c'est la matière : cuir plissé, coutures, appuie-tête piqué, carbone verni, moquette tissée.

## b) Pièces

Poste, matière CKP_SIEGES (planche existante : couleur et normale 4096, ombre/rugosité 2048, 36,4 Mo ; suffisante si le grain passe en tuile).

| Pièce (les deux sièges) | Action | t auj. | t visés | Note |
|---|---|---|---|---|
| Assises SIE_005_0n_ASSISE | retoucher | 12 212 | 16 000 | flanc de 100 mm, bas roulé, arrière fermé, fronces des coins |
| Dossiers SIE_005_0n_DOSSIER | retoucher | 13 908 | 17 000 | fronces des reins, ruban, bas du flanc |
| Socles SIE_005_0n | retoucher | 1 548 | 2 500 | ombres, grain de peinture |
| Harnais SIE_013, boucles SIE_012 | retoucher | 5 448 | 6 000 | prendre la version prête |
| Accoudoirs SIE_006 | retoucher | 1 704 | 2 000 | couture du vrai pas |
| Poignées et chauffage SIE_001 à 004 | garder | 1 436 | 1 436 | |
| Masques et coupelles SIE_016 à 023 | garder | 7 300 | 7 300 | version prête |
| Base fixe COCKPIT_SIEGES | garder | 432 | 432 | rails et platines au sol |

Cabine, aujourd'hui dans CABINE_MESH (56 423 t), matière TBM960_CABINE. Modules déjà ouverts par la refonte dans `refonte/avion/src/fuselage` : `sieges`, `cabine_parois`, `cabine_meubles` (plafonds du contrôle : 110 000, 30 000 et 32 000 t ; mes totaux : 74 500, 23 600 et 27 900). Le budget compte 13 528 t pour les sièges : coussins seuls ; avec pieds, ceintures et accoudoirs j'en trouve 24 720. Planches du contrat : S = TBM960_SIEGES, C = TBM960_CABINE_PAROIS, G = TBM960_CABINE_MEUBLES ; matières répétées M moquette, X carbone.

| Pièce | Action | t auj. | t visés | Planche | Note |
|---|---|---|---|---|---|
| Sièges intermédiaires (2) | refaire | 11 292 | 37 000 | S | modèle maître ; moitiés gauche et droite sur les mêmes pixels ; 3 à 3,5 px/mm (calcul) |
| Sièges arrière (2) | refaire | 13 160 | 36 000 | S | assise 490 mm, épaules à 850 mm, coque arrière en carbone X |
| Accoudoir central arrière | refaire | 268 | 1 500 | S | relevable, capuchon chromé |
| Garniture haute | refaire | 10 003 | 9 000 | C | moins de mailles, plus lisses ; grain GARNITURE |
| Plafond, liseuses, rubans lumineux, porte-casques, trappes | refaire | 3 178 | 6 000 | C | ruban et anneaux en matière lumineuse ; en plus, CABINE_PLAFONNIERS (288 t, nœud à garder) |
| Cadres de hublot et commandes de teinte | refaire | 2 870 | 5 000 | C | |
| Arche et cadre de porte | retoucher | 3 596 | 3 600 | C | avec la zone portes |
| Paroi basse, tablettes, accoudoirs de paroi | refaire | 5 750 | 10 000 | G | |
| Pochette (en bois aujourd'hui) | refaire | 252 | 1 500 | G, X | carbone |
| Table à deux battants, panneau PUSH | créer | 0 | 3 500 | G, X | repliée ; mouvement à décider |
| Meubles bas (2) | refaire | 1 240 | 3 000 | G | porte et tiroir |
| Écran, prises, interrupteurs, porte-gobelets | refaire | comptés ci-dessus | 2 500 | G | 3 à 4 px/mm |
| Moquette et rails | refaire | 1 098 | 1 400 | M, G | bande de rail répétée |
| Soute et filet | retoucher | 3 716 | 6 000 | G | sangles souples, 4 ancrages au sol et 6 aux parois |
| **Total cabine** | | **56 423** | **126 000** | | niveau 0 jusqu'à 14 à 18 m en Ultra (calcul) |

Mémoire (images compilées) : S en 4096 / 2048 / 4096 (couleur / COMP / normale) = 36,4 Mo ; C et G en 4096 / 2048 / 2048 = 19,6 chacune ; total 75,6 contre 19,6 aujourd'hui, juste le budget (75 Mo, T/refonte/budget/budget.txt), tuiles et bandes à part dans les communs. Mais `jeux_fus.py` déclare plus grand (COMP de S en 4096, normales de C et G en 4096) : 118 Mo, 42 de trop. Les ramener à 2048 : le grain et les coutures viennent des tuiles.

Coutures : la bande commune `lisere` (ruban de 5 mm, deux rangs à 6,5 mm, pas 4,2, point 3,1, fil 0,78) a les cotes du vrai siège (constat 2) : la prendre, environ 2 000 t par siège. Modeler les points un par un coûterait environ 10 000 t par siège (5,5 m de rangs, 1 200 points).

## c) Ce que le vrai 960 montre et que nous n'avons pas (numéros des photos : `cockpit_d/cabine/sources.md`)

| Élément | Source |
|---|---|
| Panneaux perforés en sablier au dossier, à l'assise et au nez de l'assise ; ruban d'Ultrasuede entre deux rangs de points ; fronces aux coins et aux reins | photo 20 (F-HAHF) ; Guide p. 4 |
| Flasque en alu poli, platine à trois vis, bras poli ; coque arrière en carbone ; sacoche noire sous les sièges intermédiaires | photos 20 et 02 ; Guide p. 29 |
| Signes LOW OFF HI de l'interrupteur chauffant (la pièce existe déjà, sans signes) | manuel PIM p. 668 à 674 |
| Table à deux battants (465 × 350 mm), panneau de cuir qui bascule, pastille PUSH, porte-gobelet ; pochette carbone | photos 02 et 06 ; Guide p. 11 |
| Rubans lumineux du plafond, liseuses en anneau, porte-casques gravés (1,6 kg) | Guide p. 5 ; PIM p. 91 et 813 ; photo 20 |
| Image de l'écran de confort (138 × 94 mm), dessin des prises USB sous les accoudoirs (les pièces existent, vides) | photos 02 et 06 ; PIM p. 832 |
| Verre à teinte bleue réglable (la commande existe déjà) | PIM p. 664 ; N960MR |
| Moquette rase à joints cousus, soute garnie | photo 06 ; Guide p. 17 |

## d) À ne pas renommer
- 36 animations de 3,33 s du poste, même nom que leur nœud : SIE_005_01/02, SIE_005_01/02_ASSISE, SIE_005_01/02_DOSSIER, SIE_013_01/02_HARNAIS, SIE_016_01 à 04, et SIE_001, 002, 003, 004, 006, 012, 017 à 022 (chacun _01 et _02). Sans animation mais cités dans TBM960_COCKPIT.xml : SIE_023_01/02 et SIE_023_01/02_MASQUE. Parents : SIE_005 > ASSISE > DOSSIER ; course avant limitée à 70 mm.
- CABINE_MESH n'est cité par aucun comportement : découpe libre. Garder CABINE_PLAFONNIERS et sa matière TBM960_LAMPE_CABINE (composant ECLAIRAGE_CABINE), et tout PORTE_CABINE (zone portes).
- Issue de secours : l'animation ISSUE_SECOURS (4,00 s) bouge quatre nœuds, ISSUE, ISSUE_CACHE, ISSUE_POIGNEE_INT et ISSUE_POIGNEE_EXT ; leurs mailles portent le même nom avec _MESH, et VITRE_HUBLOT_R2 est attachée à ISSUE. ISSUE_MESH et ISSUE_BAIE_MESH reçoivent les clics. Garder aussi VITRE_HUBLOT_F1, F2, R1, R3, R4 (F3 est dans la porte).
- Les étiquettes des parois (EXIT, OXYGEN MASKS, commandes de teinte F1, F2, R1, R3, R4, TABLE MUST BE STOWED, limites du filet, défense de fumer, CLOSE DOOR) sont dans FUSELAGE_MESH, matière TBM960_ETIQUETTES : les emporter avec les parois.
- La planche TBM960_CABINE sert aussi au poste simple (elle reste figée pour lui), à l'intérieur de la porte (15 758 t), à PC_LEVIER_INT, PC_BOUTON_INT et à l'escalier, qui passent aux planches P et T du contrat.
- Module CABINE : même attache que le fuselage (`attach_to_model="exterior"`, minsize 0, décalage 0,0,-1.10).

## e) Ordre de travail et points à vérifier
1. Mettre la tuile de cuir corrigée dans les communs (chapitre 2). Sièges du poste (dossier cockpit_d, fermé aux auteurs de la refonte : au coordinateur de l'ouvrir) : finir la version prête, `cd T/cockpit_d/zones/sieges/src ; DUREE=2700 bash T/cockpit_d/outils/tour.sh bash chaine_reprise.sh`, puis `chaine_fin.sh`, `bilan.py ecrit`, `socle/livraison.py -- sieges`.
2. Une seule séance d'essai dans le jeu (pour compiler : jeu fermé, compte connecté) : ces sièges avec, puis sans la tuile. Si rien ne s'affiche : plan de secours du chapitre 2.
3. Corriger ruban, points et flanc (`cuirs.py` : ruban ; `relief.py` : pas, point, fil), puis bombé, bas roulé, arrière fermé, fronces, bande de couture, rugosité, ombres.
4. Contrôler : `src/controle_corrige.py` (même vue, même décor) doit donner au moins 8,5 % en noir et 5 % en beige sur le flanc ; montrer l'image à la personne avant de continuer.
5. Module CABINE séparé (découpe déjà lancée par la refonte) : vérifier en jeu dedans, dehors, porte et issue.
6. Siège intermédiaire, puis siège arrière ; ensuite parois et plafond, paroi basse et table, sol et soute, petits équipements ; niveaux 1 à 4 ; budget.

À vérifier : effet de l'alpha des sommets et de l'image ombre/rugosité de détail (jeu) ; nœuds PILOT_0 et PILOT_1 (places des figurines du jeu) créés par `zones/sieges/src/monte.py` mais absents des modèles livrés ; taille du ruban et hauteur du flanc sur l'avion beige de 2025 ; échelle de la cible ; cabine bien visible depuis le poste une fois séparée ; arêtes claires de l'issue vues dans mon rendu (éclairage sans ombre portée, sans doute pas un défaut) ; liseré doré du seuil (x 0,43 à 0,47, z -5,53 à -5,18, FUSELAGE_MESH), à signaler à la zone portes.
À faire choisir par la personne : couleur des sièges. Le poste a un ruban et des points bleus (avion beige du guide 2025), la palette de cabine prévoit cuir LIGHT SAND, ruban BONE, points ton sur ton. Il faut la même harmonie partout ; en attendant, garder celle du poste.
