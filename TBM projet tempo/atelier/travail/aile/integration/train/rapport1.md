
# zone
LE TRAIN PRINCIPAL : jambe, roue et frein, puits et portes

# fichiers
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_puits.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_jambe.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/mouv_aile_jambe.py
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py (fonction bord_train seulement, par script « remplace ou s'arrête »)

# controle
module jambe        37975 triangles (budget 38000)
RESULTAT : conforme
module roue_princ   25868 triangles (budget 26000)
RESULTAT : conforme
module puits        26855 triangles (budget 27000)
RESULTAT : conforme
(ens5.blend, 16 h 05 ; pour information, peau construite à 15 h 55 avec le nouveau bord_train et contrôlée dans ens2.blend : module peau         29718 triangles (budget 34000) / RESULTAT : conforme)

# fait
- Point 1, jeux des portes : contour de la porte de jambe recalé sur le bord de l'ouverture, porte basse retracée en vrais arcs, anneau AILE_BORD_TRAIN aux mêmes arrondis que la porte. Jeux mesurés à plat et vus train rentré (vues/d/ferme.png).
- Point 2, pièces vues de dos : perce.py (avec avion.blend, sept vues) ne signale plus aucune pièce à train 0, 0,1, 0,2, 0,3, 0,45, 0,6, 0,8 et 1 ; à amorti 0,8 aussi, sur l'ensemble précédent (ens3). Corrigés : PORTE_FERRURE, AILE_BORD_TRAIN, PUITS_TRANCHEE, et deux défauts visibles seulement pendant la manœuvre (collerette autour de l'essieu, lèvre du joint de porte basse). JAMBE_VERIN_CORPS n'apparaît plus non plus.
- Point 3, rentrée : la boucle du flexible de frein ne traverse plus la peau ni la porte. Le flexible du vérin est devenu une chaîne souple de 10 os (FLEXIBLE_VERIN, commande train) raccordée au tuyau rigide du puits et ne croise plus PUITS_TUYAUX. PORTE_BIELLE et PORTE_EQUERRE ne se croisent plus, ni le noyau de bielle et le bloc du compas.
- Point 4, RACCORD_FREIN : jambe et roue reconstruites avec la nouvelle valeur. Le flexible et le coude bleu utilisent la même constante et se rejoignent sans vide visible de près (vues/b/z_frein.png).
- Point 5, haut du fût : la zone noire était l'intérieur de l'alésage. L'acier usiné restait noir dans l'ombre, il est donc passé en peinture blanche du train. La chape de bielle est refaite d'après les photos b et e : deux joues dorées, embout noir, vis cuivrée dans une coupelle sombre, écrou brun, tube clair ; la joue arrière est arrondie pour laisser la bielle s'incliner.
- Point 6, purge externe : la porte ne change pas. Sur la photo D-FBNV calée, la purge est bien collée au bord haut de la porte ouverte ; la proximité est réelle.
- Point 7 : dix positions de roue sans aucun croisement de jante, clavettes, disque, étrier ou pneu ; amortisseur de 0 à 1 sans croisement autre que les assemblages. croise.py etats=tout : 46 états, 10 paires, toutes des assemblages. Côté droit vérifié pour la rentrée seulement, sur ens3 : 10 paires aussi.
- Point 8 : vues proches regardées (jambe, roue côté intérieur, frein, vérin, fond du puits, TRAIN, TRAIN_INT, TRAIN_AR, TRAIN_AV, PUITS, PUITS_AR, train à 0,45). En plus, coudes des tuyaux rigides lissés.
- mouvement.py et articulation.py passent : écart nul au repos pour les deux chaînes souples.
- mod_puits.*, mod_roue_princ.* et mod_jambe.* copiés à 16 h 09 dans travail/aile/reunion/modules/. La source de la roue n'a pas changé, son module est seulement reconstruit.

# ecarts_mesures
- Porte de jambe à l'anneau, train rentré : 0,060 à 0,077 in, médiane 0,070 (avant : 0,05 à 0,08, et 0,11 à 0,14 aux deux coins arrière).
- Porte basse à l'anneau : 0,05 in au minimum, médiane 0,076, sauf la fente avant du col : 0,18 à 0,28 in entre x 49,3 et 49,8.
- Flexible de frein, amortisseur détendu : axe à 0,33 in du bord de l'ouverture (avant : 0,37 in au-delà du bord), soit environ 0,13 in libres. Écart à la photo b inchangé : 0,15 in en moyenne, 0,27 in au pire.
- Bielle de porte et oreille de l'équerre : jeu minimal 0,039 in (avant : 0,10 in de pénétration).
- Bord haut de la porte ouverte sur la photo D-FBNV calée : 2 px au plus (environ 0,25 in) sur cinq colonnes, 3,8 px au coin arrondi. Jeu vertical entre porte ouverte et peau dans le modèle : 0,43 à 0,63 in.
- Purge externe : 2,5 et 2,0 px d'écart avec la photo, soit environ 0,3 in en corde et 0,8 in en envergure. La purge d'emplanture s'écarte d'autant dans l'autre sens : c'est l'imprécision de la caméra, pas une erreur de place prouvée.
- Relevé par l'auteur de la jambe, non remesuré : photo b à 1 à 3 px (environ 0,1 in).

# croisements_restants
- JAMBE_BOULON_VERIN et JAMBE_VERIN_ROTULE_TIGE : axe dans sa rotule.
- JAMBE_COMPAS_HAUT et JAMBE_SOMMET_COMPAS : axe du sommet dans le bras.
- JAMBE_AXE_COMPAS_HAUT et JAMBE_BAGUES_HAUT : axe dans ses bagues.
- JAMBE_BAGUES_HAUT et JAMBE_SOMMET_COMPAS : contact de 10 couples de faces, non corrigé.
- JAMBE_CONDUIT_FREIN et JAMBE_FLEXIBLE_FREIN : raccord des deux tronçons.
- JAMBE_FLEXIBLE_FOURCHE et JAMBE_FLEXIBLE_FREIN : raccord des deux tronçons.
- JAMBE_COLLIERS_FUT et JAMBE_FLEXIBLE_FREIN : flexible serré dans son collier.
- JAMBE_COLLIER_FLEXIBLE et JAMBE_FLEXIBLE_FREIN : flexible serré dans son collier.
- JAMBE_FLEXIBLE_VERIN et JAMBE_VERIN_VALVE : bout du flexible dans son coude.
- JAMBE_VERIN_FAISCEAU et PUITS_FAISCEAU : deux gaines bout à bout, l'une glisse d'environ 0,5 in dans l'autre quand le vérin pivote ; peu visible, laissé ainsi.

# douteux
- Aucun essai dans le simulateur, ni export, ni cuisson, ni niveaux de détail essayés avec la nouvelle chaîne FLEXIBLE_VERIN.
- Fente avant du col (0,28 in) gardée parce que l'auteur du puits l'a relevée sur la vue officielle en vol ; je ne l'ai pas remesurée.
- Petit trou triangulaire noir d'environ 0,45 x 0,55 in, train rentré, vers x 50 à 50,45 et a -164,35 à -164,9 : il vient du tracé d'OUVERTURE_TRAIN, que je ne peux pas modifier.
- Intérieur du haut du fût jamais vu sur un 960 : la peinture blanche est un choix.
- Flexible du vérin : tracé, longueur (4,68 in) et rayon de courbure (environ 0,9 in) estimés, sans photo.
- Photo e : la boucle du flexible de frein y paraît plus serrée et remonte près de l'anneau du compas ; la nôtre s'étale davantage vers l'avant. Non corrigé.
- Relevé par l'auteur de la jambe, non corrigé : levier du contacteur environ 0,33 in trop sorti, compas trop symétriques, parcours des flexibles et faisceaux du vérin estimés, tête de jambe plus basse et plus en arrière que sur C-GOWX à cause de G.ROTULE_AV.
- De très près, les facettes restent visibles sur les flexibles, le pneu et le fût ; il ne reste que 25 triangles de marge sur la jambe, 132 sur la roue et 145 sur le puits.
- Les rendus viennent d'ensembles successifs (b : ens1, d : ens2, e : ens3, f : ens5). Seuls ceux du dossier f montrent l'état final exact ; les différences portent sur les tuyaux, la collerette d'essieu, le joint de porte et, pour b, la couleur de l'alésage.
- Les fichiers .cle et .log copiés avec les modules datent d'avant mes changements : un outil qui s'y fie reconstruira ces modules, ce qui doit donner le même résultat.

# demandes
- Chef : reconstruire le module peau depuis les sources, car bord_train a changé. Je n'ai pas copié mod_peau, d'autres zones ayant modifié ce fichier depuis (dernière écriture 16 h 03).
- Chef : ne pas effacer travail/aile/integration/train/cache, où pieces_aile_jambe.py lit maintenant ses pièces coulées ; sans lui, la jambe se recoule en environ 4 minutes au lieu de 6 secondes.
- famille.py : ajouter "FLEXIBLE_VERIN" à _OS_TRAIN et "JAMBE_FLEXIBLE_VERIN" à la règle des niveaux de détail de JAMBE_VERIN_FLEXIBLES (niv=3).
- cotes_aile.py : remonter le sommet (50,33 ; -164,9) d'OUVERTURE_TRAIN vers (50,33 ; -164,4) pour fermer le trou triangulaire, après contrôle des croisements, et arrondir les coins du polygone (30 à 40 degrés aujourd'hui).
- cotes_aile.py, facultatif : PURGES[0] vers (83,4 ; -163,9), mais l'écart reste dans l'imprécision de la photo.
- cotes_aile.py, demande de l'auteur de la jambe : revoir G.ROTULE_AV si la fermeture des portes le permet (axe mesuré 16,2 in au-dessus du bas du fût et 17,6 in en avant).
- commun/fonte.py, demande de l'auteur de la jambe : reprendre la fonction _normales de pieces_aile_jambe.py dans fonte.coule.
- Export : vérifier dans le simulateur la chaîne FLEXIBLE_VERIN, qui n'a pas de groupe parent et obéit à la commande train.

# images
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train/vues/f/TRAIN.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train/vues/f/TRAIN_AR.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train/vues/f/PUITS.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train/vues/e/compas_pose.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train/vues/d/chape_av.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train/vues/d/ferme.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train/vues/d/demi/PUITS_AR.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train/vues/b/z_frein.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train/vues/b/z_roue_int.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train/vues/b/z_verin.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train/vues/comp_e.png
- C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train/vues/purge3.png