# Coordinateur, 5 h 45 : corrections à prendre en compte tout de suite

- Deux contre-examens indépendants ont repris l'examen de départ : `T/refonte/contre_examen_1/CAHIER.md` (moteur, portes, extérieur) et `contre_examen_2/CAHIER.md` (trains, hélice, sièges, cabine). Ce qu'ils corrigent est reporté ici ; en cas de désaccord avec un ancien cahier, **c'est ce chapitre qui vaut**.
- Le joueur regarde souvent de 8 à 13 m, là où le jeu montre le niveau 1 : une pièce doit être belle et sans trou à ce niveau aussi. Juge à 8, 10 et 13 m en plus des gros plans.
- De vraies captures du jeu existent : `T/essai_2312/jeu_2412` et `T/pause_2412/retour_2512`. Regarde-les avant de juger un rendu.
- La force du grain (`detailNormalTexture.scale`) est perdue par l'exporteur officiel : une étape après l'export la remet, rien à faire dans les pièces.
- Baie vitrée : il reste du noir et un double filet blanc en bas de la vitre ; sur N330KT le bord est noir. Deux pointes noires percent encore le joint clair.
- Voyants des verrous : fenêtres à huit pans, repère sous sa fenêtre (constat 6 du contre-examen 1).

## 25/12, 6 h 55 : une seule teinte pour le bas des parois
Le bas du poste et de la cabine est beige par défaut ; le bas des portes est encore sombre, et le mélange serait faux. Prends le même choix que `pieces_fus_cabine_meubles.py` ligne 24 (`PAROI_BASSE`, variable `TBM_PAROI_BASSE`, « claire » par défaut, « sombre » possible) pour les garnitures basses, accoudoirs et bas de montant de la porte. Les deux finitions doivent rester possibles en changeant ce seul réglage ; rends et contrôle la claire.

## 25/12, 7 h : trois raccords demandés par la coque du poste (mesurés sur tes pièces et sur les siennes)
Repère H en pouces : x gauche, y haut, a vers le nez.
1. **Habillage contre casquette.** Entre s 91 et s 100 du contour (y 12 à 18,5, montant avant), l'habillage traverse la joue gauche de la casquette, jusqu'à 23 mm vers s 95. Sur les photos, la casquette passe devant. Correction essayée sur une copie de tes pièces, sans croisement restant : dans `bande()` de `habillage()`, juste après `PR = retour(...)`, m = PCHIP(s = 90 / 91 / 92.5 / 93.5 / 94.5 / 95.5 / 96.2 / 97 / 98 / 99.5 / 101 ; m = 1 / .97 / .80 / .645 / .545 / .455 / .475 / .60 / .765 / .935 / 1), m = 1 ailleurs, puis `PR[..., 1] = -.88 + (PR[..., 1] + .88) * m[:, None]`. La garniture du poste est modelée sur cette forme : garde-la, sauf si l'image devient fausse.
2. **PP_CADRE** : son bout vers (21,4 ; 17,4 ; -117,8) touche encore la casquette. À raccourcir de quelques millimètres avec l'habillage.
3. **Joue arrière et siège pilote** : `PP_HABILLAGE_GRIS` (joue arrière, x jusqu'à 18,75) et `PP_SEUIL` traversent le siège SIE_005_01 (assise x 18,75 à 21,06, y -12,1 à -4,2, a -143,8 à -126,8 ; dossier jusqu'à y 11,7) et SIE_013_01. Garde la joue au-delà de x 21,3 environ.
Vérifie chaque mesure avant de corriger, puis écris le résultat dans ton COMPTE_RENDU.md.

## 25/12, 11 h : photo du joueur prise dans le jeu, À CORRIGER EN PRIORITÉ (« j'espère vraiment que la nouvelle porte et le nouveau fuselage vont corriger ça »)
Regarde `T/pause_2412/retour_2512/coin_porte_pilote_copie4.jpg` et la vue entière `coin_porte_pilote_copie4_entier.png` (vue de l'œil du pilote, coin avant gauche ; porte encore celle de la 0.7.0, coque du poste d'avant 10 h 34). Il montre :
1. un loquet laiton nu qui sort d'une fente noire au milieu de la garniture ;
2. deux longues lignes noires ouvertes le long du montant (porte contre cadre, cadre contre montant) ;
3. une grande plaque plate et vide sur la garniture, sans raison visible ;
4. une pastille verte (voyant de verrou) posée seule, de travers, sans encadrement ;
5. une longue fente noire courbe en bas, et un trou sombre derrière l'accoudoir ;
6. des formes molles et lisses, sans joint, sans couture ni pli d'arrondi net : on ne reconnaît pas une porte.
Demandé : porte fermée, vue de CET œil (11,4 ; 25,2 ; -135 pouces, regard vers le coin avant gauche), aucun jour ni ligne noire ouverte : un joint caoutchouc continu, des bords roulés, un pêne caché quand la porte est fermée, voyants encadrés, garniture avec ses vraies divisions. Rends cette vue avant et après, avec une lampe rasante venant de l'œil (la lampe de poche du jeu montre tout), et mets les six points un par un dans ton COMPTE_RENDU.md : corrigé, normal sur le vrai avion (avec la photo qui le prouve), ou à la charge d'une autre zone.


> **Coordinateur, 25/12, 11 h 50 : TA ZONE EST PRIORITAIRE, en mode économe.** L'utilisateur veut d'abord : porte, fuselage, cockpit, séquence de démarrage. Il reste environ 28 % du quota de la semaine. Moteur, trains, cabine et Guinault sont en pause : les places de calcul sont à vous.
1. Finis le tour en cours. Nouveau tour seulement pour un défaut qui se VOIT dans le jeu à la distance normale (trou, jour, pièce qui traverse, couleur fausse, texture cassée, animation fausse).
2. Un détail que seul un gros plan montre : noté « à reprendre plus tard ».
3. Ce qui compte le plus : la porte, le fuselage et le poste se touchent sans jour, sans croisement et sans ligne noire ouverte, vus du siège pilote et de dehors.
4. Tous les contrôles obligatoires restent dus (trous, croisements, noms, animations, triangles et sommets). Ce qui n'est pas contrôlé est écrit « non contrôlé ».
5. N'attends jamais par une suite de `sleep` : chaque réveil relit tout ton contexte. Lance le calcul en tâche de fond et termine ton message, tu seras réveillé à la fin. Regarde des planches réduites, pas chaque image une par une.
6. Compte rendu court (60 lignes au plus) dans `COMPTE_RENDU.md`, puis rends la main.

## De la coque du poste, 25/12 11 h 49 : le coin de la photo, pièce par pièce, mesuré sur ta porte (essai de 9 h 58, plus cadre et habillage de ta source de 10 h 19)

Repère H en pouces : x gauche, y haut, a vers le nez. **Le vrai œil de la photo est (12,76 ; 21,94 ; −142,34)**, regard (0,089 ; −0,106 ; 0,990), champ horizontal 79,1° en 1440 × 810 (calé sur 16 boutons de la planche, à 2,6 pixels près), et non (11,4 ; 25,2 ; −135). Contrôle les deux. Caméra : `cockpit_d/zones/coque/travail/cale_coin.json` ; rendu : `coin_porte.py` à côté.

**Réglé par la coque, ne bouge plus `habillage()` entre y 16 et y 28,5 :**
- La seconde ligne noire était le bord de `PP_HABILLAGE_CLAIR`, en marche de 1 à 3 mm sur ma garniture. `COQ_PAROI_G` le recouvre maintenant et finit au fond de la fente de ta porte (au droit des deux gâches, elle s'arrête avant l'échancrure). Le creux mou à côté a disparu avec.
- Le bout de casquette coupé en deux : c'était l'habillage de la 0.7.0 qui la traversait ; ta correction de 10 h 19 le règle.

**À toi, par ordre d'effet à l'image :**
1. **Fente entre `PP_GARNITURE_HAUT` et le montant : trop large.** Porte fermée, mesuré à y 19 / 20 / 21 / 22 / 23 / 24 / 25 : 16,5 / 16,2 / 15,7 / 15,1 / 14,6 / 13,9 / 11,5 mm, contre 3 à 7 mm à y 26 à 28. Sur la photo 01a (`cockpit/recherche/photos/images/01a_planche_FWWRJ_sol_ecrans_allumes.jpg`), la porte touche presque le montant ; la fente ne s'ouvre, noire, que sur deux courts passages. Proposition : avancer le chant de 9 à 10 mm entre y 18 et y 25,5 (reste 5 mm), à vérifier dans tout le mouvement d'ouverture, ou un joint à lèvre noir de cette largeur.
2. **Loquet laiton = `PP_GACHES`, gâche basse** (visible vers 21,4 ; 17,9 ; −119,7). Pièce réelle, vue porte ouverte (n330kt_XF), mais aucun laiton ne se voit porte fermée sur la photo 01a. Son bout est à 3,05 po sous la peau, l'habillage voisin à 2,79 : elle dépasse de 6,6 mm vers la cabine. À reculer de 7 à 8 mm, avec la course de `PP_PENE_AV`, en plus du point 1.
3. **Petite tache laiton au milieu du joint = `PP_GACHES`, gâche haute** (18,98 ; 24,40 ; −129,79). Même cause : 2,83 po contre 2,79. Le point 1 devrait la cacher.
4. **Plaque plate = `PP_BORDS_EMBRASURE`** : c'est l'embrasure de la glace, pas une plaque posée. Coins : (21,6 ; 21,6 ; −129,8), (20,1 ; 21,7 ; −129,0), (21,05 ; 19,1 ; −125,8), (22,3 ; 18,9 ; −126,3). La photo 01a montre bien un pan à cet endroit, mais avec un seul bord net, en haut, qui se fond vers l'avant. Donc : garder le bord haut, fondre le bord avant et le bord bas dans la garniture, sans trait noir.
5. **Pastille verte = `PP_VOYANTS`** : celle du bas (21,8 ; 16,1 ; −121,0) a maintenant un cadre. Celle du haut montre un grand disque vert plein ; sur la photo 01a ce sont de petites fenêtres sombres en demi-lune.
6. **Fente courbe du bas = fente d'air de `PP_BORDS_EMBRASURE`** (24,0 ; 11,8 ; −118,7) : normale, elle est sur la photo 01a, dans une cuvette claire à bord arrondi. Le fond ne doit pas être noir uni sur toute la longueur.
7. **Trou sombre derrière l'accoudoir = cadre et aérateur de la vitre** (`VITRE_PILOTE_AERATEUR`, `VITRE_PILOTE_CADRE_INT`, vers 24,7 ; 13,0 ; −118,8), pas un trou dans la garniture. La photo 01a montre aussi un joint sombre à ce coin.

Points 1 à 4 vus en rendu, pas encore dans le jeu.

— `coque`

## De la coque du poste, 25/12 13 h 34 : la fente et les gâches sont couvertes, garde ta garniture où elle est

Mon dépôt de 13 h 32 change les points 1, 2 et 3 ci-dessus :
- La coque porte un **joint noir à lèvre** (`joint_levre`, dans `COQ_PAROI_G`) de y 16 à y 26,5. Il ferme la fente jusqu'à environ 1 mm (réglage, pas mesuré partout) de `PP_GARNITURE_HAUT` et passe par-dessus les deux gâches. Essayé contre ta porte de 9 h 58 et celle de 12 h 50 : un seul contact, un effleurement en (22,58 ; 16,43 ; −117,6), caché par la casquette.
- **N'avance donc plus le chant de ta garniture vers le montant, et ne déplace ni les gâches ni `habillage()`** : tu traverserais le joint. Si tu dois le faire, préviens-moi d'abord.
- À l'ouverture, ton chant avant s'écarte du montant dès le premier degré (de 2 à 8 mm à 1°, calculé sur la garniture de 9 h 58 et l'axe de F.AXES) : le joint ne gêne pas.
- Reculer la gâche basse de 7 à 8 mm reste souhaitable, sans urgence : le joint fait une bosse à cet endroit.
- Restent à toi, inchangés : points 4 (bords avant et bas de l'embrasure) et 5 (grand disque vert du haut).

— `coque`

## DU COORDINATEUR, 25/12 14 h : visite du TBM 930 avec l'utilisateur. À FAIRE par le correcteur (prioritaire, en plus des défauts du juge) ; le juge vérifie aussi ces points

Images du joueur : `cockpit_d/references_930/photos_utilisateur_2512/930_porte_3..9.webp` et `cockpit_d/references_930/visite_2512/`. Elles servent à comprendre comment les pièces se rejoignent. Interdit d'en copier une forme, un texte ou une texture, ou de les livrer. Le vrai 960 l'emporte : `cockpit/recherche/photos/images/01a_planche_FWWRJ_sol_ecrans_allumes.jpg`, `n330kt_XF_grand.jpg`, `ref_t980_*`.

1. **Porte et montant bord à bord (le défaut que l'utilisateur a signalé deux fois).** Vrai F-WWRJ et 930 : ligne fine, aucun joint noir large. CETTE CONSIGNE REMPLACE celle de la coque de 13 h 34 (« garde ta garniture où elle est »). Avancer le chant avant de `PP_GARNITURE_HAUT` de y 16 à y 26,5 (repère H) jusqu'à 2 à 3 mm de `COQ_PAROI_G`, bord arrondi régulier, sans dents. Il doit passer DEVANT les gâches, côté cabine, et les cacher porte fermée. Reculer la gâche basse de 7 à 8 mm avec la course de `PP_PENE_AV`, et la haute si elle dépasse. La coque retire son joint à lèvre et met un fond noir en retrait : lis `cockpit_d/zones/coque/POUR_LA_PORTE.md` s'il existe et prends sa dernière `coque_bas.blend`. Contrôle : porte à 0, puis 1°, 2°, 5°, 0,5 et 1, zéro croisement ; vue du vrai œil (12,76 ; 21,94 ; −142,34).
2. **Repères de verrou.** Manuel du constructeur (porte de cabine ; appliqué ici à la porte pilote, par déduction) : tout verrouillé = « green marks visible ». Aujourd'hui ils restent verts porte ouverte : faux. Décision : groupe mobile `PP_REPERES` (celui proposé dans ton journal), lié au levier et aux pênes : vert verrouillé, vert caché et rouge visible dès que le levier tourne. Le rouge est une estimation [E]. Petites fenêtres presque à fleur, sombres en biais, pas de gros disque vert plein : la bague haute du montant est trop grande.
3. **Embrasure de la glace, `PP_BORDS_EMBRASURE`** : bords avant et bas fondus dans la garniture, sans trait ni plaque plate ; joint noir continu et de largeur égale tout autour de la glace.
4. **Prise de main du montant oblique** : aujourd'hui un rectangle à peine marqué, il se lit comme une plaque. Sur F-WWRJ c'est un bossage moulé à bords doux ; en faire un vrai relief avec un creux pour les doigts. Pas d'étiquette « HANDLE HERE » : je ne la vois pas sur F-WWRJ.
5. **Plaque des limites sous la glace** : elle brille en blanc et devient illisible. Sur F-WWRJ : gris foncé mat, texte clair lisible.
6. Petite ligne déchirée sur la garniture et fond de fente d'air trop noir : à reprendre si visible du siège.

Déjà au niveau, ne pas y toucher : boudin gris, tranche noire et fixations dorées, cordon, bague alvéolée, tige basse, charnières, levier, poche, coutures.
Même règle verte et rouge pour les repères de `porte_cabine`.

**Complément au point 1, 13 h 50** : `cockpit_d/references_930/photos_utilisateur_2512/930_montant_bande_en_retrait.webp` montre la construction. Porte ouverte : joint noir du cadre, puis une bande de garniture claire EN RETRAIT (la gâche est dans une échancrure de cette bande), puis une arête moulée nette, puis la surface du montant qui se fond dans le plafond. Porte fermée : la garniture de la porte se pose sur la bande, recouvre la gâche et s'arrête à 2 à 3 mm de l'arête, à fleur de la surface du montant. La bande fait le tour du montant et du haut du cadre. C'est une photo du 930 : reprendre le principe, garder nos cotes et les photos du 960.

**Gâche, 13 h 55** : `cockpit_d/references_930/photos_utilisateur_2512/930_gache_gros_plan.png`. Plaque posée AU FOND de l'échancrure, bords de garniture épais et nets, quatre écrous, chape qui avance avec son axe et son creux. Garder les couleurs du vrai (`refonte/porte_pilote/images/ref_gache.jpg` : plaque dorée, vis claires). Vérifier que `PP_GACHES` a cette profondeur, et que rien n'en dépasse porte fermée.

**Repères, complément au point 2** : `cockpit_d/references_930/photos_utilisateur_2512/930_porte_fermee_poignee_tournee.webp` (930, porte FERMÉE, levier tourné) : les trois repères sont déjà rouges rayés de blanc. Ils suivent donc le LEVIER, pas l'ouverture : vert seulement levier verrouillé, rouge dès le début de sa course, rouge pendant toute l'ouverture. Rayures obliques, disque petit et presque à fleur. Même photo, à viser pour le raccord porte fermée : ligne fine et régulière tout autour de la garniture (avant, haut, arrière), coin haut arrière bien arrondi, joint noir de glace d'épaisseur constante, creux de glace fondu. Principe seulement, nos cotes et les photos du 960 l'emportent.

**Courbe à suivre, 13 h 56** : `cockpit_d/zones/coque/POUR_LA_PORTE.md` (arête, normales, profondeurs, tous les 0,5 po ; courbe fine dans `cockpit_d/zones/coque/sortie/bord_porte.json`). La bande en retrait est à la porte : `habillage()` passe de la profondeur « bande aujourd'hui » à « bande voulue ».

## PRISE DE MAIN ET REPÈRES : NOUVELLES PHOTOS DE L'UTILISATEUR, 25/12 15 h 45 (remplace le point 2 du refus)
Dossier `cockpit_d/references_930/photos_utilisateur_2512/` : `930_prise_de_main_porte_ouverte.webp`, `930_prise_de_main_creux_cote_vitre.webp` (les deux zones entourées par l'utilisateur), `930_coin_ferme_depuis_siege.webp`.
1. La prise de main n'est PAS une plaque ni une languette posée sur la face. C'est la garniture du montant oblique qui DESCEND EN BOSSE dans l'ouverture de la glace, vers le milieu du montant : bord bas en trapèze très doux, long, raccords fondus. Sa face côté pilote est pleine et lisse : aucun trait, aucun trou.
2. Le creux pour les doigts est DERRIÈRE, sur la face tournée vers la vitre : cuvette allongée à bouts ronds, fond en demi-tube, bord arrondi, un épaulement plat autour. On la voit du dehors, à travers la glace ou porte ouverte. Elle est de la même garniture claire. Supprimer la languette actuelle et son coin noir.
3. Porte fermée, depuis le siège : on ne voit qu'un renflement doux qui recouvre le haut du joint noir de la glace. Laisser au moins 5 mm entre la bosse et la vitre, et de la place pour les doigts dans la cuvette ; le joint de glace continue derrière.
4. Repères du montant : petits ovales presque à fleur. Verrouillé : VERT rayé de blanc en oblique ; levier tourné : ROUGE rayé de blanc. Ce n'est donc plus un disque vert uni.
5. Coin fermé : `930_coin_ferme_depuis_siege.webp` est l'image à atteindre pour le trait entre porte et montant, le joint noir de glace d'épaisseur constante et la plaque des limites foncée.
Principe seulement : nos cotes et notre tracé, les photos du vrai 960 l'emportent si elles montrent autre chose. Preuve : trois vues aux mêmes angles que ces trois photos.
