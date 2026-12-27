# Comparaison avec deux PC-12

But : situer nos réglages par rapport à deux monoturbines qui volent déjà bien, sans rien recopier.
Écrit le 24/12/2026. Marques : [M] lu dans un fichier ou mesuré, [E] calculé ou estimé par moi.

## 1. Ce qui a été lu

| | Carenado PC-12 | SWS PC-12 (train long) |
|---|---|---|
| Fichiers | `flight_model.cfg`, `engines.cfg` | les deux mêmes, plus ceux de ses hélices |
| Date | 13/12/2024 | réglage d'origine, et version installée retouchée sur ce PC le 10/11/2026 |
| Modèle de vol | moderne, sans calcul de fluide | moderne, avec calcul de fluide sur le corps et la dérive |
| Hélice | tables classiques | tables classiques |

- Lecture seule. Je n'ai ouvert que ces fichiers, et aucun autre avion.
- Les nombres ci-dessous sont **arrondis**. Ils donnent des ordres de grandeur. Aucune table n'est reproduite.
- Quand l'original et la version retouchée du SWS diffèrent, c'est l'original qui est cité.
- Un PC-12 n'est pas un TBM : plus lourd, aile plus grande, vol plus lent. Les grandeurs sont donc ramenées à la taille de chaque avion.

**Comment les grandeurs sont ramenées**
- Inertie : `k = √(I/m)` à vide, puis `2k/longueur` (tangage) et `2k/envergure` (roulis, lacet).
- Train : écrasement statique divisé par la course totale.
- Empennage : volume `S_h · l_h / (S · c)`, puis volume × pente de portance.
- Dérive : volume `S_v · l_v / (S · b)`, puis volume × pente × 2 (la surface est comptée deux fois par le simulateur).
- Traînée du train : `CD × S`, en pieds carrés.

## 2. Origine du modèle et masses

| | Carenado | SWS | Nous |
|---|---|---|---|
| Roue avant, depuis l'origine du modèle | 10 pi devant | 10 pi devant | **7,5 pi derrière** |
| Roues principales | 1,4 pi derrière | 1,3 pi derrière | 17 pi derrière |
| Centre de gravité à vide | 1,5 pi devant | 0,8 pi devant | **15,5 pi derrière** |
| Masse maximale / à vide (lb) | 10000 / 5600 | 10400 / 5500 | 7650 / 4784 |
| Charge de l'aile (lb/pi²) | 36 | 38 | 39 |
| Tangage, 2k/L | 0,48 | 0,54 | **0,38** |
| Roulis, 2k/b | 0,41 | 0,27 | 0,25 |
| Lacet, 2k/b | 0,37 | 0,53 | 0,36 |

À retenir
- Les deux PC-12 ont l'origine de leur modèle **entre les roues principales et le centre de gravité**. La nôtre est 1,1 m devant l'hélice.
- Le développeur du SWS a signalé en 2023 que son avion glissait de côté en virage quand l'origine était à la cloison pare-feu. Son repère était alors à 9,8 pi de l'origine. Il est à 19,8 pi dans le fichier actuel : l'origine a reculé de 10 pi [M, fil 6672 du forum et fichier].
- Notre inertie en tangage est basse. Le nez réagira plus vite que sur les deux autres.

## 3. Train d'atterrissage

| | Carenado | SWS | Nous |
|---|---|---|---|
| Roue avant : part de la course utilisée à l'arrêt | 32 % | 29 % | **68 %** |
| Roues principales | 20 % | 33 % | **80 %** |
| Course totale (pi), avant / principales | 0,6 / 1,0 | 1,0 / 1,0 | 0,6 / 0,54 |
| Amortissement, avant / principales | 0,8 / 0,5 | 0,9 / 0,9 | 0,6 / 0,6 |
| Exposant du ressort | 1 / 1 | 1,5 / 1 | **3 / 4** |
| Braquage maximal | 22° | 36° | 20° |
| Braquage complet jusqu'à, minimal à partir de (pi/s) | 40 / 40 | 16 / 140 | 20 / 50 |
| Braquage restant à grande vitesse | 0,2 | 0 | 0,25 |
| Vitesse d'impact qui casse (pi/min) | 2000 | 700 et 1500 | 2000 |
| Nouveau modèle de contact | non | oui | non |

À retenir
- Aucun des deux n'écrase son train au-delà du tiers. La documentation dit 30 à 50 %.
- Un exposant de 1 à 1,5 suffit. Avec 3 ou 4, le ressort est mou au début puis dur d'un coup.
- Le SWS ne garde **aucun** braquage à grande vitesse : l'avion ne zigzague pas au décollage.

## 4. Aile, polaire, volets

| | Carenado | SWS | Nous |
|---|---|---|---|
| Allongement | 10,1 | 10,2 | 9,15 |
| Traînée parasite CD0 | 0,024 | 0,020 | 0,025 |
| Oswald effectif (e / scalar) | 0,71 | 0,51 | 0,645 |
| K de la traînée induite | 0,044 | 0,061 | 0,054 |
| Portance où la traînée induite est nulle, lisse / volets | 0 | −0,1 / 0,4 | 0,1 / 0,4 |
| Pente de portance (par radian) | 5,1 | 3,3 | 5,0 |
| Portance maximale lisse | 1,1 | 1,2 | 1,70 |
| Portance ajoutée par les volets | 1,3 | 1,2 | 0,97 |
| Traînée ajoutée par les volets | 0,10 | 0,10 | 0,06 |
| Traînée du train, CD × S (pi²) | 12,5 | 5,3 | **1,9** |
| Part de la portance des volets à incidence nulle | 0,5 | 0,6 à 0,75 | 0,5 |
| Recul du centre de portance avec les volets (pi) | 0 | 1 à 3 | 0 |
| Dièdre | 6° | 6° | 6,2° |
| Vrillage | +2° | 0 | −3° |
| Cambrure | 1 | 2,5 | 1 |
| Épaisseur relative | 0,10 | 0,07 | 0,05 |
| Effet de sol sur la portance, Mach 0 / 0,1 / 0,2 | 1,10 / 1,08 / 1,06 | 1,10 / 1,06 / 1,03 | **1,25 / 1,16 / 1,10** |

À retenir
- Notre polaire lisse se place entre les deux, et elle colle au manuel du TBM (1 % d'écart en croisière, `perf.py`).
- Notre portance maximale est plus forte, et c'est juste : elle rend les vitesses de décrochage du manuel à 2 kt près.
- Notre train traîne trois à six fois moins que les leurs. Notre propre manuel demande environ 5,8 pi² (CD 0,03) [E].
- Notre effet de sol est deux fois trop fort.
- Le SWS recule la portance des volets et en donne plus dès l'incidence nulle : le nez descend quand on les sort, comme en vrai.

## 5. Empennage et gouvernes

| | Carenado | SWS | Nous |
|---|---|---|---|
| Volume d'empennage horizontal | 1,0 | 0,9 | 0,93 |
| Pente effective de l'empennage | 2,4 | 2,2 | **4,2** |
| Volume × pente (stabilité) | 2,4 | 2,0 | **3,9** |
| Autorité à cabrer (volume × pente × angle utile, degrés) | 67 | 40 | 70 |
| Volume de dérive | 0,067 | 0,080 | 0,042 |
| Pente de direction × efficacité | 0,3 | 3,1 | 2,2 |
| Effet de girouette de la dérive, par radian | 0,04 | 0,50 | 0,18 |
| Butées profondeur (cabrer / piquer) | 28 / 15 | 20 / 21 | 30 / 10 |
| Butées ailerons (haut / bas) | 27 / 13 | 20 / 15 | 15 / 20 |
| Butée direction | 30 | 25 | 35 |
| Courbe des commandes autour du neutre | adoucie, 0,7 | adoucie, 0,4 à 0,5 | **aucune** |
| Compensateur au départ | 4° | 0 | 0 |
| Efficacité du compensateur | 1,4 | 0,5 | 1 |
| Butée du compensateur | 15° | 90° | 15° |
| Calage de l'empennage | 0 | 0,7° | 0 |

À retenir
- Les deux divisent la pente de l'empennage par deux environ par rapport à la théorie. Nous l'avons laissée à sa valeur théorique : notre avion sera bien plus stable, donc lourd du nez.
- Les deux adoucissent les commandes autour du neutre. C'est utile avec un manche de bureau.

## 6. Réglages [FLIGHT_TUNING]

| Clé | Carenado | SWS (origine) | Nous |
|---|---|---|---|
| Stabilité tangage / roulis / lacet | 0,9 / 1 / 0,9 | 2 / 1 / 1 | absentes, donc 1 |
| Stabilité gyroscopique | 0 | 1 / 1 / 1 | absentes, donc 0 |
| Couple moteur en roulis | 0,1 | 1 | absent, donc 1 |
| Lacet d'hélice | 0,25 | 1 | absent, donc 1 |
| Précession tangage / lacet | 0,2 / 0,3 | 1 / 1 | absentes, donc 1 |
| Souffle sur les gouvernes | 0 | 0 (le calcul de fluide le remplace) | absent, donc 0 |
| Direction calée contre le souffle | 0 | 1 | absente, donc 1 |
| Traînée induite, lisse | 1,4 | 1,5 | 1,24 |
| Vent de travers au sol | par défaut | toujours réel | par défaut |
| Tenue des pneus à grande vitesse | 1 | 3 | absente, donc 1 |

À retenir
- Deux écoles : Carenado efface presque tous les effets de l'hélice, SWS les garde tous.
- Les retouches du 10/11/2026 sur le SWS vont dans le même sens : moins de couple et de lacet d'hélice (0,8 et 0,7), deux fois plus d'amortissement en lacet, axe moteur remis droit, pneus plus adhérents, effet de sol plus doux. C'est un **indice du goût du pilote**. Garder ces valeurs en réserve pour nous si l'avion paraît difficile.

## 7. Décrochage

| | Carenado | SWS | Nous |
|---|---|---|---|
| Fin de la perte de portance (part de l'incidence de décrochage) | par défaut (1,1) | 1,25 | 1,1 |
| Forme de la chute | par défaut (0,8) | 1,8 | 0,8 |
| Vitesse de décollement / recollement | par défaut (1 / 1) | 0,2 / 0,8 | 1 / 1 |
| Incidence ajoutée aux ailerons | par défaut (0) | 3° | 0 |

À retenir : le SWS adoucit nettement le décrochage. Le vrai TBM n'est pas brutal volets sortis : le même sens convient.

## 8. Moteur et hélice

| | Carenado | SWS | Nous |
|---|---|---|---|
| Modèle d'hélice | classique | classique | **moderne** |
| Diamètre (pi) | 8,8 | 8,8 | 7,6 |
| Inertie de l'hélice (slug·pi²) | 76 | 33 à 35 | 13 |
| Inertie / diamètre⁵ (× 1000) | 1,5 | 0,65 | 0,52 |
| Calage au ralenti sol | 15° | 6° | 8° |
| Calage en inversion | −15° | −17,5° | −9,3° |
| Limiteur de régime en inversion | non | **oui** | en commentaire |
| Butée d'inversion de la manette | −0,15 | −0,66 | −0,25 |
| Ralenti du générateur de gaz (Ng) | 62 à 70 % | 65 à 78 % | 50 à 58,5 % |
| Régulateur de carburant P / I / D | 0,1 / 0,01 / 0,1 | 0,15 / 0,05 / 0,01 | 0,05 / 0 / 0 |
| Axe de poussée, bas / droite | 0 / 0 | 2° / −1,5° (gauche) | 1° / 3° |

À retenir
- Les deux ont gardé l'hélice classique. Le développeur du SWS dit sur le forum qu'il la juge plus fiable pour un turbopropulseur. L'hélice moderne reste possible, mais demande un limiteur et un contrôle en jeu.
- Le SWS dévie l'axe de poussée vers la **gauche** alors que les vrais moteurs sont déviés vers la droite : signe que l'effet de souffle du jeu ne correspond pas à la réalité et se corrige au ressenti.
- Notre Ng de ralenti plus bas est normal : c'est la valeur du manuel du TBM.

## 9. Un PC-12 mesuré dans le jeu

Le lot d'essais a fait rouler un « PC-12 NGX VIP » le 24/12 (`enregistreur/essais_jeu/`). Ce n'est sans doute aucun des deux avions ci-dessus : son braquage (60°) et l'écrasement de son train n'y correspondent pas. Il sert donc seulement de repère [M] :

| Mesure | Valeur |
|---|---|
| Poussée au ralenti, à l'arrêt | environ 700 lb à 7900 lb de masse |
| Freins lâchés au ralenti | part tout seul, 21 kt au bout de 20 s |
| Résistance au roulement | 0,017 à 0,019 fois le poids |
| Écrasement à l'arrêt | 77 % à l'avant, 48 % aux roues principales |
| Braquage, palonnier à fond | 60° jusqu'à 5 kt, 45° vers 10 kt, 27° vers 14 kt, 12° au-dessus de 16 kt |
| Freinage, pédales à fond | 0,37 fois le poids ; tient l'avion à l'arrêt sous 0,33 fois le poids de poussée |
| Freinage, pédales à 46 % | 0,22 fois le poids, 0,38 sous 3 kt |

Un ralenti trop puissant est donc un défaut courant. Le manuel du TBM dit l'inverse pour notre avion : le ralenti sol ne suffit pas pour rouler.

## 10. Ce que nous en tirons

1. Rapprocher l'origine du modèle du centre de gravité si le virage au sol est faux.
2. Train écrasé à 48 et 58 % de sa course au lieu de 67 et 80 %, exposant 2, amortissement 0,8.
3. Pente d'empennage ramenée vers 3, avec plus d'angle pour garder l'autorité.
4. Traînée du train multipliée par trois, effet de sol divisé par deux.
5. Portance des volets donnée dès l'incidence nulle, et centre de portance un peu reculé.
6. Section [FLIGHT_TUNING] remplie, avec les effets d'hélice à 1, puis réduits si le pilote le demande.
7. Limiteur de régime en inversion.

Les valeurs proposées viennent du manuel du TBM 960 et des calculs, pas de ces deux fichiers. Elles sont dans `variante_conseillee.json` et `variante_helice.json`, et expliquées dans `critique.md`.
