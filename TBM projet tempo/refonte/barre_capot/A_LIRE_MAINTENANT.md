# Coordinateur, 5 h 45 : corrections à prendre en compte tout de suite

- Deux contre-examens indépendants ont repris l'examen de départ : `T/refonte/contre_examen_1/CAHIER.md` (moteur, portes, extérieur) et `contre_examen_2/CAHIER.md` (trains, hélice, sièges, cabine). Ce qu'ils corrigent est reporté ici ; en cas de désaccord avec un ancien cahier, **c'est ce chapitre qui vaut**.
- Le joueur regarde souvent de 8 à 13 m, là où le jeu montre le niveau 1 : une pièce doit être belle et sans trou à ce niveau aussi. Juge à 8, 10 et 13 m en plus des gros plans.
- De vraies captures du jeu existent : `T/essai_2312/jeu_2412` et `T/pause_2412/retour_2512`. Regarde-les avant de juger un rendu.
- La force du grain (`detailNormalTexture.scale`) est perdue par l'exporteur officiel : une étape après l'export la remet, rien à faire dans les pièces.
- **Pièce oubliée : la palette du loquet extérieur.** Porte de capot ouverte, une palette claire à petit crochet se dresse au-dessus du bord de la porte, à la place du loquet avant (vraie : vidéo à 934 s, et image 930_7 ; `contre_examen_1/oublis_visibles.png`). À créer des deux côtés, enfant de PORTE_G et PORTE_D, aluminium clair, 400 triangles chacune ; couchée porte fermée, dressée porte ouverte (elle se lève avant que la porte parte ; mouvement supposé, à dire).
- Dedans des portes : un seul brun, nervures douces ; joint rouge plus clair (rose-rouge à 934 s).
- Barre rangée contre la PORTE, pas contre le berceau ; le crochet fait partie de la barre et le trou est dans le tube blanc : ta version est la bonne, le plan général était faux.
