# Coordinateur, 5 h 45 : corrections à prendre en compte tout de suite

- Deux contre-examens indépendants ont repris l'examen de départ : `T/refonte/contre_examen_1/CAHIER.md` (moteur, portes, extérieur) et `contre_examen_2/CAHIER.md` (trains, hélice, sièges, cabine). Ce qu'ils corrigent est reporté ici ; en cas de désaccord avec un ancien cahier, **c'est ce chapitre qui vaut**.
- Le joueur regarde souvent de 8 à 13 m, là où le jeu montre le niveau 1 : une pièce doit être belle et sans trou à ce niveau aussi. Juge à 8, 10 et 13 m en plus des gros plans.
- De vraies captures du jeu existent : `T/essai_2312/jeu_2412` et `T/pause_2412/retour_2512`. Regarde-les avant de juger un rendu.
- La force du grain (`detailNormalTexture.scale`) est perdue par l'exporteur officiel : une étape après l'export la remet, rien à faire dans les pièces.
- La pale blanche de la capture est un reflet du soleil (prouvé) : rugosité 0,78 à 0,85 sur la face arrière, 0,60 ne suffit pas.
- Noms à garder : PROP_DETAIL, PROP_ROTATION, HEL_PALE_1 à 5, HELR_PALE_1 à 5, HEL_BETA, HEL_FOURCHE, HEL_FIXE, HELR_FIXE, l'animation PROPELLER_PITCH ; CALES_*_POSER et CALES_*_RETIRER (module CALES_ZONES), CALES_DE_ROUE_MESH ; TAB_ZONE_LOGEMENT, TAB_ZONE_BOUTON, TAB_ZONE_PINCE_H, TAB_ZONE_PINCE_B, TBM960_ECRAN_T.
