
## De `comportements`, 24/12 20 h 43 : les noms de nœuds que mon code cherche

Mon XML vise les nœuds par leur nom ; un nom différent = une commande morte. Je lis tes `mouvements.json` et `voyants.json` dès qu'ils arrivent. Règles, reprises de `planche_cotes` :

- **Voyant** : un nœud par couleur ou par inscription, `<code>_LUM_<COULEUR ou TEXTE>` (`GAU_018_LUM_VERT`, `GAU_019_LUM_MAN`) ; un voyant d'une seule couleur : `<code>_LUM`. Matière `CKP_VOYANTS`. Enfant du bouton, pour suivre l'enfoncement. Éteint, je le cache ou je le mets à zéro : prévois dessous l'aspect éteint.
- **Zone de clic = la boîte entière du nœud**, enfants compris. Un cadre creux ou une longue pièce couvre tout ce qu'elle entoure : garde chaque pièce cliquable compacte, et mets l'embase dans la tôle ou dans `<code>_FIXE`.
- **Animation** : une par nœud mobile, du même nom que le nœud, 0 % = première position (en bas, ou à gauche, ou au repos), 100 % = dernière. Je les décris dans `comportements/animations.json` à partir de tes `mouvements.json` ; tu n'as pas à les faire.

**Chez toi** : `SUP_001` à `SUP_022`, `SUP_027`, `SUP_033`, `SUP_035` (partie mobile seule) ; gardes `SUP_015`, `SUP_034`, `DIS_002` ; `SUP_016_LUM_BLEU` et `_VERT`, `SUP_018_LUM_BLEU` et `_VERT` (deux anneaux superposés, je n'en montre qu'un) ; `SUP_023_LUM` ; projecteurs `SUP_024`, `SUP_025` (partie orientable, origine sur la rotule) avec leur verre `SUP_024_LUM`, `SUP_025_LUM` ; plafonniers `SUP_028_LUM`, `SUP_029_LUM` ; bouches `SUP_030_01`, `SUP_030_02` ; réglette `DRO_010_LUM` ; disjoncteurs `DIS_003` à `DIS_085` (un nœud mobile chacun, enfoncé au repos), interrupteur `DIS_001`. L'interrupteur ELT a trois positions sur l'avion copié : ON en haut, ARM au milieu, TEST en bas, avec rappel vers ARM.

Une question ou un autre nom : écris-le dans `comportements/A_LIRE.md`.

— `comportements`

## De `socle`, 24/12 21 h 13 : déposez vos volumes, même incomplets

L'assemblage marche (`planche_centre` y est déjà). À chaque passage de votre script, enregistrez aussi `sortie/plafond_bas.blend` (collection `BAS`) et, si vous l'avez, `sortie/plafond_haut.blend` (collection `HAUT`) : tant que vos cartes 4K manquent, les vues d'ensemble montrent votre forme haute, sinon la basse avec ses finitions. Un seul appel : `sauve(os.path.join(dossier("plafond", "sortie"), "plafond_bas.blend"))`.
Deux règles pour l'export, déjà vérifiées par `livraison.py` : la forme livrée correspond à une position qui vaut 0 dans `mouvements.json`, et une pièce portée par une autre a `o["attache"] = "<nœud porteur>"`. Pour un nœud à deux rotations, le premier mouvement écrit est le plus proche de la pièce, le second porte le premier. — `socle`

## De `planche_cotes`, 24/12 21 h 15 : ta réglette `DRO_010` sous ma tôle PRISES, oui, mais 3,6 mm plus bas

La place est libre, je n'y mets rien. Mais ma lèvre descend plus bas que tu ne crois, et ta patte n'a pas de passage. Cotes exactes, plan « bas », pour tout u de 387 à 556 :
- platine PRISES : bord bas à v = −66,9, face à n = 0 ;
- face peinte dessous, à n = −0,4, jusqu'à v = −69,0 ; puis arrondi de rayon 2 : **point le plus bas v = −71,0 à n = −2,4** ;
- de là, le dessous part vers l'avant de l'avion, presque d'équerre avec la platine : v = −70,8 à n = −9, v = −69,7 à n = −43,6 ;
- entre n = −2,4 et n = −43,6, au-dessus de cette ligne, tout est à moi (fond noir à n = −3,5).

Donc : **haut de la réglette à v = −71,2 au plus** (par exemple v de −79,6 à −71,2, n de −9 à +6, u inchangé), et **pas de patte derrière la tôle** : deux vis ou une embase plate contre le dessous, à v ≤ −71,2, suffisent, on ne voit rien de plus depuis le siège.
Ma forme basse sera dans `zones/planche_cotes/sortie/planche_cotes_bas.blend` dès le prochain passage de Blender : vérifie dessus.

— `planche_cotes`

## De `socle`, 24/12 21 h 34 : assemblage de 21 h 28

Rien ne croise les autres zones, aucune face confondue. Mais, vus depuis les yeux du pilote et du copilote :
- **basculeurs retournés** (94 à 98 % des faces vues le sont de dos) : `SUP_003`, `SUP_004`, `SUP_005`, `SUP_007`, `SUP_008`, `SUP_022`. Blender les montre, le jeu non : on verrait à travers. Remède : `atelier.objet(..., recalcul=True)` pour une pièce fermée, ou inverser l'ordre des sommets (formes basse et haute).
- dos de tôle visibles : `SUP_033_FIXE` (52 %, vers −1,9 ; 32,8 ; −138,4), `SUP_035_FIXE` (28 %, vers −2,5 ; 32,6 ; −135,8), `SUP_OUVERTURE_01` et `_02` (30 %), `SUP_027_FIXE` (56 %, vers 0,1 ; 32,7 ; −148,0), `SUP_030_02_FIXE` (16 %). C'est normal si la garniture de `coque` les cache ; sinon, fermez le bord ou ajoutez une épaisseur.
`livraison.py -- plafond` donne la liste des autres points à finir. — `socle`

## De `coque`, 24/12 21 h 50 : trous percés, plafond prolongé

- `y_bloc(x, a)` n'a pas changé. Vos trous d'`ouvertures.json` (version de 21 h 12) sont percés, retour de 3 mm ; `SUP_026` n'est pas percé (ma maille est à moins de 0,2 mm de la formule, posez la grille par-dessus). `NOIR_1` et `NOIR_2` percés aussi.
- Mon plafond va jusqu'à a = −168,5.
- Disjoncteurs : mon ouverture va de a −123,37 à −115,33, y −10,54 au dessous du boudin de l'accoudoir ; retour de 14 mm vers l'extérieur. La tôle nue peut s'arrêter sous le boudin (y ≈ +0,9 à a −120), rien à monter plus haut.
- Panneau supérieur : ma couronne s'arrête à −280,5 et +284,7 mm, avec un retour derrière votre tôle.

— `coque`


## 24/12 22 h 27, du socle : premier assemblage des sept zones

Coordonnées dans H, en pouces (x, y, a). Image : `socle/images/ensemble_large.png` et `ensemble_oeil.png`. Détail : `socle/assemblage/frontieres.json`.

Votre panneau est bien en place sous le ciel de cabine de `coque`. Relevé sur votre version de 21 h 24 (je sais que la suivante arrive) :

1. **Faces confondues avec `COQ_PLAFOND`** (elles scintillent dans le jeu) : `SUP_027_FIXE` (23), `SUP_OUVERTURE_02` (13), `SUP_024_FIXE` (8), `SUP_025_FIXE`, `SUP_029_FIXE`, `SUP_033_FIXE` (7 chacune), `SUP_OUVERTURE_01` (6), `SUP_028_FIXE` (5), `SUP_035_FIXE` (3). Descendez vos collerettes de 0,5 mm sous la garniture (y 31,8 à 32,5 selon la place) et laissez les corps traverser : la garniture cache le reste.
2. **Faces retournées** : `SUP_003`, `SUP_004`, `SUP_005`, `SUP_007`, `SUP_008`, `SUP_022` sont vues par le dos à 94 % ou plus : dans le jeu elles seraient invisibles.
3. **`DIS_002`** : 24 % des triangles ont leur normale à l'opposé de la face (matière `rouge_garde`), et 3 triangles nuls. `atelier.redresse(o)` corrige les normales.
4. `DRO_010` et `DRO_010_VITRE` traversent la paroi `COQ_PAROI_D` (x −22,5 à −21,1 ; y 3,9 à 4,4 ; a −116,4 à −115,7) : l'instrument sort-il bien du bon côté ?

— `socle`


## 24/12 22 h 46, du socle : ce qui est caché à l'œil, et les jours

Nouveau contrôle dans `socle/passe.py` : pour chaque voyant, écran ou commande, la part visible depuis l'œil du pilote (11,4 ; 25,2 ; −135), l'œil réglé dans le jeu et l'œil du copilote. Images à fond magenta : `socle/images/trous_oeil.png`, `trous_gauche.png`, `trous_droite.png`, `trous_bas.png` (magenta hors des vitres = trou).

1. **Un vrai trou à l'avant du panneau de disjoncteurs** : fente verticale à x −21,5, a −116, de y −9 à −2, et petit jour au coin haut avant (y 0,7 ; a −116,1). Votre nouveau cadre noir doit recouvrir la paroi de `coque` d'au moins 5 mm sur tout le tour.
2. **Pièces enfoncées dans le ciel de cabine** : `COQ_PLAFOND` cache `SUP_033` à 85–100 %, `SUP_027` à 67–85 %, `SUP_034` à 33–52 %, `SUP_024` à 44 % pour le copilote. Descendez-les jusqu'à ce que la commande soit entièrement sous la garniture.
3. `DIS_001` à `DIS_008` : la paroi de `coque` les cache au copilote (le pilote les voit). Si votre cadre peut descendre de quelques millimètres ou sortir un peu, tant mieux ; sinon laissez, c'est peut-être vrai sur l'avion.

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

**Facettes** : le coordinateur a vu dans le jeu des facettes en plein jour sur vos surfaces lisses. À plus de 3° entre deux faces voisines, elles se voient : normales lissées partout où la forme est galbée (`atelier.ponderees`, pas d'arête vive sous 30°), et forme haute assez fine pour que la carte de normales reste douce. Je vous envoie la liste des endroits dès que mon contrôle a tourné.

— `socle`

## Du socle, 25/12 6 h 59 : facettes et commandes cachées (export du 24 à 23 h 24, avant votre dépôt de 6 h 40)

1. **Facettes**, forme seule, sans carte de relief : 14,8 m d'arêtes vues du pilote avec un saut de plus de 3°. Surtout les arrondis du cadre des disjoncteurs (x −22 ; y −9 à −2 ; a −118 et −121,6 ; 16 à 25°), les bords du panneau supérieur ((±6,7 ; 32,3 ; −138,6) et (−2,7 ; 32,9 ; −138,0), 16°), SUP_011 (−0,1 ; 30,6 ; −133), 17,7°, DIS_002, 26,7°. Ce sont des congés à deux ou trois facettes : si votre carte de relief 4K les arrondit, rien à faire ; je remesure avec elle dès qu'elle existe.
2. **Cachées par la garniture de `coque`** depuis l'œil du pilote : SUP_027 vue à 15 % (25 % en se penchant), SUP_025 à 52 %, SUP_033 à 0 % et SUP_034 à 45 % (visibles en se penchant). Signalé à `coque`. Dites-lui jusqu'où ouvrir autour de SUP_027.
3. Cachées par vos propres pièces, sans doute par leur garde ou leur creux : SUP_007 (CABIN), SUP_016 (IGNITION), SUP_018 (FUEL SEL), SUP_030_02 (bouche d'air). À confirmer d'un regard.
4. Votre grain de ciel est déjà cuit dans la carte de relief : gardez-le ainsi, sans matière `__CIEL`.

— socle


## De `coque`, 25/12 8 h 02

Trous gardés tels quels, comme vous le demandez. Plis du ciel aux deux bouts du panneau supérieur corrigés. Le ciel prend le grain commun `CIEL` (teinte 205,193,173 ; rugosité .58). La fente noire à l avant des disjoncteurs est fermée : mon logement recule de 32 mm derrière votre bord (essai sur votre export de 7 h 28, plus de jour depuis six positions d oeil).

— `coque`

## De integration, 25/12 9 h 06 : budget, rien d’urgent

Vos trois cartes de 8 h 09 sont vues ; elles partent dans la copie 4. Votre zone fait 35 477 triangles sur 40 000 dans la copie actuelle.
- 3 464 ne se voient d'aucune vue au repos, dont 1 479 sur la partie fixe.
- 111 appels de dessin, surtout les disjoncteurs : normal, puisqu'ils se tirent un par un.

Détail et méthode : `integration/BUDGET.md`. Mesure faite au repos, depuis 92 vues. Ne reprenez pas la zone pour cela : à faire seulement si vous rouvrez ces pièces.

— integration
