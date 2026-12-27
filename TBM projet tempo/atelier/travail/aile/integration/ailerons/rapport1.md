# Rapport de la zone « ailerons : aileron, spoiler et bout d'aile » (agent a57f3b82)

## fichiers
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_gauchissement.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/mouv_aile_gauchissement.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_saumon.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/dessins_aile_saumon.py (et les deux images qu'il produit : aile/decors/logo_winglet_tbm.png et logo_winglet_960.png, refaites à 15 h 39)
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py (fichier partagé : seulement levre_spoiler et la poche du panneau sous le spoiler, c'est-à-dire FERRURES_SP, recul, profondeur et colonnes)

## controle
module gauchissement   33644 triangles (budget 36000)
RESULTAT : conforme
module saumon       16871 triangles (budget 19000)
RESULTAT : conforme
module peau         29718 triangles (budget 37500)
RESULTAT : conforme

## fait
- Point 1, chaîne du spoiler : X_TAMBOURS dépend maintenant de G.X_SPOILER_COMMANDE. Toutes les biellettes gardent leur longueur de -20 à +15 degrés. Les cloisons du logement (COMMANDE_FOND) suivent les ferrures, en quatre panneaux de x 148,54 à 196,44.
- Point 1, encoche : elle se lit de haut comme un L noir net. La languette laisse 5,8 mm de jeu devant et 4,6 mm dehors, et une rigole noire est posée juste devant la tranche de la peau.
- Ferrures du spoiler (non demandé) : elles flottaient 5,5 mm sous la plaque, elles sont maintenant posées contre elle. La ferrure commandée a une paroi en pente entre ses joues, et le caisson de la plaque s'arrête franc contre elle.
- Point 2, niche : la niche de SAUMON_NERVURE est agrandie (sommet 10,24 -> 10,56 in, fond arrière 10,32 -> 10,72 in). AILERON_GUIGNOL et ses vis n'y entrent plus dans aucun des 10 états.
- Point 2, bielles : le col de COMMANDE_BIELLE_EN_I est aminci et ne touche plus COMMANDE_RENVOI_EXT. Entre AILERON_GUIGNOL et COMMANDE_BIELLE_POUSSANTE, seul le boulon traverse encore. L'aileron au neutre est au ras du profil (mesuré).
- Point 3 : SPOILER_APPUI est raccourci. La poche de la peau est supprimée et remplacée par une échancrure ouverte de 17 mm. COMMANDE_FOND va bien jusqu'à x 196,44.
- Point 4 : la tige 1 ne touche plus TAB_CORPS à +14 degrés. Le boulon est descendu de 0,5 mm et la tige pivote parallèlement à la charnière. TAB_GUIGNOL est reconstruit par sections, car sa tranche mal triangulée coupait la chape.
- Point 4, suite : la descente du boulon créait un contact entre les tiges et le bord du carter à -14 degrés. Je l'ai corrigé en arrondissant le nez du carter vu de dessous.
- Point 5 : SAUMON_JOINTS ne sort plus dans perce.py ; les rubans noirs s'arrêtent à la baie de l'aileron. J'ai aussi fermé un trou réel de SAUMON_WINGLET près du bord de fuite, un jour de 0,3 mm entre la nervure et la peau, et agrandi le voile noir devant le renvoi.
- Point 6 : les feux s'appellent aile_atterrissage, aile_roulage, aile_eclats, aile_reconnaissance et aile_nav, ce dernier en deux entrées (g rouge, d vert) ; la construction annonce 6 feux. Lecture du code : deux entrées de même nom ne se remplacent pas (construire.py les ajoute à une liste, exporter.py filtre par côté et par pièce présente). exporter.py met maintenant le nom en majuscules (l. 214).
- Point 7 : les quatre étiquettes du winglet sont replacées sur les mesures F-HAHF et N961PG. TBM (noir) et 960 (rouge) se lisent dans le bon sens sur les deux faces des deux ailes ; la droite a été rendue avec le miroir de commun/miroir.py.
- Point 8 : logement du spoiler ouvert, charnière, compensateur gauche, bout d'aile et feux sous leur glace regardés de près sur les rendus. Le feu de position est vert à droite.
- perce.py sur les 24 vues, côtés g et d, au repos : aucune pièce de gauchissement ni de saumon ne montre son dos. Rien non plus dans les vues du logement, de l'appui et du carter.
- mod_gauchissement et mod_saumon (.blend et .json) sont copiés dans travail/aile/reunion/modules/ à 16 h 24. Je n'y ai pas copié mod_peau, qui n'est pas mon module.

## ecarts_mesures
- Place du L de l'encoche contre la photo DGA 1372 : moins de 0,5 pixel, soit environ 2 à 3 mm. L'épaisseur du trait est réglée à l'oeil.
- Logos du winglet : écart restant de 0,18 à 0,25 in. Avant : 0,40 à 0,65 in sur la face extérieure, 3 à 4,1 in sur la face intérieure, avec une pente de 26 degrés au lieu de 42,6.
- Chaînes de commande : écart de longueur 0,000000 mm sur 141 positions. Écart entre noeuds et cinématique (articulation.py) : 1,1e-13.
- Jeu entre les tiges et le dessous du compensateur à +14 degrés : tige 1 de -0,56 à +0,70 mm, tige 2 de 0,71 à 1,88 mm.
- Jeu entre les tiges et le carter à -14 degrés : tige 1 de -0,38 à +0,15 mm, tige 2 de -0,15 à +0,40 mm (la valeur de départ est celle mesurée après la descente du boulon).
- Aileron au neutre : au plus 0,09 mm au-dessus de l'extrados et 0,00 mm sous l'intrados, à gauche comme à droite. Compensateur : 0,08 mm au plus.
- SPOILER_APPUI descend à 1,41 in sous l'extrados (1,90 à 1,95 in avant) ; les joues de la ferrure commandée à 1,44 in.
- Spoiler au neutre : bord arrière 2,9 mm au-dessus de l'extrados. C'est l'effet du 1,5 degré voulu par cotes_aile.py, dont le commentaire annonce 2 mm. Je n'y ai pas touché.

## croisements_restants
- Bilan de croise.py : 34 paires à gauche et 23 à droite, pièces fixes comprises. Sans les 7 paires de pièces fixes, il en reste 27 à gauche contre 33 au départ.
- Axes et boulons dans leurs trous : COMMANDE_SUPPORT_E et COMMANDE_BIELLE_EN_I x COMMANDE_TAMBOUR_EXT ; COMMANDE_CHAPES et COMMANDE_BIELLETTE_S x SPOILER_BOULONS ; COMMANDE_AXE x COMMANDE_JOUE_AR et COMMANDE_JOUE_AV ; TAB_BIELLETTE_1 et _2 x TAB_BOULONS ; AILERON_GUIGNOL_VIS x AILERON_BRAS, COMMANDE_BIELLE_POUSSANTE et AILERON_TRESSE.
- Articulations du spoiler, même raison : COMMANDE_BIELLETTE_S x COMMANDE_NOIX_S ; COMMANDE_NOIX_S x COMMANDE_RENVOI_S ; COMMANDE_MAILLON_S x COMMANDE_RENVOI_S et COMMANDE_TAMBOUR_AR.
- Câbles posés dans les gorges : COMMANDE_CABLES x COMMANDE_TAMBOUR_AV, COMMANDE_TAMBOUR_AR et COMMANDE_TAMBOUR_EXT.
- Tiges du compensateur : elles traversent AILERON_CORPS_G, AILERON_PASSAGE et AILERON_CARTER_SEMELLE, où le trou est figuré par un fond noir, et coulissent dans TAB_VERIN.
- TAB_CHARNIERE x TAB_CORPS : charnière piano noyée dans le bord du compensateur.
- Pièces fixes entre elles : AILE_EXTRADOS et AILE_INTRADOS x SAUMON_JOINTS (mastic sous le joint) ; AILE_NERVURE_E et AILE_PAROI_E x COMMANDE_PASSE_CABLES et COMMANDE_CABLES (trou non découpé, caché par le passe-câble) ; AILERON_BRAS x SAUMON_NERVURE (pied boulonné).

## douteux
- Ferrures du spoiler : profils tirés de la photo N2PD (un TBM 930) et de la figure 7.4.2 C, donc [P]/[E]. Sur N2PD les joues sont gris sombre et le trou noir ne se voit que côté emplanture ; ici les joues sont claires et l'ouverture noire dépasse d'environ 30 mm des deux côtés.
- Le noir du L vient en partie d'une bande noire posée devant la tranche blanche de la peau : c'est un artifice de rendu, pas une pièce réelle connue.
- Boulon du compensateur : 15,0 mm sous la peau au lieu des 14,5 mm mesurés, pour donner du jeu à +14 degrés.
- Carter du compensateur : nez plus rond que celui du premier modèle. La photo N850BN est trop floue pour le confirmer, et le jeu restant de 0,15 mm est très faible.
- Jeu exact du guignol dans la niche agrandie : non mesuré. croise.py ne trouve aucun contact dans les 10 états.
- Vues très rapprochées de la niche : SAUMON_WINGLET montre encore son dos sur 6 pixels vers (240,0 ; 6,2 ; -151,8) aileron à -20, et sur 11 pixels vers (239,8 ; 0,7 ; -156,1) aileron à +15.
- Logos : une seule place sert aux deux ailes et fait la moyenne entre F-HAHF et N961PG.
- Feux : noms et côtés vérifiés par lecture du code et par la construction. Je n'ai lancé ni export ni essai dans le simulateur.
- Durée : environ 70 minutes au lieu des 35 à 50 visées.

## demandes
- Reconstruire mod_peau pour la réunion : les nouvelles ferrures du spoiler ont besoin des nouvelles échancrures de pieces_aile_peau.py, et reunion/modules/mod_peau.blend date de 15 h 13. Une version conforme construite à 16 h 20 se trouve dans travail/aile/integration/ailerons/modules/mod_peau.blend et .json.
- Les fichiers .cle et .log de gauchissement et saumon dans reunion/modules datent toujours de 15 h 09 : construire_tout.py refera sans doute ces deux modules, à partir des mêmes sources.
- Module peau : AILE_DOUBLURE_BASSE montre son dos au bord arrière, vers (238,55 ; 0,51 ; -161,2) : 10 pixels dans la vue AILERON_BAS, 102 à 209 de près. Il lui faut un dos ou un retour.
- Module peau : AILE_LOGEMENT montre son dos sur 12 pixels vers (149,66 ; -6,84 ; -173,34) dans la vue BOUT, aileron à +15.
- cotes_aile.py, _axe_spoiler : les 30 et 12,5 mm du dessin 7.4.2 C sont appliqués à l'horizontale et à la verticale, alors que le dessin les donne dans le repère de la plaque. L'axe tombe donc à 27,1 mm devant et 18,2 mm sous la plaque. À trancher ; toute la chaîne en dépend.
- tolerie._accroche : une pliure qui finit à moins de 0,12 in du bord ouvre une entaille. Le même défaut existe dans le module puits : PORTE_BASSE_PANNEAU (0,087 in) et PORTE_BASSE_CAISSON (0,100 et 0,062 in). Une garde dans la fonction commune éviterait le problème.
- Autres zones, vues de dos dans perce.py : JAMBE_VERIN_CORPS (103 pixels), PORTE_FERRURE (13), MVOLET_RAIL_C (6).
- Reprendre les images logo_winglet_tbm.png et logo_winglet_960.png de 15 h 39 si une copie plus ancienne a été faite ailleurs.

## images
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/vues/a_logement.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/vues/a_ferrure.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/vues/a_appui.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/vues/a_dga_sp.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/vues/cmp_dga_flou.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/vues/cmp_n2pd_int.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/vues/a_carter.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/vues/b_niche_ar.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/vues/a_winglet_ext.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/vues/a_winglet_int.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/vues/d_winglet_ext.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/vues/d_winglet_int.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/vues/a_feux.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/vues/d_feux.png
