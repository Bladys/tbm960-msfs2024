# Découpe du fuselage en quatre modules : compte rendu

Écrit le {{date}} par `compte_rendu.py` : tous les chiffres de mesure viennent de `tableau.json` et des journaux de `refonte/decoupe/journaux`.
Tout est dans la copie de travail `refonte/avion`. **Rien n'a été compilé, installé ni essayé dans le jeu** : les distances d'affichage sont calculées, pas vues.

## En bref

- `TBM960_FUSELAGE` est coupé en quatre modèles, sortis de la même exécution de l'exporteur : FUSELAGE, EMPENNAGE, PORTES, CABINE.
- À 13 m, le jeu montrait le niveau 1 d'un bloc à tous les réglages. Il montrerait maintenant le niveau 0 des quatre modules à tous les réglages, Medium compris.
- Les faces jamais vues ne sont plus exportées, et le niveau 1 garde {{part1}} % des triangles au lieu de {{part1_avant}} %.

Niveau affiché, par distance et par réglage :

{{treize}}

## Avant, après

{{tableau}}

Avant : `refonte/avion/reference_model`. Écran du joueur : 2560 x 1440. Un feu ou une vitre compte comme un lot.

## Calcul des distances d'affichage

1. Le jeu mesure un module sur la sphère de son **dernier** niveau (`plein_format.py` ; vu dans le jeu le 24/12/2026 sur le poste de pilotage). Taille à l'écran, en % : `254,7 x tan(asin(R / d))`, avec R le rayon et d la distance ; 254,7 vient de la focale du joueur (1834 pixels) sur 1440 lignes.
2. Seuil réel d'un niveau : le plus grand entre le `minSize` écrit et le plancher tiré du nombre de sommets (courbe du SDK, `decoupe.COURBE` ; x 1,4 en High, x 2 en Medium).
3. Distance limite : `d = R / sin(atan(seuil / 254,7))`.
4. `minSize` écrits : le plancher du réglage Ultra, arrondi au dixième supérieur. Le 155,1 de l'ancien niveau 0, qui imposait le niveau 1 dès 10 m en Ultra, n'est repris nulle part.

{{calcul}}

La dernière colonne explique un choix : mesurées sur leur seule boîte, portes fermées, les PORTES ne gardaient leur niveau 0 que jusqu'à {{seule_haut}} m en High et {{seule_moyen}} m en Medium. Les quatre modules sont les morceaux d'un même objet, et une porte ouverte sort de la boîte de son propre module. Ils se mesurent donc tous sur la boîte du fuselage entier (rayon {{rayon}} m), comme avant la coupe : `plein_format.py` ajoute deux triangles de 0,5 mm au dernier niveau. Pour revenir à une mesure par module : `MESURE_COMMUNE = False` dans `decoupe.py`, puis `tout.sh` entier (l'étape ajoute ces triangles, elle ne les retire pas).
Contrepartie : le jeu dessine plus de sommets à 13 m, environ {{somme}} pour les quatre modules contre {{avant_somme}} avant. Le cahier du budget dit que la mémoire vidéo est serrée, pas le calcul ; les textures sont les mêmes, et la géométrie, tous niveaux réunis, passe de {{tous_avant}} à {{tous_apres}} sommets. À surveiller en jeu.

## Trous

Images de l'ancien modèle complet et du niveau jugé, prises des mêmes endroits. Un pixel est faux si l'on y voit le ciel ou une surface décalée de plus que la tolérance.

{{trous}}

### Niveaux mélangés, comme dans le jeu

Les quatre modules ne changent pas de niveau à la même distance : à leurs frontières, deux niveaux différents se touchent. Mesure des mélanges réels :

{{melanges}}

Aucune fente ne s'ouvre aux frontières : chaque mélange est meilleur que les quatre modules au niveau le plus grossier du mélange.

### Niveau 1 vu de près, à 8, 10 et 13 m

{{pres}}

La limite demandée est 0,1 % sur l'ensemble des vues. Le nez portes ouvertes y touche si l'on compte les contours ; ce sont surtout des bords décalés d'un pixel (0,0096 % seulement au milieu d'une surface).

Images `niveau1_de_pres_ouvert.png` et `niveau1_de_pres_ferme.png`, original et niveau 1 côte à côte, un pixel pour un pixel de l'écran. Ce que j'y vois :

- Portes ouvertes : renfoncement de l'escalier, marches percées, sièges, cadres de portes, joints et soute se confondent avec l'original dès 8 m. Aucun trou, aucune fente.
- Portes fermées : joints des portes, poignées, hublots et pointe du carénage identiques à l'œil.
- Un seul écart : sur le panneau blanc derrière la porte de cabine, l'étiquette ronde d'une serrure paraît plus noire au niveau 1. Ce panneau est l'immatriculation, que mon outil dessine opaque alors que le jeu doit la dessiner transparente. L'étiquette, décollée d'un millimètre au niveau 1, y passe devant.

## Après contrôle

Un contrôleur indépendant a trouvé trois défauts, tous au niveau 0 : des faces dites « jamais vues » se voyaient. J'ai rejoué ses vues : **les trois sont vrais**. Le contrôle des trous (`trous.py`) ne les avait pas vus, car il regarde depuis des places tirées au hasard. Un trou étroit ou une place basse lui échappe.

| défaut | vérifié avant | après correction |
|---|---|---|
| Bloquant : trou dans la garniture, à gauche du pilote | 2 273 pixels manquants, dont 2 267 sur le ciel (1600 x 900, œil de `cameras.cfg`) ; six triangles, 63 cm² | APRES_1 |
| Important : jours sous les sièges et au niveau des pieds du pilote | les neuf places basses de `bas.py` : 43 378 pixels, dont 8 114 sur le ciel | APRES_2 |
| Mineur : petits jours devant la porte du pilote et le long du flanc droit | vus de ses places de joueur, portes fermées, ouvertes et à 40 % | APRES_3 |

**Cause.** CAUSE

**Correction.** Une preuve face par face remplace le hasard (`loin.vus_par_un_oeil`, `vues.oeil`, mode `oeil` de `rayons.cs`). Chaque face que l'exporteur veut retirer envoie 300 rayons, puis 2 000 si aucun ne passe. Elle est gardée dès qu'un seul atteint une place où un œil peut aller : tout le vide relié à l'allée de la cabine ou au devant de la soute, à 3 cm au moins de toute face, et le dehors à 15 cm. Douze positions des portes : fermées, à 10, 25, 50, 75 et 100 %, puis chacune seule. La place derrière la planche de bord ne compte pas : personne n'y va.

**Résultat.** GARDEES

**Contrôle permanent.** `yeux.py` refait cette mesure sur les modèles exportés, contre l'ancien modèle complet. Avant la correction, il trouvait 22 443 faces manquantes qu'un œil peut voir (7,3 m², en grande partie des surfaces à peine aperçues). Après : {{yeux:^TOTAL}}. Il fait partie de `tout.sh`.

**Limites.**

- La preuve tire des rayons au hasard : une face visible seulement dans moins d'un deux-millième des directions peut encore partir.
- À moins de 3 cm d'une paroi, ou derrière la planche de bord, une caméra libre peut voir des faces absentes.
- **Le fichier maître définitif ne passe pas par cette correction.** Ses faces cachées sont retirées avant, par `refonte/outils/faces_vues.py`, que je n'ai pas modifié. J'ai appliqué sa règle à l'ancien modèle : le trou du pilote n'y est pas, mais 4 124 faces visibles partiraient encore, dont 721 de plus de 4 cm² (1,35 m²), presque toutes sous les sièges et près du plancher. Remède : y ajouter l'appel à `vues.oeil`, ou construire sans son masque et laisser l'exporteur retirer les faces. `tout.sh maitre` ne peut pas voir ce défaut, car il n'a plus de modèle complet à comparer.
- Rien n'a été vu dans le jeu.

## Ce que montrent les images

- **`avant_apres_13m.png`** (place exacte de la photo du joueur, réglage Medium, portes ouvertes). La photo montre un petit triangle de ciel et une fente dans le haut de la porte de cabine. L'ancien niveau 1 les reproduit au même endroit. La nouvelle version, au niveau 0, n'en a plus : tôle pleine, arrondi continu. Reviennent aussi les rivets du bord de porte, les étiquettes de l'escalier et de la cabine, les charnières complètes, les vis du pare-brise. Les marches et les sièges étaient déjà bons.
- **`travail/trous_3_ouvert.png`** (niveau 3, pires vues, au-delà de 64 m en Medium). Silhouette et portes justes. Écarts de quelques pixels : barres fines de l'escalier et de la rampe, câble de porte, levier extérieur, petites pièces de cabine.
- **`travail/trous_4_ferme.png`** (dernier niveau, au-delà de 234 m en Medium). Silhouette fermée, sans fente ni morceau absent. Manquent les antennes et un bout de quille ventrale ; les vitres sont des aplats sombres ; les bandes rouges ont de petites marches aux joints. Presque tous les pixels comptés faux sont l'intérieur de la cabine, vu à travers les vitres dans l'original.

## Autres preuves

- Comparaison avec l'ancien modèle (`compare_decoupe.py`) : {{compare:^RESULTAT}}. Mêmes nœuds, pères, animations, matières et images aux niveaux 0 et 1 ; mêmes animations et mêmes poses à tous les niveaux ; aucun nœud dans deux modules. Plus loin, les étiquettes restent en plus au niveau 2, et le dernier niveau a perdu les matières de vitres, remplacées par un aplat sombre.
- Poses à 0, 1/4, 1/2, 3/4 et 1 de chaque animation : {{poses}}.
- {{retrouves}}.
- Comportements : {{comportements:^COMPORTEMENTS}}
- Noms : {{noms:^NOMS}} (`verifie_noms.py` : chaque nœud cité par les comportements ou les feux d'un module est chez lui, dans `model/` et dans les deux variantes du paquet).
- Collisions : {{collisions:octet pour octet}}
- Paquet, deux passages de suite : {{paquet_1:^RESULTAT}} ; au second, {{paquet_2:^0 fichiers}}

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
- Le dernier niveau a deux ou trois matières, pas une : la tôle et les lampes, qui doivent s'allumer de loin. Une porte ouverte y paraît fermée, comme dans l'ancien dernier niveau, mais plus loin : au-delà de {{fermees_apres}} m en Medium au lieu de {{fermees_avant}} m.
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
