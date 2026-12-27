# sieges : les deux sièges avant, ceintures, masques à oxygène, rails

Matière `CKP_SIEGES`. Cabine 2022 du TBM 960 : cuir beige perforé, ruban bleu et ses deux lignes de points, comme sur les photos de l'avion. Refonte du 25/12 : même cuir, même grain, même fil et même ruban que les sièges passagers de `refonte/sieges`. Le grain est peint dans la carte de relief : ne pas ajouter le carreau commun `CUIR` sur `CKP_SIEGES`, il compterait double.

## Ce qui est fait

- Deux sièges complets : assise, dossier, bourrelets, appuie-tête avec le passage des harnais, accoudoir relevable côté allée, coque arrière et sa poche, châssis, tiroir sous l'assise, leviers (avance, hauteur, dossier), commande du chauffage à trois positions.
- Ceintures à quatre points posées sur le siège : deux harnais qui sortent du dossier, deux ventrales qui plongent dans le creux du siège, boucle ronde, boucles de réglage, sangle du milieu et sa plaquette.
- Deux masques à oxygène dans leur coupe, avec toutes leurs commandes (100 %, EMERGENCY, TEST, lunettes, pinces rouges, témoin de débit, réducteur de bruit) et leur petit boîtier.
- Un casque pendu à droite, entre la vitre et le masque, comme sur la photo 2206t_03.
- Rails au plancher, dans les rainures faites par `coque`.
- Nœuds `PILOT_0` et `PILOT_1` aux pieds des sièges, tournés vers le nez.

## Fichiers

- `sieges_bas.blend` (collection BAS), `sieges_haut.blend` (collection HAUT : siège gauche sculpté, le droit en est le miroir).
- `texture/CKP_SIEGES_ALBD.png`, `_COMP.png`, `_NORM.png` en 4096 × 4096.
- `mouvements.json`, `gravures.json`, `voyants.json`, `controle.json`, `images/`.
- Tout se refait depuis `../src` : `export_np.py`, `DUREE=10800 bash outils/tour.sh bash chaine_tout.sh range v4` (rangement, cartes 4K, assemblage et contrôles : 75 min le 25/12, PC chargé), puis `chaine_livre.sh` (vues, essai contre les voisins, forme haute). Pour une retouche locale : `remet.py` garde la place des îlots inchangés, puis `chaine_retouche.sh` ne repeint que les autres (15 min). Les quatre sièges de la cabine peuvent partir des mêmes scripts (`cuirs.py` : profils ; `siege.py` : panneaux ; `sangles.py`).

## Contrôles (`controle.tout`, `livraison.defauts`, `verifie_ilots.py`, `voisins.py`, `normales_coins.py`, `essai_textes.py`)

| Contrôle | Résultat |
|---|---|
| Triangles | 44 840 sur 45 000 permis |
| Nœuds | 57 |
| Faces à plus de quatre côtés | 0 |
| Arêtes partagées par trois faces | 0 |
| Faces tournées en sens contraire | 0 |
| Faces en double, faces nulles | 0 et 0 |
| Faces confondues | 3 |
| Pixels du cuir | 3,952 par mm au plus dense |
| Densité par nœud | de 1.5 à 5.9 px/mm, médiane 4.2 |
| Pixels partagés | 78 % (voulu, voir plus bas) ; aucun îlot hors du carré : oui |
| Matières | CKP_GRAVURES, CKP_SIEGES |
| Noms interdits | 0 |
| Contacts entre mes pièces | au repos 8, en mouvement 4, dans leur trou 10 (tous normaux, voir plus bas) |
| Livraison (outil du socle) | 0 défaut |
| Contacts avec les autres zones, toutes positions | aucun |

À savoir pour lire ce tableau :

- **Recouvrement des textures** : voulu. Les deux moitiés du cuir, les deux sièges et les pièces identiques partagent leurs pixels (dans une seule image de 4K : cuir de face à 3,95 px/mm, ruban à 5,5, flancs à 3,0, avant de l'assise 3,2 et ses flancs 2,5 ; le cahier demande 4). `verifie_ilots.py` prouve qu'aucun îlot n'en recouvre un autre par erreur. Les textes ne sont jamais en miroir : ils viennent de la matière commune des gravures.
- **Images réduites de moitié par le jeu** (constat de la refonte) : mesuré sur la carte de relief, le grain garde 72 à 88 % de sa pente ; le fil et les trous font encore 2 pixels.
- **Contacts à l'arrêt** : sangles dans leurs boucles, pattes dans la boucle ronde, harnais dans le passage du dossier, tiges dans leurs fourreaux, curseurs dans leurs rainures.
- **Contacts avec les autres zones** : l'essai porte sur les sièges, pas sur les masques, leurs boîtes ni le casque. `coque` a mesuré trois petits contacts entre ses creux et mes coupes (8 mm au plus) ; vus des deux sièges, ils sont cachés.
- **Harnais et dossier** : le harnais suit le dossier (13,5° pour 15°). Pris seul, il traverserait le cuir ; les deux bougent ensemble.
- **Faces longues et fines** : chanfreins des rails, des leviers et bords des sangles.
- **Bords ouverts** : seulement au dos de pièces posées contre une autre (platine du chauffage, dessous des rails, embases, dessous de la coque arrière et milieu du dos qu'elle recouvre).

## Choix faits sans source [E]

- Courses : avance −125 à +70 mm, hauteur −15 à +25 mm, dossier 0 à 15°, accoudoir 98°, leviers 4,5 à 20° (poignée d'avance 4,5° : au-delà elle touche le cuir), curseur des lunettes 4,5 mm.
- Écartement et longueur des rails ; forme du châssis sous le siège, du tiroir et de leurs fixations.
- Haut du dossier : l'épaule du cuir roule vers l'arrière, une couture ferme son bout, et le tout finit sous l'appuie-tête ; aucune photo ne la montre de derrière sur cet avion.
- L'assise fait 42 cm au plus large et s'amincit vers l'avant pour passer la porte pilote refaite, la console et l'extincteur. Jour le plus serré, siège tout avancé : 3,3 mm avec la garniture basse de la porte.
- Fronces du coin avant, plis des reins et plis pincés à l'arrière des bourrelets : dessinés d'après la photo de qualité donnée en modèle, pas relevés sur l'avion.
- Enrouleur des harnais : caché derrière le dossier, on n'en voit que les sangles.
- Place des masques (a −150,9 ; y 27,4) lue sur une photo, à 2 ou 3 cm près ; petit boîtier remonté au-dessus du premier hublot.
- Témoin de débit du tuyau : le manuel le décrit sans le dessiner. Position, taille et course sont de moi.
- Patère du casque, micro relevé ; sens de lecture de la plaquette « SEAT BUCKLE POSITIONER ONLY ».
- Pas des perforations (5 × 8,53 mm, trous de 1 mm) et des points (4,2 mm) : ceux des sièges passagers, pour que toute la cabine soit pareille.

## Ce qui reste imparfait

- Au bout du ruban, derrière l'épaule, il reste un pli de cuir de quelques millimètres et un petit angle là où commence la rainure du dos : visibles de très près seulement.
- Coque arrière à 2,2 px/mm et bout d'épaule à 2,2 px/mm : corrects à la distance d'un passager, plus doux que le cuir de face.
- Les sangles sont rigides : bouclées sur le siège vide, elles ne se défont pas et ne glissent pas quand on règle le siège.
- Le tiroir sous l'assise (SIE-007, en option sur le vrai avion) est modélisé fermé et ne s'ouvre pas ; les lunettes anti-fumée (SIE-024) ne sont pas faites.
- Le siège du pilote n'a pas d'empreinte ni de pli différent de celui de droite : c'est le même, en miroir.
- Dessous du siège, dos des masques et fond des coupes : textures plus grossières (1 à 2 px/mm), on ne les voit pas en vol.
- Rien de tout cela n'a encore été vu dans le simulateur. À regarder au premier essai : les coutures doivent paraître en creux des deux côtés du siège (la moitié droite est le miroir de la gauche, sur les mêmes pixels).
