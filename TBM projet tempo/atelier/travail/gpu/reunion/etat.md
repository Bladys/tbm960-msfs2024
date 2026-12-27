# reunion : etat a la fin (TERMINE, il ne reste que le rapport)
- Ensemble brut a jour : reunion/ens0.blend, 97 076 triangles, controle.py « RESULTAT : conforme ». Joints peints d'apercu : reunion/lignes.blend.
- Corrige par module : caisse (anneaux, verrou, larmier, capot, encadrement, quart noir jointif), chassis (pare-chocs, feux, attelage, semelles d'arceau, boucles), pupitre (brides, panneau arriere, platine de sortie), interieur (filtre, capot avant, vis), cable (brins, tirets, frettes, manchon conique, crochets), marquages (sectionneur, K1, Z1).
- collisions etats=tout : 7 couples, tous expliques (4 faux sur maillages ouverts, 3 articulations du verin). fixes=1 : 22, appuis ecrases de 0,5 a 1 mm.
- Faces confondues (outils/confondues.py) : 15 couples au depart, 3 restent, caches et minuscules (0,11 ; 0,02 ; 0,00 in2).
- Jours au travers (outils/traverse.py) : biais et bord arriere du quart noir, feu avant ; fermes. Tirets : normales bonnes, 0 % enfonce.
- Commandes verifiees une a une (vues/cmd), fiche dans la prise de l'avion sans contact sauf l'etancheite.
- 12 rendus 1600/96 dans reunion/rendus, faits sur cette version. Pour tout refaire : outils/refais.sh puis outils/finals.sh.
- Fichiers communs non touches ; les demandes (cotes_gpu, famille, collisions, controle, geo, construire) sont dans le rapport.
