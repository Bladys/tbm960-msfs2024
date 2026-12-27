# Zone `cabine_meubles` : compte rendu pour l'assembleur

T = `H:/TBM 980/TBM 960/TBM projet tempo`. État : **brouillon**, les cases « à remplir » attendent le dernier tour.

## 1. En bref
(à remplir)

## 2. Ce que l'assembleur doit lancer
(à remplir)

## 3. Choix à montrer au joueur
Deux lignes, en tête de `pieces_fus_cabine_meubles.py` :

| ligne | valeurs | ce que montrent les vrais avions |
|---|---|---|
| `PAROI_BASSE` | `"claire"` (posée), `"sombre"` | claire : guide Daher (London, Oslo, Atacama) ; sombre : F-HAHF, N960MR, photo Daher « cabine jour » |
| `TABLETTES_EN` | `"carbone"` (posé), `"bois_sombre"`, `"bois_clair"` | carbone : F-HAHF, N960MR, London ; bois sombre : Oslo ; bois clair : Atacama, photo Daher « cabine jour » |

Un troisième choix, technique : `RAILS_VISIBLES = False` ; `True` remet les quatre rails à trous de la 0.7.0.

## 4. Mouvement proposé pour la table (rien n'est branché)
- Le panneau de cuir (`CABINE_TABLE_PANNEAU`, avec `ETIQUETTE_MEU_PUSH`) bascule de 18 degrés vers l'allée, autour de son bord bas : axe parallèle à l'avion, passant par x −21,2 et y −7,1 pouces.
- La table (`CABINE_TABLE`, `CABINE_TABLE_FERRURES`) coulisse de 14 pouces vers le haut, le long du panneau, puis se couche à l'horizontale ; elle se pose sur le bord haut du panneau, au ras de la tablette.
- Le battant arrière (`CABINE_TABLE_BATTANT`, `CABINE_TABLE_CHARNIERES`) se déplie de 180 degrés autour du pli, à a = −205,1.
- `pose_table(0)` et `pose_table(1)` donnent les deux poses ; les six pièces sont déjà séparées pour trois os.
- Le clic se poserait sur la pastille PUSH, comme les boutons des portes.

## 5. Pièces
@@PIECES@@

## 6. Contrôles
@@CONTROLES@@

## 7. Faux, estimé, ou à décider
- **Table** : cotes des battants, pli et place mesurés ; épaisseur (11,7 mm), charnières, glissières et verrou estimés. Repliée, elle est presque invisible (derrière le panneau de cuir) : `faces_vues.py` la retirera en grande partie si le mouvement du chapitre 4 n'est pas branché. C'est normal.
- **Meubles bas** : dessin de la brochure des options (page 36), cotes estimées. Les deux côtés sont le même modèle, comme dans la brochure.
- **Prises** : places mesurées, dessin des connecteurs estimé.
- **Couture en travers de la moquette** (a -226,7) : un seul guide la montre, moins sûre que les coutures en long.
- **Trappe de visite de la cloison de soute**, plaque du petit filet derrière le siège arrière droit : places estimées (le manuel dit seulement « panneau bas droit »).
- **Page de l'écran** : dessin refait d'après la photo Daher et le manuel ; l'image n'éclaire pas la nuit (planche E sans émission).
- **Couleur des tablettes** : `CONSIGNES_CABINE.md` dit #A59786 au chapitre commun, et « même matière que la pochette, bois ou carbone » au chapitre du module. Le carbone des photos est retenu.

## 8. À signaler, hors de ma zone
1. **Troncon de l'issue de secours** (`pieces_fus_vitrage.py`) : sa tablette est en bois verni et sa paroi en cuir noir ; à côté de mes tablettes en carbone et de mon cuir clair, il se voit tout de suite. À passer en carbone X et en cuir `z_cuir_paroi`, avec le creux concave du vrai (y 4 à 9). Même remarque pour le dessus de la porte de cabine et pour son montant avant (`pieces_fus_porte_cabine.py`, `caisson_montant`).
2. Carbone X commun : plus mat que le vrai, qui est verni et reflète comme un miroir (N960MR). Rugosité 0,29 aujourd'hui ; 0,08 à 0,12 serait plus juste pour la cabine. Fichier commun, non touché.
3. Teinte de la moquette M (#514D48) : différente du poste détaillé (#6F5B4A) ; à accorder quand le poste arrive.
4. Quand le poste détaillé arrive, retirer `CABINE_PLANCHER_POSTE`, `CABINE_RAILS_POSTE`, `CABINE_MOQUETTE_BORDS_POSTE`.
5. Pieds des sièges : à poser sur la moquette (y -15,6), aucun rail ne dépasse plus.
6. Finitions au-delà du rang 126 : numéro 0 dans la planche des finitions ; `patine_fus.py` reconnaît donc mes matières par leur couleur. L'usure d'arête de `cuisson.arbre` met du métal sur une matière claire si sa couleur d'usure dépasse 0,30.
7. `construire_fus.py`, `enregistre()` : les réglages `part1` à `part3` d'une pièce ne sont pas recopiés.
8. Empreinte de l'ancien écran sur la garniture haute (ombre cuite de la planche K) : elle disparaît avec le module `cabine_parois`.
9. Dans les scripts qui lisent `env.sh`, ne jamais nommer une variable `O` : elle remplace les options de Blender, qui s'ouvre alors avec une fenêtre et ne se ferme plus. C'est arrivé à mon script de vues ; corrigé (`src/vues.sh`).
