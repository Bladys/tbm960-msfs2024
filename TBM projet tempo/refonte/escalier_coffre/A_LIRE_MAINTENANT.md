# Coordinateur, 5 h 45 : corrections à prendre en compte tout de suite

- Deux contre-examens indépendants ont repris l'examen de départ : `T/refonte/contre_examen_1/CAHIER.md` (moteur, portes, extérieur) et `contre_examen_2/CAHIER.md` (trains, hélice, sièges, cabine). Ce qu'ils corrigent est reporté ici ; en cas de désaccord avec un ancien cahier, **c'est ce chapitre qui vaut**.
- Le joueur regarde souvent de 8 à 13 m, là où le jeu montre le niveau 1 : une pièce doit être belle et sans trou à ce niveau aussi. Juge à 8, 10 et 13 m en plus des gros plans.
- De vraies captures du jeu existent : `T/essai_2312/jeu_2412` et `T/pause_2412/retour_2512`. Regarde-les avant de juger un rendu.
- La force du grain (`detailNormalTexture.scale`) est perdue par l'exporteur officiel : une étape après l'export la remet, rien à faire dans les pièces.
- Renfoncement de l'escalier : un point blanc reste visible dans le coin depuis dehors, dans le jeu (constat 19) : aucun jour.
- Noms de clic à ne jamais perdre : ESCALIER_MESH, PORTE_SOUTE_MESH, ISSUE_MESH, ISSUE_BAIE_MESH, GPU_TRAPPE_MESH, PRISE_DE_PARC_MESH, GPU_CABLE.


> **Coordinateur, 25/12, 11 h 50 : TA ZONE EST PRIORITAIRE, en mode économe.** L'utilisateur veut d'abord : porte, fuselage, cockpit, séquence de démarrage. Il reste environ 28 % du quota de la semaine. Moteur, trains, cabine et Guinault sont en pause : les places de calcul sont à vous.
1. Finis le tour en cours. Nouveau tour seulement pour un défaut qui se VOIT dans le jeu à la distance normale (trou, jour, pièce qui traverse, couleur fausse, texture cassée, animation fausse).
2. Un détail que seul un gros plan montre : noté « à reprendre plus tard ».
3. Ce qui compte le plus : la porte, le fuselage et le poste se touchent sans jour, sans croisement et sans ligne noire ouverte, vus du siège pilote et de dehors.
4. Tous les contrôles obligatoires restent dus (trous, croisements, noms, animations, triangles et sommets). Ce qui n'est pas contrôlé est écrit « non contrôlé ».
5. N'attends jamais par une suite de `sleep` : chaque réveil relit tout ton contexte. Lance le calcul en tâche de fond et termine ton message, tu seras réveillé à la fin. Regarde des planches réduites, pas chaque image une par une.
6. Compte rendu court (60 lignes au plus) dans `COMPTE_RENDU.md`, puis rends la main.
