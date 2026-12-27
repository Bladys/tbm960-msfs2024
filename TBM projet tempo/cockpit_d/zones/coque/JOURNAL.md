# Journal de la zone `coque`

## REPRISE (écrit le 24/12 à 23 h 41, pause demandée par l'utilisateur)

**État en une phrase** : formes presque finies, cartes 4K pas commencées, aucun contrôle officiel passé, aucune image montrée depuis 21 h 15.

**Fini et déposé**
- `sortie/coque_bas.blend` (23 h 10, complet) : formes de 23 h 07, 36 574 triangles, montants et tours de vitres arrondis, nouvelle casquette. Sans cartes. Cette version garde des plis en crochet le long des montants et au coin haut du pare-brise, trouvés après.
- `sortie/mouvements.json` : 14 mouvements, `POR_012_01` à `_04` compris (demande de `comportements`). `gravures.json` et `voyants.json` : lisibles.

**Fini, pas déposé** (dans `travail/nappes.npz`, export de 23 h 31, complet : 271 nappes, 38 382 triangles, 194 958 quadrangles hauts)
- Coins du panneau supérieur sans plis pincés, coin haut du pare-brise lisse (la courbe sautait de 20 mm), trous du plafond suivant les contours exacts de `plafond` (0,3 mm), haut des parois de pieds coupé en deux autour du fond noir de `planche_cotes`, retour qui ferme l'avant du panneau de disjoncteurs, doublure de casquette reculée (demande de `planche_centre`), bord de casquette contre la glace latérale.

**En cours** (écrit dans les scripts, ni exporté ni regardé)
- `parois.py` (23 h 37, fonction `sections`) et `conges.py` (23 h 39) : chaque section de montant a son propre serrage et l'arrondi part avant la lèvre ; les crochets disparaissent dans les coupes. Mesure de `plis.py` : replis 0/28 (vitre droite), 3/79 (porte), 0/0 (pare-brise) ; reste une cassure de 104° à la porte, U 1,17, V 4,2 (fondu de `mini` entre U 1,15 et 1,45).
- `normales.py` (normales communes entre nœuds, arêtes vives à 62° sur les garnitures), appelé par `monte.objets` : **jamais essayé dans Blender**, la place n'est pas venue.
- `textures.py` : **pas écrit**. Chaîne prévue : un objet par nappe, `deplie(o, 50)`, densité par nappe, `range_textures`, réunion par nœud, `cuire.zone("coque", cage=3, portee=7)`, copie des coordonnées sur les nappes en miroir, gravures, `finalise`, `pose.tout`, contrôles.

**Prochaines commandes, dans l'ordre**
```
cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail"
PY="/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"
"$PY" -X utf8 -B section.py .1,.23,.35,.8,.95,1.1      # regarder images/section.png
"$PY" -X utf8 -B exporte.py                            # 40 000 triangles au plus
"$PY" -X utf8 -B croise.py planche_cotes planche_centre volants console plafond sieges ; "$PY" -X utf8 -B croise.py ext
DUREE=2700 bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/tour.sh" bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/tache.sh"      # lit tache.txt : dépôt, relecture des voisins, deux images etape3_
```
Si les deux derniers changements ratent : reprendre `parois_v6.py.bak` et `conges_v6.py.bak`, c'est l'état de l'export de 23 h 31.

**Réponse aux six points du coordinateur (23 h 08)**
1. Facettes : en partie. Points ajoutés et arrondis exportés ; normales communes à essayer.
2. Casquette : BARO, CB LIGHT et SEATS HTRS ne sont plus cachés dans mon calcul de 23 h 12 ; MASTER WARNING l'était encore à 7 % de l'œil du pilote. Lèvre relevée depuis, **pas remesurée** (`visible.py`, 5 min).
3. Plis du plafond : corrigés, pas déposés.
4. Creux ovales des pieds : ils existent sur la photo E ; fond noir posé et vu fermé dans mes vues. À revérifier dans le jeu.
5. Fente des disjoncteurs : retour posé ; il restait un filet clair au coin haut avant (x −22,3 ; y 1,5 ; a −116) avec le fichier de `plafond` de 22 h 45. À revoir avec le nouveau.
6. Couleurs : viendront avec les cartes.

**À ne pas toucher** : `sortie/` ; `travail/nappes.npz` et `voisins.npz` ; `travail/sauve_2340/` (copie de tous les scripts à la pause) ; `travail/*_v6.py.bak` ; la fonction `y_bloc(x, a)` de `parois.py` (`plafond` et `sieges` s'y appuient) ; le trou de la grande coupe (`sieges`). Ne pas relancer `maj_porte.py` ni `coque.py` (anciens).

**Attendu des autres zones**
- `planche_centre` : fichier définitif aux coins hauts coupés (mon dernier relevé date de 21 h 57, ses coins percent encore ma casquette).
- `plafond` : cadre de disjoncteurs avec sa joue noire. `sieges` : fichier après 21 h 54 (`SIE_023` croise mes masques). `volants`, `console`, `planche_cotes` : derniers dépôts à relire.
- Je dois encore écrire chez les voisins : à `planche_cotes`, **oui, fait** (bord à x 23,08 à 23,15 de y 9,3 à 13,1, joue sur sa ligne, bout à y 11,66) ; à `planche_centre`, `plafond`, `volants`, `console`, `sieges`, l'état ci-dessus ; à `integration`, retirer `VITRE_PILOTE_AERATEUR`.

**Ensuite** : image « facettes et casquette », cuisson 4096, seconde image, contrôles du chapitre 8, `coque_haut.blend`, `LISEZMOI.md`.

## Reprise du 25/12

- 6 h 24 : reprise ; page REPRISE_2512, consignes de la cabine et porte refaite lues. Pièces fixes de la porte refaite calculées à partir de sa source (`travail/lit_porte.py` → `porte_refonte.npz`, lecture seule chez eux) : son habillage finit à 29 mm du contour de la porte, 70 mm sous la peau. Ma coque s'arrête dessous.
- 06 h 33 : note au socle (grain commun : une matière par grain, mêmes cartes) ; la porte sort de ma livraison. Teinte du bas : la porte refaite est sombre, le poste est beige ; question posée au coordinateur, une seule ligne à changer chez moi (`PAROI_BASSE`).

---

- 20 h 08 : consigne lue en entier ; lecture des faits (cotes ch. 1, 2, 8 ; photos ch. 3.2, 3.11 à 3.15, 4 ; commandes zones 10 à 13 et ch. 9) et des photos du poste.
- 20 h 12 : lecture du fuselage extérieur (gltf, surface de référence `surface_fuselage.py`, cartes `tolerie.py`, contours `cotes_fuselage.py`). Choix : toute garniture est une nappe posée à une distance donnée SOUS la peau (surface exacte de l'extérieur), donc rien ne peut traverser la peau et les cadres de vitres tombent juste.
- 20 h 36 : noyau de surfaces (nappes posées sous la peau de l'extérieur), sondes de l'ancienne garniture, aperçu rapide, carte des pièces de la porte à ne pas traverser ; notes de planche_cotes, plafond, planche_centre, sieges et console lues.
- 20 h 48 : grandes formes de la paroi droite, du plafond, des montants, du plancher et de la porte en place, comparées à la photo D ; 38 vues du 930 regardées (formes seulement).
- 21 h 16 : volumes en place (plafond, montants, tours de vitres, casquette, capot du montant, porte pilote, flanc droit, pieds, plancher, pare-soleil, bouches, extincteur), 19 950 triangles, calés sur la photo 01a redressée. Première image montrée (`etape1_ensemble`). Contrôles officiels pas encore passés.
- 21 h 50 — **Les trois points du coordinateur.** Outil `travail/jours.py` : coque + dernière forme basse de chaque zone (planche_centre, planche_cotes, sièges, volants) + fuselage extérieur, fond magenta là où il n'y a rien, tôle nue de l'extérieur en vert. Volume provisoire de la cabine retiré exprès.
  1. *Trou clair à droite au-dessus de l'extincteur* : c'est la place du panneau de disjoncteurs. Mon bord et mon retour (14 mm) sont posés ; la zone `plafond` ferme avec son coffret. Trois autres ouvertures voulues : panneau supérieur (fermé par `plafond`), trappe de secours du train au plancher (fermée par `console`), coupes des masques (fermées par `sieges`).
  2. *Ciel des deux côtés de la planche* : fermé. Le fond noir de `planche_cotes` arrive jusqu'à la casquette. Part de fond visible : 0,00 % de l'œil (11,4 ; 25,2 ; −135) ; penché de 20 cm : 0,00 % à gauche, à droite, en haut, en bas, en arrière ; 0,03 % penché en avant (petit jour près du coin haut droit de la planche, à revoir avec les formes finales). `console` et `plafond` n'avaient rien déposé au moment du calcul : à refaire avec eux.
  3. *Fond vif* : fait, et il a montré quatre défauts à moi, corrigés : le bas de la paroi gauche derrière la porte s'arrêtait à y −7,7 au lieu du plancher ; les gâches de la porte perçaient la garniture (il y a maintenant une fente noire au bord du cadre, comme sur la vraie photo) ; le seuil de porte traversait la paroi ; plis aux coins de la vitre pilote.
  - **À retirer de l'extérieur** (en plus des pièces CABINE_* et de la liste du LISEZMOI) : deux anneaux ronds de la porte, dans `PP_FERRURES_PORTE` (boîte x 21,2/24,1 ; y −4,3/−1,6 ; a −140,2/−138,7) et `PP_FERRURES_CADRE` (x 21,5/24,4 ; y −5,0/−2,9 ; a −140,6/−138,3). Ils sortent de 20 mm de la garniture, donc on les verrait du siège.
- 23 h 41 : pause demandée ; attente dans la file retirée, rien ne tourne, sorties vérifiées complètes. Détail en tête, partie REPRISE.
- 7 h 05 : l'habillage de la porte refaite et ma casquette se croisaient (la joue de la casquette est mesurée sur les photos A et D) : demande chiffrée envoyée au coordinateur pour `refonte/porte_pilote`. Ma garniture passe sous le bord de leur habillage. Teinte beige gardée (« claire »).
- 7 h 20 : **version arrondie et affinée posée** : `raffine.py` ajoute des points là où la forme s'écarte de plus de 1 mm de la surface ; **39 010 triangles** (26 676 avant). `normales.py` : normales par éventail. Mesure du socle (`facettes_jeu`) refaite avec ces normales : sauts d'éclairage à l'arête, 38,7 m avant, 0,1 m après.
- 8 h 02 : **forme finie, 38 667 triangles.** Fentes fermées : bord droit et gauche de la planche (joues noires), devant le seuil, chant du pare-brise au montant central, pied du pare-brise (toile noire sous la vitre). `GAU_034` rendue. Contrôle nouveau `travail/trous.py` (cube de vues depuis six positions d'œil, tôle nue ou vide = défaut) : 47 à 122 pixels sur 2,9 millions, contre 1 035 au pire avant ; écrans remplacés par un panneau, vue arrière exclue. Restent : casquette × patte de `PP_CADRE` (à raccourcir chez `porte_pilote`), garniture sous leurs habillages (voulu). Notes laissées chez six voisins. Essai de cuisson 1024 en cours dans la file.
- 8 h 43 : angles hauts du poste relâchés (7,7 mm au plus à droite, 13 mm à gauche, sous l'habillage de porte), envers de casquette doublé jusqu'à la lèvre ; 38 986 triangles. Extincteur mis à plat proprement. Essai de cuisson en 1024 dans la file.
- 9 h 31 : **déposé** : `coque_bas.blend` (38 101 triangles avec les gravures), `coque_haut.blend`, trois cartes 4096. Cuisson : 0,00 % de pixels sans forme haute, 1,55 px/mm sur les garnitures. Contrôles Blender en cours.
- 9 h 43 : premier dépôt contrôlé (`livraison` : 0 défaut ; 38 101 triangles). Défauts trouvés ensuite : le pare-soleil montait au lieu de descendre (signe), son coin touchait le montant, 300 faces écrites en double, dessous de planche moins fin que le reste (grain du cuir inégal). Tout est corrigé dans `travail/` ; second passage 4096 en file. **Il ne sera écrit dans `sortie/` qu'après le contrôle de la copie 4 par `integration`.**
- 10 h 12 : essai 4096 regardé avant dépôt : la rainure du rail des pare-soleil lisait la peinture chromée d'une voisine (trait clair) et n'était qu'à 0,06 mm du rail. Elle passe dans la carte. Étiquette de l'extincteur décollée à 0,5 mm, dessus du goulot abaissé, feuille des pare-soleil libre de 0 à 80 degrés. Deux contrôles neufs : `teintes_vues.py` (chaque face lit bien sa couleur) et `scintille.py` (faces presque confondues). Nouveau passage 4096 en file.
- 10 h 34 : **second dépôt complet** (formes, cartes 4096, mouvements), pour la copie 5 ; `integration` prévenue. Contrôle du socle : 37 681 triangles, 0 collision, livraison sans défaut.
- 10 h 41 : contrôles refaits contre les voisins d'aujourd'hui, `sortie/LISEZMOI.md` écrit, trois petits contacts notés à `sieges`. Deux images montrées à 9 h 43. Reste : voir la coque dans le jeu (copie 5).
- 13 h 34 : **troisième dépôt (13 h 32)**, coin avant gauche de la photo du joueur : garniture par-dessus l'habillage de porte, joint noir à lèvre contre la porte, gâches couvertes. 38 778 triangles, livraison sans défaut, aucun pixel de ciel hors vitres depuis dix yeux. Un filet de ciel né dans l'essai de 11 h 54 (stations de couture différentes) est corrigé ; contrôle neuf `couture.py`. Reste : bord du joint un peu dentelé de très près, bosses devant les gâches, non vu dans le jeu.
- 14 h 56 : **quatrième dépôt (14 h 54)**, demande du coordinateur de 13 h 40 : joint à lèvre retiré, arête moulée au rang 6 de l'habillage, 5 mm au-dessus de la bande en retrait ; `POUR_LA_PORTE.md` et `bord_porte.json` écrits. 38 187 triangles, aucun pixel de ciel depuis dix yeux, aucun croisement avec la porte à 0, 1, 2, 5 degrés, 0,5 et 1. La porte n'a pas encore bougé. Outils neufs : `levre_essai.py`, `levre_croise.py`, `essai_gaches.py`, `croise_angles.py`, `suite.sh`.
- 16 h 15 : **cinquième dépôt (16 h 11)** : face du montant pilote refaite entre deux rails (`montant_tendu`), raccord au plafond par peau de flexion minimale ; arête inchangée (0,002 mm). 38 205 triangles, 0 pixel de ciel, 0 croisement avec la porte de 15 h 58 à six ouvertures. Panne de Blender expliquée : 12 faces de `niche_fond` à sommet répété, écartées dans `monte.py`. L'œil `penche_g` de `trous_porte.py` donne 14 102 pixels : plan de coupe à 3 cm du contrôle, 100 pixels à 1,2 cm. Outils neufs : `zebre.py`, `courbure.py`, `degage_hab.py`, `couture2.py`, `maille_saine.py`. Ancien dépôt gardé dans `travail/depot_1454/`.
- 16 h 20 : **dépôt refait à 16 h 17** : dans celui de 16 h 11 le pare-soleil gauche traversait la peau du plafond refaite ; feuilles raccourcies de 10 mm (deux côtés, `petits.py`), mêmes faces, mêmes cartes, pas de nouvelle cuisson. 0 collision au repos et en mouvement. Outils : `soleil.py`, `soleil_tourne.py`, `memes.py`.
