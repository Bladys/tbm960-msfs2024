# Rapport de la zone « Train principal (jambe, roue et frein, puits et portes), seconde passe » (agent ab9890a6)

## fichiers
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_puits.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_jambe.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/mouv_aile_jambe.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_roue_princ.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py (fichier partagé : bord_train seulement, par script « remplace ou s'arrête »)
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/cotes_aile.py (fichier partagé : PORTE_JAMBE, PORTE_BASSE, JEU_PORTE, OUVERTURE_TRAIN et VIS_PORTE_BASSE seulement, même genre de script)
- Copiés dans C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/reunion/modules/ : mod_jambe.*, mod_puits.*, mod_roue_princ.* (clés de cache à jour). mod_peau n'a pas été copié.

## controle
module jambe        39911 triangles (budget 40000)
RESULTAT : conforme
module roue_princ   26650 triangles (budget 27000)
RESULTAT : conforme
module puits        29657 triangles (budget 30500)
RESULTAT : conforme
module peau         35417 triangles (budget 37500)
RESULTAT : conforme

## fait
- 1. Défaut 5, porte basse trop basse : le critique a raison. J'ai recalé la photo officielle Daher b sur 15 points de la jambe et de la roue, sans aucun point de porte (écart moyen 1,7 px, environ 0,07 in). Avant : lèvre haute 0,98 in trop bas sur la fourche, coin avant 1,4 in, vis et attaches 0,72 à 0,75 in. Porte basse, vis, attaches et ferrure sont remontées : lèvre fermée x 50,72 -> 51,32, bord droit fermé x 36,50/34,46 -> 37,84/34,80, ferrure +0,72 in. Train sorti, le coin avant passe de y -56,9 à -55,63 (D-FBNV : -55,8). Après : bords à 0,1-0,2 in de la photo b, lèvre encore environ 0,2 in trop bas. La porte de jambe n'est ni trop longue ni trop basse (écarts de 0,2 à 0,8 in), mais son bord avant était 0,5 à 0,9 in trop en arrière : contour corrigé.
- 2. Défaut 9, ouverture en gros pans : le critique a raison. Avant : coins de la peau en 4 ou 5 segments de 25 à 35 degrés, trous de 0,2 à 0,3 in. Après : 130 points, tour exact des deux portes décalé de 0,08 in. Jeu mesuré 0,079 à 0,080 in partout, sauf un point à 0,143 in (x 50,15 ; a -164,30). Angles sous 10 degrés, sauf 10 sommets dans les petits coins de rayon 0,22 in (19,6 degrés au plus, flèche sous 0,0035 in). La fente avant du col est supprimée : aucune photo portes fermées ne la montre. Le trou noir au bout avant du joint est fermé (coin de la lèvre redessiné). AILE_BORD_TRAIN, la tranchée et la peau suivent le même tracé. Le module peau construit dans mon dossier est conforme et n'a pas été copié.
- 3. Défaut 8, bande noire sur la face peinte : le critique a raison. F-HAHF, D-FBNV, N2PD vu de derrière et Daher e vu de l'avant extérieur ne montrent aucun noir. Avant : bande de 0,35 à 0,4 in. Après : plus de noir sur cette face. La lèvre rentre par une marche de 0,10 in et un filet gris mat de 0,10 in court à son pied. Portes fermées, il fait un trait gris continu et régulier entre les deux portes.
- 4. Défaut 23, vis de travers et col : le critique a raison. Avant : têtes dépassant de -0,050 à +0,007 in. Après : chaque vis est sur la normale locale, le maillage du panneau passe par son centre, saillie prévue par construction 0,002 à 0,008 in. Les quatre paires sont replacées d'après D-FBNV et la photo b. Le col arrière part en biais avec épaulement d'après F-HAHF et D-FBNV, au lieu de l'encoche.
- 5. Défaut 22, bourrelets trop plats : le critique a raison sur le manque de relief, mais la photo b montre un biseau d'environ 1,35 in de large (rampe d'environ 39 degrés, arête nette, coin en onglet) plutôt qu'un bourrelet rond. Les deux bandes intérieures sont redessinées ainsi, plateau à 0,80 in sur la porte de jambe et 0,58 in sur la porte basse. Elles se superposent à la photo b.
- 6. Défaut 6, épaule de la fourche : le critique a raison. Avant : dessus presque plat jusqu'à u 4,05 puis chute verticale. Après : pente de 30 degrés de (u 2,60 ; 11,98 in au-dessus de l'essieu) à (u 4,58 ; 10,84), congés de 0,45 in ; N2PD donne 29 degrés. La bride du flexible n'est pas posée sur l'épaule : sur la photo b elle est tenue par le bloc doré, environ 1 in devant la fourche. Je l'ai laissée là et vérifiée après la refonte.
- 7. Défaut 25, flexible plié en V : le critique a raison. Avant : angle vif à 0,95 d'enfoncement, longueur 13,1 in. Après : 12,0 in, forme d'équilibre calculée pour onze enfoncements. Rayon mini 1,37 in à 0,8 ; 1,33 à 0,95 ; 1,32 à fond ; 1,26 vers 0,64. Écart à la boucle de la photo b : 2,1 px en moyenne (0,09 in), 5,3 px au plus (0,22 in). La boucle plus serrée de la photo e vient d'un autre montage (collier du fût 1,2 à 1,3 in plus haut par rapport à l'axe du compas) : non reprise.
- 8. Levier du contacteur : sur la photo e, le bout était 0,21 in et le bord 0,31 in trop sorti. Levier et contacteur sont avancés de 0,40 in et rentrés de 0,05 in, lame et patin amincis. Reste environ 0,1 in à la superposition.
- 9. Les deux contacts sont réglés. JAMBE_BAGUES_HAUT et JAMBE_SOMMET_COMPAS ne se touchent plus (le fil de masse s'arrête au ras de la bague). JAMBE_VERIN_FAISCEAU coulisse maintenant dans un manchon de caoutchouc fixe de PUITS_FAISCEAU sans le toucher, dans les 46 états. Le contact entre le caisson de la porte de jambe et les raidisseurs du puits, vu dans 2 états, est aussi supprimé.
- 10. Facettes : bande de roulement du pneu 52 -> 72 côtés (6,9 -> 5 degrés), flancs 36 -> 40, flexibles et gaines 7-10 -> 9-16 côtés, fût 6 498 -> 7 104 triangles avec un écart de fonte plus faible (12,7 -> 9,8). Pour payer cela, le petit texte moulé du flanc de pneu caché par la fourche et la porte est retiré ; GOODYEAR y reste.
- 11. Côté droit contrôlé dans les 46 états de croise.py : 8 paires, les mêmes qu'à gauche, toutes des assemblages voulus. perce.py : 0 pièce vue de dos, à gauche et à droite, dans trois états (train sorti, à mi-course, amortisseur à 0,8). mouvement.py : tous les groupes à l'identité au repos. articulation.py : les deux chaînes souples ont un écart de 0,0000 au repos.

## ecarts_mesures
- Photo Daher b : portes, ferrure et vis à 0,1-0,2 in ; lèvre haute de la porte basse environ 0,2 in trop bas dans le modèle
- N2PD vu de derrière : la lèvre haute de la porte basse serait au contraire environ 0,4 in trop haut dans le modèle. Le modèle est entre les deux photos
- Portes fermées (Sirocco, OE-EKZ) : bord droit de la porte basse environ 0,25 à 0,3 in trop loin du fuselage, donc croissant ouvert un peu plus grand
- D-FBNV jambe détendue : coin avant de la porte basse à y -55,63 contre -55,8 (0,17 in) ; bas de la porte de jambe environ 0,2 à 0,45 in trop haut, dans la précision de cette caméra
- Trait entre les portes : 0,12 in, contre 0,12 (a -154), 0,17 (a -156) et jusqu'à environ 0,24 in sur Sirocco ; il est gris moyen alors que la photo le montre plus sombre
- Pente de l'épaule de la fourche : 30 degrés contre 29 sur N2PD
- Flexible de frein sur la photo b : 0,09 in en moyenne, 0,22 in au plus
- Levier du contacteur sur la photo e : environ 0,1 in, lu sur la superposition
- Longueur du flexible de frein pendant la course : varie de 0,06 in au plus autour de 12,0 in

## croisements_restants
- JAMBE_BOULON_VERIN / JAMBE_VERIN_ROTULE_TIGE (190 couples) : boulon dans sa rotule
- JAMBE_FLEXIBLE_FOURCHE / JAMBE_FLEXIBLE_FREIN (155) : les deux morceaux du même flexible se recouvrent sous la bride
- JAMBE_CONDUIT_FREIN / JAMBE_FLEXIBLE_FREIN (127) : même raccord en haut
- JAMBE_COMPAS_HAUT / JAMBE_SOMMET_COMPAS (124) : axe monté dans le compas
- JAMBE_COLLIERS_FUT / JAMBE_FLEXIBLE_FREIN (96) : flexible serré dans son collier
- JAMBE_AXE_COMPAS_HAUT / JAMBE_BAGUES_HAUT (84) : axe dans ses bagues
- JAMBE_COLLIER_FLEXIBLE / JAMBE_FLEXIBLE_FREIN (60) : flexible serré dans sa bride
- JAMBE_FLEXIBLE_VERIN / JAMBE_VERIN_VALVE (44) : embout dans la valve
- Les huit paires sont des pièces assemblées, présentes dans les 46 états, identiques à gauche et à droite. Aucun autre croisement sur la zone.

## douteux
- Hauteur de la porte basse : compromis rigide entre des photos qui se contredisent de 0,2 à 0,4 in. À tenir pour juste à ±0,3 in.
- Bord avant de la porte de jambe : j'ai suivi la photo b et D-FBNV. La photo e le voudrait 0,4 à 1 in plus en arrière, mais sa caméra est décalée sur tout le bas de la jambe (0,3 à 0,8 in) : je ne l'ai pas retenue.
- [E] Couleur grise du filet au pied de la marche : aucune photo ne la montre de près.
- [E] Manchon de caoutchouc du faisceau du vérin : inventé pour cacher le coulissement.
- [E] Profondeur exacte du contacteur et du levier : lue sur une vue de face et une vue oblique, à environ ±0,1-0,2 in.
- Boucle du flexible : relevée à un seul enfoncement (0,68, photo b), calculée pour le reste. Sur D-FBNV jambe détendue l'écart moyen est de 0,50 in contre 0,54 avant, mais cette caméra est fausse d'environ 0,7 in sur la jambe : cela ne prouve rien.
- Deux petites taches sombres d'environ 0,1 in restent au bout arrière du joint, là où trois jeux se croisent.
- Trame du nid d'abeilles à l'intérieur des portes : presque invisible au rendu alors qu'elle se voit sur la photo b.
- Quelques traits d'ombre fins et hachés restent sur l'arête haute de la fourche de très près (maillage réduit de la fonte), et les nervures blanches du puits gardent des bords un peu dentelés : non repris.
- Jambe à 39 911 triangles sur 40 000 : plus de marge.
- Rien n'a été vu dans le simulateur : tout est contrôlé dans Blender.

## demandes
- Peau : OUVERTURE_TRAIN et bord_train ont changé. Le mod_peau de la réunion, refait par sa zone à 17 h 53, contient déjà la nouvelle ouverture (AILE_BORD_TRAIN identique au mien). Ne pas revenir à une version antérieure.
- cotes_aile.py a changé : construire_tout.py refera tous les modules des autres zones au prochain passage, c'est normal.
- Cotes de la jambe (ESSIEU, COURSE_AMORTI) : sur D-FBNV, jambe détendue, la roue réelle est environ 0,45 in plus bas que le modèle. À vérifier sur une autre photo avant de changer.
- famille.py : relever GRAIN de nid_blanc (0,0022 aujourd'hui) pour que la trame du nid d'abeilles se voie sur la rampe des portes.
- À essayer dans le simulateur : la chaîne FLEXIBLE_FREIN (24 os, nouvelle forme) sur toute la course de l'amortisseur, et la chaîne FLEXIBLE_VERIN pendant la rentrée.

## images
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train2/ref/final_photo_b.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train2/vues/f_portes_fermees.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train2/vues/w_joint.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train2/vues/f_ext_gauche.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train2/vues/w_bas_ar.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train2/vues/f_epaule.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train2/vues/f_boucle80.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train2/vues/f_boucle100.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train2/vues/f_gaine.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train2/vues/f_train_droit.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train2/ref/dt_porte_d.png
