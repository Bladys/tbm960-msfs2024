# Coordinateur, 17 h 35, sur coin11_* : fente ACCEPTÉE. Prise de main et garniture haute : encore refusées.
Vu à l'œil dans coin11_prise et coin11_coin :
1. La lèvre commence par un **coin vif** en haut à gauche (petit bec), son bord gauche est **irrégulier** (segments, petites bosses).
2. Sous la lèvre, un **creux en gouttière** côté pilote : il ne doit pas exister de ce côté.
3. Au-dessus, la garniture **ondule** (taches claires et sombres le long de la vitre, coin11_coin en haut à gauche).
Ton tracé exact (lance2_pres) est lisse, donc le maillage livré ne le suit pas. À faire, dans cet ordre :
- garder toute la zone prise de main + garniture haute **hors de la réduction** (24 sections x 10 rangs au moins, grille régulière alignée sur les courbes) ; rogner ailleurs, sur des faces cachées ;
- poser des **normales personnalisées calculées sur la surface exacte**, pas sur les facettes ;
- supprimer tout surplomb vu de l'œil pilote (12,76 ; 21,94 ; -142,34) : côté pilote la surface doit être une pente continue de la garniture jusqu'au bord bas, départ et fin tangents (hauteur nulle ET pente nulle aux deux bouts, sur au moins 60 mm) ;
- le creux pour les doigts : côté vitre seulement.
Contrôle chiffré avant de rendre une image : écart maillage/surface exacte < 0,2 mm, angle entre normales voisines < 3 degrés sur toute la zone, silhouette de la lèvre sans changement de signe de courbure sauf aux deux raccords.
Preuve : prise, coin, large, zebre. Si un tour d'images coûte cher, ne rends que `prise` et `coin` d'abord.
Piste précise : `pieces_fus_porte_pilote.py` l. 1218, modificateur DECIMATE (collapse) appliqué à toute la garniture. Lui donner un groupe de sommets (`vertex_group`, poids 0 dans la zone, `invert_vertex_group` selon le sens) pour protéger la prise de main et la garniture haute, ou couper la pièce en deux morceaux et ne réduire que le reste ; puis reprojeter les sommets sur la surface exacte APRÈS la réduction.
Budget : la garniture haute n'a que 4 560 triangles, c'est trop peu pour cette forme. **Accordé : jusqu'à 8 000** pour elle, et 52 000 pour toute la porte ; reprendre le reste sur les faces cachées. Le paramètre `soin` de `coule_` (0 = garde, 1 = libre) existe déjà : l'utiliser sur la zone.
