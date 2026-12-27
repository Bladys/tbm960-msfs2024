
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
