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
