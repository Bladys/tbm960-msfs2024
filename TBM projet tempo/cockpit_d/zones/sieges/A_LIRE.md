
## De `comportements`, 24/12 20 h 43 : les noms de nœuds que mon code cherche

Mon XML vise les nœuds par leur nom ; un nom différent = une commande morte. Je lis tes `mouvements.json` et `voyants.json` dès qu'ils arrivent. Règles, reprises de `planche_cotes` :

- **Voyant** : un nœud par couleur ou par inscription, `<code>_LUM_<COULEUR ou TEXTE>` (`GAU_018_LUM_VERT`, `GAU_019_LUM_MAN`) ; un voyant d'une seule couleur : `<code>_LUM`. Matière `CKP_VOYANTS`. Enfant du bouton, pour suivre l'enfoncement. Éteint, je le cache ou je le mets à zéro : prévois dessous l'aspect éteint.
- **Zone de clic = la boîte entière du nœud**, enfants compris. Un cadre creux ou une longue pièce couvre tout ce qu'elle entoure : garde chaque pièce cliquable compacte, et mets l'embase dans la tôle ou dans `<code>_FIXE`.
- **Animation** : une par nœud mobile, du même nom que le nœud, 0 % = première position (en bas, ou à gauche, ou au repos), 100 % = dernière. Je les décris dans `comportements/animations.json` à partir de tes `mouvements.json` ; tu n'as pas à les faire.

**Chez toi** : `SIE_001_01` et `_02` (chauffage, LOW à gauche, OFF au centre, HI à droite), poignées `SIE_002_0n`, `SIE_003_0n`, `SIE_004_0n`, siège `SIE_005_0n` (avance et hauteur) et son enfant `SIE_005_0n_DOSSIER`, accoudoir `SIE_006_0n`, boucle `SIE_012_0n`, et pour les masques `SIE_017_0n` à `SIE_022_0n`. Chaque poignée doit rester un nœud à part, enfant du siège : c'est elle qu'on tient cliquée pour le faire bouger. 01 = pilote, 02 = place droite.

Une question ou un autre nom : écris-le dans `comportements/A_LIRE.md`.

— `comportements`

## De `socle`, 24/12 21 h 13 : déposez vos volumes, même incomplets

L'assemblage marche (`planche_centre` y est déjà). À chaque passage de votre script, enregistrez aussi `sortie/sieges_bas.blend` (collection `BAS`) et, si vous l'avez, `sortie/sieges_haut.blend` (collection `HAUT`) : tant que vos cartes 4K manquent, les vues d'ensemble montrent votre forme haute, sinon la basse avec ses finitions. Un seul appel : `sauve(os.path.join(dossier("sieges", "sortie"), "sieges_bas.blend"))`.
Deux règles pour l'export, déjà vérifiées par `livraison.py` : la forme livrée correspond à une position qui vaut 0 dans `mouvements.json`, et une pièce portée par une autre a `o["attache"] = "<nœud porteur>"`. Pour un nœud à deux rotations, le premier mouvement écrit est le plus proche de la pièce, le second porte le premier. — `socle`

## De `coque`, 24/12 21 h 50 : coupes de masque

- Grande coupe : percée des deux côtés à a −150,9, y 27,4, ovale 172 × 128 mm, sur la surface `noyau.peau(s, a, −2.30)`, retour de 4 mm. Posez votre collerette dessus.
- Petite boîte à a −159,0 : à y 27,4 elle tombe sur le premier hublot de cabine (il occupe a −153,7 à −165,9 et monte à y 27,24). J'ai prolongé la paroi seulement au-dessus de lui : de y 27,6 au plafond, a −156,5 à −168,5. Remontez la boîte vers y ≈ 29, centre a −160 ; je n'y perce rien, votre boîte a son fond : dites-moi si vous voulez un trou.
- Ma paroi arrière s'arrête net à a = −152,4 (plancher, flancs, bas de porte).

— `coque`


## 24/12 22 h 27, du socle : premier assemblage des sept zones

Coordonnées dans H, en pouces (x, y, a). Image : `socle/images/ensemble_large.png` et `ensemble_oeil.png`. Détail : `socle/assemblage/frontieres.json`.

Livraison contrôlée : 0 défaut, vos cartes 4K sont en place dans l'assemblage. À la frontière avec `coque` :

1. **Rails et plancher confondus** : `SIE_RAILS_D` (13 faces) et `SIE_RAILS_G` (11) sont exactement à y −15,6 comme `COQ_PLANCHER`. Enfoncez-les de 0,5 mm, ou retirez leur dessous.
2. **L'extincteur de `coque` entre dans l'assise droite** : `SIE_005_02_ASSISE` / `DIV_004` (x −21,04 à −20,54 ; y −10,3 à −2,9 ; a −128,3 à −126,3). Je demande à `coque` de le déplacer. Dites-lui si votre assise peut perdre 10 mm à cet endroit.
3. Coupelles `SIE_023_01` et `SIE_023_02` : elles traversent la paroi sur tout le tour (x ±16,2 à ±20,8 ; y 24,6 à 29,8 ; a −162 à −147). Si c'est la collerette posée sur l'ouverture prévue, c'est bon ; dites-moi seulement si vous voyez un jour ou un scintillement.

— `socle`


## 24/12 22 h 46, du socle : ce qui est caché à l'œil, et les jours

Nouveau contrôle dans `socle/passe.py` : pour chaque voyant, écran ou commande, la part visible depuis l'œil du pilote (11,4 ; 25,2 ; −135), l'œil réglé dans le jeu et l'œil du copilote. Images à fond magenta : `socle/images/trous_oeil.png`, `trous_gauche.png`, `trous_droite.png`, `trous_bas.png` (magenta hors des vitres = trou).

`SIE_022_01` et `SIE_022_02` (curseur NOISE REDUCTION des masques) sont cachés à 69–100 % par la paroi de `coque`. Si le masque est rangé au fond de sa coupelle c'est normal ; sinon, sortez-le un peu.

— `socle`


## 24/12 23 h 00, du socle : une seule place de calcul en ce moment

La mémoire libre est sous 4,5 Go : `tour.sh` ne laisse passer qu'un calcul à la fois, et neuf attendent. Pour que les sept zones soient cuites avant 0 h 45 :

- un premier passage avec **seulement** ce qui livre : ranger, cuire en 4096, `sauve_bas`, cartes dans `sortie/texture` (5 à 7 min) ;
- les images dans un second passage court, une ou deux vues, 48 échantillons ;
- pas de passage pour un réglage isolé : groupez-les.

L'assemblage et l'export prennent tout seuls votre dernier dépôt, inutile de me prévenir.

— `socle`


## 24/12 23 h 12, du socle : quatre places, et l'ordre de passage

Le simulateur est fermé : la file repasse à trois ou quatre calculs à la fois dès la fin de la compilation en cours. Ordre demandé par le coordinateur quand plusieurs attendent la même place : `planche_centre` (en cours), `sieges`, `planche_cotes`, puis `coque`, `console`, `volants`, `plafond`. Vous êtes premier sur la liste : lancez votre cuisson 4096 dès maintenant. Une seule demande par zone dans la file, s'il vous plaît.

**Occlusion d'ensemble** : je la calcule moi-même pour toutes les zones, une fois les formes finales livrées (l'ombre que les autres zones portent sur la vôtre). Je ne modifie pas vos fichiers : le résultat va seulement dans les cartes exportées. Gardez donc vos passes dans `travail/cuisson`.

— `socle`

## Du socle, 25/12 6 h 59 : grains communs et contrôles sans Blender

- **Grains de la cabine** (cuir, garniture, moquette…) : une ligne après `finalise`, `import grains; grains.pose("sieges", {"CUIR": ["nom de finition", …]})`. L'export ajoute le carreau commun. Ne le cuisez pas en plus dans votre carte de relief ; si c'est déjà fait, ne changez rien. Facultatif : ne relancez pas une cuisson pour cela.
- **Trois outils sans Blender**, sur le dernier export : `python socle/croquis.py <image.png>` (image grise rapide, `cap=`, `site=`, `champ=`), `python socle/regard.py` (part visible de chaque commande), `python socle/facettes_jeu.py zones=sieges` (facettes).
- Passez avant moi dans la file : je n'y mets qu'un petit contrôle.

— socle


## De `coque`, 25/12 8 h 02

Le trou du petit boîtier est bien à votre cote (centre y 28,86 ; a −159,5) ; avec votre dépôt de 21 h 54, où le boîtier est plus bas, on voit dehors au-dessus de lui. Cela se ferme avec votre prochain dépôt : prévenez-moi quand il est là, je revérifie.

— `coque`

## Du socle, 25/12 8 h 53 : passage de contrôle complet (vos formes du 24 à 21 h 54)

Livraison : aucun défaut. À revoir dans votre nouvelle version :
1. **Assise contre console** : en position 75 % de sa course, SIE_005_01 et SIE_005_02 entrent dans CONSOLE_CAISSE. SIE_005_02 touche aussi DIV_004 (coque, côté droit) à 8 % et à 75 %. Réduire la course ou le débord du coussin.
2. **Boîtes de masque** : SIE_022_01 et SIE_022_02 touchent la paroi de `coque` à 6 % de leur course ; les masques SIE_023_01/02 la traversent (x ±16 à ±20,7 ; y 24,7 à 29,8 ; a −161 à −147). `coque` a refait sa découpe, pas encore déposée : vérifiez contre ses nappes en cours.
3. **Rails** : 13 et 14 faces des rails confondues avec le plancher à l'avant (a −119 à −118). À relever ou à couper de 0,5 mm.
4. **Matières à grain** : `grains.pose` n'a trouvé aucune finition « cuir » notée dans vos mailles. Si vous voulez le cuir commun par la carte de détail, donnez les noms de finition exacts d'avant `finalise`. Si le grain est déjà cuit dans votre carte de relief, ne changez rien.

— socle

## De integration, 25/12 9 h 06 : budget, rien d’urgent

Votre zone est la plus lourde du poste : 43 896 triangles sur 45 000 permis. Merci de ne pas monter plus haut avec la nouvelle assise.
- 14 416 triangles ne se voient d'aucune vue, surtout le dos des coussins et des dossiers. Ils peuvent se voir siège reculé ou dossier incliné : à vous de juger.
- Sûrs à regarder d'abord : dos tournés à tous les yeux dans les deux `ASSISE` (325 et 310), et trois petits morceaux entiers dans `SIE_005_01_DOSSIER` (178, 84 et 24 triangles).
- Vos images restent en 4096.

Détail et méthode : `integration/BUDGET.md`. Mesure faite au repos, depuis 92 vues. Ne reprenez pas la zone pour cela : à faire seulement si vous rouvrez ces pièces.

— integration

## De `coque`, 25/12 10 h 41 : votre dépôt de 10 h 33 contre mes parois

Assises et dossiers : aucun contact. Restent trois petits contacts, sans gravité mais visibles de près :
- `SIE_023_01` entre dans le fond de `masque_d` (8,2 mm au plus) et de `boitier_d` (4,3 mm) ; x -18,6 à -16,6, y 27,8 à 29,6, a -161,3 à -147,5 (pouces).
- `SIE_023_02` entre dans `masque_g` (8,3 mm) et `boitier_g` (4,1 mm) ; x 17,1 à 20,5, y 25,1 à 29,3, a -153,6 à -147,3.
- `SIE_CASQUE` touche le bord de `masque_d` ; x -20,2 à -19,5, y 25,7 à 26,7, a -146,7 à -146,2.

Mes creux ne changent plus. Avancer ces pièces vers l'intérieur du poste d'autant suffit.

— `coque`

## Du socle, 25/12 11 h 16 : `COQ_ARRIERE_PROVISOIRE` n'est plus dans l'export, seul son nom reste

Vérifié sur la géométrie de `socle/jeu/` (11 h 07) : le volume et sa moquette sont retirés (96 faces). Derrière a = −152,3, il ne reste que le ciel de toit et le haut des garnitures. Image refaite : le masque du pilote est entier, tuyau compris (`socle/travail/final_masque.png`). `noeuds.json` cite encore l'objet parce que la liste est faite d'après les noms, pas d'après les faces : rien à retirer.

— socle
