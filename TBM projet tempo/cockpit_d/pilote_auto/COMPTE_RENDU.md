# Pilote automatique du TBM 960, copie 5 (25/12/2026)

## Cause
Les réglages qui font suivre les ordres du G3000 ne sont pas dans `systems.cfg` mais dans **`ai.cfg`, section `[STICKANDRUDDER]` : `pitchPID` et `rollPID`**. Les nôtres étaient les valeurs par défaut de la documentation (I = 0,01 en tangage, 0,001 en roulis).
Le terme I doit trouver l'équilibre (couple d'hélice, carburant, vitesse, puissance). Il est trop petit : l'écart d'équilibre présent à l'engagement n'est presque jamais rattrapé, et P seul ne compense pas.

Ce ne sont ni les vitesses maximales, ni nos systèmes : aucun de nos codes n'écrit les gouvernes, et les trims électriques n'agissent que si l'interrupteur est actionné. Les tables d'élasticité (0,14 à 0,43 du débattement de profondeur entre 150 et 266 kt) réduisent l'autorité du pilote automatique ; elles font partie du ressenti approuvé, on n'y touche pas.
`ELEVATOR POSITION` à 0 est normal : en tangage, le jeu agit par le compensateur (`pitch_use_elevator_only = 0`, défaut).

## Preuves
| Constat | Source | Statut |
|---|---|---|
| Seuls `pitchPID` et `rollPID` règlent le suivi avec le G3000 | doc G3000 ; réponse d'Asobo (forum) | prouvé |
| Tangage v6 : compensateur = départ + P x taux de tangage lissé sur 1,8 s - 0,034°/s | ajustement, R² 0,999 | prouvé |
| Cette pente est celle d'un I égal à environ 1 % de P (calcul 0,027°/s) : il faudrait plus d'une minute pour rattraper 2,5° | v6 | déduit, écart 25 % |
| Roulis v6 rejoué avec les PID d'origine et un écart d'équilibre de 0,025 aileron : 14,6° -> 2,0° en 26 s, mesuré 2,8° | modèle, erreur 0,7° | prouvé à ce niveau |
| Roulis v5 (14 à 53 s) : écart 0,031, erreur 1,8° ; pointe calculée 33°, mesurée 36° | modèle | bon ordre de grandeur |
| Tangage v6 rejoué : erreur 0,8 à 1,5° ; la vitesse et l'inclinaison ne sont pas dans le modèle | modèle | ordre de grandeur |
| ALT avec un compensateur décalé de 2,5° : 440 ft de trop calculés, 385 ft mesurés (6 720 contre 6 335) | modèle et lois ALT de Working Title | concordant, décalage supposé |

**Figeage.** Dans v5, l'aileron saute de 0,20 à 0,06 au relâchement : c'est l'emballement dû au figeage, limité aux premières secondes. L'écart d'équilibre reste le même dans v5 (0,031) et dans v6 (0,025), en vol libre depuis longtemps : la faiblesse est réelle, pas un effet du figeage. v3 et v4 (palonnier braqué) ont été écartés.

## Modèle de l'avion
Échelons à la main de la 0.7.0 (`vol_..._210555.csv`, 95, 125 et 170 kt), erreurs 0,04 à 0,13°.

| | 125 kt | 170 kt | au-delà et 28 000 ft |
|---|---|---|---|
| Roulis : amortissement / taux par aileron entier | -5,1 /s, 108°/s | -6,6 /s, 155°/s | extrapolé (127 à 227°/s) |
| Tangage : pulsation / amortissement | 2,6 rad/s, 0,44 | 3,4 rad/s, 0,45 | extrapolé |
| 1° de compensateur | 0,9°/s environ | 0,9°/s environ | 0,66 à 0,97°/s, **estimé** |

L'effet du compensateur n'a jamais été mesuré seul ; les réglages ont donc été essayés avec un effet de x0,5 à x2 et un retard de 1 à 2,5 s. Le modèle ne pompe pas, même à x12, mais il ignore les retards internes du jeu : ce n'est pas une garantie.

## Trois jeux
| | origine | **conseillé** | doux | ferme |
|---|---|---|---|---|
| pitchPID | 1, 0.01, 2, 0.6, 5 | **2, 0.5, 4, 1, 5** | 1.5, 0.2, 3, 1, 5 | 3, 1, 6, 1, 5 |
| rollPID | 1, 0.001, 1, 0.5, 8 | **2, 0.5, 1, 8, 8** | 1.5, 0.2, 1, 8, 8 | 3, 1, 1, 8, 8 |
| Assiette 0 -> 5° (à 0,5° près) | 6 à 7 s | **4,1 à 4,3 s** | 4,5 à 5 s | 3,8 à 4,0 s |
| Cas v6 : 7,7° -> 0 | plus de 30 s | **7 s** | 10 s | 6 s |
| Dépassement d'assiette | - | **0,3°** | 0,3° | 0,3° |
| Taux de roulis en virage | 1,9°/s | **2,7°/s** | 2,4°/s | 2,8°/s |
| Dépassement d'inclinaison | - | **0,6°** | 0,9° | 0,3° |
| Cas v5 : 36 -> 25° | plus de 40 s | **6,5 s** | 8,5 s | 5,6 s |
| ALT, écart tenu | 22 ft | **8 ft** | 10 ft | 8 ft |

Tout ce tableau est **calculé**, pas mesuré en jeu. Pire cas du conseillé (effet x0,5 à x2, retards extrêmes, équilibre très décalé) : 1,8° de dépassement en assiette, 2,1° en inclinaison, juste au-dessus du but de 2°.

Justification :
- **I x50 et x500** : l'équilibre est retrouvé en quelques secondes. C'est le changement principal.
- **P x2** : l'effet des écarts restants est réduit. D garde le même rapport à P en tangage ; en roulis il ne change pas.
- **Limite de I** : 0,5 semble être en radians (28,6°) et la doc dit que I est remis à zéro au-delà. v6 (39° d'écart) était donc hors limite. D'où 8 en roulis, 1 en tangage. L'unité n'est pas écrite dans la doc [estimé].
- **Limite de D inchangée** (5 et 8) : pas de coup quand l'ordre saute.
- **Vitesses et accélérations inchangées** (3°/s et 1,8°/s² ; 2°/s et 1°/s²) : elles donnent déjà le mouvement lourd voulu.
- **Engagement** : modes 2 et 2 conservés (reprise depuis la position actuelle [doc]).

Avions installés, ordres de grandeur seulement : P 1 à 3, I 0,05 à 1, limite de I de 1 à 100, avec quelques exceptions. Un seul autre avion garde les valeurs par défaut.

## Amortisseur de lacet
`yaw_damper_rudder_gain` vaut 0 par défaut et multiplie l'ordre envoyé à la direction : notre amortisseur était sans doute sans effet (direction exactement à 0 pendant tout le virage de v5 ; l'état du bouton YD n'était pas enregistré).
Proposé : 1. Amortissement naturel mesuré 0,21 à 0,27, calculé 0,43 à 0,55 avec le gain 1, si l'ordre est en fraction de direction par rad/s **[estimé]**. En cas d'oscillation ou de bille décentrée en virage, remettre 0.

## Pilotage à la main
`flight_model.cfg` n'est pas touché. Les deux PID ne servent qu'au pilote automatique et au copilote du jeu ; la ligne de lacet n'agit que si YD est allumé.

## Essai sans recompiler
Deux méthodes ont servi le 24/12 sur l'avion extérieur, pour `flight_model.cfg`, `engines.cfg` et `systems.cfg` : écrire le fichier installé **à la même taille, à l'octet près** (`vol\en_jeu\poser_cfg.ps1`, `poser_fichier.ps1`), ou déposer le fichier dans le projet ouvert en mode développeur, puis répondre Oui au rechargement (`essayer.sh`). La doc confirme que l'éditeur relit tous les fichiers de l'avion (Reload, Resync). Des plantages en vol sont signalés sur les forums.
**Non prouvé pour `ai.cfg`.** Contrôle simple : poser `ai_ferme.cfg`, recharger, refaire la mesure 1 ; si rien ne change, il faut relancer le jeu. `panel.xml`, lui, n'est relu qu'au lancement.
Fichiers prêts, à la taille de la copie 4 : `ai_origine.cfg`, `ai_doux.cfg`, `ai_conseille.cfg`, `ai_ferme.cfg` (1 572 octets), `systems_lacet.cfg` (30 249 octets). Les deux scripts visent `...-nez` : adapter le chemin à `...-cockpit`.

## Protocole, une minute par mesure
Vol libre, 8 000 ft, 160 kt, palonnier et manche au neutre, avion **jamais figé** depuis 2 minutes. Enregistrer aussi `ELEVATOR TRIM POSITION`, `AILERON POSITION`, `RUDDER POSITION`, `AUTOPILOT YAW DAMPER`, `INCIDENCE BETA`, `TURN COORDINATOR BALL`.
1. **Roulis** : AP, HDG, cap +90° puis -90°. Attendu : 2,5 à 3°/s, dépassement de 2° au plus.
2. **Tangage** : mode PIT, +5° puis -5°. Attendu : 3 à 5 s, pas de va-et-vient du compensateur.
3. **ALT** : VS +1 500 ft/min, cible à +1 000 ft. Attendu : ±50 ft à la capture, ±20 ft ensuite.
4. **Engagement** : à la main, 15° d'inclinaison et 5° à cabrer, AP. Attendu : aucun à-coup.
5. **Lacet** : AP coupé, YD allumé, petit coup de palonnier. Attendu : 2 balancements au plus, bille centrée en virage.
6. Refaire 1 à 3 à 120 kt, puis à 28 000 ft.

Choix : oscillation ou compensateur nerveux -> doux ; trop lent sans oscillation -> ferme. Tangage et roulis peuvent venir de jeux différents.

## Sources
- G3000 : https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/g3000/features/autopilot
- ai.cfg : https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/ai.cfg/
- systems.cfg : https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/systems.cfg/
- PID : https://docs.flightsimulator.com/msfs2024/retail/samples-tutorials/primers/pid-primer/
- Asobo, fil 17271 : https://devsupport.flightsimulator.com/t/autopilot-pids/17271
- Lois ALT : https://github.com/microsoft/msfs-avionics-mirror (`src/sdk/autopilot/directors`)
- Éditeur : https://docs.flightsimulator.com/msfs2024/retail/devmode/editors/simobject-editor/menus/

Calculs : `donnees.py`, `avion.py`, `ident4.py` à `ident6.py`, `boucle.py`, `calage.py`, `choix.py`, `jeux.py`, `marges.py`, `lacet.py`, `fabrique.py`.

## Roulis revu après les spoilers et l'épaisseur d'aile (25/12, 20 h 41)
Effet des ailerons mesuré en vol sans compensation : x0,83 à 147 kt, x0,88 à 93 kt ; `aileron_effectiveness 1.15` le ramène en principe à x0,95 à x1,01. `roulis_115.py` : de x0,83 à x1,15, rollPID conseillé garde le même temps (écart 0,8 s au plus hors cas -25 -> 25 à x1,15 : 2 s) et 1,0° de dépassement au pire. **Aucun changement.** Toujours calculé, à mesurer en vol.

> **26/12 : essayé en jeu par l'utilisateur, NE MARCHE PAS** : modes en vert, l'avion ne suit ni route, ni VNAV, ni montée. Voir enquete_2612/.
