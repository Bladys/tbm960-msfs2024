# Budget du poste et de l'avion entier (25/12/2026, 9 h 05)

Décision du coordinateur (8 h 52) : **le 4K reste.** Plafond de l'avion entier 1 020 Mo d'images, visée 850 à 900, en ne retirant que ce qui ne se voit pas. Cette version remplace celle de 8 h 42.

**Suite (9 h 07)** : plafond relevé à 1 100 Mo, visée 1 065, sans perte visible. L'objectif de 65 matières est abandonné : on jugera aux images par seconde. Faces cachées : sujet clos. La couleur des volants passe en 2048 dans la copie 4, c'est la seule réduction faite.

**Suite (9 h 37)** : la couleur des volants reste en 4096 (décision revue du coordinateur). Les cartes COMP du poste restent à 2048.

Mesuré sur la répétition finale (`final/projet` : fuselage en quatre modèles + poste neuf), au niveau de détail le plus fin. La mémoire est **calculée** d'après la taille et le format des images, pas lue dans le jeu.

## En bref
| | Aujourd'hui | Repère |
|---|---|---|
| Triangles, avion entier | 1 928 577 | 1 500 000 ; la refonte vise 1,69 à 1,74 M |
| dont poste | 225 168 (12 %) | 275 000 (cahier) |
| Matières, comptées par nom | 80 ; **99 avec le fuselage refait** | 65 |
| Mémoire des images | 907 Mo ; 980 avec les cartes de la coque et du plafond | 1 020 |
| dont poste | 217 Mo ; 290 fini | |
| Appels de dessin | 1 024, dont 589 au poste (86 à son niveau 1) | aucun |

1. **Alerte : avec la refonte, le total calculé est d'environ 1 100 Mo, 80 de trop.** Détail plus bas.
2. **65 matières ne sont pas atteignables** sans fondre les grains fins : environ 76 après toutes les fusions sûres. Liste : `refonte/raccords/FUSIONS_MATIERES.md`.
3. Le poste n'est pas ce qui pèse en triangles : moteur, train avant, portes et fuselage font 44 % de l'avion.

## Le poste, zone par zone
| Zone | Triangles (plafond) | Sommets | Appels | Mo aujourd'hui → fini | Planche occupée | Jamais vus au repos |
|---|---|---|---|---|---|---|
| sieges | 43 896 (45 000) | 37 812 | 41 | 36,4 | 84 % | 14 416 |
| plafond | 35 477 (40 000) | 22 259 | 111 | 0,1 → 36,4 | cartes neuves pas encore intégrées | 3 464 |
| volants | 34 660 (35 000) | 24 598 | 35 | 36,4 | 72 % | 5 102 |
| planche_centre (A) | 25 986 (45 000) | 23 808 | 63 | 36,4 | 51 % | 1 409 |
| coque | 25 852 (40 000) ; 38 986 annoncés | 19 232 | 5 | 0,1 → 36,4 | pas encore livrée | 4 878 |
| planche_cotes (B) | 23 826 (40 000) | 19 523 | 45 | 36,4 | 52 % | 2 409 |
| console | 23 169 (30 000) | 15 176 | 16 | 36,4 | 68 % | 6 989 |
| inscriptions (commun) | 3 136 | 6 236 | 158 | 33,6 | | 16 |
| voyants (commun) | 4 736 | 4 099 | 75 | 1,4 | 13 % | 109 |
| clics, collisions, verres, cache-lumière, 7 écrans | 4 430 | | 40 | 0 | | |

Chaque zone a **une** matière, plus les communes : 20 en tout.

## Faces cachées du poste
Mesure : 92 vues de 600 × 600 points (`outils/jamais_vu.py`), depuis 13 positions de tête, toutes les vues rapprochées et cinq places dehors, vitres transparentes.
- 38 792 triangles sur 225 168 (17 %) ne se voient d'aucune vue, **au repos**.
- **Ne pas les supprimer en bloc.** La plupart appartiennent à des pièces mobiles : siège avancé, dossier, molettes, masques. `SOL_003` et `SOL_004` sortent cachés à 100 % : ce sont le sélecteur et la pompe de secours du train, sous la trappe du plancher.
- Sur les pièces **fixes** : 10 661 triangles, au plus, à examiner par les zones.
- Morceaux entiers jamais vus, retirables après un coup d'œil : environ 1 500 triangles, soit 0,7 % du poste. Dos tournés à tous les yeux : 2 753.
- Conclusion : le gain est faible. **Rien ne presse, aucune zone n'est à reprendre pour cela.**

## Images : ce qui ne se voit vraiment pas
Refait **au réglage du joueur**, où le jeu divise déjà les images par deux. Avant / après : `images/reductions.jpg`, à l'endroit où la pièce change le plus. Écran supposé : 2160 lignes.

| Réduction | Mo | Jugement sur l'image |
|---|---|---|
| Couleur des volants en 2048 | −8,4 | à 50 cm, seuls les contours s'adoucissent à peine : **acceptable** |
| Couleur de la console en 2048 | −8,4 | la moquette devient plus floue : **refusé** |
| Relief du capot en 2048 | −16,8 | des reflets fins disparaissent à 1 m : **refusé** |
| Relief et COMP de l'hélice en 2048 | −25,2 | bords un peu plus mous à 1 m : à juger par la zone |
| Couleur des planches A et B, des sièges | | gardées en 4096 (décision) |

Je retire donc ce que j'écrivais à 8 h 42 (« 34 Mo sans se voir ») : j'avais comparé au plein format.

Sans aucune perte :
| Retrait | Mo |
|---|---|
| Ancien poste et cabine simples : planche `TBM960_CABINE`, dès qu'aucun modèle ne la cite | −19,6 |
| `CKP_VOYANTS_EMIS` est la copie exacte de `CKP_VOYANTS_ALBD` : une seule image suffit | −0,7 |
| Étiquettes des cales : planche occupée à 8 % | −4 environ |
| Ancien groupe de parc (84,0), remplacé par le Guinault (25,9 au budget) | −58 |

Planches les moins remplies, à resserrer par la refonte : `CONE` 29 %, `CABINE` 34 %, `GPU_CAISSE` 36 %, `FUSELAGE_AR` 38 %, `MECANISME_AILE` 39 %. Mieux remplir n'ôte pas de mémoire : cela rend la pièce plus nette à poids égal.

## Avec la refonte : où passent les 1 020 Mo
| Étape | Mo |
|---|---|
| Avion d'aujourd'hui, poste fini | 980 |
| − `TBM960_CABINE`, − ancien groupe de parc, + Guinault | 902 |
| + nouvelles planches : peau centrale 30,8 ; parois 19,6 ; meubles 19,6 ; dedans des portes 44,8 ; escalier et coffre 44,8 ; sièges 36,4 | 1 098 |
| + images répétées déjà posées dans `refonte/avion/projet/texture` : bandes 55,9 ; cartes de grain, moquette, carbone, tôles 61,5 | 1 215 |
| − trains, soute, hélice, capot aux tailles prévues par le cahier de la refonte (4K + 2K + 2K) | 1 123 |
| − cales en 1024, volants, voyants | **1 101** |

Il manque encore à ce compte la planche `TBM960_COUTURES`, pas trouvée dans ce dossier. Pistes, **à essayer avec une image avant / après** :
- `TBM960_BANDES` : trois images 4096, dont la couleur et le COMP en qualité haute ou pleine taille. COMP en 2048 : −8,4. Couleur sans la qualité haute : −11,2, si elle n'a pas besoin de transparence.
- COMP des portes et de l'escalier en 2048 : −16,8.
- Relief des bandes en 2048 : −16,8, le plus risqué, car les points de couture y sont.
- Relief du moteur et de son entourage en 2048 : −33,6, visible capot ouvert.
Les trois premières lignes sans le relief des bandes ramènent à environ 1 065. **Tenir 1 020 demandera donc un choix visible, ou une planche de moins.**

## Ce qui n'est pas prouvé
- La mémoire est calculée. L'analyseur du jeu donnera le vrai chiffre.
- Les images avant / après sont planes, avec une seule lumière : elles ne remplacent pas un coup d'œil en jeu.
- Aucun gain en images par seconde n'est mesuré.
- Les planches de la refonte peuvent encore changer.
