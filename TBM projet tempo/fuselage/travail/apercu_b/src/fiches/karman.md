# Module `karman` : raccords d'aile, emplanture sans l'aile, porte à oxygène, ventre entre les ailes. Cible 36 000 triangles, maximum 45 000

Atlas `B` (extérieur), `D` pour les ferrures. Rapport : `faits_empennage.txt` faits 48 et 61 à 84 (tout le raccord d'aile, avec cotes) ; `faits_structure.txt` faits 99 et 100 (vis) ; `faits_trappes.txt` fait 51. Conversion `F.de_empennage(bras, z)` (le rapport donne |y| en mètres pour |x|) : recale-la sur le bord supérieur relevé `F.KARMAN_HAUT` (a, y), qui prime.

L'aile n'est pas modélisée. Le fuselage doit donc montrer proprement son emplanture : la peau nue avec ses ferrures, et par-dessus les carénages, fermés côté aile par une nervure. Dans la visionneuse on pourra cacher les carénages et voir les attaches.

## 1. Carénages (objets séparés gauche et droite : bande supérieure avant, nez, milieu, queue, dessous)
- Bord supérieur sur le flanc : `F.KARMAN_HAUT`, identique des deux côtés ; épaisseur visible 0,06 in, appliqué sur la peau (d 0,01 à 0,07) avec un petit joint. Nez arrondi devant le bord d'attaque de l'aile (bras 4,267), queue en bec qui finit en pointe arrondie à a −234,6.
- Bord libre côté aile à |x| ≈ 29,5 à 31,1 (0,75 à 0,79 m), qui suivait l'aile : profil d'emplanture faits 75 à 78. Dessous : bord intérieur, fait 69 (la peau du ventre passe sans interruption entre les deux carénages), rangée de vis quelques centimètres en dehors, joint en zigzag à bras 5,54, détails du fait 70, capot blanc sous le volet.
- **Vis** : liste gauche fait 63 (17 vis et paires), droite fait 64 ; joints transversaux fait 65 (doubles colonnes à bras 5,546 et 6,097). Relevés [M] à gauche : (22,62 ; −19,10 ; −124,60), (24,65 ; −14,45 ; −128,76), (25,22 ; −12,04 ; −135,14), (25,27 ; −11,69 ; −142,04), (25,29 ; −11,53 ; −148,63).
- Formes galbées, continues, sans facettes : construis une surface par sections transversales (bord haut, renflement, bord d'aile, dessous) en suivant S, puis épaissis-la. Finition `fuselage_ext`.

## 2. Coin arrière gauche porté par la porte de cabine (groupe PORTE_CABINE, objets `KARMAN_COIN_…`)
- La pièce derrière la double colonne de vis (a −195,9, soit bras 6,09) jusqu'à la pointe : ligne haute y −10,55 à a −196,3 → −13,75 à a −218,5 → pointe −18,0 à a −232,6. Coin creux, ouvert dessous, nervure plate à l'avant, deuxième nervure à 62 % de la longueur, lèvre basse à 6 fixations claires, dedans sombre, un trou de purge rond. Vis : faits 28 de `faits_portes.txt`. Ligne de coupe avec la partie fixe : fait 27 de `faits_portes.txt`. Le carénage sous le seuil reste au fuselage.
- Porte ouverte (`etat=cabine:1`), il monte avec elle : compare à `ho_cabine`, `dh_cabine`, `W/fuselage/recherche/portes/hahf_portes.jpg`. Il ne doit pas traverser la peau ni la partie fixe pendant le mouvement.

## 3. Droite : queue fixe avec **porte à oxygène** (groupe KARMAN_PORTE_OXY, clé `oxygene`)
- Bord avant bras 6,223, arrière 6,375 à 6,386, z 1,10 à 1,217, serrure ronde bras 6,297 ; placard « OXYGEN SERVICE POINT / USE NO LUBRICANTS » (n° 29). S'ouvre de 100° (charnière en haut ou à l'avant : non trouvée, choisis en haut et dis-le). Dedans : tête de bouteille verte, robinet de remplissage, manomètre 0–2000 psi, placard 28 (tableau pression / température, manuel page pdf 912).

## 4. Emplanture nue sous les carénages (groupe FUSELAGE)
- **Quatre ferrures d'attache** des longerons (deux par côté) : avant bras 4,708 à 4,835, centre 4,772 ; arrière 5,324 à 5,420, centre 5,372 ; |x| ≈ 27,6, chapes jaunâtres (cadmium) à deux yeux, fonderie avec congés, boulons, hauteur 0,33 à 0,36 m.
- Rails de fixation des carénages avec pattes (faits 81, 82), petits trous et plaques (fait 83), aile horizontale entre les attaches, passages de câbles, tuyaux de carburant et d'air bouchés, tresses de masse.
- **Nervure de fermeture** à |x| = `F.X_NERVURE` (29,6) : tôle au profil d'emplanture (`F.PROFIL_EMPLANTURE`, faits 75 à 78 ; calage 2°, profil 16 %), bord tombé, trous d'allègement, les ferrures passent au travers ; elle ferme le carénage : aucun vide visible de dehors.

## 5. Ventre entre les ailes et panneaux du ventre
- La peau est faite. Ajoute les trappes de visite et bouchons vus sur les photos de ventre (vis réelles, joints en `LIGNES`), sans toucher aux antennes du module `equipements`.

## Photos à ouvrir
`W/fuselage/vues_fus/` : kt_karman, pg_karman, us_avant, us_arriere, ho_cabine. `W/fuselage/recherche/photos/vues/` : emplanture_g.png, sans_ailes.png, bas_fuselage.png, bas1.jpg à bas4.jpg, a980_mid.jpg, N90KJ_mid.jpg. `W/fuselage/recherche/structure/img/` : usine_profil_4000.jpg, usine_fuselage.png, usine_fal_4000.jpg, alamy_7RN.jpg, alamy_7T1.jpg, alamy_7TC.jpg, aopa_980_1.jpg, aopa_960_02.jpg. `W/fuselage/recherche/videos/stills/` : z_2Zks_fairing.jpg, z_ClVD3_fair.jpg, z_I0Ok2_oxy.jpg, sh_belly.jpg. `W/fuselage/recherche/antennes/img/` : c_980f_emplanture.jpg, c_ebace_bas.jpg. `W/fuselage/recherche/trappes/ph/` : 850_belly1.jpg, 850_belly2.jpg. `W/fuselage/recherche/empennage/` : dossier `v` (planches).
Comparer avec : `photos=kt_karman,pg_karman,hf_cabine,kt_cabine` ; `us_avant,us_arriere` pour l'emplanture nue (`cache=KARMAN_CARENAGE`).
