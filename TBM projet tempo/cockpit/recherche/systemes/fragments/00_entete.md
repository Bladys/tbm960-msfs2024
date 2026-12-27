# Faits : les systèmes du TBM 960, pour un avion de niveau « study level »

Domaine : les systèmes, les procédures, les performances, et ce que MSFS 2024 sait déjà faire. Écrit le 23 décembre 2026.

## 0. Mode d'emploi

**Document de base.** « Pilot's Information Manual » du TBM 960, P/N DMMPIPYEE0EN, édition 0, révision 04, 945 pages. « p. 330 » veut dire page 330 du fichier PDF, pas le numéro imprimé en bas de page.

**Marques.**

| Marque | Sens |
|---|---|
| [D] | document officiel, avec sa page. Sans autre nom, c'est le manuel. « SDK » = documentation Microsoft / Asobo |
| [M] | mesuré, avec la figure et la précision |
| [E] | estimé ou déduit. À vérifier |
| [W] | page publique qui n'est pas un document officiel (presse, forum, boutique) |

Dans un tableau, toutes les lignes sont [D] sauf mention contraire. Une colonne marquée [E] dans son titre l'est en entier.

**Fichiers qui vont avec.**

| Fichier | Contenu |
|---|---|
| `faits_systemes.json` | les tableaux de ce document, en données : messages, voyants, sons, disjoncteurs, commandes, minuteries, limites, pannes, points de performance, classement, étapes |
| `faits_commandes.md` et `.json` | autre domaine : chaque pièce du poste, sa place, son mouvement. Vérifié : les 91 disjoncteurs y ont les mêmes noms et les mêmes barres qu'ici |
| `faits_avionique_cas.json` | autre domaine : les mêmes 86 messages, avec la première action et la donnée à simuler. Les deux listes, faites séparément, donnent les mêmes noms et les mêmes couleurs |

**Modifications d'avion citées par le manuel.** Il faut choisir une version et s'y tenir.

| Modification | Effet sur les systèmes | Page |
|---|---|---|
| MOD70-0753-00C | seuils des messages ITT, OIL PRESS, OIL TEMP ; ajoute FEATHER SECURED | 339, 752-754, 764 |
| MOD70-0800-00 | poussoirs SEATS HTRS et CB LIGHT à voyant, bouton BARO du pilote à gauche. Listes : « jusqu'au n° 1463 » et « à partir du n° 1465 » | 328, 618-620, 674, 820 |
| MOD70-0793-25 | habillage de l'issue de secours | 661, 663 |

Conseil [E] : prendre l'avion récent, avec les trois modifications.

## 1. À retenir

1. **Le 960 est un avion à calculateurs.** Une manette, un interrupteur de démarrage tenu 2 s, et le FADEC fait le reste [D 334-336, 745]. Le cœur du travail est donc un programme, pas de l'animation.
2. **Le manuel donne assez de nombres pour programmer.** Relevés ici : {{N_CAS}} messages, {{N_SONS}} alarmes sonores, {{N_DISJ}} disjoncteurs, {{N_TEMPS}} minuteries, {{N_PANNES}} pannes avec leur page, {{N_POINTS}} points de performance.
3. **{{N_ORG}} organes sont touchés par les procédures.** Les plus cités : manette, volets, INERT SEP, sélecteur de réservoir, touches AFCS, allumage, mode dégivrage, BLEED.
4. **MSFS 2024 simule déjà** le réseau électrique, le carburant, l'hydraulique, l'air, le givre, l'usure et une turbine libre [D SDK]. **Rien trouvé dans sa documentation** pour l'oxygène, un FADEC qui démarre et protège, un détecteur de givre, un séquenceur de réservoir tout fait, l'EDM et HomeSafe.
5. **Un seul module de calcul (WASM) suffit** [E]. Il porte le FADEC, l'hélice, le carburant, la cabine, le givre, les alarmes et les pannes. Il parle au poste 3D et aux écrans par des variables L:.
6. **L'usure native du moteur est un piège.** Sur le TBM 850 d'un autre éditeur, elle a détruit la turbine sans prévenir [W]. Il faut la couper et garder la nôtre.
7. **Notre paquet actuel part de loin** [M sur la version 0.3.0] : une barre électrique, aucun disjoncteur, hydraulique et air vides, usure coupée, pas de module.
8. **Trois préalables** : ailes, volets et train principal modélisés ; commandes cliquables ; module vide qui se charge dans le simulateur.
9. **Ordre conseillé** : électricité, moteur et hélice, carburant, train et volets, air et oxygène, givre, alarmes, automanette, pannes et état gardé, HomeSafe en dernier.
10. **Le manuel n'est pas complet sur l'avionique.** Il renvoie au guide Garmin 190-02923-00 [D 620]. Nous ne l'avons pas.

