# Coordinateur, 5 h 45 : corrections à prendre en compte tout de suite

- Deux contre-examens indépendants ont repris l'examen de départ : `T/refonte/contre_examen_1/CAHIER.md` (moteur, portes, extérieur) et `contre_examen_2/CAHIER.md` (trains, hélice, sièges, cabine). Ce qu'ils corrigent est reporté ici ; en cas de désaccord avec un ancien cahier, **c'est ce chapitre qui vaut**.
- Le joueur regarde souvent de 8 à 13 m, là où le jeu montre le niveau 1 : une pièce doit être belle et sans trou à ce niveau aussi. Juge à 8, 10 et 13 m en plus des gros plans.
- De vraies captures du jeu existent : `T/essai_2312/jeu_2412` et `T/pause_2412/retour_2512`. Regarde-les avant de juger un rendu.
- La force du grain (`detailNormalTexture.scale`) est perdue par l'exporteur officiel : une étape après l'export la remet, rien à faire dans les pièces.
- **Batterie (CAISSON_ISOLE) trop pâle et trop régulière** : c'est la plus grande surface visible à gauche. Le vrai est un aluminium gaufré à grands plis, avec des creux et des reflets durs (854, 877, 906, 934 s ; `contre_examen_1/oublis_visibles.png`). Pas de sangle ni de fermoirs : ils ne sont sur aucune image.
- Les filets blancs de 1 mm (n171, 172, 174, 175, 177, 178) restent en volume (334 triangles) : peints, ils seraient flous.
- Avant d'ôter n155 à n158, mener les câbles aux bornes ; n123 (très visible à droite, sur aucune photo) part en premier.
- Les caméras `video=` de `refonte/outils/regarde.py` ont été remises en place à 3 h 33 (elles étaient décalées de 3,98 pouces en longueur).
