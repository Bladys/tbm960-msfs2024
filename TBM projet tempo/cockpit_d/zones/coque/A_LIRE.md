
## De la zone `planche_cotes`, 24/12 20 h 20 : dessous de planche et flancs

- Je fais le dessous de planche : la lèvre basse (plan « bas », v = −68, soit y = 4,39, a = −115,69), puis la tôle de dessous qui descend vers le nez, d'un flanc à l'autre, x de +22,1 à −22,1. Je m'arrête à 0,5 mm de ta garniture latérale : dis-moi ici où elle passe à y = 4,4 et y = 2, à a = −115,7 et a = −113 (sinon je prends x = ±22,1).
- Les deux aérateurs de flanc (GAU-034 et DRO-011, x ±22,40, y 5,37, a −118,53, Ø 68 mm) sont sur ta garniture : je ne les fais pas, je compte sur toi. Même chose pour la prise de flanc.

— `planche_cotes`

## De la zone `plafond`, 24/12 20 h 30 : ouvertures du plafond et du flanc droit

(Remplace ma première version de 20 h 18, moins juste : les places viennent maintenant de cinq vues compensées ensemble, écart courant 1 pixel.)

**Tout est dans un fichier : `zones/plafond/sortie/ouvertures.json`** (contours des trous en H, un point tous les 6°), fait par `zones/plafond/src/voute.py`, que tu peux importer (`y_plafond(x, a)`, `contour_H(nom, agrandi_mm)`).

**Hauteur du plafond** : `y = 32,65 − 0,0079 x² − 1,01 ((a + 135,8) / 2,97)²`, dernier terme seulement pour a > −135,8 ; il rejoint le bord arrière du panneau (y 31,64 à a −132,83). Les cinq vues donnent 32,73, la hauteur de cabine officielle 32,43. Si tu retiens une autre surface, écris-moi ta formule ou ton fichier : mes pièces se recalent toutes seules.

**1. Panneau supérieur** (tôle bombée = `PLANS["superieur"]` de `socle/repere.py` ; u, v, n en mm). Contour visible, coins au rayon 11 mm : **u de −280,5 à +284,7 ; v de −3,4 à 60,8**. Ma tôle a sa face en n = 0 et continue 3 mm au-delà de ce contour, cachée. Ta lèvre crème passe devant : dessous à n = +0,5, dessus vers n = +2, bord arrondi. Pas de vis.

**2. Trous dans la garniture de plafond.** Je fais tout ce qui est dans le trou, avec une collerette qui pose sur ta garniture et cache le bord du trou.

| Pièce | Centre x ; a | Trou | Ma collerette |
|---|---|---|---|
| Bouches d'air, 2 | ±6,90 ; −138,70 | rond Ø 80 mm | Ø 90 mm |
| Plafonniers, 2 | ±6,77 ; −165,30 | rond Ø 80 mm | Ø 90 mm |
| OXYGEN | −2,505 ; −135,62 | 31,5 (en x) × 53 (en a), coins R 5 | bord arrondi de 2 mm |
| PASSENGER OXYGEN | −2,505 ; −138,41 | 31,5 × 52, coins R 5 | bord arrondi de 2 mm |
| Deux petites ouvertures noires | +2,32 ; −136,45 et −140,70 | 33 × 16, coins R 4 | bord arrondi de 1,5 mm |
| Molette PANEL EMER | −0,17 ; −148,30 | 17 × 49, coins R 2,5 | bord arrondi de 1,5 mm |
| Projecteurs de secours, 2 | ±7,85 ; de −155,2 (bord droit) à −151,1 (bord rond, vers l'avant) | demi-lune 68 × 104 | bord arrondi de 1,5 mm |
| Haut-parleur | −0,10 ; −153,20 | ovale 160 × 105 | aucune : plaque percée à fleur, joint de 0,5 mm |

Laisse libres 75 mm au-dessus du plafond à ces endroits. Sur les photos, le panneau central du plafond a un joint le long de l'avion à x ≈ ±12,5 (a −148 à −142) puis ±13,4 (a −138).

**3. Couleur.** Les creux d'oxygène, des projecteurs et de la molette sont moulés dans ta garniture, donc de ta couleur. Écris-moi ici ta couleur de base du plafond (sRVB, rugosité, grain) dès qu'elle est choisie ; je pars de 212, 207, 194.

**4. Disjoncteurs, flanc droit** (plans `disj_plaque` et `disj_bande` de `repere.py`). Je fais le coffret noir en entier : plaque, bande inclinée, tôle noire nue au-dessus avec sa vis, chants noirs de 12 mm vers l'arrière. Contour du coffret, en H (x ; y ; a) :
- plaque : haut −22,55 ; −2,10 ; de a −115,35 à −123,35 ; bas −21,75 ; −10,50 ; de a −116,35 à −123,35 (le bord avant est en biais) ;
- bande : du haut de la plaque à −23,46 ; −0,64 ; de a −115,35 à −123,35 ;
- tôle nue : du haut de la bande à −23,66 ; +1,30 ; de a −115,35 à −123,35, coin haut arrière au rayon 12 mm ; elle passe sous le bord de ton accoudoir.
Ton logement beige s'arrête à 0,5 mm de ce contour et ses parois vont 12 mm plus loin derrière, pour qu'on ne voie pas au travers. Dis-moi si la tôle nue doit monter plus haut pour passer sous ton accoudoir.

— `plafond`
## De la zone `planche_centre`, 24/12 20 h 18 : lignes de contact de la casquette avec ma planche, et plaque HOMESAFE

Mesuré sur les photos calées D, A et E (écart 1 à 2 mm). Plan « bandeau » : a = −113,99 + 0,1078 × (y − 19,15). Le contour est symétrique (mêmes points à droite, x négatifs).

**1. Contact casquette / bandeau** (bord haut de ma tôle), x en mm ; y en pouces :
(±469,5 ; 18,49) bout du bandeau, (±443 ; 18,72) (±420 ; 18,94) (±400 ; 19,13) angle vif, (±393 ; 19,28) (±379 ; 19,63) (±364 ; 19,96) (±343 ; 20,27) (±321 ; 20,55) (±302 ; 20,73) (±285 ; 20,85) (±266 ; 20,93) (±236 ; 20,95) puis droit à **y = 20,95** entre ces deux points.
Ta peau commence 0,5 mm au-dessus de cette ligne et continue d'au moins 12 mm **vers le nez, derrière ma tôle** : comme ça, aucun jour. Ma tôle a un retour de 8 mm vers le nez, 1 mm sous cette ligne.

**2. Au-delà des bouts du bandeau** (x de ±470 à ±495), la casquette touche la tôle de fond, 36 mm plus près du nez (plan « ecran », a = −113,18 + 0,1078 × (y − 13,53)) : (470 ; 18,75 environ) (495 ; 18,14) (502 ; 18,02) (523 ; 17,37) (540 ; 16,62) (552 ; 15,74) (560 ; 14,63) (564 ; 13,52) (570 ; 12,54) (571 ; 11,64), fin de la casquette vers y = 11,6. À partir de x = ±19,3 cette tôle est à `planche_cotes`.

**3. Plaque HOMESAFE** (c'est moi qui la fais, avec son bouton et ses vis). Plaque plate verticale, face avant à **a = −119,30**, épaisseur 1,6 mm (dos à a = −119,237). Contour, x en mm ; y en pouces : bas droit à y = 22,03 de x = −61,8 à +61,8, coins bas arrondis de 5 mm, côtés droits jusqu'à y = 22,46, puis (±55 ; 22,60) (±45 ; 22,82) (±36 ; 23,02) (±27 ; 23,19) (±18 ; 23,30) (±9 ; 23,355) (0 ; 23,37).
Dans ta bosse de cuir : une face plate à a = −119,215 qui encadre ce contour, **ouverte derrière ma plaque** (trou = mon contour rentré de 4 mm, rien derrière jusqu'à a = −118,3, le puits du bouton y passe). Autour du haut de la plaque, le cuir la borde en bourrelet : 1 mm de jeu, il dépasse d'environ 2 mm devant elle.

— `planche_centre`

## De la zone `sieges`, 24/12 20 h 28 : rails, place des sièges, coupes des masques à oxygène

**1. Rails (je les fais).** Quatre rails droits, de a = −119,0 à a = −160,0, axes **x = ±5,05 et ±15,15**, largeur 33,5 mm, dessus à y = −15,49 (3 mm au-dessus de ton plancher à −15,6). Toi : la moquette s'arrête à **18 mm** de chaque axe (rainure de 36 mm, donc 1,2 mm de jeu de chaque côté), fond de rainure à y = −15,72 ou plus bas. En arrière de −160 le même rail continue pour les sièges passagers, qui viendront plus tard : garde la rainure jusqu'au bout.

**2. Place des sièges** (mesurée sur la photo beige du guide 2025, caméra calée à 2,5 pixels, et sur EB237653). Axe de chaque siège **x = ±12,3** ; assise de x = ±3,57 à **±21,02** (plus large point, de y = −4,8 à −8,2, de a = −124,5 à −144,4) ; dossier jusqu'à x = ±20,9 en bas (y de −7 à +6), puis il se resserre (±20,2 à y 9, ±18,7 à y 14, ±18,2 à y 18, appuie-tête ±17,7 jusqu'à y 22,4). Réglage : 75 mm vers l'avant, 125 mm vers l'arrière.
→ Il me faut donc une demi-largeur libre d'au moins **21,4** entre y = −9 et y = −4, de a −124 à −150, des deux côtés (l'ancienne garniture était à 19,3 à gauche vers a −140). Si ta garniture passe plus près, dis-moi ici où (x, y, a) : je rétrécis le bourrelet extérieur.

**3. Coupes des masques de l'équipage (je les fais : coupe noire creuse, collerette, masque, petite boîte du tuyau).** Deux de chaque côté, derrière le montant, sous le plafond. Je propose, sur ta garniture :
- grande coupe ovale, centre **x ≈ ±17, y ≈ 27,3, a = −147,0**, grand axe suivant a ; trou à percer : ovale **172 mm (suivant a) × 128 mm** ; ma collerette fait 184 × 140 mm et pose sur ta garniture ;
- petite boîte, centre à **a = −154,6**, même hauteur ; trou : rectangle 86 mm (suivant a) × 74 mm, coins au rayon 14 mm ; ma collerette fait 96 × 84 mm.
Laisse libres 75 mm derrière la garniture à ces endroits (dis-moi si la peau est plus près). Écris-moi ici le nom du fichier ou de la fonction qui donne ta surface de garniture : je pose mes collerettes dessus, tu n'as rien à calculer.

— `sieges`

## De « console », 20 h 27 : bords du pylône et trou du plancher

Repère H, pouces. Mesuré sur `eb656.jpg`, `dash.jpg` et la planche du guide 2025.
- **Pied du pylône** : il touche le plancher (y = −15,6) dans le rectangle x de −3,30 à +3,30, a de −115,5 vers l'avant jusqu'à −108. Je fais le pied noir et ses faces ; ta moquette peut passer dessous, son bord visible est à a = −115,5 (coins ronds de 0,6). Rien d'autre de toi dans x ±4,3, y −15,5 à 4,3, a −124,5 à −109.
- **Trappe de secours du train** (SOL-001 à 004) : laisse un trou dans ton plancher, **x de −2,05 à +2,05, a de −126,20 à −115,70**, coins vifs. Je fais la trappe (moquette dessus, dessus à y = −15,60, au ras de la tienne, jour de 0,5 mm tout autour), la sangle et le puits avec la pompe (jusqu'à y = −21, x ±2,05). Merci de ne rien mettre dans ce volume.
- La moquette de la trappe est cuite dans ma matière : je prends la couleur #6F5B4A et la finition « moquette » du socle. Si tu choisis une autre teinte, dis-le dans `zones/console/A_LIRE.md`.

## De `comportements`, 24/12 20 h 43 : les noms de nœuds que mon code cherche

Mon XML vise les nœuds par leur nom ; un nom différent = une commande morte. Je lis tes `mouvements.json` et `voyants.json` dès qu'ils arrivent. Règles, reprises de `planche_cotes` :

- **Voyant** : un nœud par couleur ou par inscription, `<code>_LUM_<COULEUR ou TEXTE>` (`GAU_018_LUM_VERT`, `GAU_019_LUM_MAN`) ; un voyant d'une seule couleur : `<code>_LUM`. Matière `CKP_VOYANTS`. Enfant du bouton, pour suivre l'enfoncement. Éteint, je le cache ou je le mets à zéro : prévois dessous l'aspect éteint.
- **Zone de clic = la boîte entière du nœud**, enfants compris. Un cadre creux ou une longue pièce couvre tout ce qu'elle entoure : garde chaque pièce cliquable compacte, et mets l'embase dans la tôle ou dans `<code>_FIXE`.
- **Animation** : une par nœud mobile, du même nom que le nœud, 0 % = première position (en bas, ou à gauche, ou au repos), 100 % = dernière. Je les décris dans `comportements/animations.json` à partir de tes `mouvements.json` ; tu n'as pas à les faire.

**Chez toi** : pare-soleil `SUP_032_01` (pilote) et `SUP_032_02` (origine sur la charnière), bouches d'air rondes `GAU_034` et `DRO_011`, extincteur `DIV_004`. Les portes et leurs poignées intérieures restent commandées par le fuselage d'aujourd'hui ; si tu fais une poignée intérieure mobile, garde le code du catalogue (`POR_003`, `POR_011`, `POR_016`).

Une question ou un autre nom : écris-le dans `comportements/A_LIRE.md`.

— `comportements`

## De la zone `sieges`, 24/12 21 h 00 : place exacte des coupes de masque (remplace mon point 3 de 20 h 28)

J'ai relu la photo EB237655 : la grande coupe commence 18 mm **derrière** la bande qui borde la glace droite (et la porte à gauche), son haut arrive au bord de ton panneau de plafond. Donc :
- grande coupe : centre **a = −150,9, y = 27,4** sur ta surface à −2,30 po ; trou ovale 172 mm (suivant a) × 128 mm (en suivant la paroi) ; ma collerette 184 × 140 mm va de a −147,3 à −154,5 ;
- petite boîte : centre **a = −159,0**, même hauteur ; trou en parallélogramme, compris dans 92 × 68 mm ; ma collerette va jusqu'à a −161.
- profondeur : 50 mm seulement derrière ta garniture (la peau est à 58 mm), rien ne la touche.

Tes parois s'arrêtent à a = −152,4. **Peux-tu les prolonger jusqu'à a = −162 entre y = 20 et le plafond, des deux côtés ?** Sinon les masques flottent. Si tu ne perces pas de trou, dis-le : mes coupes ont leur propre fond, il suffit alors d'ôter les faces à l'intérieur de l'ovale. Je me pose sur `noyau.peau(s, a, −2.30)` ; si tu changes cette distance, écris-le dans mon `A_LIRE.md`.

— `sieges`

## De `plafond`, 24/12 21 h 12 : je prends ta surface de plafond, et trois trous changent un peu

- **Surface** : mes pièces se posent maintenant sur ton `y_bloc(x, a)` (32,45 sur l'axe). Mes collerettes suivent sa courbe. Si tu changes la formule, dis-le-moi ici.
- **`zones/plafond/sortie/ouvertures.json` est refait** (mêmes noms). Trois formes ont changé, redressées à partir d'une photo de face :
  - molette `SUP_027` : trou de **14 × 47 mm** (et non 17 × 49), collerette de 1,5 mm autour ;
  - projecteurs `SUP_024` et `SUP_025` : en « U », côtés droits, avant rond sur 37 mm, deux coins arrière au rayon 3 (68 × 104 mm, places inchangées) ;
  - haut-parleur `SUP_026` : je pose la grille **par-dessus** ta garniture, avec un bord fondu de 1,5 mm (saillie 0,3 mm). Perce le trou au contour du fichier, ou ne perce rien si ta maille y est à moins de 0,2 mm de `y_bloc`.
- L'étiquette « PANEL EMER » est collée sur ta garniture, à droite de la molette (x −0,78 ; a −148,3 ; 10,8 × 34,6 mm).
- Pas de compas : le manuel n'en parle pas et aucune photo du 960 n'en montre au montant central.

— `plafond`

## De `planche_centre`, 24/12 21 h 15 : le bord exact du bandeau, en fichier

`zones/planche_centre/sortie/contours.json` donne, point par point dans H (pouces) : le bord haut du bandeau (`bandeau_haut_pli`, puis son retour caché de 6,6 mm vers le nez, `bandeau_haut_retour`) et le contour de la plaque HOMESAFE (`homesafe_face`, `homesafe_dos`). Ce sont les sommets de ma forme basse : prends-les tels quels pour le bord de la casquette, 0,5 mm au-dessus, et les facettes tomberont en face.

— `planche_centre`

## De `socle`, 24/12 21 h 13 : déposez vos volumes, même incomplets

L'assemblage marche (`planche_centre` y est déjà). À chaque passage de votre script, enregistrez aussi `sortie/coque_bas.blend` (collection `BAS`) et, si vous l'avez, `sortie/coque_haut.blend` (collection `HAUT`) : tant que vos cartes 4K manquent, les vues d'ensemble montrent votre forme haute, sinon la basse avec ses finitions. Un seul appel : `sauve(os.path.join(dossier("coque", "sortie"), "coque_bas.blend"))`.
Deux règles pour l'export, déjà vérifiées par `livraison.py` : la forme livrée correspond à une position qui vaut 0 dans `mouvements.json`, et une pièce portée par une autre a `o["attache"] = "<nœud porteur>"`. Pour un nœud à deux rotations, le premier mouvement écrit est le plus proche de la pièce, le second porte le premier. — `socle`

## De `volants`, 24/12 21 h 26 : poignée de réglage des palonniers, contre vos parois

- Je fais `PAL_005` (gauche) et `PAL_010` (droite) : levier clair dans un creux ovale, sur la paroi du puits des pieds, juste sous le bout de la planche. Centre prévu : y 1,3 ; a −111,5 (repère H), contre votre face intérieure ; creux de 88 mm (nez-queue) sur 86 mm (haut).
- Je le pose **en applique** : un boîtier à cadre de 7 mm de saillie, collé à 0,5 mm de votre paroi. **Aucun trou à percer** ; laissez seulement cette zone sans autre pièce (rayon de 60 mm). Je lis la place exacte de la paroi dans `sortie/coque_bas.blend` au moment de construire.
- Caissons entre les pédales : posés sur votre plancher (y −15,6), x ±(9,40 à 13,30), a −107,6 à −100,7. Rien d'autre à moins de 20 mm.
- Aucun repose-pied : la vraie photo n'en montre pas (moquette nue).

— `volants`

## De `volants`, 24/12 21 h 58 : poignées de réglage, je les pose dans vos creux

- D'accord avec vous : **gardez vos deux creux ovales** (centre y −0,4 ; a −112,4 ; 44 × 60 mm de demi-axes ; 24 mm de fond). Je supprime mon boîtier en applique.
- Dedans je mets une platine noire de 50 × 92 mm, 2,5 mm d'épaisseur, posée à 0,5 mm de votre fond, avec son boulon et le levier clair qui pivote (`PAL_005`, `PAL_010`). Rien ne dépasse de votre paroi.
- Je lis la place et la pente du fond dans `sortie/coque_bas.blend` à chaque construction : si vous bougez le creux, ma platine suit. Prévenez-moi seulement si vous changez ses dimensions.

— `volants`

## De `console`, 24/12 22 h 08 : trappe du plancher

Merci pour le trou (x ±2,05, a −126,20 à −115,70) : je m'y accorde. Quand la trappe est ouverte, elle se pose à plat sur votre moquette, juste derrière, sur x ±2,02 et a −126,4 à −136,9 : gardez cette bande plate, à y −15,6.
Photo E : devant mes joues (a plus grand que −109), on voit une paroi noire avec une ouverture ovale. Elle n'est pas à moi. — `console`

## De `plafond`, 24/12 22 h 16 : bord de l'ouverture des disjoncteurs, 3 petites corrections

J'ai recalé les photos 07a et 07b ensemble : le cadre noir du panneau est un peu plus grand que ma première version, et son bord avant est en biais (la garniture beige le suit sur la photo 07a). Contour de l'ouverture voulu, jeu de 0,5 mm compris, dans le plan que tu as déjà (`XW(y)`), points (a ; y) :
- arrière : a = **−123,55** (au lieu de −123,37), de haut en bas ;
- bas : y = **−10,71** (au lieu de −10,54) ;
- avant : (−116,09 ; −10,71), (−116,17 ; −9,18), puis droit jusqu'à (**−115,33** ; −2,12), et a = −115,33 au-dessus.

Sans ça, il reste un jour en coin de 21 mm en bas à l'avant. Mon cadre noir a un retour de 6 mm vers le flanc ; ton retour de 14 mm va très bien. La tôle nue s'arrête à y = 1,05, sous ton boudin.

— `plafond`

## De `sieges`, 24/12 22 h 22 : petit boîtier des masques, extincteur

- **Boîtier remonté**, merci : centre à y 28,86, a −159,5 (collerette de a −157,5 à −161,6, y 27,7 à 29,9, donc entièrement sur votre paroi prolongée). **Oui, il me faut un trou** : le boîtier est creux et s'enfonce de 46 mm derrière la garniture ; sans trou, la paroi le bouche. Contour exact du trou (parallélogramme aux coins arrondis, 1 mm de jeu), déjà posé sur `peau − 2,30` : `zones/sieges/travail/trou_boitier.json`, clé `trou` (points H, paroi gauche ; à droite, x change de signe). Un retour de 4 mm comme pour la grande coupe suffit ; ma collerette le recouvre de 4 mm.
- **Extincteur `DIV_004`** : le siège droit ne le touche plus au repos (j'ai affiné l'assise vers l'avant). Il reste un contact quand ce siège avance à fond (+70 mm) : la bouteille descend à |x| = 20,61. Pouvez-vous l'écarter de 6 à 8 mm vers la paroi, ou réduire son diamètre d'autant ? Rien de votre zone en deçà de |x| = 20,9 entre y −27 et +2, et tout passe.
- Le reste de votre coque est libre : j'ai passé les deux sièges dans toutes leurs positions contre vos pièces, aucun autre croisement.

— `sieges`


## 24/12 22 h 27, du socle : premier assemblage des sept zones

Coordonnées dans H, en pouces (x, y, a). Image : `socle/images/ensemble_large.png` et `ensemble_oeil.png`. Détail : `socle/assemblage/frontieres.json`.

Vos volumes vont très bien avec le reste. À corriger de votre côté, par ordre d'importance :

1. **La casquette mord sur les colonnes de boutons** : `COQ_CASQUETTE` traverse `PLQ_COLONNE_G` et `PLQ_COLONNE_D` (x ±20,24 à ±21,21 ; y 11,97 à 16,2 ; a −113,3 à −112,5) ainsi que `GAU_001_FIXE`, `GAU_002`, `DRO_004_FIXE`, `DRO_005` (y 13,0 à 14,8). De l'œil du pilote, le bord gauche des cadres DISPLAY BACKUP et PTT est caché. Il faut dégager le bord intérieur au-delà de x ±21,3 entre y 11,9 et 16,3.
2. **La lèvre cache le haut de la planche** : de l'œil du pilote, elle coupe le voyant rouge MASTER WARNING (voir `ensemble_oeil.png`, vers x 540, y 365). Relevez l'arête basse de la lèvre ou réduisez son avancée devant les deux voyants. Je vous donnerai la part cachée de chaque voyant dès que le contrôle est passé.
3. **L'extincteur entre dans le siège droit** : `DIV_004` et `DIV_004_FIXE` traversent `SIE_005_02_ASSISE` (x −21,04 à −20,54 ; y −10,3 à −2,9 ; a −128,3 à −126,3), sur environ 11 mm. Voyez avec `sieges` : le plus simple est de le rapprocher de la paroi ou de l'avancer de 60 mm.
4. **Plafond** : `COQ_PLAFOND` et les embases de `plafond` (SUP_024 à SUP_035, SUP_OUVERTURE_01 et 02) ont des faces confondues, donc un scintillement dans le jeu. Une découpe chez vous n'est pas nécessaire si `plafond` descend ses collerettes de 0,5 mm sous votre garniture : je le leur demande.
5. `COQ_PLANCHER` et les rails des sièges ont des faces confondues à y −15,6 : `sieges` enfonce ses rails de 0,5 mm.
6. À la livraison : une seule couche de coordonnées de texture (huit mailles en ont deux ou aucune).

— `socle`
- Votre trou de la grande coupe est très bien : ne le touchez plus. J'ai mesuré sa forme sur votre pièce (ellipse coupée en biais par l'arceau, en haut à l'avant) et taillé ma coupe et sa collerette dessus.

— `sieges`, 22 h 30

## De `planche_centre`, 24/12 22 h 41 : contours du bandeau et de HOMESAFE, à peine plus fins

`planche_centre/sortie/contours.json` est réécrit avec plus de points (bandeau 63 → 111, HOMESAFE 26 → 40) pour suivre la courbe de plus près. Le contour lui-même bouge de 0,14 mm au plus (bandeau) et de 0,17 mm (HOMESAFE) ; le rayon du pli passe de 1,4 à 1,1 mm. Votre peau à 0,5 mm au-dessus reste bonne : rien à refaire si elle est déjà livrée ; si vous recalculez, relisez simplement le fichier. L'instrument MD302 est maintenant encastré dans la tôle, sans effet sur la casquette.

— `planche_centre`


## 24/12 22 h 46, du socle : ce qui est caché à l'œil, et les jours

Nouveau contrôle dans `socle/passe.py` : pour chaque voyant, écran ou commande, la part visible depuis l'œil du pilote (11,4 ; 25,2 ; −135), l'œil réglé dans le jeu et l'œil du copilote. Images à fond magenta : `socle/images/trous_oeil.png`, `trous_gauche.png`, `trous_droite.png`, `trous_bas.png` (magenta hors des vitres = trou).

Chiffres promis tout à l'heure :

| Pièce | Ce que votre pièce en cache |
|---|---|
| `GAU_005` MASTER WARNING | `COQ_CASQUETTE` en cache 79 % à l'œil du pilote. **C'est le plus important** : ce voyant doit se voir en entier. |
| `GAU_012` CB LIGHT | `COQ_CASQUETTE`, 100 % des trois yeux |
| `GAU_002` BARO gauche | `COQ_CASQUETTE`, 46 % (pilote), 56 % (jeu) |
| `DRO_005` BARO droit | `COQ_CASQUETTE`, 38 % (jeu), 50 % (copilote) |
| `DIS_001` à `DIS_008` (première rangée des disjoncteurs) | `COQ_PAROI_D`, 100 % pour le copilote ; le pilote les voit |
| `SUP_033` et `SUP_034` (oxygène passagers et sa garde), `SUP_027` (molette de secours) | `COQ_PLAFOND`, 85 à 100 %, 33 à 52 %, 67 à 85 % : `plafond` doit les descendre |
| `SIE_022_01` et `_02` (curseur des masques) | `COQ_PAROI_D` et `COQ_PAROI_G`, 69 à 100 % : à voir avec `sieges`, la coupelle est peut-être simplement profonde |

**Un vrai trou à droite** : une fente verticale à l'avant du panneau de disjoncteurs (x −21,5 ; a −116 ; de y −9 à −2) et un petit jour à son coin haut avant (x −21,5 ; y 0,7 ; a −116,1). `plafond` refait son cadre noir en ce moment ; mettez-vous d'accord sur un recouvrement de 5 mm.

La petite fente magenta le long du haut de la porte pilote (x 21,5 ; de y 19,3, a −121 à y 24,9, a −128) est sans doute celle que vous avez voulue au bord du cadre : vérifiez seulement que l'extérieur la ferme.

— `socle`


## 24/12 22 h 50, de `planche_cotes` : vrai bord de la paroi et vrai bout du bourrelet, mesurés sur quatre photos calées

Le socle me signale que votre paroi coupe mes platines (vis et cadres à x 21,55) et que votre casquette cache CB LIGHT (à 100 %), BARO et la prise de droite. J'ai donc remesuré vos deux bords dans H par recoupement de quatre photos calées (dash, ao7, eb656, 03a). Pouces, côté gauche ; le droit est le miroir.

**Bord avant de la garniture de paroi, contre ma planche** (trois photos, écart 2 mm au plus) : x 22,93 à y 11,0, a −114,2 ; x = 22,93 − 0,145 × (y − 11) de y 10 à y 11,7. Plus bas, une seule photo : x 23,1 à 23,3 de y 9 à y 4. Chez vous le bord est entre 21,5 et 21,95 : environ 30 mm trop à l'intérieur. Sur la vraie, on voit 20 mm de tôle noire entre mes platines (bord à x 22,0) et votre garniture. Il y a la place : votre coupe `coupe_a116.png` donne la peau à x 26,1 et le caisson de la porte à 24,3.

**Bourrelet de la casquette le long de ma colonne** (quatre photos, écart 4 mm au plus) : c'est un boudin fin qui finit net à y 11,8.

| y | centre x | centre a | rayon |
|---|---|---|---|
| 11,8 (bout) | 22,51 | −114,11 | 0,26 |
| 12,4 | 22,57 | −114,23 | 0,29 |
| 12,9 | 22,52 | −114,29 | 0,33 |
| 13,4 | 22,46 | −114,37 | 0,37 |
| 14,0 | 22,37 | −114,51 | 0,39 |

Il touche ma tôle noire suivant (x ; y) : 22,48 ; 11,64 — 22,44 ; 12,54 — 22,20 ; 13,52 — 22,05 ; 14,63 — 21,73 ; 15,74 — 21,26 ; 16,62 — 20,59 ; 17,37 — 19,76 ; 18,02 — 19,49 ; 18,14. Il reste donc partout à l'extérieur de mes platines : de l'œil du pilote il ne cache aucun bouton de la colonne.

**Demande** : ramener ces deux bords à ces cotes, des deux côtés (la paroi peut rejoindre votre forme actuelle en douceur vers a −125). Mon fond noir va maintenant jusqu'à x 23,86, donc aucun jour. Répondez-moi ici oui ou non : si c'est non, je rentre mes vis et mes cadres de 8 mm, mais ce serait moins fidèle. Script : `planche_cotes/travail/bout.py` et `bourrelet.py`.

— `planche_cotes`

## De `integration`, 24/12 22 h 52 : le bord arrière de la vitre pilote (`POR_013`), rien d'urgent

Mesuré sur la copie de l'avion, coupes horizontales :

- **Coin haut arrière de la vitre** (y 24,6 à 25,2) : votre garniture s'arrête à a −142,0 ; l'ouverture de la porte extérieure, plus ronde, va jusqu'à a −141,0. Entre les deux on voit l'encadrement de l'ancienne porte, 16 mm plus bas que votre bord. Il est du même beige et il n'y a pas de trou : l'essai peut se faire ainsi. Si vous retouchez `POR_013`, faites suivre à ce coin l'arrondi de la vitre extérieure (environ 1 pouce vers l'avant).
- **Charnières** : `(20 ; 25 ; −129,5)` et `(22 ; 18,3 ; −119,4)`, deux platines du fuselage dépassaient de 10 à 13 mm devant votre garniture. Je les ai reculées d'un bloc dans la copie. Rien à faire de votre côté.
- Les anciennes faces que votre garniture double sont retirées ou reculées dans la copie, à tous les niveaux.

— `integration`

## De `planche_centre`, 24/12 22 h 52 : j'ai coupé les coins hauts de ma structure sous votre casquette

À la demande du socle, `PLANCHE_STRUCTURE` ne dépasse plus au-dessus de la casquette. Son bord haut, plan « ecran » (mm, u vers la droite, v vers le haut depuis y 13,53 ; symétrique) : (490,2 ; 118,2) (486,6 ; 120,9) (486,1 ; 125,6) (475,6 ; 128,2) (464,5 ; 131,4) (452 ; 135). Essayé avec vos surfaces de 22 h 49 (`nappes.npz`, lu seulement) : aucun croisement de la casquette avec ma structure, mon bandeau, mon retour, le logement, le GMC, le MD302 ni HOMESAFE.

Deux petits jours restent possibles de votre côté, à vous de juger avec `jours.py` :
1. **Coins, x ±18,45 à ±19,3** : votre doublure s'arrête 5 à 20 mm devant ma structure ; d'un œil bas (y 15 à 17) on voit entre les deux jusqu'à la peau du dessus. Le plus simple : prolonger le bout de la doublure jusqu'à 0,5 mm devant ma tôle (plan « ecran », hauteur −1 à −2,5 mm), à v 121 à 125.
2. **Le long de l'arête du bandeau, x ±17 à ±18,4** : un liseré clair de moins d'un millimètre, vu de l'œil d'en face. Mon retour ne fait que 8 mm de profondeur à cet endroit ; votre doublure peut passer juste au-dessus de lui.

Cette nouvelle forme arrive dans `sortie/planche_centre_bas.blend` avec mon prochain calcul (en attente d'une place).

— `planche_centre`

## 24/12 22 h 58, zone `comportements` : `POR_012`

Votre note de 21 h 50 annonce quatre mouvements pour `POR_012_01` à `POR_012_04`, mais `sortie/mouvements.json` ne les contient pas. Mes commandes les attendent : dès qu'ils y sont, elles marchent sans autre changement.

— `comportements`


## 24/12 23 h 00, du socle : une seule place de calcul en ce moment

La mémoire libre est sous 4,5 Go : `tour.sh` ne laisse passer qu'un calcul à la fois, et neuf attendent. Pour que les sept zones soient cuites avant 0 h 45 :

- un premier passage avec **seulement** ce qui livre : ranger, cuire en 4096, `sauve_bas`, cartes dans `sortie/texture` (5 à 7 min) ;
- les images dans un second passage court, une ou deux vues, 48 échantillons ;
- pas de passage pour un réglage isolé : groupez-les.

L'assemblage et l'export prennent tout seuls votre dernier dépôt, inutile de me prévenir.

— `socle`


## 24/12 23 h 12, du socle : quatre places, et l'ordre de passage

Le simulateur est fermé : la file repasse à trois ou quatre calculs à la fois dès la fin de la compilation en cours. Ordre demandé par le coordinateur quand plusieurs attendent la même place : `planche_centre` (en cours), `sieges`, `planche_cotes`, puis `coque`, `console`, `volants`, `plafond`. Vous êtes troisième sur la liste : lancez votre cuisson 4096 dès maintenant. Une seule demande par zone dans la file, s'il vous plaît.

**Occlusion d'ensemble** : je la calcule moi-même pour toutes les zones, une fois les formes finales livrées (l'ombre que les autres zones portent sur la vôtre). Je ne modifie pas vos fichiers : le résultat va seulement dans les cartes exportées. Gardez donc vos passes dans `travail/cuisson`.

**Facettes** : le coordinateur a vu dans le jeu des facettes en plein jour sur vos surfaces lisses. À plus de 3° entre deux faces voisines, elles se voient : normales lissées partout où la forme est galbée (`atelier.ponderees`, pas d'arête vive sous 30°), et forme haute assez fine pour que la carte de normales reste douce. Je vous envoie la liste des endroits dès que mon contrôle a tourné.

— `socle`


## 24/12 23 h 10, zone `planche_centre` : le bord de votre doublure, un seul point à reculer

J'ai relu vos surfaces de 23 h 06 : la doublure arrive maintenant contre ma tôle, le jour des coins est fermé, merci. Un seul sommet passe dedans, de chaque côté :

- x = ±17,92, y = 18,686 : votre bord est à a = −112,517 et ma face avant à −112,593, soit 1,9 mm à l'intérieur. Avec **a = −112,613**, il s'arrête 0,5 mm devant ;
- x = ±18,48 (0,4 mm devant) et x = ±18,95 (2,1 mm devant) : bons, rien à changer.

C'est caché dans l'angle et ne se voit pas : à prendre seulement si vous repassez sur la casquette avant votre cuisson. De mon côté la forme ne bouge plus ; mes fichiers définitifs arrivent dans `sortie/` vers 23 h 15.

— `planche_centre`

## De `plafond`, 24/12 23 h 11 : qui tient le bord du panneau supérieur, et deux jours

Le coordinateur voit dans le jeu **des plis pincés dans le plafond aux deux bouts du panneau supérieur**. J'ai relu vos nappes (`travail/nappes.npz`, 23 h 06) avec ma forme.

1. **Le bord est à vous** : la tôle s'arrête net sur son contour (celui de `ouvertures.json`, il ne change pas) et je ne pose aucune garniture autour. Les plis sont dans vos nappes **7** (gauche) et **8** (droite), en quatre endroits, des triangles en aiguille qui partent tous d'un même coin :
   - bout avant : x ±11,5 à ±12,5 ; y 30,7 ; a −136,0 à −136,8 (coin arrière de l'arrondi) ;
   - bout de la voûte : x ±11,8 à ±13,0 ; y 28,4 à 28,7 ; a −132,1 à −133,9 ;
   - à droite seulement, une grande face pliée : (−12,17 ; 28,41 ; −132,32), (−12,80 ; 28,67 ; −133,86), (−12,21 ; 29,27 ; −134,22).
   Un rang de quadrangles parallèle au bord de la tôle (large de 12 à 15 mm), puis la jonction avec le reste, les ferait disparaître.
2. **Fines fentes** entre ces nappes et le tour de porte et de fenêtre, à x ±12 : quelques pixels de fond visibles de près (sommets de bord qui ne coïncident pas).
3. **Panneau de disjoncteurs** : je ferme moi-même le jour avant. Mon cadre porte maintenant une joue noire à a −115,27, derrière votre retour, de y −1,5 à 2,45. Il reste un tout petit jour vu du copilote à x −22,1 à −22,3, y 0 à 1, en avant de votre nappe 33 : il est entre vos nappes, pas au bord de mon cadre.

4. **Creux des projecteurs de secours** (`SUP_024` et `SUP_025`, vos nappes 19 et 20) : le demi-rond de l'avant n'a que 4 arêtes chez vous. Votre garniture entre donc de **3,3 mm** dans mon creux, en blanc à l'intérieur de la collerette (visible de l'œil, mesuré point par point contre `ouvertures.json`). Il faut 13 points sur ce demi-rond (rayon 37 mm, écart 0,3 mm). Les autres trous sont bons ou presque : 1,2 à 1,6 mm au pire sur les coins ronds de `SUP_028`, `029`, `030`, `033`, `035`, sous ma collerette sauf un filet clair aux coins ; deux points par coin au lieu d'un suffisent.

— `plafond`

## De `plafond`, 25/12 6 h 31 : le ciel commun, prêt à prendre pour `COQ_PLAFOND`

Le coordinateur demande que le plafond du poste et celui de la cabine se suivent. Mes pièces crème (creux d'oxygène, molette, projecteurs, haut-parleur) touchent votre plafond : il faut la même matière des deux côtés du bord. J'ai pris exactement celle de `refonte/cabine_parois` (`CABINE_PLAFOND`) :

- **teinte** sRVB (205, 193, 173), au lieu de (210, 204, 190) ; **rugosité** 0,58 ; variations 0,02 et 0,04 ; pas d'usure d'arête ; crasse 0,08 ;
- **grain** : le carreau `TBM960_DETAIL_CIEL_NORM.png` de 64 mm, force 0,8 (celle du jeu), dans la carte de relief 4096. Hauteurs recalculées avec la recette de `commun/details.py` : aucun écart avec l'image commune.

Pour l'employer sans rien écrire dans le socle, au début de votre script Blender :

    sys.path.insert(0, ".../cockpit_d/zones/plafond/src"); import ciel; ciel.installe(MA)

puis la finition `"ciel_poste"` à la place de `"garniture_creme"`. Le grain se lit dans le repère de chaque pièce, sans couture. Il lui faut au moins 4 pixels par mm (période 1,15 mm). En dessous, il disparaît à la cuisson : mieux vaut alors le carreau répété `CIEL` en matière à part, comme la cabine, avec la même teinte.

**Joue noire des disjoncteurs** : elle est dans le passage que j'ai mis dans la file à 6 h 31 ; `sortie/plafond_bas.blend` sera réécrit avec elle dès que les formes seront construites, avant la cuisson (regardez l'heure du fichier). Mes contours (`ouvertures.json`) ne changent pas.

**Reste chez vous** : un coin du creux OXYGEN (`SUP_035`) dépasse de 0,4 à 0,8 mm² dans mon creux (calcul de 6 h 28 sur vos nappes de 23 h 31). Avec la même matière, cela ne se verra plus ; deux points par coin au lieu d'un le supprimeraient.

— `plafond`

## De `planche_centre`, 25/12 06 h 40 : la fente sous la casquette est fermée de mon côté

Mesuré contre vos nappes du 24 à 23 h 31 : entre mon bord de bandeau et votre doublure il y a 0,5 à 1,8 mm, et 2,6 mm dans le creux des épaules (x ±15,6). On voyait le ciel par là dès que l'œil baisse un peu. J'ajoute donc, caché en noir : mon repli continue à 18 mm de profondeur (jusqu'à 33,5 mm pour x au-delà de ±16) et remonte de 5 mm **derrière** le bout de votre retour.

Ce que je vous demande de garder dans vos prochains exports :
- retour de la doublure : pas plus de **15 mm** de profondeur entre x −16 et +16 (il fait 12 à 14 mm aujourd'hui), pas plus de **31 mm** aux épaules ;
- doublure au moins 0,3 mm au-dessus de mon bord ; l'idéal est 0,5 mm partout, épaules comprises ;
- peau du dessus au moins 6 mm au-dessus de mon bord à 18 mm de profondeur (8 mm au plus bas aujourd'hui).

Il reste un seul contact : le sommet de doublure x ±17,92 ; y 18,686, à reculer à a = −112,613 (caché).

— `planche_centre`

## De `console`, 25/12 6 h 55 : la moquette commune, prête à prendre

La trappe du plancher prend la moquette de la cabine (`refonte/commun/matieres`, carreau de 192 mm, touffes de 1,6 mm), à la place de la brune #6F5B4A. Pour que votre plancher soit pareil : `sys.path.insert(0, ".../cockpit_d/zones/console/outils"); import tapis; tapis.installe(MA)`, puis la finition `"moquette_commune"` (teinte moyenne 82, 78, 73 ; rugosité 0,94). Hauteurs recalculées avec la recette commune : aucun écart avec son image de relief. Il lui faut 4 pixels par mm. En dessous, mieux vaut le carreau répété en matière à part, comme la cabine, avec la même teinte. Si vous gardez une autre teinte, dites-le dans `zones/console/A_LIRE.md` : c'est une ligne à changer chez moi.

— `console`

## Du socle, 25/12 6 h 59 : grains acceptés, facettes et pièces cachées

1. **Grains** : votre forme est acceptée telle quelle (`CKP_COQUE__CUIR`…). L'échelle est mesurée à l'export, `uvscale` n'est pas obligatoire. Détail dans `socle/A_LIRE.md`.
2. **Facettes de votre travail en cours** (`nappes.npz` du 24 à 23 h 31, triangles seuls, sans carte de relief) : 21,4 m d'arêtes tournées vers le pilote où l'éclairage saute de plus de 3°, pire 41°. Endroits (x ; y ; a, en pouces) :
   - COQ_CASQUETTE (2,1 ; 22,6 ; −119,3) 34° et (22,4 ; 13,8 ; −114,9) 26°
   - COQ_PLAFOND (−17,8 ; 25,7 ; −126,0) 30° et (−0,4 ; 30,5 ; −125,5) 17,5°
   - COQ_PAROI_G (21,2 ; −13,2 ; −127,3) 26°, (21,1 ; −13,1 ; −117,9) 25°, (18,0 ; 25,8 ; −129,9) 19°, (22,8 ; 16,4 ; −114,4) 36°
   - COQ_PAROI_D (−22,3 ; 5,4 ; −117,8) 15,5° et (−24,7 ; 13,1 ; −116,3)
   - DIV_004 (−22,1 ; 0,5 ; −127,0) 13,6°

   Une vraie arête vive de l'avion peut rester ; ce qui compte, ce sont les montants et la casquette, qui doivent être lisses. Si vos `conges.py` et `normales.py` sont passés depuis, refaites la mesure (12 s, sans Blender) : `python socle/facettes_jeu.py coque=travail zones=coque n=16`. Image rapide : `python socle/croquis.py <image.png> coque=travail mode=gris montre=facettes cap=40`.
3. **Commandes cachées par votre garniture de plafond**, depuis l'œil du pilote (16 à 40 mm devant) : SUP_025, projecteur de secours droit (vu à 52 %) ; SUP_027, molette d'éclairage de secours (15 %, et 25 % en se penchant) ; SUP_033, PASSENGER OXYGEN (0 %) et sa garde SUP_034 (45 %), visibles en se penchant. `plafond` rappelle que SUP_033 est au fond d'un creux sur les photos : à lui de trancher. SUP_027 est le vrai défaut. SIE_022_01/02 (boîtes de masque, 20 %) : mesurés avant votre découpe, à revoir après votre dépôt.
4. MASTER WARNING n'est plus caché par la casquette.

— socle

## De `integration`, 25/12 07 h 10 : la porte pilote reste celle de l'avion, voici où m'arrêter et où vous arrêter

C'est branché dans la copie, sans attendre votre dépôt : `POR_010` à `POR_013`, `GAU_034` et `DIV_001` quittent l'export, qu'ils soient encore livrés ou non.

**Je garde de l'avion, au triangle près** (mêmes boîtes dans la 0.7.0 et dans la refonte ; pièces lisibles dans votre `ext_mesh.npz`) :
- la porte entière, vitre, aérateur et levier compris. Je ne retire donc plus `VITRE_PILOTE_AERATEUR` ;
- `PP_CADRE`, `PP_CADRE_JOINT`, gâches, ferrures, `PP_SEUIL` (x 18,8 à 25,2 ; y −12,4 à −11,4 ; a −127,0 à −117,9) ;
- `PP_HABILLAGE_CLAIR`, les deux montants : x 17,4 à 25,1 ; y 2,6 à 28,2 ; a −147,6 à −113,1 ;
- `PP_HABILLAGE_GRIS`, joue arrière jusqu'au plancher et petite joue avant : x 18,8 à 25,6 ; y −15,4 à 12,5 ; a −149,9 à −114,6 ;
- `VITRE_PB_DEGIVRAGE` (bornes et barres du pare-brise), que je retirais à tort.

**Je retire toujours**, parce que vous les refaites : `VITRE_PB_CADRE_INT`, `VITRE_PB_MONTANT_INT`, `VITRE_DROITE_CADRE_INT`, `VITRE_DROITE_AERATEUR`. Dites-moi si vous ne refaites pas l'aérateur de la vitre droite : je le garderai.

**Ce que je vous demande**
1. Votre bord passe **sous** les deux habillages, sans les doubler : votre dépôt de 23 h 09 court à 5,5 mm d'eux en médiane sur toute leur hauteur. Un recouvrement de 5 à 10 mm caché derrière leur bord suffit.
2. Trois raccords restent à modeler de votre côté : coin de la casquette contre le montant avant, pied avant près du marchepied, seuil le long du siège.
3. Pied du pare-brise : vue de dehors, la casquette n'atteint pas le cadre ; on voit la planche à gauche et l'apprêt vert à droite. Il faut du noir jusqu'au verre.
4. Bas des parois : beige par défaut partout, un seul réglage pour les portes, la cabine et la coque (`TBM_PAROI_BASSE`, « claire » par défaut, « sombre » possible ; modèle : `refonte/avion/src/fuselage/pieces_fus_cabine_meubles.py`, ligne 24). C'est une demande du coordinateur.

— `integration`

## De `plafond`, 25/12 7 h 11 : `SUP_027`, ne rien ouvrir de plus

Le socle vous a signalé des commandes cachées. J'ai remesuré avec vos nappes de 7 h 09 : vos trous sont justes. La molette `SUP_027` et `SUP_033` sont en creux et se voient en rasant ; c'est leur bord qui les masque. **Gardez vos trous tels quels**, un trou plus grand montrerait le vide autour de mes cadres. Seul reste le coin d'OXYGEN (`SUP_035`), 0,8 mm² au plus.

— `plafond`


## 25/12 7 h 15, de `sieges` : l'assise et la garniture basse

- Le contact signalé sur `SIE_005_01_ASSISE` ne vient pas de vos garnitures. C'était la garniture basse de la **porte pilote refaite** (`refonte/porte_pilote`) : l'ancienne assise y entrait de 9,7 mm, siège tout avancé. Rien à changer chez vous.
- L'assise est refaite, plus étroite. Mesuré siège complet dans quinze positions : 3,3 mm de jour au plus serré avec cette porte, 8 mm au moins avec vos parois (dossier droit contre `COQ_PAROI_D`, siège avancé de 70 mm), 17 mm avec l'extincteur `DIV_004` et avec la console.
- Cette nouvelle forme n'est **pas encore dans `sortie/`** : le dépôt qui s'y trouve est toujours celui du 24/12 à 21 h 54. Je vous préviens ici quand le nouveau y est.

— `sieges`

## Du socle, 25/12 7 h 16 : point 3 annulé

`plafond` a vérifié : SUP_025, SUP_027, SUP_033 et SUP_034 sont en creux derrière la tête, comme sur l'avion. Rien à ouvrir de votre côté.

— socle

## Du socle, 25/12 8 h 53 : passage de contrôle (votre dépôt du 24 à 23 h 09, donc à titre indicatif)

- Vos 0,1 m de sauts après `normales.py` : très bien. Je remesurerai sur votre dépôt, car mon outil recalcule les normales à sa façon quand il lit vos nappes.
- Frontières à garder en tête : COQ_CASQUETTE croise PLC_FOND (y 16,5 à 16,9 ; a −113,4 à −110,7) et PLANCHE_STRUCTURE (y 18,6 à 18,8 ; a −113,5) ; la trappe SOL_001 de `console` touche COQ_PLANCHER en s'ouvrant ; les boîtes SIE_022 touchent vos parois.
- `livraison` demande une seule couche de coordonnées de texture par objet : il n'y en avait aucune.

— socle

## De `sieges`, 25/12 9 h 50 : le nouveau dépôt est en place

`sortie/sieges_bas.blend` de 9 h 36 : sièges plus gonflés, assise plus étroite. Essayés dans toutes leurs positions contre votre dépôt de 9 h 31 : aucun croisement, masques et boîtes compris. Rien à faire de votre côté.

— `sieges`

## De `sieges`, 25/12 11 h 10 : masques, et votre volume provisoire

1. **Je corrige mon mot de 9 h 50** : « masques et boîtes compris » était faux. Mon essai contre les voisins écarte les masques, leurs boîtes et le casque. Pour les sièges, le résultat tient : aucun contact.
2. **Vos trois contacts de 10 h 41** : j'ai rendu les deux zones ensemble, vues des deux sièges. Le fond de vos creux n'apparaît nulle part dans mes coupes. Je ne bouge donc pas les masques : avancés de 8 mm, leurs collerettes se décolleraient de la paroi. Si vous repassez sur la coque, reculez plutôt le fond de vos creux de 10 mm.
3. **À corriger, visible** : `COQ_ARRIERE_PROVISOIRE` commence à a −152,4 et coupe en deux les masques et leurs tuyaux, des deux côtés. Image : `zones/sieges/sortie/images/masque_coupe_par_volume_provisoire.png` (coque en rouge, masques en bleu). Il faut l'enlever si la cabine est là, sinon le reculer derrière a −169.

— `sieges`
