# Rapport de la zone « Bord d'attaque, boudins, radar, équipements et raccord au fuselage (dossier C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque) » (agent a906e189)

## fichiers
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_equipement.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/dessins_aile_equipement.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py (seulement boudins et leurs vis, cloison, marche, plaques de visite, joint du karman, grandes peaux ; par scripts « remplace ou s'arrête »)

## controle
module peau         29718 triangles (budget 37500)
RESULTAT : conforme
module equipement   13911 triangles (budget 16500)
RESULTAT : conforme

## fait
- Point 1, radar : le pied du collier n'a PAS été ramené de 1,3 in, contrairement à la consigne. Sur F-HEGM, x 182,95 est le bord de l'ombre de l'oreille du collier. Le bord extérieur du mastic se lit à 183,64-183,67 et le modèle est à 183,62-183,72. Plan des vis gardé à -129,35 (calage : -129,26). Boudin 3G à partir de x 184,42, fin du 2G à 170,35. Queue de nacelle arrondie, vis de queue relevées, cordon de mastic lissé, liseré de 2 mm autour de la langue.
- Point 2, cloison : pied, cordon, trous et raccord au boudin vérifiés après l'ouverture de 2,4 degrés. Pied aminci à l'avant et à l'arrière.
- Point 3, plaques : sur N850BN la mise à l'air libre est posée SUR la plaque ronde, le contact est donc voulu. Aucun anneau de plaque n'est visible sous la queue du radar : peau pleine à gauche (AILE_PEAU_RADAR), plaque gardée à droite. La mise à l'air est ramenée à x 206,0, a -150,4 à -154,4, avec quatre vis sur la plaque au lieu de deux sur le flanc.
- Point 4, vis des plaques : de 6 923 à environ 3 311 triangles pour les deux côtés (3 047 à gauche), têtes plates de 11 triangles avec leur croix.
- Point 5, joint du karman : normales corrigées, AILE_JOINT_KARMAN n'est plus vu de dos dans aucune vue de perce.py, à gauche comme à droite.
- Point 6, raccord au fuselage : aucun jour trouvé, marche mesurée au plus à .031 in, vu de dessus et de dessous sur les deux ailes. La marche noire de l'aile gauche s'arrête au karman.
- Point 7, aile droite : bord d'attaque continu, palette de décrochage et bande rapportée en place, aucune pièce de l'aile gauche, étiquettes lisibles à l'endroit. Une vis basse de boudin passe de 175,56 à 175,80 pour dégager la platine de la palette.
- Point 8, équipements revus de près. Sonde de température ramenée de 42 à 25 mm. Purges plus rondes. Ferrure d'amarrage refaite (bout en demi-cercle, trou rond) et déplacée à x 170,7, a -163,4. Placard carburant et étiquette d'amarrage redessinés ; les 25 images de aile/decors ont été régénérées.
- Pitot avancé de 1 in : le code prenait la cote a -166,2 pour le bord avant du mât, alors que la fiche la donne pour son pied. Cote commune non modifiée.
- Fond noir ajouté derrière les joints entre tronçons de boudin ; l'extrados ne perce plus la marche.
- mod_peau.* et mod_equipement.* copiés à 16:33 dans C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/reunion/modules/, identiques octet par octet aux modules contrôlés.

## ecarts_mesures
- Collier, boudin et vis près du nez de nacelle, sur F-HEGM : environ .03 à .05 in.
- Ligne arrière du mastic du radar : ±.3 in en hauteur d'un calage de caméra à l'autre.
- Marche aile moins karman : dessus gauche médiane +.008 in (-.005 à +.031) ; dessus droit +.006 in (-.010 à +.020) ; dessous des deux ailes, pour a > -174, +.006 in (-.008 à +.024). Pas de mesure : .02 in.
- Ferrure d'amarrage : N850BN (caméra calée à 1,2 px) donne x 170,5 à 171,5 et a -163,3 à -163,8. Sur F-HEGM il reste .52 in d'écart, la photo la voulant plus vers le fuselage.
- Mise à l'air libre : moins de .6 in d'écart sur N850BN. Trois de ses quatre vis lues sur N850BN, deux recoupées sur F-HAHF à .15 in près.
- Pitot après correction : sur N850BN, le modèle est encore environ .7 in trop vers le bout d'aile et .5 in trop en arrière. C'est dans la tolérance de ±1 in de la fiche.
- Aile droite : part de normales retournées, au pire .0047.

## croisements_restants
- Mouvement : 0 paire entre mes pièces et les pièces mobiles, dans les 46 états de famille.py, à gauche et à droite. L'outil trouve bien 29 paires pour volet, mecavolet et jambe dans les mêmes états.
- Au repos : 38 paires à gauche, 30 à droite, réparties ci-dessous.
- Voulus : embases d'équipement noyées dans la peau (radar, bouchon, purges, prise de terre, pitot, amarrage, sonde, placard, palette).
- Voulus : AILE_PLAQUES x EQ_MISE_A_L_AIR (64 couples), posée sur sa plaque ; AILE_BOUDIN_3D x EQ_PALETTE_PLATINE (67) et EQ_PALETTE_VIS (26), platine encastrée dans le boudin.
- Zone train : AILE_LONGERON_AR x PUITS_BOSSAGE 334, PUITS_COLLIERS 109, PUITS_RAIDISSEURS 92, PUITS_TRANCHEE 29, PUITS_NERVURES 15 ; AILE_LONGERON_SEMELLES x PUITS_TRANCHEE 11 ; AILE_BORD_TRAIN x PUITS_TRANCHEE 8.
- Zone ailerons : AILE_NERVURE_E x COMMANDE_PASSE_CABLES 74 et COMMANDE_CABLES 48 ; AILE_PAROI_E x COMMANDE_PASSE_CABLES 64 et COMMANDE_CABLES 40 ; AILE_EXTRADOS x SAUMON_JOINTS 120 ; AILE_INTRADOS x SAUMON_JOINTS 107.
- Les modules des autres zones sont ceux de leurs dossiers vers 16:23 : ces chiffres peuvent avoir changé depuis.

## douteux
- Ferrure d'amarrage : place à ±.5 in, les deux photos ne concordent pas exactement.
- Pitot : N850BN est un TBM 850, pas un 960. Son tube paraît à environ 75 mm sous la peau, contre 90 mm dans la cote commune, que j'ai gardée.
- Bout du pitot : il est maintenant vers a -161,7 alors que la cote commune dit -162,7. Le pied à -166,2 et ce bout sont incompatibles avec la norme AN5812 ; j'ai suivi le pied.
- Estimés [E], sans photo assez nette : côté fuselage de la langue du collier, épaisseur de la ferrure, profil du pied de la cloison, dessin de l'étiquette d'amarrage, quatrième vis de la mise à l'air, vis d'embase et contour d'embase du pitot.
- Vis de boudin de l'aile droite : pas et décalage supposés identiques à la gauche.
- Palette de décrochage non comparée à une photo de dessous de l'aile droite.
- Absence de plaque sous la queue du radar : déduite d'une seule photo (N850BN), de définition moyenne.
- perce.py signale encore 2 pièces vues de dos, 10 pixels chacune et hors de mes fonctions : AILE_DOUBLURE_BASSE et SAUMON_NERVURE.

## demandes
- cotes_aile.py, RADAR : collier[1] 182,95 -> environ 183,65 (182,95 est une ombre) et vis -128,9 -> -129,35.
- cotes_aile.py, PITOT : préciser que a = -166,2 est le milieu du pied du mât, et passer bout de -162,7 à environ -161,7.
- cotes_aile.py, MISE_A_L_AIR : x 206,0, a (-150,4 ; -154,4), h 26 mm.
- cotes_aile.py, AMARRAGE : x 170,7, a -163,4, l 38 mm, h 34 mm, trou rond de 20 mm.
- cotes_aile.py, OAT : h 42 -> 25 mm.
- cotes_aile.py, TRAPPES_RONDES : la plaque (190,0 ; -139,4) paraît 1 à 1,2 in trop vers le fuselage sur F-HEGM. À confirmer, je ne l'ai pas déplacée.
- Responsable de doublures_basses() dans pieces_aile_peau.py : fermer le bout côté saumon par une petite paroi verticale, vue de dos en (237,74 ; 0,4 ; -161,25).
- Zone ailerons : SAUMON_NERVURE se voit de dos en (238,12 ; 6,2 ; -152,35), vue BOUT ; croisements COMMANDE_* et SAUMON_JOINTS listés plus haut.
- Zone train : croisements PUITS_* avec AILE_LONGERON_AR, AILE_LONGERON_SEMELLES et AILE_BORD_TRAIN.
- Zone volets : fente sombre entre le bout intérieur du volet et le karman, à partir de a -185 environ, sur les deux ailes ; largeur à vérifier.
- Fuselage : légère bosse d'ombrage au bord bas du karman avant droit, vers a -150 ; les sommets y sont pourtant symétriques à .03 in près.
- famille.py, PEAUX_VISIONNEUR : ajouter AILE_BA_.

## images
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque/vues/v7/controle_final.jpg (F-HEGM et modèle côte à côte, puis dessous des deux ailes, état final)
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque/vues/fin_g/planche.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque/vues/fin_d/planche.jpg
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque/vues/fin_g/radar.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque/vues/fin_g/radar_haut.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque/vues/v7/controle_pitot.jpg (pitot sur N850BN)
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque/vues/v7/controle.jpg (mise à l'air et ses vis ; la ferrure y est à sa place précédente)
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque/vues/mele_hegm_fin.jpg (superposition F-HEGM de 16:14, avant le déplacement de la ferrure)
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque/vues/mele_eb651_fin.jpg (superposition F-HAHF EBACE de 16:14, même réserve)
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque/vues/z_langue.jpg
