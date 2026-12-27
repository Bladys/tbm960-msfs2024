# Rapport de la zone « Le bord d'attaque, les boudins, le radar, les équipements, les grandes peaux et le raccord au fuselage (seconde passe) » (agent a381544d)

## fichiers
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_equipement.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/dessins_aile_equipement.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/cotes_aile.py

## controle
module peau         35417 triangles (budget 37500)
RESULTAT : conforme
module equipement   16484 triangles (budget 16500)
RESULTAT : conforme

## fait
- 1. Défaut 2 (marche trouée) : AILE_MARCHE est tirée des faces mêmes de l'extrados, .030 in au-dessus. Tirs verticaux au pas de .25 in : 3085 points, 0 où la peau dépasse, garde .0301 à .0313 in. Au début de la passe : 0 point aussi, garde .0261 à .0509 ; le trou vu par le critique venait d'un état de 15 h 19 à 15 h 43. 523 -> 354 triangles. Même contrôle sur toutes les pièces posées, des deux côtés : il ne reste sous la peau que des bords enterrés exprès (chiffres dans ecarts_mesures).
- 2. Défaut 11 (radôme à pans) : 48 -> 64 segments, 24 anneaux serrés au nez, normales lissées, EQ_RADOME 1440 -> 3712 triangles ; plus de cassure sur la silhouette. Finition satinée (rugosité .36) -> brillante (.21), d'après les reflets nets de F-HEGM et F-HAHF.
- 3. Défaut 18 : vis de boudin avec coupelle concave à 20 côtés et tête à 12 pans, 56 triangles par vis, teintes tirées des photos (coupelle grise d'albédo .21, tête en métal un peu doré). Trappes rondes : cercle visible 36 -> 72 segments, vis à 12 pans de 9,4 mm en métal nu (elles étaient blanches, à 7 pans). Fente par où l'on voyait le boudin en rasant : 6 px -> 0. Vis de boudin 6536 -> 9632 triangles, vis de trappes 3311 -> 4214.
- 4. Défaut 12 (purges plates) : saillie .105 -> .30 in, bride sombre de 2.20 in de diamètre, tête de laiton de 1.22 in à deux méplats, percée, 8 vis. Le critique a raison sur l'aplat, mais pas sur la tête hexagonale ni sur .4 à .5 in : les photos retro3 et Daher montrent deux méplats et .26 à .29 in.
- 5. Défaut 19 (panneau fixe) : avant, rien. Maintenant AILE_PANNEAU_FIXE : bourrelet de .036 in au bord avant (x 196.4 à 199.5, a -163.9 à -163.45, mesuré sur DGA1372) puis au bord extérieur jusqu'au coin de l'aileron (200.1 ; -166.9), avec un trait sombre de .03 in.
- 6. Défaut 20 (logement du déporteur) : AILE_FOND_SPOILER, AILE_JOUE_SPOILER_I, AILE_JOUE_SPOILER_E et AILE_LEVRE_SPOILER passent du blanc à soute_gris (albédo .21), la même finition que COMMANDE_FOND, le fond réellement vu, livré gris par sa zone à 17 h 53. Au rendu, le logement est entièrement gris.
- 7a. Reste de première passe, palette de décrochage (aile droite) : fente .34 x 1.15 in en long -> 1.02 x .38 in en travers, lame de .86 in, saillie .5 in, d'après N961PG et F-HAHF.
- 7b. Reste de première passe, radar : vis latérales de la queue .46 in plates -> .59 in à coupelle ; vis près des oreilles .30 in claires -> .37 in en métal sombre. Mastic gris foncé partout -> gris moyen (albédo .25) jusqu'à 1.0 in derrière la fente de la queue, trait noir au-delà. Couture brisée entre capot et oreilles (écarts d'environ .03 in) -> pli arrondi régulier. Filet du capot .034 -> .018 in de relief. Épine du mastic au coin de la queue supprimée, couture capot/corps nette.
- 7c. Autres restes : pied de cloison, 55 -> 9 points enterrés (max .056 -> .031 in) ; trait autour de AILE_PEAU_RADAR supprimé ; trois étiquettes sous l'aile sans preuve photo retirées (purge, amarrage, pitot).
- 8. Dernier regard de près, aile gauche et aile droite : pitot affiné (tube 480 -> 720 triangles, vis à 12 pans), karman dessus et dessous sans trou. Un nouveau contrôle à pas fin, dosfin.py, a trouvé des parois de creux à l'envers, que le jeu ne dessinerait pas et que perce.py ne voit pas (il tire environ tous les .19 in). Rayons vus de dos : vis du radôme 1416 -> 0, vis de la queue 1116 -> 0, purges 253 -> 0, vis de la palette 153 -> 0. Les croix des vis de la queue et de la palette laissaient aussi voir la surface claire du dessous ; leur fond est maintenant sombre. perce.py au neutre : 0 pièce de dos à gauche et à droite.
- (a) Cinq lignes de cotes_aile.py mises d'accord (RADAR, PITOT, OAT, MISE_A_L_AIR, AMARRAGE). Aucun autre module ne lisait les anciennes valeurs ; mes pièces lisent ces cotes.
- (b) Plaque (190,0 ; -139,4) non déplacée : la seconde photo ne confirme pas. RIAT donne x 189.6 à 190.0 et a -138.8 à -139.4, D-FBNV ne la met pas plus à l'extérieur ; seule F-HEGM, vue à 1,3 degré de rasance, donne 1 à 1.2 in.
- (c) Pitot non déplacé : D-FBNV (149.2 ; -166.0) et RIAT 700A (149.7 ; -166.5) contredisent N850BN (149.5 ; -164.7).
- (d) Reconstruction avec le nouveau tolerie.py : 0 objet déplacé sur 45 (peau) et 0 sur 41 (équipement), à 1e-4 in près.
- (e) Verre des feux : noté, rien changé.
- Livraison dans reunion/modules/, copies vérifiées identiques : mod_peau (.blend, .json) construit à 17 h 59, mod_equipement (.blend, .json) construit à 18 h 30.

## ecarts_mesures
- Pitot, modèle (149.2 ; -166.2) : écart en x 0 / +.5 / +.3 in et en a +.2 / -.3 / +1.5 in selon D-FBNV, RIAT, N850BN.
- Plaque (190,0 ; -139,4) : RIAT à .4 in près en x et .6 in en a ; F-HEGM 1 à 1.2 in.
- Queue du radar sur F-HEGM : la fente, la vis et la fin du mastic sont toutes décalées d'environ .34 in dans l'image par rapport à la photo ; entre elles, l'écart est de .04 in ou moins.
- Vis du radar sur F-HEGM : vis de queue .59 in sur la photo comme dans le modèle ; vis d'oreille .37 à .385 in contre .37 ; distance de cette vis au bord de l'oreille juste à .02 in près.
- Mastic du radar : .29 fois la peinture sur F-HEGM ; albédo du modèle .31 fois celui de la peinture.
- Palette : trait noir .8 à 1.1 in sur photo contre 1.02 ; lame environ .9 in contre .86 ; précision d'environ .12 in.
- Panneau fixe : à .1 in près sur DGA1372. Ferrure d'amarrage : à .5 in près. Saillie de purge : .30 in contre .26 à .29 in mesurés sur photo.
- Coupelle de boudin par rapport à la peinture : .17 à .37 sur photos, .26 en albédo dans le modèle.
- Trait autour des plaques : environ .05 in sur N101NX contre .024 in. Fente entre corps et queue du radar : environ .06 in, beige-brun, sur F-HEGM contre .03 in, sombre.
- Raccord au karman : marche de .031 in au plus. Pied du mastic du collier : x 183.62 à 183.72 contre 183.64 à 183.67 lus sur F-HEGM.
- Points encore sous la peau (pas de .25 in) : AILE_CLOISON_PIED 9 sur 319 (max .031), AILE_PANNEAU_FIXE 22 sur 147 (.004), EQ_RADAR_COLLIER 9 sur 1033 (.126), EQ_RADAR_CORPS 8 sur 2055 (.062), EQ_RADAR_QUEUE 13 sur 827 (.064), EQ_RADAR_MASTIC 6 sur 170 (.0046), EQ_SONDE_EMBASE 1 sur 206 (.0067), EQ_PALETTE_PLATINE 1 sur 11 (.025), AILE_PLAQUES 1 sur 8101 (.0003). Ce sont des bords enterrés.

## croisements_restants
- croise.py, 46 états : 37 paires à gauche (38 en fin de première passe), 29 à droite (30).
- Voulus dans ma zone, 24 à gauche et 16 à droite : bouchon, embase, prise de terre et placard dans l'extrados ; purges, pitot, amarrage et embase de sonde dans l'intrados ; mise à l'air libre vissée sur sa plaque ; corps, queue, collier, mastic, liseré et vis du radar enfoncés dans les peaux ; platine et fond de fente de la palette sur le bord d'attaque et le boudin 3D.
- AILE_LONGERON_AR avec PUITS_BOSSAGE : 334 couples, boîte [39.7, -22.8, -167.4] à [54.7, -15.2, -166.6]. Aussi avec PUITS_COLLIERS (109), PUITS_RAIDISSEURS (92), PUITS_TRANCHEE (27) et PUITS_NERVURES (15). Autre zone, non corrigé.
- AILE_LONGERON_SEMELLES avec PUITS_TRANCHEE (9 couples) et AILE_BORD_TRAIN avec PUITS_TRANCHEE (8 couples). Autre zone, non corrigé.
- AILE_EXTRADOS (120 couples) et AILE_INTRADOS (107) avec SAUMON_JOINTS : joints posés dans la peau.
- AILE_NERVURE_E et AILE_PAROI_E avec COMMANDE_PASSE_CABLES et COMMANDE_CABLES : passages de câbles à travers la tôle.

## douteux
- Rien n'a été vu dans le jeu ni dans une construction complète : seulement des aperçus bruts, où les lignes peintes (LIGNES : joints de tôle, contour du panneau fixe) n'apparaissent pas.
- mod_peau livré à 17 h 59 ne contient pas une modification faite par une autre personne dans pieces_aile_peau.py à 18 h 33 (voir demandes).
- Pitot : profondeur de 90 mm (92 mm sur deux 960, mais 75 à 80 mm sur 700A, 850 et 940) ; contour de l'embase et ses deux vis estimés ; place contredite par N850BN.
- Plaque (190,0 ; -139,4) : contredite par F-HEGM. Absence de plaque sous la queue du radar : une seule photo (N850BN).
- Radar : la vis intérieure près de l'oreille (x 172,1) est placée par symétrie, aucune photo ne la montre. Le trait noir de la queue repose sur F-HEGM et sur N850BN, qui est floue. Le relief du filet du capot reste estimé.
- Radar, à 5 in de cadre ou moins : bord du mastic irrégulier d'environ .02 in près de la queue et petit pli de .3 à .7 in sur le corps vers (173.15 ; -6.43 ; -138.9).
- Panneau fixe : hauteur du bourrelet (.036 in) estimée. Amarrage à .5 in près. Bouts du pied de cloison estimés.
- Brillant du radôme choisi à l'oeil. Teintes des vis jugées sur des rapports de luminance ; au rendu de studio la coupelle reste plus claire que sur photo (.48 à .51 fois la peinture).
- Trait de plaque et fente de la queue plus fins que sur certaines photos, laissés tels quels.
- Vis de la prise de terre et de la sonde restées à 8 pans : il ne reste que 16 triangles au budget de l'équipement. Les trous de peau sous les plaques sont restés à 36 côtés, cachés.
- Vues de dos restantes en rasant, sans effet attendu : pastilles du radôme (101 rayons sur 38025) et coupelles de boudin (29 à 31 sur 77800).
- croise.py ne compare pas les pièces d'un même module.

## demandes
- Zone gauchissement : AILERON_CARTER_VIS, vers (205.2 ; -3.4 ; -176.6), et AILERON_TRAPPE_VIS, vers (202.0 ; -4.1 ; -169.9), ont les deux défauts que j'avais : parois de la croix à l'envers et fond caché sous la peau de l'aileron. Remède : fonctions tete() et vis_plate() de pieces_aile_equipement.py.
- Zone du puits et des portes : PORTE_BASSE_VIS a ses parois de croix à l'envers, vers (82.4 ; -50.1 ; -163.8). Des rivets de PUITS_RIVETS sur le mur arrière sont retournés, vers (53.7 ; -20.55 ; -166.7). PORTE_BIELLE, vers (82.0 ; -31.4 ; -158.0), est à vérifier.
- Zone du saumon : quelques faces de dos sur SAUMON_MECHE_VIS, vers (249.3 ; 10.1 ; -179.5), à vérifier.
- Zones déporteur et volet : déporteur levé (aileron +15), vu de l'avant et du dessus, on voit AILE_LOGEMENT de dos par la fente sous le déporteur (24 px dans la vue PHOTO, x 155 à 190, a -166 à -168.1). Le jeu montrerait le volet blanc à travers. Il faut fermer l'arrière du logement.
- Volet sorti : 6 px de dos sur la lèvre de AILE_EXTRADOS, vers (81.2 ; -15.2 ; -182.1), vue PUITS.
- Intégration : reconstruire mod_peau depuis la source commune, modifiée à 18 h 33 par une autre personne (joue du logement, retours de AILE_DOUBLURE_BASSE). Essayée sans être livrée : elle se construit, 35575 triangles, conforme, perce.py à 0 des deux côtés, mais avec une paire nouvelle, AILE_DOUBLURE_BASSE avec SAUMON_JOINTS.
- Outils communs : perce.py ne voit pas les faces de dos des petites pièces. Mon script peut servir à toutes les zones : C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/dosfin.py (options cote=, mod=, propre=1, etiq=1).
- Zone du puits : dire si les croisements de AILE_LONGERON_AR avec PUITS_BOSSAGE, PUITS_COLLIERS et PUITS_RAIDISSEURS sont voulus.
- famille.py : retirer "eq_purge" de BLANCHIR et "ETIQUETTE_EQ_AMARRAGE", "ETIQUETTE_EQ_PITOT" de REGLAGES, qui ne servent plus. Les images eq_purge.png, eq_amarrage.png et eq_pitot.png de aile/decors ne servent plus non plus.
- famille.py : porter le budget de l'équipement à 16800 si l'on veut 12 pans sur toutes les petites vis.
- Vérifier les lignes peintes (contour du panneau fixe, joints de tôle) sur une construction complète, non brute.

## images
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/p_hegm_cmp.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/queue_cmp.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/oreille_cmp.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/oreille_a980.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/capot_avant.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/capot_rendu.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/creux.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/final_1.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/final_2.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/final_3.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/p_coin_cmp.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/langue_cmp.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/vis_hegm3.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/purge_cmp.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque2/vues/palette_cmp.jpg
