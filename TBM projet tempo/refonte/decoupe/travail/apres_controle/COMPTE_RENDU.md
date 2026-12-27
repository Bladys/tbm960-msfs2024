# Découpe du fuselage en quatre modules : compte rendu

Écrit le 25/12/2026 à 07:30 par `compte_rendu.py` : tous les chiffres de mesure viennent de `tableau.json` et des journaux de `refonte/decoupe/journaux`.
Tout est dans la copie de travail `refonte/avion`. **Rien n'a été compilé, installé ni essayé dans le jeu** : les distances d'affichage sont calculées, pas vues.

## En bref

- `TBM960_FUSELAGE` est coupé en quatre modèles, sortis de la même exécution de l'exporteur : FUSELAGE, EMPENNAGE, PORTES, CABINE.
- À 13 m, le jeu montrait le niveau 1 d'un bloc à tous les réglages. Il montrerait maintenant le niveau 0 des quatre modules à tous les réglages, Medium compris.
- Les faces jamais vues ne sont plus exportées, et le niveau 1 garde 48 % des triangles au lieu de 15 %.

Niveau affiché, par distance et par réglage :

| | FUSELAGE (d'un bloc) | FUSELAGE | EMPENNAGE | PORTES | CABINE |
|---|---|---|---|---|---|
| 8 m, Ultra | niveau 0 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 8 m, High | niveau 0 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 8 m, Medium | niveau 0 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 10 m, Ultra | niveau 0 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 10 m, High | niveau 0 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 10 m, Medium | niveau 1 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 13 m, Ultra | niveau 1 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 13 m, High | niveau 1 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 13 m, Medium | niveau 1 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 20 m, Ultra | niveau 1 | niveau 0 | niveau 0 | niveau 0 | niveau 0 |
| 20 m, High | niveau 1 | niveau 0 | niveau 0 | niveau 1 | niveau 0 |
| 20 m, Medium | niveau 1 | niveau 1 | niveau 0 | niveau 1 | niveau 0 |

## Avant, après

| | module | niv. | triangles | sommets | lots | matières | seuil écrit (%) | affiché jusqu'à, en m (Ultra / High / Medium) |
|---|---|---|---|---|---|---|---|---|
| avant | FUSELAGE | 0 | 586 036 | 577 076 | 106 | 17 | 155,1 | 10,1 / 10,1 / 8,2 |
| avant | FUSELAGE | 1 | 88 329 | 111 607 | 100 | 17 | 45,9 | 29,6 / 29,6 / 21,8 |
| avant | FUSELAGE | 2 | 25 933 | 39 368 | 62 | 16 | 16,2 | 82,6 / 82,6 / 60,2 |
| avant | FUSELAGE | 3 | 11 573 | 17 087 | 40 | 16 | 7,0 | 190,8 / 190,8 / 138,3 |
| avant | FUSELAGE | 4 | 6 224 | 8 545 | 13 | 13 | 0,0 | au-delà / au-delà / au-delà |
| après | FUSELAGE | 0 | 158 513 | 134 275 | 18 | 9 | 38,0 | 37,8 / 27,1 / 19,5 |
| après | FUSELAGE | 1 | 76 085 | 77 657 | 18 | 9 | 22,0 | 64,9 / 46,1 / 32,9 |
| après | FUSELAGE | 2 | 28 531 | 30 348 | 12 | 9 | 8,6 | 165,5 / 117,3 / 82,9 |
| après | FUSELAGE | 3 | 7 924 | 9 029 | 9 | 8 | 2,6 | 547,1 / 393,9 / 279,6 |
| après | FUSELAGE | 4 | 491 | 493 | 3 | 2 | 0,0 | au-delà / au-delà / au-delà |
| après | EMPENNAGE | 0 | 65 256 | 59 983 | 16 | 5 | 17,0 | 83,9 / 59,6 / 42,3 |
| après | EMPENNAGE | 1 | 31 340 | 33 206 | 16 | 5 | 9,5 | 149,9 / 107,3 / 75,9 |
| après | EMPENNAGE | 2 | 11 752 | 12 036 | 14 | 5 | 3,4 | 418,5 / 295,6 / 209,4 |
| après | EMPENNAGE | 3 | 3 258 | 3 555 | 14 | 5 | 1,0 | 1422,7 / 1000,5 / 714,6 |
| après | EMPENNAGE | 4 | 453 | 414 | 4 | 3 | 0,0 | au-delà / au-delà / au-delà |
| après | PORTES | 0 | 174 607 | 185 379 | 75 | 10 | 52,5 | 27,7 / 20,0 / 14,7 |
| après | PORTES | 1 | 81 495 | 97 068 | 74 | 10 | 27,5 | 52,0 / 37,1 / 26,5 |
| après | PORTES | 2 | 31 450 | 39 695 | 47 | 10 | 11,3 | 126,0 / 89,8 / 63,6 |
| après | PORTES | 3 | 8 756 | 10 807 | 26 | 9 | 3,1 | 458,9 / 329,1 / 233,3 |
| après | PORTES | 4 | 485 | 423 | 4 | 3 | 0,0 | au-delà / au-delà / au-delà |
| après | CABINE | 0 | 73 086 | 67 814 | 3 | 3 | 19,3 | 73,9 / 52,7 / 37,5 |
| après | CABINE | 1 | 35 081 | 36 852 | 3 | 3 | 10,5 | 135,6 / 96,7 / 68,4 |
| après | CABINE | 2 | 13 154 | 14 670 | 3 | 3 | 4,2 | 338,7 / 242,5 / 171,6 |
| après | CABINE | 3 | 3 654 | 4 327 | 2 | 2 | 1,3 | 1094,2 / 821,9 / 587,1 |
| après | CABINE | 4 | 319 | 496 | 3 | 2 | 0,0 | au-delà / au-delà / au-delà |

Avant : `refonte/avion/reference_model`. Écran du joueur : 2560 x 1440. Un feu ou une vitre compte comme un lot.

## Calcul des distances d'affichage

1. Le jeu mesure un module sur la sphère de son **dernier** niveau (`plein_format.py` ; vu dans le jeu le 24/12/2026 sur le poste de pilotage). Taille à l'écran, en % : `254,7 x tan(asin(R / d))`, avec R le rayon et d la distance ; 254,7 vient de la focale du joueur (1834 pixels) sur 1440 lignes.
2. Seuil réel d'un niveau : le plus grand entre le `minSize` écrit et le plancher tiré du nombre de sommets (courbe du SDK, `decoupe.COURBE` ; x 1,4 en High, x 2 en Medium).
3. Distance limite : `d = R / sin(atan(seuil / 254,7))`.
4. `minSize` écrits : le plancher du réglage Ultra, arrondi au dixième supérieur. Le 155,1 de l'ancien niveau 0, qui imposait le niveau 1 dès 10 m en Ultra, n'est repris nulle part.

| module | sommets du niveau 0 | plancher Ultra / High / Medium (%) | taille à 13 m (%) | niveau 0 jusqu'à (m) | avec sa seule boîte (m) |
|---|---|---|---|---|---|
| FUSELAGE | 134 275 | 38,0 / 53,7 / 76,0 | 121,2 | 37,8 / 27,1 / 19,5 | 26,5 / 18,9 / 13,7 |
| EMPENNAGE | 59 983 | 17,0 / 24,0 / 33,9 | 121,2 | 83,9 / 59,6 / 42,3 | 54,3 / 38,6 / 27,4 |
| PORTES | 185 379 | 52,4 / 74,2 / 104,9 | 121,2 | 27,7 / 20,0 / 14,7 | 15,6 / 11,3 / 8,3 |
| CABINE | 67 814 | 19,2 / 27,1 / 38,3 | 121,2 | 73,9 / 52,7 / 37,5 | 32,2 / 23,0 / 16,3 |

La dernière colonne explique un choix : mesurées sur leur seule boîte, portes fermées, les PORTES ne gardaient leur niveau 0 que jusqu'à 11,3 m en High et 8,3 m en Medium. Les quatre modules sont les morceaux d'un même objet, et une porte ouverte sort de la boîte de son propre module. Ils se mesurent donc tous sur la boîte du fuselage entier (rayon 5,58 m), comme avant la coupe : `plein_format.py` ajoute deux triangles de 0,5 mm au dernier niveau. Pour revenir à une mesure par module : `MESURE_COMMUNE = False` dans `decoupe.py`, puis `tout.sh` entier (l'étape ajoute ces triangles, elle ne les retire pas).
Contrepartie : le jeu dessine plus de sommets à 13 m, environ 447 000 pour les quatre modules contre 112 000 avant. Le cahier du budget dit que la mémoire vidéo est serrée, pas le calcul ; les textures sont les mêmes, et la géométrie, tous niveaux réunis, passe de 753 683 à 818 527 sommets. À surveiller en jeu.

## Trous

Images de l'ancien modèle complet et du niveau jugé, prises des mêmes endroits. Un pixel est faux si l'on y voit le ciel ou une surface décalée de plus que la tolérance.

| niveau, portes | avant : au milieu d'une surface / contours compris | après | tolérance |
|---|---|---|---|
| 0, ouvertes | non mesuré | 0,0009 % / 0,002 % | 1,5 mm |
| 0, fermées | non mesuré | 0,0011 % / 0,002 % | 1,5 mm |
| 1, ouvertes | 0,0916 % / 0,490 % | 0,0033 % / 0,064 % | 10,0 mm |
| 1, fermées | 0,0511 % / 0,230 % | 0,0007 % / 0,024 % | 10,0 mm |
| 2, ouvertes | 2,8708 % / 4,946 % | 0,0381 % / 0,276 % | 15,0 mm |
| 2, fermées | non mesuré | 0,0228 % / 0,105 % | 15,0 mm |
| 3, ouvertes | 8,1260 % / 10,738 % | 0,5764 % / 1,285 % | 40,0 mm |
| 4, fermées | 3,0882 % / 3,928 % | 3,1558 % / 4,099 % | 250,0 mm |

### Niveaux mélangés, comme dans le jeu

Les quatre modules ne changent pas de niveau à la même distance : à leurs frontières, deux niveaux différents se touchent. Mesure des mélanges réels :

| niveaux FUSELAGE, EMPENNAGE, PORTES, CABINE | portes | en Medium | au milieu d'une surface | contours compris | tolérance |
|---|---|---|---|---|---|
| 0, 0, 1, 0 | ouvertes | de 15 à 20 m | 0,0027 % | 0,030 % | 10,0 mm |
| 0, 0, 1, 0 | fermées | de 15 à 20 m | 0,0003 % | 0,003 % | 10,0 mm |
| 1, 0, 1, 0 | ouvertes | de 20 à 27 m | 0,0028 % | 0,037 % | 10,0 mm |
| 1, 0, 2, 0 | ouvertes | de 27 à 33 m | 0,0224 % | 0,136 % | 15,0 mm |
| 2, 0, 2, 0 | fermées | de 33 à 38 m | 0,0192 % | 0,067 % | 15,0 mm |
| 2, 1, 3, 1 | ouvertes | de 64 à 68 m | 0,3251 % | 0,745 % | 40,0 mm |

Aucune fente ne s'ouvre aux frontières : chaque mélange est meilleur que les quatre modules au niveau le plus grossier du mélange.

### Niveau 1 vu de près, à 8, 10 et 13 m

| portes | endroit | pixels faux au milieu d'une surface | contours compris |
|---|---|---|---|
| ouvertes | porte de cabine, escalier | 0,0018 % | 0,065 % |
| ouvertes | porte du pilote, marches | 0,0071 % | 0,088 % |
| ouvertes | queue | 0,0009 % | 0,022 % |
| ouvertes | nez, soute avant | 0,0096 % | 0,101 % |
| ouvertes | milieu | 0,0017 % | 0,061 % |
| ouvertes | pointe du carénage | 0,0037 % | 0,072 % |
| ouvertes | **toutes les vues** | 0,0035 % | 0,064 % |
| fermées | porte de cabine, escalier | 0,0005 % | 0,019 % |
| fermées | porte du pilote, marches | 0,0011 % | 0,022 % |
| fermées | queue | 0,0010 % | 0,020 % |
| fermées | nez, soute avant | 0,0012 % | 0,023 % |
| fermées | milieu | 0,0004 % | 0,015 % |
| fermées | pointe du carénage | 0,0008 % | 0,024 % |
| fermées | **toutes les vues** | 0,0008 % | 0,020 % |

La limite demandée est 0,1 % sur l'ensemble des vues. Le nez portes ouvertes y touche si l'on compte les contours ; ce sont surtout des bords décalés d'un pixel (0,0096 % seulement au milieu d'une surface).

Images `niveau1_de_pres_ouvert.png` et `niveau1_de_pres_ferme.png`, original et niveau 1 côte à côte, un pixel pour un pixel de l'écran. Ce que j'y vois :

- Portes ouvertes : renfoncement de l'escalier, marches percées, sièges, cadres de portes, joints et soute se confondent avec l'original dès 8 m. Aucun trou, aucune fente.
- Portes fermées : joints des portes, poignées, hublots et pointe du carénage identiques à l'œil.
- Un seul écart : sur le panneau blanc derrière la porte de cabine, l'étiquette ronde d'une serrure paraît plus noire au niveau 1. Ce panneau est l'immatriculation, que mon outil dessine opaque alors que le jeu doit la dessiner transparente. L'étiquette, décollée d'un millimètre au niveau 1, y passe devant.

## Ce que montrent les images

- **`avant_apres_13m.png`** (place exacte de la photo du joueur, réglage Medium, portes ouvertes). La photo montre un petit triangle de ciel et une fente dans le haut de la porte de cabine. L'ancien niveau 1 les reproduit au même endroit. La nouvelle version, au niveau 0, n'en a plus : tôle pleine, arrondi continu. Reviennent aussi les rivets du bord de porte, les étiquettes de l'escalier et de la cabine, les charnières complètes, les vis du pare-brise. Les marches et les sièges étaient déjà bons.
- **`travail/trous_3_ouvert.png`** (niveau 3, pires vues, au-delà de 64 m en Medium). Silhouette et portes justes. Écarts de quelques pixels : barres fines de l'escalier et de la rampe, câble de porte, levier extérieur, petites pièces de cabine.
- **`travail/trous_4_ferme.png`** (dernier niveau, au-delà de 234 m en Medium). Silhouette fermée, sans fente ni morceau absent. Manquent les antennes et un bout de quille ventrale ; les vitres sont des aplats sombres ; les bandes rouges ont de petites marches aux joints. Presque tous les pixels comptés faux sont l'intérieur de la cabine, vu à travers les vitres dans l'original.

## Autres preuves

- Comparaison avec l'ancien modèle (`compare_decoupe.py`) : RESULTAT : 0 echec(s). Mêmes nœuds, pères, animations, matières et images aux niveaux 0 et 1 ; mêmes animations et mêmes poses à tous les niveaux ; aucun nœud dans deux modules. Plus loin, les étiquettes restent en plus au niveau 2, et le dernier niveau a perdu les matières de vitres, remplacées par un aplat sombre.
- Poses à 0, 1/4, 1/2, 3/4 et 1 de chaque animation : 0,000 mm et 0,059 degré au plus, sur les cinq niveaux.
- 471 401 triangles sur 471 428 du niveau 0 retrouvés un à un dans l'ancien modèle, même place, même côté, même matière (les 27 autres couvrent la même surface, coupée par d'autres diagonales) ; aucun triangle déplacé dans l'image ; 114 601 faces jamais vues laissées (36,5 m²).
- Comportements : COMPORTEMENTS : identiques a la reference, 18 composants repartis
- Noms : NOMS : tout est conforme (`verifie_noms.py` : chaque nœud cité par les comportements ou les feux d'un module est chez lui, dans `model/` et dans les deux variantes du paquet).
- Collisions : TBM960_POSTE : 9 fichiers sur 9 identiques octet pour octet aux temoins
- Paquet, deux passages de suite : RESULTAT : tout est conforme ; au second, 0 fichiers copies ou mis a jour

## Ce qui a été fait, point par point

1. **Quatre modèles en une exécution** (`exporter_fus.py`). La répartition tient dans une seule table, `src/decoupe.py`, lue par l'exporteur, les contrôles, les étapes après export et le paquet : une pièce mobile suit la commande qui l'anime, une pièce fixe suit son module. Aucune liste de noms de pièces. `fuselage.json` et `feux.json` gardent leur contenu ; chaque feu a en plus son module.
2. **Niveaux de détail.** Niveau 0 complet sans les faces jamais vues ; niveaux 1 à 3 allégés d'un seul coup par module, à l'erreur la plus petite, avec un outil écrit pour cela (`src/reduction.cs`, `src/loin.py`). Au niveau 3, les marches du pilote et les corps des vérins restent mobiles, et une pièce rare à l'image mais grande (le sac rouge de la soute) n'est plus retirée. Dernier niveau : une coque fermée des trois modules du dehors, coupée aux limites communes, donc sans trou ni fente ; vitres peintes en noir ; antennes absentes ; portes fermées.
3. **Sommets.** De 0,98 à 0,95 sommet par triangle au niveau 0 (le 1,08 du cahier était celui de l'avion entier). L'objectif de 0,75 n'est pas atteignable à l'export : les seuls îlots d'image imposent 0,85, les arêtes vives font le reste. Il faut le gagner dans les pièces, d'abord `MP_HAUT_MESH` (1,23), `ESCALIER_MESH` (1,13) et `PORTES_MESH` (1,09) : moins d'îlots, coutures posées sur les arêtes vives.
4. **Étapes après export.** Toutes lisent `decoupe.py` ; un second passage de `paquet.py` ne change aucun fichier.
5. **Paquet.** `attached_objects.cfg` des deux variantes identiques octet pour octet ; `systems.cfg`, effets, immatriculations et `texture.cfg` coupés par module ; textures toujours dans `TBM960_Fuselage/texture`.
6. **CABINE_PARE_SOLEIL.** L'étape perdue est bien `essai_2312/poste_060.py` : elle a sorti 13 pièces (9 796 triangles) vers TBM960_POSTE. L'exporteur les écarte maintenant lui-même à tous les niveaux, d'après `src/poste_simple.json`.
7. **Comportements.** Les 18 composants d'aujourd'hui, retouches comprises, répartis sans perte.

## Réponses aux messages du coordinateur

- **Cabine en quatre modules, planches C, G, S, K.** L'exporteur accepte le module `cabine` seul (maître d'aujourd'hui) ou les quatre (`jeux_fus.MODULES_CABINE`, `o["dedans"]`, `CABINE_PLAFONNIERS`).
- **`faces_vues` = 1.** Aucun calcul de visibilité, toutes les faces gardées au niveau 0. Une pièce absente ne gêne pas.
- **Planche F.** Rien n'est écrit en dur : les listes viennent de `jeux_fus.JEUX`.
- **Décalcomanies H et N.** Essayées avec `TOLE_JOINT` et `TOLE_RIVETS` : présentes aux niveaux 0, 1 et 2, jamais allégées, décollées de 0,4 mm en moyenne au niveau 1 et de 1,1 mm au niveau 2.
- **Essai d'ensemble.** Un maître composé avec dix modules déjà refaits (31 matières, toutes les planches sauf S et K) s'exporte et passe `verifier_export_fus.py`. Au niveau 0, PORTES y a 195 063 sommets : il resterait affiché jusqu'à 14 m en Medium. Limite à ne pas dépasser pour tenir 13 m en Medium : 214 000 sommets. Dans cet essai, la soute avant laisse voir au travers, au niveau 0 aussi : à regarder à l'assemblage du module coffre.
- **Seuil de 155,1.** Voir le calcul plus haut.
- **Dix noms.** Neuf sont dans PORTES, `KARMAN_PORTE_OXY_MESH` est dans FUSELAGE ; contrôle permanent `verifie_noms.py`.
- **`paquet.py` et `exporter_fus.py`** ne sont plus en travaux chez moi.

## Ce qui reste, ce qui est incertain

- La commande complète `tout.sh` n'a pas tourné d'un seul trait dans sa version finale : l'export et son contrôle ont été lancés seuls (06:12), puis `tout.sh paquet`. Le mode `maitre` n'a pas encore été lancé en entier ; ses deux outils principaux ont été essayés sur le maître composé (comparaison sans échec, niveau 1 à 0,0019 % contre son propre niveau 0, 3 vues par zone).
- `verifier_integration.py` : 679 contrôles bons, puis arrêt sur sa dernière partie, car le dossier `integration` (extraits de configuration de la version stable) n'existe pas dans `refonte/avion/projet`. Cette partie n'est donc pas vérifiée.
- Des calculs à moi ont tourné entre 05:48 et 06:01 pendant un essai dans le jeu : une mesure de fluidité prise alors est à refaire.
- Rien n'est vu dans le jeu. À y vérifier d'abord : clics sur les portes, câbles, éclairages des portes, distance réelle de chaque changement de niveau (Debug LODs), fuites de lumière par les faces retirées, fluidité.
- La règle « taille mesurée sur le dernier niveau » a été vue dans le jeu sur le poste de pilotage, pas sur un module extérieur.
- Le dernier niveau a deux ou trois matières, pas une : la tôle et les lampes, qui doivent s'allumer de loin. Une porte ouverte y paraît fermée, comme dans l'ancien dernier niveau, mais plus loin : au-delà de 233 m en Medium au lieu de 138 m.
- L'exporteur ignore les réglages par pièce `niv`, `part1` à `part3`, `petit1`, `garde` et `coutures` de `CONTRAT.md`.
- Sur le fichier maître définitif : `tout.sh maitre`. L'ancien modèle n'y sert plus de témoin, chaque niveau est jugé contre son propre niveau 0.

## À reporter dans des fichiers que je n'ai pas touchés

- `livree_rs/outils/avion.py` (`MODULES`) et les filtres de modules de `peintre.py`, `livree.py`, `carte.py`, `amas`, `barre`, `blancs_noeuds`, `cotes_uv`, `eclat`, `filet`, `grille`, `grille_niv`, `ou_blanc`, `ou_uv` : ajouter `TBM960_EMPENNAGE`, `TBM960_PORTES`, `TBM960_CABINE`.
- `cockpit_d/integration/outils/lampes.py`, ligne 41 : les feux `CABINE_FEU_POSTE_D/G` et `CABINE_FEU_ACCES_D/G` sont maintenant dans `TBM960_Cabine/config/systems.cfg`.
- `tablette/integre_tablette.py`, étape 2 : inutile, la fente est taillée par l'exporteur ; suivre `src/fente_tablette.py` si le boîtier bouge.
- **Fiches de texture partagées.** L'exporteur officiel réécrit les `.png.xml` qui diffèrent des siennes, et ces fichiers sont liés en dur entre `refonte/avion/projet/texture` et tous les essais. Mon essai de 05:08 a ainsi remis à zéro sept fiches communes ; je les ai rétablies aussitôt. `exporter_fus.py` protège maintenant toutes les fiches et `paquet.py` remet la haute qualité ; les autres exporteurs (train, moteur) n'ont pas cette protection.

## Relancer

```
bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/tout.sh"           export, contrôle, paquet deux fois, preuves, ce compte rendu
bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/tout.sh" paquet    sans l'export
bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/tout.sh" preuves   comparaisons, trous, images
bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/tout.sh" maitre    fichier maître refait : export, paquet, puis contrôles sans l'ancien modèle
```

Il s'arrête au premier contrôle en échec ; journaux dans `refonte/decoupe/journaux` (`journaux_maitre` pour le mode `maitre`, qui ne touche pas à ce compte rendu). Il attend tout seul la fin d'un essai dans le jeu, la file commune et 5 Go de mémoire libre.

## Fichiers modifiés

Dans `refonte/avion/src` : `decoupe.py`, `loin.py`, `reduction.*`, `seuils.py`, `sommets.py`, `poste_simple.json`, `fente_tablette.py` (nouveaux) ; `paquet.py`, `plein_format.py`, `films.py`, `anneaux.py`, `etiquettes_loin.py`, `cable_suspendu.py`, `baie_issue.py`, `vues.py`, `rayons.*`, `collisions/volumes.py`, `verifier_accord_textures.py`, `verifier_integration.py` ; dans `src/fuselage` : `exporter_fus.py`, `comportements_fus.py`, `verifier_export_fus.py`. Dans `refonte/avion/projet` : `model/`, `model_jeu/`, `paquet/`, `feux.json`, `fuselage.json`.

## À effacer un jour, avec précaution

`refonte/decoupe/projet`, `projet_tole` et `projet_futur` sont des essais. Le premier contient cinq **jonctions vers les vrais dossiers de textures** : les retirer d'abord une à une, jamais d'effacement récursif. Restent aussi `refonte/decoupe/projet/tmp_15544`, `tmp_46476` et `travail/reduction_46912_e.bin` : un contrôle de sécurité a refusé leur effacement, je n'ai pas insisté.
