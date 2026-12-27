# Rapport de la zone « volets » (agent af07d1cf)

## fichiers
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_volet.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_mecavolet.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/mouv_aile_mecavolet.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py (partagé : seulement TROUS_LONGERON, logement(), les doublures hautes et doublures_basses() ; mes textes y sont toujours à 17 h 20, après les changements des autres zones)
- dessins_aile_mecavolet.py : non modifié
- Déposés dans travail/aile/reunion/modules/ : mod_volet.* et mod_mecavolet.* (17 h 19). mod_peau.* n'est pas déposé : voir demandes.

## controle
Ensemble ens2.blend, 17 h 18, avec la peau partagée de 17 h 07 :
module mecavolet    61101 triangles (budget 67000)
RESULTAT : conforme
module volet         9656 triangles (budget 15500)
RESULTAT : conforme
module peau         36791 triangles (budget 37500)
RESULTAT : conforme

## fait
- 1. Bout intérieur du volet : le corps va jusqu'à t = -67,1 mm du rail I (et non -62) et son coin suit le karman. Plaque de bout, vis, échancrure et bande noire refaites ; peau d'intrados ajoutée entre la plaque et le flanc du carenage mobile I. Aucun croisement avec le karman à 0, 0,05, 0,1, 0,294, 0,6 et 1.
- 2. MVOLET_FERRURES raccourcies : elles ne traversent plus l'intrados, l'étiquette ni l'embase du pitot.
- 3. Longeron arrière percé d'un trou de 19 mm en (194,96 ; -3,08 ; -161,29), avec passe-fil et gaine fermée autour du câble du vérin E. Carter du vérin E, renfoncement du carénage fixe externe et soufflet de MVOLET_BIELLE_4 repris : plus aucun de ces croisements.
- 4. Pièces vues de dos : la vraie cause sur RAIL_C était un contour de poche qui se recroisait, et sur AILE_DOUBLURE_HAUTE un panneau qui dépassait le plan t = 27 de 2,8 mm. perce.py : 0 pièce signalée à 0, 0,294 et 1 sur VOLET, VOLET_HAUT, RAIL_I, RAIL_C et RAIL_E, et 0 pixel sur la doublure haute vue de trois directions.
- 4 bis. Test ajouté (outils/dos_partout.py) : pour chaque triangle, des rayons cherchent si son dos se voit du dehors. Il a trouvé et j'ai corrigé : fond des deux coupelles de drainage à l'envers, contours croisés dans les rails I et E et dans les ferrures 0 et 1, coupelles de vis du flanc côté fuselage supprimées par erreur, nez des carénages fixes C et I, cordon noir sans dos.
- 4 ter. Un défaut venait de moi : la bande sous la langue du volet dépassait le bord de fuite de 30 mm. Corrigé.
- 5. Flanc extérieur de MVOLET_CARENAGE_MOBILE_E : plus de vis ; bord haut baissé de 7,5 mm (13 demandés, voir douteux) ; lèvre retirée côté fuselage du carénage I et côté aileron du carénage E ; trait noir de la plaque à environ 15 mm sous le joint sur toute la longueur.
- 6. Intérieur des six demi-carénages en « stratifie_vert ».
- 7. Trait de jonction : c'est un cordon noir mince. Il est modelé au pied du carénage C (deux moitiés) et du carénage fixe I ; il épouse le flanc, ses bouts sont fermés et il s'arrête au bord de fuite.
- 8. Rails I, C et E regardés à 0, 0,294 et 1 : écrous, entretoises, soufflets, câble et passe-fil repris ; coupelles jaunes des vis posées sur la coque.
- Joint entre les deux moitiés des carénages : lèvre de caoutchouc plate qui remplit la fente, à la place du bourrelet rond qui laissait voir des éclats clairs.
- Arrière des carénages mobiles : le bord haut suit la peau jusqu'au bord de fuite ; sur le C il s'en écartait 28 mm trop tôt et laissait un jour.
- mouvement.py : 44 groupes à l'identité au repos ; articulation.py : écart maximal 1e-13.

## ecarts_mesures
- Joint entre moitiés de carénage, F-HAHF en vue calée : photo 8,9 mm (E) et 8,6 mm (C) ; modèle 8,6 mm et 8,9 mm. Avant : environ 12,0 et 9,6 mm.
- Trait noir de la plaque de bout externe : photo 13,5 mm devant, 15 au milieu, 17 derrière ; modèle environ 15 mm partout.
- Jonction carénage-peau, plus basse sur la photo que notre peau et NON corrigée : C 16 / 13,5 / 9 / 6,6 / 6,7 / 8,5 mm ; I environ 16 et 13 mm ; E 6,1 / 4,9 / 3,6 mm.
- Quilles des carénages fixes contre F-HAHF : moyenne 1,4 mm, maximum 5,8 mm (mesure de l'auteur précédent, non refaite).
- Distance minimale volet-karman : 2,9 mm à 0 ; 4,7 mm à 0,05 ; 5,4 mm à 0,1 ; 6,7 mm à 0,294 ; 16,7 mm à 0,6 ; plus de 25 mm à 1.
- Dos encore visibles dans mes deux modules, au total : 273 mm2 à 0, 763 mm2 à 0,294, 478 mm2 à 1, presque tous sous 1 % des directions.

## croisements_restants
- croise.py, volet et mecavolet, à 0, 0,1, 0,294, 0,6 et 1 : 22 paires, que je juge toutes être des contacts d'assemblage. Axes dans leurs bossages et écrous (AXES_I et AXES_E avec VOLET_BOSSAGES, ECROU_I, ECROU_E) ; vis dans leurs écrous et vérins ; arbres dans vérins, bielles et accouplement ; bielles 1 à 4 dans les paliers 1 à 3 ; ACCOUPLEMENT dans SORTIE ; CHAPE_C posée sur VOLET_DOUBLURE_C ; FUSELAGE_BIELLE dans MOTEUR.
- MVOLET_SORTIE traverse la nervure et les raidisseurs du karman gauche (x 29,0 à 29,3 ; y -24,2 à -21,1 ; a -173,9 à -171,0) à tous les états : pièces du fuselage à percer, hors de ma zone.
- MVOLET_ACCOUPLEMENT touche les raidisseurs du karman à 0,294 et 0,6 (10 à 12 couples de triangles), même endroit.

## douteux
- Bord haut du flanc extérieur du carénage E baissé de 7,5 mm au lieu d'environ 13 : au-delà il sortait de sous la plaque de bout, haute de 10 à 12 mm.
- Point 7 : le cordon est fait, mais pas l'écart de hauteur de 4 à 16 mm. Je n'ai pas tranché entre des carénages trop profonds et un intrados trop haut.
- Coin de la langue du volet [E] : poussé jusqu'à 12 mm au-delà de la forme lue sur la photo DGA, pour suivre notre karman.
- Bande d'intrados sous la langue : présence déduite de XO125 (TBM plus ancien) et de T7-LCNH, largeur non mesurée.
- Lèvre de caoutchouc du joint : largeur mesurée, mais profil plat supposé [E], sans photo volet sorti qui le montre de près.
- Trou de l'oreille basse du rail I déplacé de 3,2 mm [E], et deux bouts de poche des rails I et E retouchés de quelques millimètres, pour supprimer des contours croisés.
- Coupelles jaunes des vis (16,4 mm) : taille et couleur lues à 0,394 pixel par mm.
- Second trait peint du bout intérieur : position à 10 mm près. Les traits peints ne se voient pas dans les rendus bruts et je ne les ai pas vus en place.
- Paliers 1 à 3 : quelques faces internes retirées restent visibles de dos à 10 degrés (jusqu'à 243 mm2 sur le palier 1, au plus 1 % des directions). Restent aussi quelques éclats du cordon à la pointe des nez C et I.
- dehors.py signale AXES_E, CHARIOT_E, RAIL_E et VIS_E « +21 à +39 mm » hors du carénage E. Je pense à une fausse alerte due au flanc abaissé ; les vues et croise.py ne montrent rien, mais je ne l'ai pas prouvé.
- Non faits, notés par les auteurs précédents : patte triangulaire du carénage fixe externe, encoche oblique du bout externe (18 mm au nez), nez commun du volet environ 7 mm trop mince.
- Pièces cachées dans le fuselage (moteur, sortie) simplifiées. Aile droite non regardée. Cuisson des textures et export non lancés.
- Durée : environ deux heures, au lieu des 35 à 50 minutes visées.

## demandes
- Chef d'assemblage : reconstruire mod_peau depuis la source partagée. Celui de la réunion date de 16 h 33 et pieces_aile_peau.py a encore changé à 17 h 18. J'ai contrôlé la version de 17 h 07, pas celle de 17 h 18.
- cotes_aile.py : PLANS["volet_i"] vaut -62 alors que le volet va à -67,1 ; mettre environ -67.
- Fuselage : percer la nervure et les raidisseurs du karman gauche pour MVOLET_SORTIE et MVOLET_ACCOUPLEMENT (x 29,0 à 29,7 ; y -24,2 à -21,1 ; a -173,9 à -171,0).
- Fuselage : le bord du karman au droit de la lèvre du volet est 12 à 16 mm trop vers l'intérieur par rapport à la photo DGA ; un trou rond noir de la nervure du karman (x 29,2 ; a -187 à -189) se voit de dessus et n'est pas sur la photo.
- Zone peau ou ailerons : AILE_LEVRE_SPOILER montre le dos de 8 à 12 triangles « fond_vis » (256 mm2 volets rentrés, 523 mm2 sortis) vers (159,07 ; -3,97 ; -165,2).
- Zones saumon et ailerons : jour à la jonction peau, saumon et bout d'aileron vers (238,4 ; 0,5 ; -161,2). SAUMON_WINGLET et AILE_DOUBLURE_BASSE s'y voient de dos par-dessous, SAUMON_JOINTS vers (238,4 ; 4,4 ; -161,7).
- À trancher avec la zone peau : hauteur de l'intrados ou profondeur des carénages (écart de 4 à 16 mm contre F-HAHF).

## images
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/vues/final/rails.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/vues/final/pres.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/vues/final/ensemble.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/vues/hahf2/planche.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/vues/final/p13.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/vues/final/p12.png
