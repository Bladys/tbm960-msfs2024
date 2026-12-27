# Refonte du TBM 960 : plan pièce par pièce (25/12/2026, 3 h 20)

Six examens (moteur, portes, extérieur, trains et hélice, sièges et cabine, budget) : dossiers `moteur portes exterieur trains_helice sieges_cabine budget`, fichier `CAHIER.md` de chacun. Règles communes : `CONTRAT.md`. Ce plan dit quoi garder, quoi refaire, combien ça pèse et dans quel ordre.

## 1. Ce que l'examen a changé dans le diagnostic
1. **Les « bugs » des photos viennent d'abord du jeu, pas des formes.** Le modèle du fuselage a 509 984 sommets pour une limite de 250 000 : au-delà de 10 m le jeu affiche notre version allégée (80 834 triangles au lieu de 514 085), qui a des trous autour des portes. Remède : couper le fuselage en quatre modèles et refaire les versions allégées.
2. La porte pilote qui s'ouvrait mal est la pièce provisoire du poste d'essai ; l'original est intact et conforme à la photo de F-HAHF.
3. Formes du fuselage : 8 mm d'écart moyen sur trois photos du vrai 960. On garde les formes. Un seul défaut : un pli de 10 cm à l'avant des deux carénages d'emplanture.
4. Moteur : des pièces entières (bulbe et venturi inox) étaient effacées à l'export, et les ombres étaient calculées portes fermées, donc presque noires.
5. La finesse manquait surtout à cause de planches mal remplies (38 à 54 %), et du relief trop petit pour une planche : il passe en bandes répétées à 16 pixels par mm.

## 2. Pièce par pièce
| Zone | Décision | Triangles, avant → visé | Planches (couleur + COMP + relief) |
|---|---|---|---|
| Peaux avant, cabine, arrière ; carénages d'emplanture | garder les formes, refaire la maille, le pli des carénages, les joints et vis en relief | 113 000 → 100 000 | A, F, B : 4K + 2K + 2K chacune, bandes H et N |
| Vitres, feux, étiquettes | retoucher (entourage du pare-brise, liserés des hublots) | 15 900 → 15 000 | étiquettes 4K |
| Empennage, antennes, petits équipements | retoucher ; antennes trop lourdes | 125 700 → 65 000 | Q : 4K + 2K + 2K |
| Porte cabine et escalier, porte pilote, coffre, issue | refaire l'intérieur, les cadres, les mécanismes | 186 500 → 213 000 au plus (budgets donnés aux auteurs) | D : 4K + 2K + 2K ; P : 4K + 2K + 4K ; T : 4K + 2K + 2K |
| Cabine sans sièges | refaire | 59 300 → 70 000 | C et G : 4K + 2K + 2K ; moquette et carbone répétés |
| Quatre sièges passagers | refaire au niveau de la photo cible | 13 500 → 100 000 | S : 4K + 2K + 4K, cuir répété, rubans et coutures en bandes |
| Capot | garder la forme, refaire dedans, cadres et barre | 120 800 → 85 000 | dehors et dedans : 4K + 2K + 2K |
| Moteur et son entourage | refaire | 325 400 → 225 000 à 273 000 | deux jeux 4K + 2K + 4K |
| Hélice et cône | garder la forme, refaire les matières | 81 300 → 55 000 à 65 000 | pales 4K + 2K + 2K ; cône 2K |
| Ailes, volets, mécanismes | garder les formes, alléger, corriger boudins et saumons | 251 400 → 180 000 | peaux : deux jeux 4K + 2K + 2K ; volets 4K + 2K + 2K |
| Trois jambes, trois roues | garder les formes, refaire peintures et petites pièces | 256 000 → 200 000 | T et J : 4K + 2K + 2K ; roue 2K |
| Logements et trappes de train | refaire l'habillage | 80 300 → 60 000 | SOUTE et PUITS_PRINCIPAL : 4K + 2K + 2K |
| Groupe de parc | remplacer par le Guinault GB2/3 | 74 000 → 50 000 | une feuille 4K |
| Cales ; tablette | retoucher | 48 700 → 24 000 ; 17 000 | 1K ; 2K |
| Poste de pilotage détaillé | en pause (`pause_2412/REPRISE.md`) | 214 200 → 230 000 | sept jeux |
| **Total** | | **1,98 M → 1,69 à 1,74 M** | **≈ 1,02 Go avec le poste détaillé fini** (980 Mo sans la refonte) ; tout en 4K partout : 1,5 Go, trop lourd |

## 3. La barre du capot et les tuyaux
- La barre est tenue par un vrai support : elle porte elle-même un crochet en Z, qui entre dans la bouche percée du gros tube blanc du bâti (gousset, axe et goupille) ; elle se range contre la PORTE du capot, des deux côtés. (Corrigé à 5 h 45 : le plan disait l'inverse.)
- 200 tuyaux recensés (`moteur/inventaire_tubes.txt`) : 102 gardés, 22 retouchés, 35 raccordés à leurs deux bouts, 13 enlevés, 28 n'existaient plus. Règle : un tuyau sans rôle ou qui finit dans le vide disparaît.

## 4. Qui fait quoi, dans quel ordre
1. En route : portes (3 auteurs), moteur (3 auteurs et la chaîne d'images), trains et hélice (3 auteurs), Guinault (6 auteurs), découpe du fuselage (1), contre-examen (2).
2. Ensuite : extérieur (peaux, empennage, ailes), puis cabine et sièges.
3. Chaque zone : auteur, juge indépendant qui regarde les images sans connaître l'auteur, correcteur.
4. Fin : images définitives de toutes les planches, cinq livrées, étapes de l'avion complet, contrôle contradictoire, compilation (jeu fermé, connexion Xbox de la personne), essai en jeu.

## 5. Durée honnête
Mesuré cette nuit : 1 h pour l'examen, 2 h pour l'outillage, 3 à 4 h par zone (auteur, juge, corrections), cinq zones dont trois à la fois ; 3 à 4 h pour les images définitives, les livrées et l'assemblage ; 1 à 2 h pour compiler et essayer. **Soit 18 à 22 h depuis 1 h du matin : fin entre 19 h et 23 h le 25/12**, si le PC reste allumé et le jeu fermé pour la compilation. Une première version avec portes, moteur, trains, Guinault et fuselage découpé peut être essayée avant, dans l'après-midi. Le poste de pilotage détaillé demande 8 à 10 h de plus, en partie en parallèle.
