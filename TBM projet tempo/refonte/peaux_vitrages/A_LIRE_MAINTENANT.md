# Coordinateur, 5 h 45 : corrections à prendre en compte tout de suite

- Deux contre-examens indépendants ont repris l'examen de départ : `T/refonte/contre_examen_1/CAHIER.md` (moteur, portes, extérieur) et `contre_examen_2/CAHIER.md` (trains, hélice, sièges, cabine). Ce qu'ils corrigent est reporté ici ; en cas de désaccord avec un ancien cahier, **c'est ce chapitre qui vaut**.
- Le joueur regarde souvent de 8 à 13 m, là où le jeu montre le niveau 1 : une pièce doit être belle et sans trou à ce niveau aussi. Juge à 8, 10 et 13 m en plus des gros plans.
- De vraies captures du jeu existent : `T/essai_2312/jeu_2412` et `T/pause_2412/retour_2512`. Regarde-les avant de juger un rendu.
- La force du grain (`detailNormalTexture.scale`) est perdue par l'exporteur officiel : une étape après l'export la remet, rien à faire dans les pièces.
- Vis et joints sont DÉJÀ peints dans la couleur : un relief posé à côté se verrait en double (un pixel de peinture vaut 1,4 à 2,3 mm). Caler chaque bande H ou N exactement sur la marque peinte, ou ôter la marque peinte.
- Vitres : un voile très léger de poussière et de micro-rayures (930_4, 930_5) ; aujourd'hui le verre est parfait.
- Ne noircis pas antennes ni support de radar dans la planche de base : ils sont blancs sur N132, un vrai 960 noir. La livrée du joueur s'en occupe.

## 25/12, 7 h 12 : le verre des hublots est trop bleu dans le jeu
Vu sur la planche d'essai (case 33, `refonte/essais/planche_jeu/jeu_jour/29_verres_face.png` et `jeu_nuit/29_verres_face.png`) : l'image de verre actuelle donne une vitre bleue. Une pastille blanche derrière elle devient bleue, et la nuit une lampe de cabine paraît bleue du dehors. Compare avec les photos du vrai 960 (verre presque neutre, un peu gris), puis propose une teinte neutre et plus claire pour les hublots et le pare-brise ; garde les bandes et bords peints. Dans le jeu, la couleur du verre multiplie ce qu'on voit au travers.


> **Coordinateur, 25/12, 11 h 50 : TA ZONE EST PRIORITAIRE, en mode économe.** L'utilisateur veut d'abord : porte, fuselage, cockpit, séquence de démarrage. Il reste environ 28 % du quota de la semaine. Moteur, trains, cabine et Guinault sont en pause : les places de calcul sont à vous.
1. Finis le tour en cours. Nouveau tour seulement pour un défaut qui se VOIT dans le jeu à la distance normale (trou, jour, pièce qui traverse, couleur fausse, texture cassée, animation fausse).
2. Un détail que seul un gros plan montre : noté « à reprendre plus tard ».
3. Ce qui compte le plus : la porte, le fuselage et le poste se touchent sans jour, sans croisement et sans ligne noire ouverte, vus du siège pilote et de dehors.
4. Tous les contrôles obligatoires restent dus (trous, croisements, noms, animations, triangles et sommets). Ce qui n'est pas contrôlé est écrit « non contrôlé ».
5. N'attends jamais par une suite de `sleep` : chaque réveil relit tout ton contexte. Lance le calcul en tâche de fond et termine ton message, tu seras réveillé à la fin. Regarde des planches réduites, pas chaque image une par une.
6. Compte rendu court (60 lignes au plus) dans `COMPTE_RENDU.md`, puis rends la main.
