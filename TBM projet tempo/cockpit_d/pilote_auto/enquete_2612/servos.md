# La couche qui fait obéir l'avion (26/12/2026)

Rien n'a été volé : aucun enregistrement de la copie 5 n'existe. « Calculé » = notre modèle, calé sur les vols v3 à v6 de la copie précédente.

## Réponse
1. **`yaw_damper_rudder_gain = 1` est le premier suspect de cette couche.** Il est nouveau dans la copie 5, et nos touches AP, LVL et HOME SAFE allument YD en même temps que l'AP. S'il s'exprime en degrés par seconde, la direction part contre le virage et l'avion ne tient plus sa route. **Unité non documentée : possible, pas prouvé.** À remettre à 0, comme le HJet.
2. **Notre roulis automatique est trop lent** : 3°/s et 1,8°/s², contre 10 et 5 sur le HJet et le Vision Jet. Calculé : la route est dépassée de 0,65 NM à 200 kt / 28 000 ft, avec des S pendant plus de 200 s.
3. **Les bornes de I et de D ne sont pas la cause** (preuve plus bas). Les passer à 100 ne coûte rien.
4. **Cette couche n'explique pas à elle seule une montée ou un VNAV qui ne marchent pas** : en tangage, nos valeurs tiennent la montée dans tous les cas calculés. Si la montée échoue, regarder d'abord si le mode passe au vert et si la barre du directeur de vol bouge.

## Copie installée et sources
- `ai.cfg`, `systems.cfg`, `engines.cfg` : identiques à l'octet.
- `flight_model.cfg` : une ligne change de place. **`aileron_effectiveness = 1.15` est dans `[FLIGHT_TUNING]` dans la copie installée (l. 387), bonne section d'après la doc, mais dans `[AIRPLANE_GEOMETRY]` dans les sources (l. 230).** À corriger dans les sources, sinon la prochaine compilation risque de perdre ces 15 % d'ailerons.
- `panel.xml` : seuls les chemins `TBM960` / `TBM960C` diffèrent.
- Le `ai.cfg` du préréglage installé est un fichier vide fabriqué à la compilation (`auto = true`), comme sur le HJet : il n'écrase pas le nôtre.

## Preuves
| Constat | Source | Statut |
|---|---|---|
| Avec le G3000, seuls `pitchPID` et `rollPID` font suivre les barres | doc G3000 ; fil 17271 | prouvé |
| Copie précédente, v6 : ordre 25° à gauche, l'avion passe de 14,6° à 2,4° à droite en 27 s ; tangage 7,7° -> 3,1° pour un ordre voisin de 0 | enregistrement | prouvé, avec les anciens PID |
| v3, v4 : direction à -0,29, l'AP ne met que 0,14 d'aileron et reste à 56-63° d'inclinaison du mauvais côté | enregistrement ; origine du braquage inconnue | prouvé avec les anciens PID : un braquage de direction suffit à battre l'AP |
| `yaw_damper_rudder_gain` a été ajouté pour les avions à commandes électriques avec `autopilot_version = 1`. Nous sommes en version 2, sans commandes électriques | doc `systems.cfg` ; fil 17844 | prouvé |
| Sur 200 dossiers d'avion relevés : 27 l'écrivent à 0, 3 à 0,17 (F-35), 3 à 1 (nous et deux copies d'un même projet) | `releve.txt` | prouvé |
| `CIRCUIT_AUTOPILOT` : présent, sur BUS_1, disjoncteur 7,5 A | `systems.cfg` l. 105 et 206 | correct. Une coupure éteindrait l'AP, elle ne l'empêcherait pas de suivre |

### Unité des bornes de I
La doc dit que I est **remis à zéro** quand l'erreur dépasse la borne. Dans v6, la borne valait 0,6 et l'erreur de taux restait vers 2°/s. J'ai rejoué le compensateur enregistré :

| Hypothèse | R² |
|---|---|
| I jamais remis à zéro (borne en radians, 34°/s) | **0,998** ; I/P retrouvé 0,014, écrit 0,010 |
| Remise à zéro au-delà de 0,6°/s | 0,06 |
| Accumulation limitée à 1° | 0,09 |

Nos bornes 1 et 5 vaudraient donc 57 et 286°/s : jamais atteintes. La limite `pitch_pid_max_I_accumulation` (1 par défaut) ne bloque pas non plus. Pour le roulis, l'unité est supposée la même.

## [AUTOPILOT], ligne à ligne
Défauts : page `systems.cfg` du SDK.

| Clé | Nous | HJet | Vision Jet | Défaut | Avis |
|---|---|---|---|---|---|
| `yaw_damper_rudder_gain` | **1** | 0 | absent | 0 | **mettre 0** |
| `max_bank_velocity` | **3, 3** | 10 | 10 | 3 | **6, 6** |
| `max_bank_acceleration` | **1.8** | 5 | 5 | 1.8 | **4** |
| `use_no_default_bank` / `_pitch` | absents | 1 / 1 | 1 / 1 | 0 / 0 | écrire 1 / 1 : le jeu n'ajoute pas son mode de base à l'engagement |
| `default_bank_mode` / `_pitch_mode` | absents | 0 / 0 | 3 / 1 | 0 / 1 | écrire 0 / 0 |
| `autopilot_version` | 2 | absent | absent | 1 | garder |
| `pitch` / `roll_pid_reset_mode` | 2 / 2 | 1 / 2 | 2 / 2 | 0 | garder, conseillé par la doc du G3000 |
| `heading_pid_reset_mode` | absent | 2 | absent | - | inutile : le G3000 ne s'en sert pas |
| `max_pitch` | 20 | 25 | 10 | 0 | garder : `panel.xml` demande 20 au plus |
| vitesse / accélération de tangage | 2 puis 1,5 / 1 | idem | idem | idem | garder |
| `max_bank` | 25, 15 | 30, 15 | 30, 15 | 25 | garder |
| `min_feet_for_ap` | absent | -1000 | 400 | -1000 | ne pas écrire |
| `flc_min_pitch_low_alt`, `flc_min_low_alt_limit` | absents | 0 / 0 | absents | 0 / 0 | ne pas écrire |
| `alt_mode_slot_index` | absent | 2 | 2 | 0 | inutile : l'altitude capturée est gardée dans le code du G3000 |
| `pitch_use_elevator_only` | absent | absent | absent | 0 | garder : l'AP agit par le compensateur |
| `pitch` / `roll_pid_max_I_accumulation` | absents | absents | absents | 1 | ne pas écrire |
| `auto_disengage_with_pilot_input` | 1 | absent | absent | 1 | garder : plus de 50 % de l'axe pendant 1 s **déconnecte**, cela ne fausse pas le suivi |
| `yaw_damper_gain` | 1 | 1 | 1 | 0 | garder |
| `yaw_damper_max_speed` | absent | 0.5 | absent | 0.5 | ne pas écrire |
| `min`/`max` VS, IAS, Mach | bornés | larges | larges | larges | garder |

## PID
| | Nous | HJet | Vision Jet |
|---|---|---|---|
| `pitchPID` | 2, 0.5, 4, 1, 5 | 8, 0.18, 90, 100, 100 | 1, 0.2, 8, 0.6, 5 |
| `rollPID` | 2, 0.5, 1, 8, 8 | 2, 0.05, 0.4, 8, 100 | 1, 0.001, 1, 0.5, 8 |

**Ne pas reprendre le tangage du HJet.** Son avion est très différent : inertie de tangage 50 124 contre 15 300, stabilité 10 contre 1, compensateur 1,8 contre 0,7. Calculé chez nous : le compensateur bat d'une butée à l'autre.

## Autorité
Le compensateur est réduit par `elevator_elasticity_table` et `elevator_trim_effectiveness` (doc `flight_model.cfg`). Calculé :

| | Élasticité | Compensateur par degré d'incidence |
|---|---|---|
| 120 kt, 3 000 ft | 0,67 | 1,2° |
| 170 kt, 8 000 ft | 0,30 | 1,5° |
| 230 kt, 10 000 ft | 0,17 | 2,6° |
| 200 kt, 28 000 ft | 0,21 | 2,1° |
| 266 kt, 10 000 ft | 0,14 | 3,2° |

Pour une butée de 15°, l'autorité est faible à grande vitesse mais suffisante. On ne touche ni aux tables, ni aux inerties, ni au compensateur : c'est le ressenti approuvé.
À signaler : la doc annonce **5 points au plus** pour ces tables ; celle de profondeur en a 7. L'effet des deux derniers n'est pas connu.

## Rejeu (calculé)
Pire de quatre cas : air calme, commandes deux fois moins efficaces, équilibre décalé à l'engagement, air agité. Lacet neutre. Lois du G3000 lues dans le code public : 1,25° d'inclinaison par degré d'écart, interception à 45° au plus, barres à 10°/s.

| | Nous | HJet | Vision Jet | **Conseillé** | Secours calme | Secours vif |
|---|---|---|---|---|---|---|
| Montée établie | 4 à 7 s | 4 à 6 s | 4 à 10 s | **4 à 8 s** | 4 à 9 s | 4 à 7 s |
| Capture d'altitude | +3 ft | +2 ft | 0 ft | **+2 ft** | +1 ft | +3 ft |
| Va-et-vient du compensateur | 2,1° | **30°, inutilisable** | 1,6° | **2,0°** | 1,6° | 2,5° |
| Virage de 90° à 120 kt, dépassement | 6,8° | 0,4° | 1,9° | **0,5°** | 10,6° | 0,4° |
| Route à 230 kt, dépassement | 0,44 NM | 0,25 | 0,34 | **0,28** | 0,48 | 0,23 |
| Route à 200 kt / 28 000 ft, dépassement | 0,68 NM | 0,36 | 0,43 | **0,43** | 0,67 | 0,35 |
| Même cas, écart après 210 s | **2 068 ft** | 23 ft | 87 ft | **16 ft** | 572 ft | 17 ft |

À 170 kt, tous dépassent la route de moins de 0,1 NM. Pour le conseillé, 170 kt a été calculé à 5°/s et 3°/s², pas à 6 et 4.

Retard que le roulis supporte avant d'osciller : 0,10 s chez nous, **0,18 s** pour le conseillé (0,06 s si les ailerons sont deux fois plus efficaces). C'est peu : si l'avion se dandine, passer au secours calme.

### Effet de l'amortisseur de lacet sur la route (nos PID)
| Unité supposée | Résultat |
|---|---|
| gain 0 | route rejointe aux quatre vitesses |
| gain 1, en rad/s | presque sans effet, un peu plus de S en altitude |
| gain 1, en °/s | **route jamais rejointe**, écart de 7 500 à 12 500 ft |

## Réglage conseillé
`ai.cfg` :
```
pitchPID = 2.0, 0.3, 5.0, 100.0, 100.0
rollPID = 1.5, 0.2, 1.0, 100.0, 100.0
```
`systems.cfg` :
```
use_no_default_bank = 1
use_no_default_pitch = 1
default_bank_mode = 0
default_pitch_mode = 0
max_bank_velocity = 6, 6
max_bank_acceleration = 4
yaw_damper_rudder_gain = 0
```
- **Roulis 6 et 4** : le taux atteint reste vers 5°/s, deux fois moins vif que le HJet, et la route est tenue en altitude. Le pilotage à la main ne change pas.
- **P de roulis 1,5** : davantage de marge avant oscillation. **I à 0,2 et 0,3** : l'équilibre est encore retrouvé en quelques secondes.

| Secours | pitchPID | rollPID | Roulis | Quand |
|---|---|---|---|---|
| calme | 1.5, 0.2, 4, 100, 100 | 1.5, 0.1, 1, 100, 100 | 4 et 2.5 | l'avion se dandine ou le compensateur bat. Suit moins bien en altitude |
| vif | 3, 0.5, 8, 100, 100 | 2, 0.2, 1, 100, 100 | 8 et 4 | suit trop mollement, sans oscillation |

Fichiers prêts : `ai_conseille.cfg`, `ai_secours_calme.cfg`, `ai_secours_vif.cfg` (1 577 octets, contre 1 569 installés). Les lignes de `systems.cfg` sont à reporter à la main.

## Essai qui tranche
Vol libre, 8 000 ft, 160 kt, manche et palonnier au neutre.
1. **Copie 5 telle quelle** : AP, HDG à 90° à droite. Pendant le virage, éteindre **YD** seul. Si l'avion se met à suivre, la cause est l'amortisseur.
2. Regarder les barres du directeur de vol et la couleur du mode. Mode vert et barres qui commandent, avion immobile : cette couche. Mode blanc ou barres fixes : le G3000 ou nos touches.
3. Enregistrer `AUTOPILOT FLIGHT DIRECTOR BANK/PITCH`, `PLANE BANK/PITCH DEGREES`, `RUDDER POSITION`, `AILERON POSITION`, `ELEVATOR TRIM POSITION`, `AUTOPILOT YAW DAMPER`, `INCIDENCE BETA`.

## Incertain
- L'unité et le signe de l'ordre de lacet.
- L'origine du braquage de -0,29 dans v3 à v5. Un axe de palonnier mal centré ferait le même effet : regarder `RUDDER POSITION` au repos.
- Le modèle ignore les retards internes du jeu. L'effet du compensateur n'a jamais été mesuré seul, et tout est extrapolé au-dessus de 170 kt.

## Sources
- https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/systems.cfg/
- https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/ai.cfg/
- https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/flight_model.cfg/
- https://docs.flightsimulator.com/msfs2024/retail/samples-tutorials/primers/pid-primer/
- https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/g3000/features/autopilot
- https://github.com/microsoft/msfs-avionics-mirror (`AutopilotDriver.ts`, `APHdgDirector.ts`, `LNavComputer.ts`, `LNavRollSteerComputer.ts`, `APValues.ts`)
- https://devsupport.flightsimulator.com/t/17844 (gain de lacet) et https://devsupport.flightsimulator.com/t/17271 (PID)

Calculs, dans ce dossier : `unites_v6.py`, `lois_v5.py`, `rejeu.py`, `isole.py`, `tri.py`, `marge_r.py`, `final.py`, `final2.py`, `releve_avions.py`. À lancer avec `venv\Scripts\python.exe`.
