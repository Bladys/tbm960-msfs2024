# Coordinateur, 5 h 45 : corrections à prendre en compte tout de suite

- Deux contre-examens indépendants ont repris l'examen de départ : `T/refonte/contre_examen_1/CAHIER.md` (moteur, portes, extérieur) et `contre_examen_2/CAHIER.md` (trains, hélice, sièges, cabine). Ce qu'ils corrigent est reporté ici ; en cas de désaccord avec un ancien cahier, **c'est ce chapitre qui vaut**.
- Le joueur regarde souvent de 8 à 13 m, là où le jeu montre le niveau 1 : une pièce doit être belle et sans trou à ce niveau aussi. Juge à 8, 10 et 13 m en plus des gros plans.
- De vraies captures du jeu existent : `T/essai_2312/jeu_2412` et `T/pause_2412/retour_2512`. Regarde-les avant de juger un rendu.
- La force du grain (`detailNormalTexture.scale`) est perdue par l'exporteur officiel : une étape après l'export la remet, rien à faire dans les pièces.
- **Bord de porte : la bande grise est LARGE sur le 960** (au moins 19 mm sur F-HAHF, un peu plus sur N960DH ; image `contre_examen_1/levre_porte.png`). Les 6 à 7 mm venaient d'un TBM 910, et « ne pas copier la bande large du 930 » est faux. Donc : bande gris moyen (105 à 116 sur 255 au même éclairage que F-HAHF), finement striée dans sa longueur, 16 à 20 mm, plus le filet clair de 2 mm.
- **Pointe de carénage portée par la porte** : `noir_mat` (métal 0, rugosité 0,65 à 0,75) dessous et sur ses retours, pas `composite_noir` : le coin blanc vu par le joueur est un reflet du soleil (calculé), il faut du mat autant que du noir.
- **Coin arrière bas** : sur les deux vrais 960, un pan d'environ 12 cm sur 7 descend derrière le dernier crochet ; chez nous il est coupé court, en biais vers le haut. À refaire (même image).

## 25/12, 6 h 55 : une seule teinte pour le bas des parois
Le bas du poste et de la cabine est beige par défaut ; le bas des portes est encore sombre, et le mélange serait faux. Prends le même choix que `pieces_fus_cabine_meubles.py` ligne 24 (`PAROI_BASSE`, variable `TBM_PAROI_BASSE`, « claire » par défaut, « sombre » possible) pour les garnitures basses, accoudoirs et bas de montant de la porte. Les deux finitions doivent rester possibles en changeant ce seul réglage ; rends et contrôle la claire.


> **Coordinateur, 25/12, 11 h 50 : TA ZONE EST PRIORITAIRE, en mode économe.** L'utilisateur veut d'abord : porte, fuselage, cockpit, séquence de démarrage. Il reste environ 28 % du quota de la semaine. Moteur, trains, cabine et Guinault sont en pause : les places de calcul sont à vous.
1. Finis le tour en cours. Nouveau tour seulement pour un défaut qui se VOIT dans le jeu à la distance normale (trou, jour, pièce qui traverse, couleur fausse, texture cassée, animation fausse).
2. Un détail que seul un gros plan montre : noté « à reprendre plus tard ».
3. Ce qui compte le plus : la porte, le fuselage et le poste se touchent sans jour, sans croisement et sans ligne noire ouverte, vus du siège pilote et de dehors.
4. Tous les contrôles obligatoires restent dus (trous, croisements, noms, animations, triangles et sommets). Ce qui n'est pas contrôlé est écrit « non contrôlé ».
5. N'attends jamais par une suite de `sleep` : chaque réveil relit tout ton contexte. Lance le calcul en tâche de fond et termine ton message, tu seras réveillé à la fin. Regarde des planches réduites, pas chaque image une par une.
6. Compte rendu court (60 lignes au plus) dans `COMPTE_RENDU.md`, puis rends la main.

## DU COORDINATEUR, 25/12 14 h
Repères de verrou : le manuel dit « all latch pins and hooks correctly engaged, with green marks visible ». Vert verrouillé, vert caché (rouge visible, estimé) dès que la poignée tourne. Détail : point 2 en fin de refonte/porte_pilote/JOURNAL.md.
