# Porte pilote, cadre fixe, charnières, mécanisme : journal

Zone `porte_pilote`. Repère H en pouces. Fichiers changés : `pieces_fus_porte_pilote.py`, `dessins_fus_porte_pilote.py` (originaux dans `avant/`).
La nouvelle version est fabriquée par `travail/passe1.py` (substitutions exactes sur la copie de départ, puis remplacement des définitions par celles de `travail/neuf1.py`).
Relancer : `"$PY" -X utf8 -B refonte/porte_pilote/travail/passe1.py "$SF"`.

## Écarts au départ, par importance pour l'œil

| rang | constat | ce qu'on voyait | réponse |
|---|---|---|---|
| 1 | P9 | joint clair percé par le chant, tube à pans | chant et tube tirés des mêmes sections (`caisson()`), tube fermé de 14 côtés |
| 2 | P11 | levier sans épaisseur, corps et lame confondus ; tirette posée sur l'accoudoir | lame polie d'un seul tenant (face, chanfrein, retours), corps noir, bouton dans sa cuvette ; tirette encastrée dans une vraie poche de l'accoudoir |
| 3 | P6 | voyants : pastille sans fond, un seul | trois fenêtres de 16 mm et une de 25 mm près du levier, bague comprise : logement creusé dans la garniture, bague fine qui épouse la surface, puits noir, repère au fond, vitre en retrait |
| 4 | P8 | arcs lisibles, mais bouton et flèche confondus | arcs gardés, triangle rouge gardé, bouton noir brillant dans sa bague |
| 5 | P10, faits 32, 83 | anneaux du raccord d'air sombres, sans épaisseur | anneaux clairs à double chanfrein, porte et cadre, fond noir et tamis à fils croisés |
| 6 | fait 80 | gâches dorées : vis noyées | quatre vis à tête six pans sur rondelle par gâche |
| 7 | fait 82 | huit fixations sans relief lisible | les huit que montre N330KT, tête à six pans sur rondelle, posées à plat sur l'aile |
| 8 | anneau alvéolé | anneau noir lisse | lèvre et chemise crème, face sombre, trois rangs de plots, tube d'aluminium |
| 9 | coutures | points triangulés | points en décalcomanie (planche U), couture sombre du bord haut, jonc sombre au raccord haut-bas |
| 10 | matière | garnitures sans grain, sur les planches D et C | haut en GARNITURE, bas et accoudoir en CUIR, tout le dedans sur la planche P |

## Décisions

- Les repères des voyants sont fixes et verts (porte fermée et verrouillée). Un repère qui passe au rouge demanderait un groupe mobile de plus (`PP_REPERES`, glissement d'environ 17 mm) : à décider par l'assembleur.
- Restent sur la planche D : la tôle peinte (`PP_PEAU`), les bouts peints des bras (`PP_BRAS_NEZ`), leurs plaques (`PP_BRAS_PLAQUES`), les bossages de la tôle (`PP_BOSSAGES`).
- Les vis des ferrures de charnière (tête de 10 à 12 mm) restent modelées : la vis en décalcomanie de la planche U mesure 6 mm.

## Tours

### Tour 1 (construit le 25/12, 4 h)
Première version complète : 52 272 triangles, 47 606 sommets (0,91). Vu et corrigé ensuite : garnitures en ombres cassées (normales prises sur le maillage réduit), déplis tordus, noyau blanc au milieu de la sortie d'air, vis dorées simples disques, voyants à bord en étoile, joint du cadre à facettes.

### Tour 2 (construit à 5 h)
53 565 triangles, 45 980 sommets (0,86). Normales des garnitures prises sur la surface exacte, déplis refaits îlot par îlot, 97 sections communes au joint, au caisson et au joint du cadre, bord des voyants gardé par la réduction, sortie d'air toute noire, plaque argentée, anneau alvéolé à picots, tamis des deux anneaux, liseré et coutures.
Vu sur les 23 vues, à corriger :
1. anneau du cadre à moitié enfoui : la joue sombre est creuse à cet endroit ;
2. anneau de la porte : le bord du trou de la garniture perce la bague par endroits ;
3. bord de la poche et bas de l'accoudoir en ligne brisée ;
4. bouts des fentes des pênes à huit pans ;
5. fixation du pan oblique à moitié au-dessus de la gorge du joint, une autre penchée ;
6. bagues des voyants, pointe rouge et empreintes de vis à l'envers : invisibles dans le jeu, qui ne dessine pas le dos des faces (Blender montre les deux côtés) ; trouvé par `outils/jamais_vues.py` ;
7. couture sombre de l'accoudoir coupée par endroits, vue rasante ;
8. trait ondulé là où le bord de l'embrasure sort de la garniture ;
9. tour de glace gris clair, alors qu'il est noir sur trois photos.

### Tour 3 : mêmes angles que deux photos de plus
Les caméras calées en décembre sur `n330kt_ml_pil.jpg` et `t980_pilote_z.jpg` (porte ramenée fermée) suivent maintenant notre porte ouverte : vues `p330` et `p980` de `outils/vues.py`. Écarts trouvés de cette façon :
- voyants deux fois trop gros : trous sombres de 10 à 13 mm et disque clair de 20 mm sur la photo ; la bague fait désormais 16 et 25 mm hors tout (cotes lues sur la figure du manuel), claire sur la garniture claire ;
- voyant arrière à cheval sur l'arête, alors qu'il est sur le chant, à côté de la fente ;
- deux fixations dorées ajoutées au tour 1 à des endroits où la photo n'en montre pas : retirées ;
- cadre de la fente arrière plus large que sur les deux photos : 61 × 26 mm ramenés à 58 × 23 mm.

> **Coordinateur, 25/12, 7 h 10** : lire la fin de `refonte/CONTRAT.md` (« ce que le jeu a montré ») et relire `porte_pilote/A_LIRE_MAINTENANT.md` avant le compte rendu ; dire dans le compte rendu ce qui a été appliqué.

> **Coordinateur, 25/12, 7 h 35** : limite de sommets pour les portes : lire la toute fin de `refonte/CONTRAT.md`. Donner sommets et triangles dans le compte rendu.

> **Coordinateur, 25/12, 7 h 35** : trois demandes de la coque du poste (joue de casquette, bout du cadre, seuil contre le siège) sont dans `porte_pilote/A_LIRE_MAINTENANT.md` ; à traiter avant le compte rendu.

Suite du tour 3 (écrite le 25/12 entre 7 h et 7 h 25, après le changement de réglage ; `travail/neuf1.py`, `travail/passe1.py`, et ajouts dans `mouv_fus_porte_pilote.py`) :
- montant arrière : sur trois photos calées ensemble (980, F-HAHF, N960DH), la largeur de la fente du pêne ne s'accorde que si le chant s'ouvre peu (pente .13 à .14 au lieu de .45). C'est aussi la direction dans laquelle la porte part. Arête plus vive et plus près du bord ;
- fente du pêne arrière replacée (abscisse 56,84, profondeur 2,58), 55 × 21 mm ; le doigt garde sa place et son mouvement ;
- voyant arrière : sur la face, juste après l'arête (rayon de la photo 980), et non sur le chant ; voyant haut avancé de 8 mm ; vis du haut replacée ;
- montant avant de l'encadrement : limite clair-sombre au ras de la platine du cordon, platine de 46 mm, bague alvéolée plus basse ;
- ferrure noire du bas et tige de retenue basse (pièce oubliée, visible sur n330kt_ml_pil) : nouveau groupe `PP_CORDON_BAS`, comme le cordon ;
- bord arrière du panneau sous l'accoudoir en grand rayon ;
- teinte du bas des parois : `TBM_PAROI_BASSE`, « claire » par défaut, « sombre » possible.

Tour 3, construit et cuit en 1024 entre 8 h 35 et 10 h 05 (53 517 triangles, 46 575 sommets, 0,87 ; 21 vues dans `images/tour3/`), finition claire. Vu, image par image :
- photo N330KT, même angle : la tige basse, le cordon, la platine, la bague alvéolée et la limite clair-sombre tombent au même endroit que sur la photo ; ferrure noire et chape en place ;
- photo 980 : fente du pêne arrière et voyant à leur place, arête du montant juste ;
- défauts : le doigt du pêne, poli comme un miroir, ne renvoie que le noir de sa fente et paraît cassé (passé en métal brossé) ; dents blanches au bord du tamis (dessin de 1 mm trop grand, réduit) ; ligne du pli de l'accoudoir trop noire sur le cuir clair (ton sur ton maintenant, noire si `sombre`) ; 1 500 triangles de trop (sections du joint, du caisson et du cadre tous les 7,8° au lieu de 6,5°, garnitures un peu allégées).
Le montant avant de l'encadrement est plus large vers la cabine que je ne l'avais fait : la photo n330kt_XF, calée sur seize coordonnées de points connus, donne la platine, le trou du cordon et le bord clair à 2 mm près avec l'autre photo de N330KT ; la section tourne vers la cabine à 80 mm sous la peau et s'élargit vers le bas.

Trois raccords de la coque du poste (A_LIRE_MAINTENANT, 7 h), écrits à 10 h 25, avant l'essai 4 :
1. habillage entre les abscisses 90 et 101 : profondeur ramenée par la courbe donnée (`repli_`) ;
2. PP_CADRE, fond derrière le réceptacle avant : même courbe ;
3. joue arrière et seuil : plus aucun sommet dans la boîte du siège (x 18,75 à 21,06 ; y -12,1 à 11,7 ; a -143,8 à -126,8), compté par `travail/local5.py` ; bord côté siège à x 21,40.


> **Coordinateur, 25/12, 11 h 50 : TA ZONE EST PRIORITAIRE, en mode économe.** L'utilisateur veut d'abord : porte, fuselage, cockpit, séquence de démarrage. Il reste environ 28 % du quota de la semaine. Moteur, trains, cabine et Guinault sont en pause : les places de calcul sont à vous.
1. Finis le tour en cours. Nouveau tour seulement pour un défaut qui se VOIT dans le jeu à la distance normale (trou, jour, pièce qui traverse, couleur fausse, texture cassée, animation fausse).
2. Un détail que seul un gros plan montre : noté « à reprendre plus tard ».
3. Ce qui compte le plus : la porte, le fuselage et le poste se touchent sans jour, sans croisement et sans ligne noire ouverte, vus du siège pilote et de dehors.
4. Tous les contrôles obligatoires restent dus (trous, croisements, noms, animations, triangles et sommets). Ce qui n'est pas contrôlé est écrit « non contrôlé ».
5. N'attends jamais par une suite de `sleep` : chaque réveil relit tout ton contexte. Lance le calcul en tâche de fond et termine ton message, tu seras réveillé à la fin. Regarde des planches réduites, pas chaque image une par une.
6. Compte rendu court (60 lignes au plus) dans `COMPTE_RENDU.md`, puis rends la main.

Tour 4 (2048, construit 12 h 05, vues 12 h 14 à 12 h 24 ; 52 597 triangles, 0,87 ; `images/tour4/`). Vu : formes et lettres bonnes, à toutes les distances. Défauts trouvés par les vues et par les calculs :
- le doigt du pêne arrière, rentré de 40,5°, sortait de 5 mm par la garniture du montant ;
- le joint de caoutchouc de la glace était une bande à une seule face : son dos se voyait de dehors à travers la glace (il aurait été invisible dans le jeu) ;
- oreilles de la chape de la tige trop serrées ; 600 triangles de trop ; bord ouvert signalé sur sept coques voulues ouvertes ;
- petites dents au chanfrein du levier, vues de tout près (relief d'arête cuit, moins d'un texel).

Tour 5 (2048, 12 h 38 à 13 h 00 ; 51 817 triangles, 45 449 sommets, 0,88 ; 28 vues dans `images/tour5/`) :
- pêne arrière : ligne ajoutée dans `mouv_` (28° au lieu de 40,5, doigt 5 mm plus bas dans sa fente), fente à deux profondeurs ; le doigt reste à 3 mm au moins de la face du montant ;
- joint de la glace fermé sur lui-même ; seuil et vis des poches repris ; levier dessiné plus fin (les dents ont diminué de moitié, il en reste) ;
- défaut restant : un éclat de garniture claire dans le fond noir de la fente arrière.

Tour 6 (2048) : seule la doublure noire de cette fente change (elle s'arrête 2,5 mm avant le fond taillé).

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

Tour 6 : l'éclat clair restait ; il venait du second fond, trop près de la face du montant. Tour 7 (2048, 14 h 36 à 14 h 48 ; 51 821 triangles, 45 441 sommets, 0,88) : pêne arrière à 24°, fente moins profonde ; l'éclat a disparu (vues joint_ar et a2). Reste un point clair de 2 mm au bord du cadre noir. Mêmes 11 couples de croisements, un seul défaut de contrôle (plafond périmé).

## DÉCISION DU COORDINATEUR, 25/12 14 h 58 : montant déposé, gâches et lèvre (priorité 1 du correcteur)
La coque a déposé son montant à arête nette (`cockpit_d/zones/coque/sortie/coque_bas.blend`, 14 h 54). Image de l'œil du pilote : `cockpit_d/zones/coque/sortie/images/etape6_montant_arete.png`. Tant que la porte ne bouge pas, il reste une fente d'environ 20 mm et deux bouts dorés visibles porte fermée. Les six points « visite du TBM 930 » ne sont PAS faits dans le tour 7 : ils sont tous à faire.
1. Lèvre de `PP_GARNITURE_HAUT` : suivre `cockpit_d/zones/coque/POUR_LA_PORTE.md` (2,5 mm de l'arête, 3,5 mm d'épaisseur, face en pente douce sur 20 mm : elle est environ 10 mm trop haute aujourd'hui).
2. Gâches (`gache`, `S_RECEPT`, pièce `PP_GACHES`) : le recul de 7 à 8 mm écrit plus haut est ANNULÉ, il ne suffit pas. Mesuré : 17 mm en bas, 9 mm en haut. Reculer la platine autant que le cadre le permet ; si la place manque, raccourcir la langue fendue pour le reste. Les pênes `PP_PENE_AV` et `PP_PENE_HAUT` suivent la gâche. Ne pas creuser la lèvre jusqu'à la percer.
3. Réussi si : porte fermée, aucun doré visible depuis l'œil (12.76 ; 21.94 ; -142.34) ni depuis (11.4 ; 25.2 ; -135) ; aucun croisement lèvre × gâches × coque à 0, 1°, 2°, 5°, 0,5 et 1 ; pêne engagé dans sa gâche porte verrouillée ; porte ouverte, plaque dorée au fond de son échancrure.
4. Contrôle avec la coque de 14 h 54 et une image porte fermée du même œil, à comparer à `etape6_montant_arete.png`.

## REFUS DE L'UTILISATEUR, 25/12 15 h 20 : « c'est toujours pas bon » (image du coin gauche, porte fermée)
À traiter AVANT tout autre défaut. Comparer à `cockpit_d/references_930/photos_utilisateur_2512/930_porte_fermee_poignee_tournee.webp` (principe) : une seule surface lisse qui va de la porte au montant, coupée par un trait fin et régulier.
1. Fente : 2 à 3 mm partout, à fleur du montant, aucun doré ni noir visible (voir la décision sur les gâches juste au-dessus). La coque lisse son montant en ce moment ; l'arête `bord_porte.json` ne bouge pas.
2. Prise de main du montant oblique : la plaque rectangulaire à bords irréguliers, avec son coin noir déchiré côté glace, se lit comme une pièce mal collée. La supprimer et la remplacer par un bossage moulé dans la garniture : bords fondus sur 10 à 20 mm, aucun trait, aucun trou vers le noir.
3. Repères : le grand disque vert dans sa bague épaisse et en biais est trop gros. Disque d'environ 8 à 10 mm vu, presque à fleur, bague fine ; même taille pour les deux du montant.
4. Garniture haute : une seule courbure tendue le long du montant, sans creux mou près du repère ni du coin haut ; contrôle en reflets zébrés.
5. Plaque des limites : gris foncé mat, texte clair lisible (elle sort blanche et illisible).
6. Joint noir de la glace continu et d'épaisseur constante sur tout le tour, y compris le long du montant oblique, où il disparaît aujourd'hui.
Preuve demandée : la même vue avant / après, œil (12.76 ; 21.94 ; -142.34), et une vue large depuis (11.4 ; 25.2 ; -135) vers la glace pilote, lumière normale, avec la coque du dépôt le plus récent. Ne pas rendre la zone tant qu'un de ces six points se voit encore.

## DÉCISIONS DU COORDINATEUR, 25/12 15 h 36 (pour le correcteur)
1. Ordre : le refus de l'utilisateur (six points ci-dessus), puis les autres bloquants du juge, puis les importants.
2. Bas de la porte pilote : FONCÉ (`TBM_PAROI_BASSE` = sombre pour cette porte), accordé aux parois noires du poste. La porte cabine garde sa teinte. Le changement doit rester réversible par ce réglage.
3. La languette du montant oblique : la règle est celle du refus, point 2 (bossage moulé fondu, avec un creux pour les doigts).
4. Repères : rouge rayé dès que le levier tourne, donc rouges porte ouverte.
5. Nouveau dépôt de la coque attendu (montant lissé, même arête) : reprendre le plus récent pour les vues finales.

## PRISE DE MAIN ET REPÈRES : NOUVELLES PHOTOS DE L'UTILISATEUR, 25/12 15 h 45 (remplace le point 2 du refus)
Dossier `cockpit_d/references_930/photos_utilisateur_2512/` : `930_prise_de_main_porte_ouverte.webp`, `930_prise_de_main_creux_cote_vitre.webp` (les deux zones entourées par l'utilisateur), `930_coin_ferme_depuis_siege.webp`.
1. La prise de main n'est PAS une plaque ni une languette posée sur la face. C'est la garniture du montant oblique qui DESCEND EN BOSSE dans l'ouverture de la glace, vers le milieu du montant : bord bas en trapèze très doux, long, raccords fondus. Sa face côté pilote est pleine et lisse : aucun trait, aucun trou.
2. Le creux pour les doigts est DERRIÈRE, sur la face tournée vers la vitre : cuvette allongée à bouts ronds, fond en demi-tube, bord arrondi, un épaulement plat autour. On la voit du dehors, à travers la glace ou porte ouverte. Elle est de la même garniture claire. Supprimer la languette actuelle et son coin noir.
3. Porte fermée, depuis le siège : on ne voit qu'un renflement doux qui recouvre le haut du joint noir de la glace. Laisser au moins 5 mm entre la bosse et la vitre, et de la place pour les doigts dans la cuvette ; le joint de glace continue derrière.
4. Repères du montant : petits ovales presque à fleur. Verrouillé : VERT rayé de blanc en oblique ; levier tourné : ROUGE rayé de blanc. Ce n'est donc plus un disque vert uni.
5. Coin fermé : `930_coin_ferme_depuis_siege.webp` est l'image à atteindre pour le trait entre porte et montant, le joint noir de glace d'épaisseur constante et la plaque des limites foncée.
Principe seulement : nos cotes et notre tracé, les photos du vrai 960 l'emportent si elles montrent autre chose. Preuve : trois vues aux mêmes angles que ces trois photos.

## 16 h 46 : refus du coordinateur, voir travail/refus_1646.md (deux defauts bloquants avant de rendre)

## Correcteur, 25/12, tours 8 à 17 (18 h 25)
- Fente : la réduction faisait onduler le bout de la lèvre (dents de scie). Remède : `bord_levre()`, baguette tracée sur l'arête exacte, qui recouvre le bout du volume moulé.
- Prise de main froissée, trois causes : le champ de la paroi saute à la profondeur -2,60 dès qu'on lui ajoute une hauteur (on déplace maintenant la paroi elle-même, `paroi_m`) ; congé plus étroit que les triangles (élargi, `montant_`) ; normales trop locales (moyennées à la taille d'une facette, `redresse`).
- Taches sombres du montant arrière : des sommets calés sur la ligne de la lèvre, qui n'existe pas là, sortaient de 2,4 mm. Garde ajoutée dans `coule_` : un sommet calé hors de la surface revient à sa place.
- HOLD « caché à 33 % » : erreur de mon outil, il comptait le centre vide du décalque. Corrigé dans `outils/coin.py`. Le liseré en cachait vraiment 12 à 23 % : arc descendu et réduit.
- Outils nouveaux : `outils/coin.py` (poste détaillé, rayons, croisements), `outils/extrait.py`, `travail/lance.py` (surface exacte vue sans Blender), `travail/c16.py` (écart des normales), `travail/c17.py` (sommets sortants).
- Retouches appliquées dans l'ordre : `travail/retouche1.py` à `retouche14.py`. Ne pas les rejouer.
