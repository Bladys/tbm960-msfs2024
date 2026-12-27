# Module `phare` : le phare de roulage et d'atterrissage à diodes (tout en JAMBE, atlas T). Cible 14 000 triangles, maximum 17 000

C'est ce qui distingue le TBM 960 de 2024 : phare Whelen à diodes de la taille d'un PAR-36, porté par la partie fixe de la jambe, 49 mm à gauche de l'axe de l'avion. Il est au premier plan de toutes les vues de face.

## Pièces à faire
1. **PHARE_CORPS** : boîtier noir anodisé, arrière bombé à ailettes, presse-étoupe et deux fils. Glace centrée en `K.PHARE_T` = (1,82 ; 19,23 ; 4,62), normale dans le plan YZ inclinée de 12,6° sous Z : direction T (0 ; −0,218 ; 0,976). Rayon de la glace `K.PHARE_R[0]` = 2,17.
2. **PHARE_OPTIQUES** (`phare_optique`, `phare_fond`, `phare_diode`) : **huit optiques hexagonales** à facettes ou nervures concentriques, en trois rangées 3 / 2 / 3. Centres lus (X ; Y) à Z 4,63 : (0,86 ; 20,25) (1,80 ; 20,25) (2,76 ; 20,26) · (0,36 ; 19,34) (3,19 ; 19,34) · (0,81 ; 18,44) (1,71 ; 18,45) (2,66 ; 18,45) : pas de 0,95 in ; hexagones presque jointifs (à comparer à la photo pour l'orientation des pointes). Au centre de la rangée du milieu, le fond noir porte « WAT » (décor) ; en bas « FLYWAT.COM » en arc ou en ligne (décor).
   Quatre lamages ronds de vis dans la face : deux en haut, deux de part et d'autre du texte du bas.
3. **PHARE_GLACE** : glace mince presque plate (`phare_glace`), à 0,05 in devant les optiques : objet séparé (il sera rendu transparent), `ouvert` interdit : disque fermé de 0,06 in d'épaisseur.
4. **PHARE_JOINT** : double anneau de caoutchouc noir nervuré autour de la glace.
5. **PHARE_COLLIER** (`train_blanc`) : collier fendu blanc, bande large (environ 0,9 in de profondeur, rayon extérieur `K.PHARE_R[1]` = 2,40), fermé EN BAS par une vis horizontale à travers deux pattes repliées, écrou freiné ; lus de face : X −0,56 à 4,25, Y 17,14 à 22,14.
6. **PHARE_SUPPORT** (`train_blanc`) : équerre blanche : plaque verticale plaquée sur le flanc GAUCHE de la nervure du corps (`K.NERVURE_PHARE`, X > 0,21), tenue par deux boulons horizontaux transversaux (Y 17,92 et 16,40 ; Z 2,60 ; X −0,55 à +0,65), dessus à Y 18,4, bas à Y 16,05 ; bras horizontal vers la GAUCHE jusqu'à X 2,30 à Y 16,8, qui porte le collier par un boulon vertical à écrou nylstop en (1,96 ; 16,47 ; 3,06), trait de peinture rouge sur l'écrou.
7. **PHARE_BOULONS** (niv 1), **PHARE_FILS** : deux fils gainés qui descendent en boucle du boîtier vers la jambe et remontent le long du fût (colliers), boucles de fil visibles sur la photo de face.

## Règles
- Le phare ne touche pas le corps (r 1,82) ni l'oreille gauche. Train rentré, le bas du collier passe à 0,59 in au-dessus de la face extérieure de la trappe : ne dépasse pas le rayon 2,45 autour de l'axe du phare, et rien ne dépasse de plus de 0,12 in devant le plan de la glace.
- L'allumage : les optiques recevront une texture lumineuse. Garde les optiques et les diodes dans leur propre objet, avec des UV propres (projection de face, un seul îlot par optique).
- Expose dans le module `FAISCEAU = dict(o=K.PHARE_T, d=(0, -.218, .976))` : il servira à placer la lumière.

## Photos à ouvrir
`W/train/aopa/01_87uwb2.jpg` à `14_ldu591.jpg` (chercher les cadrages du phare), `W/train/vues/28kemb.jpg`, `3l95vt.jpg`, `W/bas/aopa2101.jpg`, `aopa2206.jpg`, `aopa2608.jpg`, `W/bas/xg_front.jpg`, `W/train/photos/1q3egj.jpg`, `2pcxxa.jpg`, `uyovuf.jpg`, `5c8auy.jpg`, `W/bas/n961_g.jpg`, `W/bas/z103.jpg`, `W/bas/lightplate.jpg` (support), `W/train_avant_pim/taxi/vled1.png`, `vled2.png`, `view0.png` à `view2.png`, `p001_150.png` (fiche du fabricant).
Comparer avec : `photos=28kemb,3l95vt,lksn93`, et une vue libre de face centrée sur la glace (`T=1 centre=1.82,19.23,4.62 dir=0,-.2,1 large=6`).
