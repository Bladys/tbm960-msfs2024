# Module `empennage` : dérive, plan horizontal, gouvernes, cône de queue, quilles ventrales. Cible 60 000 triangles, maximum 70 000

Atlas `Q` ; surfaces peintes `fuselage_ext`, boudins `degivreur`. Rapport à lire en entier : `faits_empennage.txt` (conversion `F.de_empennage(bras, hauteur)`, à recaler sur les relevés ci-dessous) ; `faits_antennes.txt` (antennes NAV, détecteur de givre, perditances, feu de queue).

## 1. Dérive (groupe FUSELAGE), relevés [M] en (y ; a), axe de l'avion x = 0
- Bord d'attaque avec arête dorsale : 36,9/−277, 38,2/−286, 40,3/−295,7, 42,2/−301, 44,7/−305,5, 46,7/−308,6, 49,3/−311,6, puis droit 52,9/−315,8, 59,5/−322,5, 67,5/−330,9, 75,8/−339,6, 84,5/−348,8, 93,2/−357,5, 100,7/−366,1, saumon arrondi 102,8/−368,8, 103,65/−372, 104,0/−375,5 ; dessus 104,0/−386, 103,8/−400,7.
- Emplanture (x ≈ 3) : 32/−273, 31,1/−285, 30,3/−302,2, 28,9/−324,3, 27,9/−341, 27,5/−352,3, 26,4/−361,8. L'arête dorsale se raccorde au toit en congé.
- Profil NACA 63-A012 modifié ; épaisseurs 0,088 m au saumon, 0,142 à z 3,5, 0,168 vers z 3,0, 0,18 à 0,22 au pied.
- Boudin de dégivrage : bord arrière droit de 94,3/−362,6 à 43,0/−314,6 ; bout bas 47,1/−307,2, 45,9/−311,2, 43,1/−315,5 ; bout haut 96,1/−360,3 → 94,2/−363,5 ; en relief de 0,06 in, chambres suggérées, 13 vis affleurantes par côté derrière.
- Joint de l'arête dorsale : 43,2/−313,7, 40,2/−310,6, 37,3/−308, 34,4/−305,5, 30,6/−302,9, avec 6 vis et 3 rivets.
- **Antennes NAV** : une lame de chaque côté, bord 72,7/−342,6, 73,4/−346,2, 74,4/−353, 74/−366,6 (|x| ≈ 6), pied 71,8/−353,7 à 72,5/−358,2.
- **Détecteur de givre** à DROITE : bras 10,336, panneau rond Ø 177 mm à 6 vis dorées, sonde.

## 2. Direction (groupes QUEUE_DIRECTION, QUEUE_TAB_DIR, QUEUE_BIELLES_DIR)
- Bord de fuite droit : 104/−401 → 98/−398,8 → 86,8/−394,3 → 55,7/−381,6 → 41,9/−376,2 → 27,6/−370,5 ; bas 27,6/−370,5, 27,9/−359, 28,7/−347,3, 30,4/−345,2. Débord compensé (corne) : fente 104/−376,4 → 95,7/−371,6 → 95,2/−372,2 → 95,1/−387,1 → 93,5/−386,9 (vérifie la marche au droit de la charnière). Ligne de charnière : 93,1/−384,2, 80,3/−376, 66,4/−367, 53,2/−358,7, 38,5/−349,8, 29,8/−343,9.
- Tab : haut 55,5/−380 à 55,9/−374,4 ; ligne avant 55,9/−374,4 → 48,8/−371,3 → 38,5/−366,6 → 28,1/−362 ; ferrure vive à droite, ferrure blanche à deux embouts à rotule à gauche. Trappe ronde Ø 115 mm à DROITE seulement (bras 10,243, hauteur 3,084). Découpe de charnière visible, trois vis.
- Débattements `F.GOUVERNES` ; tab conjugué.

## 3. Plan horizontal (groupe FUSELAGE) et profondeurs (QUEUE_PROFONDEUR_G, _D liées, QUEUE_TAB_PROF_G, _D, bielles)
- Envergure 4,988 m (±98,2 in), cordes 1,186 m au centre et 0,795 au saumon, dièdre 6,5°, calage 0,5° ; bord d'attaque bras 10,031 à |y| 0,38 → 10,103 à 2,30 ; bord de fuite 11,189 à 0,11 → 10,904 à 2,442 ; plan des cordes z 2,20 au centre → 2,49 au saumon ; profil NACA 64-A415 modifié **retourné ou non : vérifie sur les photos**. Boudins (26 vis par moitié), corne |y| 2,28 à 2,494 avec son petit boudin, ligne de fente bras 10,764 à |y| 0,084 → 10,652 à 2,106, tab |y| 0,293 à 1,645, carénage de bielle sous la demi-envergure |y| 1,07 à 1,14 avec deux biellettes blanches, deux trappes rondes par côté, ferrures de charnière.
- **La place en hauteur doit tomber sur les photos** `kt_queue`, `pg_queue`, `hf_queue`, `dh_queue` : la conversion du rapport a 0,8 à 1,7 in d'erreur ; recale.
- Congé d'emplanture qui contourne le bord d'attaque, 9 vis ; trappe rectangulaire sur le dessus à droite.

## 4. Cône de queue et dessous
- De la peau (a −363,6, raccord exact avec `S.point(th, −363,6)`) au cul de l'avion bras 11,311 m (a −402) : cône composite, joint bras 10,325 à 10,335 ; facette arrière avec **feu rond** Ø 49 mm (bague Ø 52, verre Ø 40, barrettes de diodes, `FEUX`). `S` donne un prolongement jusqu'à a −404 : vérifie-le sur les photos.
- **Quilles ventrales** (deux, inclinées de 13°) : pied avant bras 8,075/|y| 0,163/z 1,242, bas avant 8,192/0,209/1,098, bas arrière 9,395/0,209/1,479, pied arrière 9,499/0,176/1,697 ; joint 9,077/1,556 → 9,131/1,398 (partie arrière démontable) ; un relevé [M] : bout avant −22,8/−283,4, bout arrière −8,5/−334,0, pied arrière 0,5/−328,8, |x| 8 à 12. Entre elles, porte de visite arrière avec six ouïes (2 × 3), couture avant à cinq vis, trous de purge.
- Trois perditances : une par profondeur, une à la direction (102,4/−400,9 → 102,5/−406,4).
- Logos « TBM 960 » de la dérive : peints plus tard, ne les fais pas.

## Règles
- Gouvernes : jeux réels (0,15 à 0,3 in), bords d'attaque ronds, pas de traversée à fond de course avec les tabs (`etats=gouvernes`).
- `LIGNES` : joints et rangées de rivets visibles (peu : l'empennage est collé).

## Photos à ouvrir
`W/fuselage/vues_fus/` : hf_queue, kt_queue, pg_queue, dh_queue, hf_arriere, pg_arriere. `W/fuselage/recherche/photos/vues/` : a980_tail.jpg, N90KJ_tail.jpg, g_queue.jpg, c_*.jpg. `W/fuselage/recherche/antennes/img/` : c_14_derive.jpg, c_14_queue.jpg, c_14_nav.jpg, c_961_derive.jpg, c_961_givre.jpg, c_n14nx_derive.jpg, c_n14nx_nav.jpg, c_bd_derive.jpg, c_jb_sousqueue.jpg, c_1569_sousqueue.jpg, c_980sa_queue.jpg, c_ols_queue.jpg. `W/fuselage/recherche/empennage/` : dossiers `dessins`, `photos`, `v` (planches). `W/fuselage/recherche/structure/img/` : aopa_980_3.jpg, aopa_960_01.jpg, tc1.png à tc4.png, usine_arriere_4000.jpg.
Comparer avec : `photos=hf_queue,kt_queue,pg_queue,dh_queue`, `gris=1` d'abord.
