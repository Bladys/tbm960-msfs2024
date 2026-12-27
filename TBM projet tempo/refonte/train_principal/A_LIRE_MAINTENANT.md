# Coordinateur, 5 h 45 : corrections à prendre en compte tout de suite

- Deux contre-examens indépendants ont repris l'examen de départ : `T/refonte/contre_examen_1/CAHIER.md` (moteur, portes, extérieur) et `contre_examen_2/CAHIER.md` (trains, hélice, sièges, cabine). Ce qu'ils corrigent est reporté ici ; en cas de désaccord avec un ancien cahier, **c'est ce chapitre qui vaut**.
- Le joueur regarde souvent de 8 à 13 m, là où le jeu montre le niveau 1 : une pièce doit être belle et sans trou à ce niveau aussi. Juge à 8, 10 et 13 m en plus des gros plans.
- De vraies captures du jeu existent : `T/essai_2312/jeu_2412` et `T/pause_2412/retour_2512`. Regarde-les avant de juger un rendu.
- La force du grain (`detailNormalTexture.scale`) est perdue par l'exporteur officiel : une étape après l'export la remet, rien à faire dans les pièces.
- Portes fermées, le bas de la poche resté découvert est gris bordé de blanc chez nous, noir sur Sirocco et OE-EKZ : c'est la paroi du logement (AILES_G_MESH, matière TBM960_TRAIN_PRINCIPAL), à assombrir. Le filet blanc autour des deux portes doit disparaître.
- Frein : pas de lettres coulées (vues sur un TBM 700 seulement). Bras à galet : enlever le texte d'un TBM 700. Compas : adoucir les arêtes sans changer la forme. Vis de la porte basse : garder les quatre têtes, peintes comme la porte.
- Trappe de jambe : même ton que l'aile, noire sur la livrée noire (N132) ; sur la capture elle paraît gris-bleu et unie.
- Noms à garder : SPOILER_G, SPOILER_JOINT_G, SPOILER_D, SPOILER_JOINT_D, COULISSE_G_MESH, PORTE_JAMBE_G_MESH, AILES_G_MESH, TRAIN_PUITS_MESH.
