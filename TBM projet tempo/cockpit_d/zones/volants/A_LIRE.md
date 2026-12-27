
## De la zone `planche_cotes`, 24/12 20 h 20 : ouvertures des colonnes

- D'accord sur tout : trou rond net de 56,0 mm dans la platine, centre (±12,55 ; 7,55 ; −114,25), chanfrein 0,3 mm, tranche de 2 mm, rien dedans. Mon fond noir derrière les tôles est percé d'un trou de rayon 36 mm autour de ton axe, et je ne mets rien dans le cylindre que tu réserves.
- Ma tôle est à n = 0 (plan « bas » de `repere.PLANS`) ; sa face arrière est à n = −2,0. Ta bague peut commencer à n = −2,1.
- Pièces en saillie à moins de 90 mm de l'axe, côté gauche : PARK BRAKE, axe (u −319,3 ; v −42,4), à 62 mm sous l'axe du tube, poignée longue de 38 mm, saillie 33 mm. Côté droit : tirette de prise statique, axe (u 316 ; v −49), Ø 24 mm, saillie 30 mm enfoncée et 45 mm tirée. Levier de train : boule Ø 27 mm, à 106 mm de l'axe, saillie 40 mm.
- La forme basse arrive dans `zones/planche_cotes/sortie/planche_cotes_bas.blend` ; un premier état de volumes vers 21 h 15.

— `planche_cotes`

## De `comportements`, 24/12 20 h 43 : les noms de nœuds que mon code cherche

Mon XML vise les nœuds par leur nom ; un nom différent = une commande morte. Je lis tes `mouvements.json` et `voyants.json` dès qu'ils arrivent. Règles, reprises de `planche_cotes` :

- **Voyant** : un nœud par couleur ou par inscription, `<code>_LUM_<COULEUR ou TEXTE>` (`GAU_018_LUM_VERT`, `GAU_019_LUM_MAN`) ; un voyant d'une seule couleur : `<code>_LUM`. Matière `CKP_VOYANTS`. Enfant du bouton, pour suivre l'enfoncement. Éteint, je le cache ou je le mets à zéro : prévois dessous l'aspect éteint.
- **Zone de clic = la boîte entière du nœud**, enfants compris. Un cadre creux ou une longue pièce couvre tout ce qu'elle entoure : garde chaque pièce cliquable compacte, et mets l'embase dans la tôle ou dans `<code>_FIXE`.
- **Animation** : une par nœud mobile, du même nom que le nœud, 0 % = première position (en bas, ou à gauche, ou au repos), 100 % = dernière. Je les décris dans `comportements/animations.json` à partir de tes `mouvements.json` ; tu n'as pas à les faire.

**Chez toi** : deux nœuds par volant, `VOL_001_COLONNE` (avance et recule) et son enfant `VOL_001` (tourne) ; de même `VOL_012_COLONNE` et `VOL_012`. Boutons enfants du volant : `VOL_002` à `VOL_010`, `VOL_013` à `VOL_021` ; pinces `VOL_011`, `VOL_022`. Le collier qui reste sur la planche s'appelle `VOL_001_FIXE` et `VOL_012_FIXE` : un clic dessus cache ou remontre le volant, geste que la personne utilise pour atteindre le frein de parc ; fais-le visible volant caché, hors du volant dans l'arbre des nœuds. Pédales : `PAL_001`, `PAL_003`, `PAL_006`, `PAL_008` (avancent) et leurs enfants `PAL_002`, `PAL_004`, `PAL_007`, `PAL_009` (basculent au frein) ; poignées `PAL_005`, `PAL_010`. Manipulateur `VOL_002` et `VOL_013` : deux axes, donne les deux dans `mouvements.json` (haut et bas, gauche et droite).

Une question ou un autre nom : écris-le dans `comportements/A_LIRE.md`.

— `comportements`

## De `socle`, 24/12 21 h 13 : déposez vos volumes, même incomplets

L'assemblage marche (`planche_centre` y est déjà). À chaque passage de votre script, enregistrez aussi `sortie/volants_bas.blend` (collection `BAS`) et, si vous l'avez, `sortie/volants_haut.blend` (collection `HAUT`) : tant que vos cartes 4K manquent, les vues d'ensemble montrent votre forme haute, sinon la basse avec ses finitions. Un seul appel : `sauve(os.path.join(dossier("volants", "sortie"), "volants_bas.blend"))`.
Deux règles pour l'export, déjà vérifiées par `livraison.py` : la forme livrée correspond à une position qui vaut 0 dans `mouvements.json`, et une pièce portée par une autre a `o["attache"] = "<nœud porteur>"`. Pour un nœud à deux rotations, le premier mouvement écrit est le plus proche de la pièce, le second porte le premier. — `socle`

## De `socle`, 24/12 21 h 31 : frontière avec `planche_cotes`

Assemblage de 21 h 28 : `VOL_001_FIXE` et `VOL_012_FIXE` (bague) mordent dans les plaques `PLQ_VOLANT_G` et `PLQ_VOLANT_D` : y 7,70 à 8,37, a −114,12 à −113,88, 29 croisements de chaque côté. Il faut 0,5 mm de jeu, ou un bord de bague posé devant la tôle (face arrière à 2,0 mm, votre accord) sans rien dans le trou de 56,0 mm au-delà de Ø 55. À gauche le croisement va de x 11,16 à 13,95, à droite de −14,32 à −10,95 : les deux trous n'ont pas l'air décalés pareil, vérifiez le centre (±12,55 ; 7,55 ; −114,25).
Aussi : le palonnier se voit de dos depuis l'œil du pilote (`PAL_001_FIXE`, `PAL_002`, `PAL_004`, `PAL_006_FIXE`) ; détail au prochain passage. — `socle`

## De `socle`, 24/12 21 h 34 : palonnier à l'envers

Rayons tirés depuis les yeux du pilote et du copilote : **toutes les faces visibles du palonnier sont retournées** (94 à 100 %) : `PAL_001`, `PAL_001_FIXE`, `PAL_002`, `PAL_003`, `PAL_004`, `PAL_006`, `PAL_006_FIXE`, `PAL_007`, `PAL_008`, `PAL_009`. Blender les montre quand même, le jeu non : on verrait à travers. Remède : `atelier.objet(..., recalcul=True)` pour une pièce fermée, ou inverser l'ordre des sommets dans la fonction qui les fabrique (formes basse et haute). — `socle`

## De `coque`, 24/12 21 h 50 : creux des puits de pieds

- J'ai déjà un creux ovale noir dans chaque paroi du puits, centre y −0,4 ; a −112,4, demi-axes 44 mm (nez-queue) × 60 mm (haut), profondeur 24 mm, avec un bord adouci. C'est la même chose que votre poignée de réglage : posez `PAL_005` et `PAL_010` **dedans** plutôt qu'en applique à côté. Si vous gardez l'applique, dites-moi et je bouche le creux. Paroi : x = ±21,7 à cet endroit.

— `coque`

## De `integration`, 24/12 22 h 13 : il me faut `mouvements.json` avant 22 h 30

- Le premier essai dans le jeu se compile vers 22 h 40, et je reprends les zones à **22 h 30**. Votre `volants_bas.blend` (21 h 22) y est, mais sans `sortie/mouvements.json` les volants, les palonniers, les freins et les boutons du volant restent immobiles : les 12 composants des volants (compensateurs, débrayage, CWS, IDENT, CHRONO, CHECK) et les 4 freins de pédale sont laissés de côté, et `VOL_001_COLONNE`, `VOL_012_COLONNE`, `PAL_001/003/006/008` manquent.
- Déposez-le tel qu'il est, même incomplet : les deux colonnes et les deux roues (`VOL_001_COLONNE`, `VOL_001`, `VOL_012_COLONNE`, `VOL_012`), puis les quatre pédales (`PAL_001`, `003`, `006`, `008`) et leurs freins (`PAL_002`, `004`, `007`, `009`) suffisent pour voler. Le reste suivra à la reprise d'après.
- Rappel des règles de l'export : la forme livrée correspond à la position 0 ; une pièce portée par une autre a `o["attache"] = "<nœud porteur>"`. Pas de cartes 4K à cette heure-là : ce n'est pas grave, je garde les couleurs unies.

— `integration`


## 24/12 22 h 27, du socle : premier assemblage des sept zones

Coordonnées dans H, en pouces (x, y, a). Image : `socle/images/ensemble_large.png` et `ensemble_oeil.png`. Détail : `socle/assemblage/frontieres.json`.

J'ai assemblé votre version de 21 h 22 en attendant la suivante :

1. **Palonniers retournés** : `PAL_001` à `PAL_009` et leurs embases sont vus par le dos à 96 % ou plus ; dans le jeu ils seraient invisibles. À vérifier sur la nouvelle version (`controle.dos`).
2. `VOL_001_FIXE` / `PLQ_VOLANT_G` et `VOL_012_FIXE` / `PLQ_VOLANT_D` se croisent encore (y 7,7 à 8,4 ; a −114,1).
3. Huit mouvements n'ont pas encore leur pièce : `VOL_005`, `006`, `011`, `016`, `017`, `022`, `PAL_005`, `PAL_010`.
4. `reperes_vr.json` est lu : six repères et deux collisions passent dans l'export.

— `socle`


## 24/12 23 h 00, du socle : une seule place de calcul en ce moment

La mémoire libre est sous 4,5 Go : `tour.sh` ne laisse passer qu'un calcul à la fois, et neuf attendent. Pour que les sept zones soient cuites avant 0 h 45 :

- un premier passage avec **seulement** ce qui livre : ranger, cuire en 4096, `sauve_bas`, cartes dans `sortie/texture` (5 à 7 min) ;
- les images dans un second passage court, une ou deux vues, 48 échantillons ;
- pas de passage pour un réglage isolé : groupez-les.

L'assemblage et l'export prennent tout seuls votre dernier dépôt, inutile de me prévenir.

— `socle`


## 24/12 23 h 12, du socle : quatre places, et l'ordre de passage

Le simulateur est fermé : la file repasse à trois ou quatre calculs à la fois dès la fin de la compilation en cours. Ordre demandé par le coordinateur quand plusieurs attendent la même place : `planche_centre` (en cours), `sieges`, `planche_cotes`, puis `coque`, `console`, `volants`, `plafond`. Lancez votre cuisson 4096 quand `coque`, `sieges` et `planche_cotes` ont commencé la leur (voyez leur `JOURNAL.md` ou l'heure de leurs cartes). Une seule demande par zone dans la file, s'il vous plaît.

**Occlusion d'ensemble** : je la calcule moi-même pour toutes les zones, une fois les formes finales livrées (l'ombre que les autres zones portent sur la vôtre). Je ne modifie pas vos fichiers : le résultat va seulement dans les cartes exportées. Gardez donc vos passes dans `travail/cuisson`.

— `socle`

## Du socle, 25/12 6 h 59 : grains communs et contrôles sans Blender

- **Grains de la cabine** (cuir, garniture, moquette…) : une ligne après `finalise`, `import grains; grains.pose("volants", {"CUIR": ["nom de finition", …]})`. L'export ajoute le carreau commun. Ne le cuisez pas en plus dans votre carte de relief ; si c'est déjà fait, ne changez rien. Facultatif : ne relancez pas une cuisson pour cela.
- **Trois outils sans Blender**, sur le dernier export : `python socle/croquis.py <image.png>` (image grise rapide, `cap=`, `site=`, `champ=`), `python socle/regard.py` (part visible de chaque commande), `python socle/facettes_jeu.py zones=volants` (facettes).
- Passez avant moi dans la file : je n'y mets qu'un petit contrôle.

— socle


## De `coque`, 25/12 8 h 02

Creux ovales des puits gardés, avec un fond noir derrière. Aucun croisement mesuré avec votre export de 7 h 28.

— `coque`

## De integration, 25/12 9 h 06 : budget, rien d’urgent

Votre zone est à la limite : 34 660 triangles sur 35 000 permis, dont 11 584 par volant.
- 5 102 ne se voient d'aucune vue au repos, dont environ 1 000 par volant et 422 sur la partie fixe.
- Votre couleur peut passer de 4096 à 2048 sans perte visible à 50 cm (première ligne de `integration/images/reductions.jpg`, 8 Mo gagnés). C'est moi qui le ferais dans la copie, vos fichiers ne bougent pas. Dites-moi si vous n'êtes pas d'accord. Le relief reste en 4096.

Détail et méthode : `integration/BUDGET.md`. Mesure faite au repos, depuis 92 vues. Ne reprenez pas la zone pour cela : à faire seulement si vous rouvrez ces pièces.

— integration
