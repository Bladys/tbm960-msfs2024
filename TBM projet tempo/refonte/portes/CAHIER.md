# Portes, escalier et trappes du TBM 960 : constat et cahier de reprise

T = H:/TBM 980/TBM 960/TBM projet tempo. Les images et les outils cités sont dans T/refonte/portes. « Fait N » renvoie à T/fuselage/faits_portes.txt.
Positions en mètres, portes fermées : x vers la gauche de l'avion, y vers le haut, z vers le nez. Teintes de 0 à 255. Triangles du niveau 0 (le plus détaillé).
Provenance : [O] document officiel, [M] mesuré, [P] photo, [V] vidéo, [E] estimé.

## L'essentiel
1. **Les formes, les places et les mouvements des portes sont justes.** Calées sur la photo du 960 F-HAHF, nos portes tombent à 10 pixels près sur 1 320 (pilote) et les trois crochets à 7 pixels près sur 1 540 (cabine) [M]. On ne redessine pas les portes.
2. **La porte pilote a reculé le 24/12 au soir.** La mise en place du poste détaillé a retiré une garniture et un cadre très proches du vrai 960, et mis à leur place une coque provisoire pleine de jours (cote_avant_apres_pilote.png). L'ancienne version est intacte dans T/avion/projet, et ses textures sont encore, à l'identique, dans le projet actuel [M]. **La remettre est le premier travail** ; l'essai sur image donne déjà, de l'extérieur, une porte très proche du vrai (essai_remise_pilote.png). Vu du siège, son raccord avec le poste neuf reste à modeler (essai_remise_dedans.png).
3. **La porte cabine est une bonne base** : noircir trois faces du carénage, boucher deux fentes, puis refaire la lèvre, les crochets et les coins bas.
4. **À plus de 7 m environ, le jeu montre le niveau 1, et ses jointures s'ouvrent** : c'est de là que viennent le trait clair et le petit triangle blanc de la capture (N1).
5. **Escalier, main courante, cadre cabine, porte du coffre, trappes de parc et d'oxygène sont bons** : on garde les formes.
6. L'écart avec le 930 vient surtout des **textures** : 0,58 pixel par mm sur les mécanismes, 0,36 sur les habillages, 0,01 sur la garniture pilote. Rugosité et relief sont en 2048, pas en 4096.

## a) Constats
### Porte pilote
- **P1. Cadre d'ouverture plein de jours** (v_tour_cadre_pilote.png ; état sain : v_tour_cadre_pilote_avant.png). Sur 1,9 m des 3,2 m de tour, le regard passe là où l'ancien cadre l'arrêtait [M, vu de 9 points]. Pire endroit : montant avant haut et montant oblique, 57 cm de long, 3 cm de large en moyenne (6,5 au plus). On voit le ciel, le plancher et l'apprêt vert, des vis et des lèvres de joint flottent, le bord arrière est en dents de scie. *Cause* : T/cockpit_d/integration/outils/cabine.py retire l'ancien cadre, ses gâches et ses vis, et COCKPIT_COQUE ne va pas jusqu'au joint. *Correction* : remettre l'ancien cadre (`cadre()`, `habillage()`, `gache()`, `details_cadre()` de T/avion/src/fuselage/pieces_fus_porte_pilote.py) et arrêter COCKPIT_COQUE à son bord intérieur.
- **P2. Garniture POR_013 loin du vrai** (cote_vrai960_porte_pilote.png, cote_930_4.png). Contour en ligne brisée qui laisse voir un coin noir en bas à l'arrière, visible aussi dans le jeu (z_user1_pilote.png) ; marche au milieu du bord arrière, facettes jusqu'à 21° ; ni piqûre, ni poignée de maintien. *Cause* : pièce provisoire. *Correction* : repartir de l'ancienne garniture (14 846 triangles), rangée sous le nom POR_013.
- **P3. Verrous cachés.** Les crochets dans leurs logements et la plaque noire à 4 vis existent toujours dans PORTE_PILOTE_MESH (v_pilote_nue.png), mais POR_013 les couvre et montre trois boîtes noires (v_pilote_chant.png). *Correction* : vraies découpes, boîtes supprimées.
- **P4. Teintes.** Haut 210,204,190 et bas 198,183,162 : deux crèmes. Vrai 960 : haut blanc, bas de la couleur sombre du bas de cabine (fait 84 [O], F-HAHF [P]). Notre bas de cabine est noir. Couleur à faire choisir.
- **P5. Texture de 256 pixels** pour les trois images de CKP_COQUE : ni grain ni couture possibles [M]. *Correction* : jeu H (voir b).
- **P6. Voyants des verrous** (z_voyants_pilote.png) : le repère rouge de POR_012_03 traverse la garniture sous sa fenêtre ; fenêtres à 8 pans ; vert à peine visible sur deux des quatre. *Correction* : trois fenêtres de 16 mm, une de 25 mm près du levier (fait 79 [E]), repère entièrement caché derrière.
- **P7. Reste noir dans la baie vitrée**, coin haut arrière : ancien encadrement dont l'ombre cuite vaut 0,12 [M]. Il disparaît avec P2.
- **P8. Inscriptions illisibles** : 18 lettres posées une par une ; « PULL » et « HOLD » sont blancs sur crème. *Correction* : reprendre les arcs rouges et blancs de TBM960_ETIQUETTES (fait 36 [O]).
- **P9. Joint clair percé par deux faces noires du chant** (z_joint_pilote.png) : 10 cm environ au montant oblique, vers (0,544 ; 0,650 ; -3,300), et 1,5 cm au milieu arrière, vers (0,648 ; 0,295 ; -3,698). *Cause* : chant et joint découpés à des endroits différents ; le défaut existait déjà avant le poste détaillé [M]. *Correction* : mêmes sections pour les deux (`d_tube()`, `caisson()`).
- **P10. Anneau bas arrière sombre**, sur la porte et sur le cadre : clair sur le vrai (fait 83 [P]). Il revient avec P1 et P2.
- **P11. Levier, bouton, tirette trop simples** ; la tirette est posée sur l'accoudoir au lieu d'être encastrée. Vrai levier : lame plate, face polie, corps noir, debout porte ouverte (faits 84 [O] et 85 [O]).

### Porte cabine et carénage
- **C1. Bande grise sous la pointe** que la porte emporte, et ses deux retours avant (cote_vrai960_porte_cabine.png, cote_930_9.png), noirs sur le vrai (fait 26 [P]). Sur la capture du jeu, la tache presque blanche (219,220,218) a la place et la forme du coin avant de cette bande, et rien de plus clair n'est à moins de 4 pixels, sauf la lèvre (z_user1_pointe2.png) : c'est le soleil sur une finition un peu métallique (explication supposée). *Cause* : finitions `gris_boitier` et `anodise_gris` de `coin_interieur()`, pieces_fus_karman.py ; même teinte dans la base et dans toutes les livrées [M]. *Correction* : changer la finition dans le script et recuire, plutôt que retoucher chaque image.
- **C2. Fente au bout du carénage fixe** (v_fixe.png) : la cloison noire `cloison_g()` ne touche pas la coque du bas ; on voit l'intérieur clair et l'apprêt vert. Ce sont les « facettes grises ». *Correction* : souder la cloison à la coque, noircir l'intérieur.
- **C3. Lèvre du bord trop claire et trop large** (z_levre.png, cote_vrai_chant_cabine.png) : teinte 171 contre environ 135 d'après F-HAHF [E] ; environ 15 mm sur les côtés contre 6 à 7 sur la vidéo d'un TBM 910 [V]. *Cause* : `lisere()`, une seule bande lisse. *Correction* : filet clair de 2 mm au bord de la peau (fait 45), joint gris moyen strié, profil arrondi. Ne pas copier la bande large du 930.
- **C4. Crochets plats** : sur le vrai, trois pièces épaisses, nickel ou or, de 30 × 80 mm (fait 24 [E]). *Correction* : crochets en C avec épaisseur, axe et découpe nette (`crochets()`, `supports_crochets()`).
- **C5. Coins bas et bande des crochets en tôles anguleuses**, avec entailles et jours (v_tour_cabine.png, vues 2, 3 et 5). *Correction* : un seul moulage continu à la place de `jupe()`, `bande_basse()` et du bas de `garniture_basse()`.
- **C6. Petites pièces du chant arrière trop grosses** (cote_vrai_chant_cabine.png). En prenant la pastille de 18 mm pour règle [E] : rondelle du goujon 24 mm au lieu de 17, disque brun 31 au lieu de 22, bague du pêne 29 au lieu de 16 ; écart goujon-pêne 152 mm au lieu d'environ 190 (`goujon()`, `ferrures_porte()`).
- **C7. Renfoncement de l'escalier** (z_trait.png) : bouchon, trait courbe et bossages seulement dessinés dans le relief ; fente de 8 cm × 2 à 3 mm dans le coin avant haut, l'habillage clair passe au travers (point blanc visible dans le jeu). *Correction* : modeler `fond_niche()`, fermer le coin. Le long trait clair du bord est un vrai liseré, à garder.
- **C8. Bandes rouges en marches d'escalier** de près : la peau des portes est sur OUVRANTS (0,58 px/mm), pas sur la texture du fuselage. *Correction* : peau extérieure des portes sur les textures du fuselage, à la même finesse.
- **C9. Levier intérieur droit** : une anse courbe à cadre poli et insert foncé sur l'image officielle (fait 41 [O]). *Correction* : refaire `poignee_int()` en gardant l'axe.
- **C10. Petites finitions** : hublot clair alors que celui de F-HAHF paraît bleu foncé (vitre à teinte variable, fait 41) ; tablette à chant de bois brun alors que F-HAHF montre un filet clair ; salissure autour de CLOSE DOOR à effacer (cote_930_8.png).

### Niveau 1, celui que l'on voit au-delà de 7 m environ
- **N1. Jointures ouvertes** (n1_jeu_cabine.png, n1_jeu_pilote.png, n1_ferme.png) [M]. Porte cabine ouverte, on voit le ciel entre la pointe et la bande, par le trou rond devenu un triangle, sous la lèvre et dans le coin du renfoncement ; trois de ces jours se reconnaissent sur la capture du jeu. Portes fermées : ciel par la charnière cabine et par le bord arrière de la vitre pilote, garniture crème par le joint avant de la porte pilote. *Cause* : `simplifie()` de T/avion/src/fuselage/niveaux.py réduit chaque pièce à part, sans tenir les bords communs. *Correction* : bloquer les sommets de bord, mettre un fond noir derrière chaque jointure, garder six côtés au trou rond.

### Le reste
- **R1. Bon niveau, à garder** : escalier, main courante, cadre, seuil et charnière cabine (v_cabine_cadre.png, v_tour_cadre_cabine.png), porte et baie du coffre (v_soute.png), trappe et prise de parc, poignées extérieures (v_ferme.png), trappe d'oxygène (v_oxygene.png). Seul défaut vu : bout de garniture en escalier au montant arrière cabine (vue 12).
- **R2.** Le modèle détaillé ne s'affiche qu'à moins de 7 m environ [E]. Au-delà, les silhouettes du niveau 1 tiennent (v_niveau1.png), pas ses jointures (N1). Les teintes se voient de partout, les triangles ajoutés seulement de près.
- **R3. Pas des défauts** : la pointe noire au-dessus de la porte (fait 26), les antennes blanches sous le ventre, la tablette devant la vitre pilote.

### Faces à repeindre (base, et livrées BLANC_NEUTRE, NOIR_INTEGRAL, RAYSTUDIO_N530VX ; les cinq premières ont la même teinte partout [M])
| Face | Pièce, matière | Centre (x ; y ; z) | Surface | Aujourd'hui | À mettre |
|---|---|---|---|---|---|
| Bande sous le bord de la porte | PORTE_CABINE_MESH, FUSELAGE_AR | 0,584 ; -0,489 ; -5,348 | 962 cm², 92 tri. | 97,99,101 | noir 30,30,30 |
| Retour avant | idem | 0,636 ; -0,438 ; -5,020 | 278 cm², 152 tri. | 97,99,101 | noir 30,30,30 |
| Nervure avant | idem | 0,700 ; -0,542 ; -5,063 | 189 cm², 56 tri. | 108,111,123, métal 0,5 | noir, métal 0 |
| Intérieur du carénage fixe | FUSELAGE_MESH | 0,603 ; -0,572 ; -5,105 | 937 cm², 122 tri. | 213,213,211 | noir 30,30,30 |
| Intérieur du carénage fixe, apprêt | FUSELAGE_MESH | 0,499 ; -0,552 ; -5,097 | 635 cm², 65 tri. | 146,172,149 | noir 30,30,30 |
| Lèvre de la porte cabine | PORTE_CABINE_MESH, OUVRANTS | tout le tour | non mesurée | 171,171,168 | gris moyen, environ 135 |
| Anneaux bas arrière pilote | POR_013 et COCKPIT_COQUE | 0,566 ; -0,064 ; -3,584 | non mesurée | environ 26 | gris clair, grille sombre |

## b) Pièces
H = nouveau jeu « habillages des portes » ; M = nouveau jeu « mécanismes, chants, cadres, escalier ». Chaque jeu a couleur, rugosité-métal-ombre et relief, tous en 4096 ; environ 64 Mo de mémoire vidéo par jeu [E]. Finesse attendue : 1,6 pixel par mm environ [E], plus un grain répété pour le cuir et la peinture.
| Pièce | Action | Aujourd'hui | Visé | Matière et jeu |
|---|---|---|---|---|
| PORTE_CABINE_MESH | retoucher | 41 781 | 47 000 | peau sur les textures du fuselage ; chant laque noire, lèvre caoutchouc strié (M) ; haut clair, bas noir grainé (H) |
| PC_CROCHETS | refaire | 2 136 | 4 500 | acier nickelé, attaches dorées (M) |
| PC_LEVIER_INT, PC_BOUTON_INT | refaire | 648 | 2 600 | cadre poli, insert foncé (H) |
| PC_PENE_AR, PC_PENE_AV | retoucher | 288 | 1 200 | acier poli, bague dorée (M) |
| PC_LEVIER_EXT, PC_REPERES, PC_VOYANTS_VERRE, VITRE_HUBLOT_F3 | garder | 2 344 | 2 344 | inchangé |
| VERIN_CAB_* (4), câbles (2) | retoucher | 1 644 | 3 000 | embouts à rotule, tige chromée (M) |
| ESCALIER, ESC_MARCHE_BAS, ESC_MARCHE_MI, ESC_BARRES | garder | 23 614 | 24 000 | alu poli, marches noires rainurées (M) |
| RAMPE, RAMPE_BIELLE, RAMPE_BARRE | garder | 4 844 | 4 844 | tube poli, pivots laiton (M) |
| Cadre et seuil cabine (dans FUSELAGE_MESH) | garder | 22 630 | 22 630 | joint à lèvres, seuil poli (M) |
| Cloison du carénage fixe | créer | 0 | 300 | composite noir |
| PORTE_PILOTE_MESH | retoucher | 12 732 | 14 000 | chant noir, joint clair, attaches dorées (M) |
| PP_LEVIER_EXT, PP_PENE_*, PP_PHARE_*, VITRE_PILOTE, cordon | garder | 2 846 | 2 846 | inchangé |
| POR_013 | refaire (base : l'ancienne) | 8 622 | 20 000 | haut blanc, bas foncé grainé, piqûres (H) |
| POR_010, POR_011, POR_012_01 à 04 | refaire | 726 | 2 500 | lame polie, corps noir, voyants (H) |
| GAU_034 (sortie d'air de la porte pilote) | garder | 706 | 706 | elle remplace la sortie d'air fixe de l'ancienne garniture |
| Cadre pilote (dans FUSELAGE_MESH) | refaire (base : l'ancien) | 8 308 | 20 000 | bande noire à rivets, plaques dorées à 4 vis (M) ; habillage blanc et noir (H) ; raccord au poste compris |
| MP_HAUT, MP_BAS (marchepied) | retoucher | 9 028 | 11 000 | bras évidés polis, goupilles dorées (M) |
| PORTE_SOUTE, SOUTE_* | garder | 12 246 | 12 246 | OUVRANTS, relief à passer en 4096 |
| Baie du coffre (dans FUSELAGE_MESH) | garder | 27 489 | 27 489 | idem |
| GPU_TRAPPE, GPU_LOQUET, GPU_GACHETTE, prise de parc | garder | 5 012 | 5 012 | idem |
| KARMAN_PORTE_OXY (trappe d'oxygène) | garder | 1 093 | 1 093 | inchangé |

Total : 188 737 aujourd'hui, environ 229 300 visés, soit +5,5 % sur FUSELAGE et COCKPIT réunis. Niveau 1 : environ 2 000 triangles de plus pour tenir les bords [E] ; niveaux 2 à 4 inchangés.

## c) Ce que le vrai 960 montre et que nous n'avons pas
1. Plaques dorées à 4 vis du montant oblique (fait 80, n330kt_XF_grand.jpg), poignée de maintien (79, F-HAHF), arcs PULL & TURN et HOLD TO UNLOCK (36), anneaux clairs (83) : **perdus le 24/12, présents dans l'ancienne version**.
2. Plaque argentée en bas de la porte pilote et tirette chromée encastrée (84). Anneau de caoutchouc alvéolé du montant avant (n330kt_XF_grand.jpg) : le nôtre est lisse.
3. Crochets épais (24), filet brillant au bord de la peau (45), levier cabine courbe à insert (41), marchepied à bras évidés et goupilles dorées (87, 90).

Comparaisons au même angle, nous à gauche : cote_930_2.png, cote_930_4.png, cote_930_8.png, cote_930_9.png.

| Détail vu sur le 930 | Vrai 960 | Nous |
|---|---|---|
| Joint large perforé (930_9) | filet clair et joint fin (45) ; perforation non vérifiée | bande lisse trop claire |
| Vis de chant tous les 10 à 15 cm | oui, petites et claires (45) | oui, un peu petites |
| Trois crochets dans leurs découpes | oui (24, 40) | plaques plates |
| Renfoncement moulé, bossages, bouchon ; sangle à deux vis | oui (40) ; sangle non vue | dessinés, pas modelés |
| Plaque de mécanisme, poulies cuivrées (930_8) | anneau clair sur plaque noire (F-HAHF), poulies (48) | oui ; bague avant dorée au lieu de claire |
| Vérins, équerres, câbles, charnière piano, gouttière | oui (13, 18, 19, 21, 45) | oui, embouts simples |
| Cinq pastilles rayées vertes ou rouges | oui (31, 32, 39) | oui, lisibles de près |
| Dessous de pointe noir, trous ronds (930_9) | noir, un trou vu à l'avant (26) | faces claires, deux trous |
| Joint tubulaire clair, attaches dorées (930_2) | oui, une dizaine (82) | oui, mais joint percé (P9) |
| Fenêtres de verrou, plaque à 4 vis | oui (80, F-HAHF) | cachées (P3) |
| Autocollant HANDLE HERE, textes rouges (930_4) | non vu ; arcs à la place (36) | lettres illisibles (P8) |
| Accoudoir ondulé, vide-poche, sortie d'air, fente d'air | oui, accoudoir piqué (79, 84) | formes justes, sans piqûre |
| Charnières en col de cygne, cordon vert | oui (75, 76, 82) | oui, bon |

**Le vrai 960 a, et le 930 ne montre pas** : arcs rouges et blancs (36), plaques dorées triangulaires (80), anneau alvéolé (n330kt_XF_grand.jpg), marchepied redessiné (87, 90), bouton CLOSE DOOR et demi-anneau (43), hublot à touche noire (41), contremarche à trois trous, tringle de rampe à pivots laiton (67), seuil poli (62). Les cinq derniers sont déjà bons chez nous.
Non vérifiés sur le 960, donc à ne pas ajouter : poche à cartes, velcro et fente oblongue de 930_8.

## d) Mécanismes à préserver (noms exacts ; les changer casserait le jeu)
- **PORTE_CABINE** (6,67 s) : PORTE_CABINE et ses enfants PC_BOUTON_INT, PC_CROCHETS, PC_LEVIER_EXT, PC_LEVIER_INT, PC_PENE_AR, PC_PENE_AV, PC_REPERES, VERIN_CAB_AR_CORPS, VERIN_CAB_AV_TIGE ; côté fixe VERIN_CAB_AR_TIGE, VERIN_CAB_AV_CORPS ; ESCALIER > ESC_MARCHE_BAS et ESC_MARCHE_MI > ESC_BARRES ; RAMPE > RAMPE_BIELLE ; RAMPE_BARRE ; os CABLE_CAB_AR_A, CABLE_CAB_AR_B, CABLE_CAB_AV_A, CABLE_CAB_AV_B.
- **PORTE_PILOTE** (5,33 s) : PORTE_PILOTE et ses enfants PP_BOUTON et PP_LEVIER_INT (vides mais animés), PP_LEVIER_EXT, PP_PENE_AR, PP_PENE_AV, PP_PENE_BAS, PP_PENE_HAUT, LUM_FEU_GIVRE, PP_PHARE_DIODES, PP_PHARE_VERRE, VITRE_PILOTE ; MP_HAUT > MP_BAS ; os PP_CORDON_A, PP_CORDON_B.
- **PORTE_COFFRE** (3,33 s) : PORTE_SOUTE, SOUTE_GACHETTE_AR et _AV, SOUTE_LOQUET_AR et _AV, SOUTE_PENE_AR et _AV, SOUTE_VERIN_CORPS, SOUTE_VERIN_TIGE. **TRAPPE_GPU** (2 s) : GPU_TRAPPE, GPU_GACHETTE, GPU_LOQUET. **TRAPPE_OXYGENE** (2 s) : KARMAN_PORTE_OXY.
- **COCKPIT** : POR_013 (5,33 s) et ses enfants POR_010, POR_011 (animations POR_011 et POR_011_TRANSLATION), POR_012_01 à POR_012_04, GAU_034_CADRE > GAU_034 (animations GAU_034 et GAU_034_ROTATION2, sortie d'air réglable). **TABLETTE** : TAB_PORTE (5,33 s) > TAB_SUPPORT, TAB_GRIFFES, TAB_CORPS.
- T/cockpit_d/integration/outils/porte.py recopie la courbe de PORTE_PILOTE sur POR_013 : garder le même axe. Le levier POR_011 se tire puis tourne quand la porte s'ouvre (T/cockpit_d/comportements/outils/ecrit_commandes.py, lignes 290 à 300) : garder son axe et ses positions nommées.
- **Clics** : PORTE_CABINE_MESH, ESCALIER_MESH, PORTE_PILOTE_MESH, PORTE_SOUTE_MESH, GPU_TRAPPE_MESH, POR_010, POR_011, GAU_034 ; GRAVURES_POR_013 vise POR_013.

## e) Ordre de travail
0. **Faire choisir la couleur du bas de porte et de poste** : noir, comme F-HAHF et comme notre cabine, ou crème comme le poste actuel. Tout le point 1 en dépend : l'ancienne garniture est noire en bas.
1. Remettre l'ancien cadre et l'ancienne porte pilote : ne plus les retirer dans cabine.py, ranger garniture, bouton, levier et voyants sous POR_013, POR_010, POR_011 et POR_012, couper COCKPIT_COQUE au bord. À faire avec la zone poste, qui possède ces fichiers. Aucune texture nouvelle si le bas reste noir. À régler :
   - raccord à modeler en trois endroits : coin de la casquette, pied avant près du marchepied, seuil le long du siège (essai_remise_dedans.png ; une partie des jours vient de ma découpe d'essai) ;
   - la sortie d'air fixe de l'ancienne garniture est au même endroit que GAU_034 : la retirer ;
   - le bas de la garniture entre de 15 mm au plus dans le coussin pilote SIE_005_01_ASSISE, sur environ 260 cm² : à voir avec la zone sièges ;
   - griffes de la tablette (TAB_GRIFFES) à régler de nouveau sur la garniture. Aucun autre choc mesuré, porte fermée puis à moitié ouverte ; pas contrôlé à 100 %.
2. Repeindre les faces du tableau, fermer C2 et C7, corriger P9, tenir les bords du niveau 1 (N1) : petites retouches, effet visible tout de suite dans le jeu.
3. Porte cabine : lèvre, crochets, coins bas, tailles du chant, renfoncement, levier.
4. Finitions pilote : plaque argentée, tirette encastrée, marchepied à bras évidés, anneau alvéolé.
5. Jeux H et M en 4096, peau des portes sur les textures du fuselage (à caler avec la zone fuselage), puis niveaux 1 à 4.

### À vérifier après chaque étape
- `v_tour.py` et `v_tour_cadre.py` (pilote, puis cabine) : ni ciel ni vert entre joint et garniture ; `q_jours.py` : zéro mètre de jour nouveau. `q_niveau1.py` (jeu_cabine, jeu_pilote, ferme) : aucun repère rouge sur les portes. `v_avant_apres.py`, `v_vrai_cabine.py`, `vues_930.py 8 9 4 2` : mêmes angles que les photos.
- `q_arbre.py` : mêmes noms, mêmes durées, avant et après. `v_remise.py chocs` à 0, 50 et 100 % d'ouverture.
- Dans le jeu, à 3 m puis à 8 m, livrée noire puis base, au soleil et à l'ombre. Rien n'a été essayé dans le jeu pour ce cahier : tout vient de rendus, de mesures sur les fichiers et de la capture user_1.
- Vu en passant, pour les zones fuselage et poste : apprêt vert visible au coin bas du pare-brise droit, et ciel au même endroit au niveau 1 (n1_jeu_pilote.png, repère 1).
