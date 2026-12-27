# Pilote automatique : les modes et les ordres (26/12/2026)

Demande : « C'est l'avion qui ne suit pas la route ni le vnav , nav , monté, etc.... »

## En bref

1. **Les boutons ne sont pas en cause.** Chaque touche de mode envoie un ordre que le G3000 écoute. HDG, ALT, VS et FLC passent actifs dans nos enregistrements du 25/12. NAV, APR et VNV n'ont jamais été enregistrés en vol.
2. **L'ordre arrive au jeu, l'avion ne le suit pas.** `v4.csv` : ordre 25° à droite, avion à 55-63° à gauche presque tout du long.
3. **Le palonnier du joueur repose à 29 % à gauche.** Relevé dans son propre passage du 24/12 (`visite_utilisateur2.csv`) et dans `v3`, `v4`, `v5`. Avec les anciens PID, le pilote automatique ne pouvait pas le contrer.
4. Les PID installés (copie 5) sont nouveaux. **Aucun enregistrement ne montre s'ils contrent ce palonnier.** L'essai du 26/12 n'a pas été enregistré.
5. Trois pièges peuvent s'ajouter : source restée sur NAV1 si le vol commence en l'air, altitude jamais choisie (FLC refusé), VNV qui ne fait pas monter à lui seul.

## Tableau par bouton

Source : `TBM960_COCKPIT.xml`. Les ordres K: et H: sont les mêmes dans le `behavior.xml` installé (comparaison par nom et par nombre). Les touches du panneau demandent `Circuit_AP_CTRL` (circuit 35, BUS_1).

| Bouton | Envoyé | Attendu | Verdict |
|---|---|---|---|
| AP | `K:YAW_DAMPER_ON` puis `K:AP_MASTER`, si AP/TRIMS sur ON | ordre du jeu | juste |
| YD | `K:YAW_DAMPER_TOGGLE` | ordre du jeu | juste |
| FD | `1 K:TOGGLE_FLIGHT_DIRECTOR` | indice 1 | juste |
| HDG | `K:AP_PANEL_HEADING_HOLD` | intercepté, HDG (HJet : `AP_HDG_HOLD`) | juste, **vu actif** |
| NAV | `K:AP_NAV1_HOLD` | intercepté, NAV (HJet : le même) | juste, jamais vu en vol ; dépend de la source |
| APR | `K:AP_APR_HOLD` | intercepté (HJet : le même) | juste, jamais vu en vol |
| BC | `K:AP_BC_HOLD` | intercepté | juste, jamais vu |
| ALT | `K:AP_PANEL_ALTITUDE_HOLD` | intercepté (HJet : `AP_ALT_HOLD`) | juste, mode **vu actif** |
| VS | `K:AP_PANEL_VS_HOLD` | intercepté (HJet : `AP_VS_HOLD`) | juste, **vu actif** |
| FLC | `K:FLIGHT_LEVEL_CHANGE` | intercepté (HJet : le même) | juste, **vu actif** ; refusé sans altitude choisie |
| VNV | bascule `L:XMLVAR_VNAVButtonValue` | c'est la variable lue par le G3000 | juste, jamais vu en vol |
| BANK | `K:AP_MAX_BANK_INC` | indice 0 ou 1 (25° ou 15°) | juste, **vu** 25, 15, 25 |
| LVL | `K:AP_WING_LEVELER_ON` et `K:AP_PITCH_LEVELER_ON` | interceptés | juste, non enregistré |
| Molette HDG | `1 valeur K:2:HEADING_BUG_SET` | valeur, puis indice 1 | juste, **vu** |
| Appui HDG | `H:Garmin_AP_HDG_Sync` | événement par défaut du G3000 | juste |
| Molette ALT SEL | `0 100 K:2:AP_ALT_VAR_INC/DEC`, 5 fois au plus | pas de 100 ft, indice 0 pris comme 1 | juste, **vu** 0 puis 100 |
| Appui ALT SEL | altitude indiquée telle quelle, `K:AP_ALT_VAR_SET_ENGLISH` | altitude | marche ; valeur non arrondie, et l'altitude choisie devient l'altitude présente |
| Molette UP/DN | VS : `1 valeur K:2:AP_VS_VAR_SET_ENGLISH` ; FLC : vitesse ou Mach ; tangage : `K:AP_PITCH_REF_SET` | mêmes formules que le modèle public | juste, VS **vu** |
| Molette SPD, FMS/MAN | `L:XMLVAR_SpeedIsManuallySet`, `K:2:AP_SPD_VAR_SET` / `AP_MACH_VAR_SET` | acceptés seulement sur MAN | juste ; **sur FMS la molette ne fait rien** |
| CRS 1 et 2 | `H:AS3000_PFD_1_CRS_INC/DEC/PUSH`, idem PFD 2 | nom lu par le PFD | juste |
| CWS | `K:SYNC_FLIGHT_DIRECTOR_PITCH` | absent de la liste interceptée et du directeur de tangage du G3000 | **douteux** : effet non prouvé |
| TO/GA | `K:AUTO_THROTTLE_TO_GA` (ligne 3068) | intercepté (HJet : le même) | juste |
| AP/TRIM DISC | `K:AUTOPILOT_OFF`, `K:YAW_DAMPER_OFF`, `H:Generic_Autopilot_Disc` | ordre du jeu | juste |
| AT | `K:AUTO_THROTTLE_ARM` | FAUX jusqu'à la copie 7 : le vrai 960 en a une, elle n'était pas écrite | copie 8 : notre régulateur (`g3000/greffons/src/55_automanette.js`), `autothrottle_available` reste à 0 |
| XFR | `L:1:TBM960_XFR` | rien | décor |

## Ce que montrent les enregistrements (25/12, anciens PID)

Signe du jeu : inclinaison positive = à gauche.

| Fichier | Modes actifs | Relevé |
|---|---|---|
| `v1` | AP, HDG, puis ALT | inclinaison 0 à 56° à gauche ; altitude 6 714 à 6 236 ft |
| `v2` | AP, HDG, puis ALT | inclinaison 1 à 58,5° à gauche ; palonnier non enregistré |
| `v4` | AP ; ordre 25° à droite presque tout du long | inclinaison 54 à 63° à gauche ; direction -0,293 ; aileron bloqué vers 0,14 |
| `v4`, 3 à 6 s | palonnier à 0 | l'inclinaison commence à diminuer (62,6 à 58,3°) |
| `v5` | AP ; palonnier remis à 0 | l'avion part du bon côté, dépasse (36° pour 25°) et revient lentement |
| `v7` | AP, YD, VS puis FLC | les modes changent bien ; altitude choisie 12 000 ft, vitesse 124 kt |

`v3` et `v4` avaient été écartés du calcul des PID parce que le palonnier était braqué (`COMPTE_RENDU.md`). C'est pourtant l'état normal des commandes du joueur.

**Le palonnier du joueur** : dans `visite_utilisateur2.csv` (24/12, 23 h 39), `RUDDER PEDAL POSITION` reste à -6,48. Si l'unité est le degré et la butée 22°, cela fait 29,4 %, la valeur des vols.

**Les nouveaux PID peuvent-ils le contrer ? (estimation, jamais volée)** `v4` donne environ 0,093 d'aileron par radian d'écart avec P = 1. Avec P = 2 et I = 0,5, il faudrait à peu près 3 rad.s d'écart cumulé pour atteindre 0,143, soit 6 à 12 s avec 15 à 30° d'écart. L'avion partirait donc d'abord à gauche, puis reviendrait en dérapage.

## Les pièges des modes

- **Altitude jamais choisie.** Le G3000 ignore FLC et n'arme pas la capture d'altitude tant qu'ALT SEL n'a pas été tourné. Une vraie mise sous tension remet cet état à zéro.
- **Descente VNAV.** PATH ne s'arme que si l'altitude choisie est au moins 75 ft plus bas que l'avion. Il s'arrête à cette altitude.
- **Montée VNAV.** Presser VNV n'engage pas de montée. Il faut FLC et une altitude choisie plus haute. VNAV reprend ensuite la montée seul après un palier de contrainte.
- **Voyant VNV.** Il montre l'état du bouton, pas un mode actif. Regarder le bandeau du PFD.
- **NAV.** En FMS, il suit le plan de vol. En NAV1, il arme VOR/LOC et ne suit jamais le plan.
- **Source au départ.** Au sol, notre greffon demande FMS une fois. En l'air, il ne fait rien et se déclare fini : le jeu garde la source du fichier de départ. Une source NAV1 au chargement a déjà été relevée (avion froid, `g3000/JOURNAL.md`, 25/12, 6 h 43).
- **FLC en FMS.** La vitesse vient du FMS (124 kt relevés en montée). En croisière rapide, FLC cabre donc jusqu'à revenir à 124 kt.

## Le reste du poste

- `AUTO_PILOTE` : il ne sait que couper AP et YD (AP/TRIMS, courant, disjoncteur, sol). Il n'écrit aucune gouverne. **Hors de cause** pour « engagé mais ne suit pas ».
- Trims : celui des ailerons est mis au neutre (1) au départ (ligne 8003). Aucun trim ne tourne seul d'après la lecture.
- `auto_disengage_with_pilot_input = 1` est la valeur par défaut : coupure au-delà de 50 % d'un axe pendant 1 s. Le palonnier à 29 % ne le déclenche pas.
- Nos greffons : aucun n'arrête un écran ou un capteur, aucun ne remplace un mode.
- `panel.xml`, `panel.cfg`, `systems.cfg`, `ai.cfg` : la copie installée a les réglages des sources, au chemin html près.
- **Navigraph** (`navigraph-avionics-g3000-g5000`) est chargé sur tous les G3000. Aucun ordre de pilote automatique trouvé dans son greffon MFD.
- **steebloom-tbm930-prime** est dans `Community`. Son code refuse tout titre contenant « TBM 960 » ; le nôtre le contient. Hors de cause d'après la lecture.
- **Autres versions installées** : `Rays TBM 960 Complet` et `N360SF` ont `autopilot_available = 0`. Le pilote automatique n'y existe pas. Il faut voler avec « Rays TBM 960 Cockpit Sons 930 ».
- **Écart trouvé** : `aileron_effectiveness = 1.15` est dans `[FLIGHT_TUNING]` dans la copie installée, mais dans `[AIRPLANE_GEOMETRY]` dans les sources. Le journal de compilation dit ce paramètre inconnu dans cette section. Une nouvelle compilation risque de perdre ces 15 % d'ailerons.

## Corrections proposées (rien n'est appliqué)

1. **Palonnier du joueur** : le recalibrer dans Windows, ou régler sa zone neutre dans les commandes du jeu, jusqu'à lire 0 au repos. À faire en premier.
2. **`flight_model.cfg` des sources** : remettre `aileron_effectiveness = 1.15` dans `[FLIGHT_TUNING]`.
3. **`90_commun.js`, `SourceDepart`** : demander aussi FMS en vol, sauf si NAV ou APR est déjà engagé.
4. **Appui ALT SEL** : arrondir à 100 ft. Confort.
5. **CWS** : à essayer avant de changer.

## Essai en jeu

Titre « Rays TBM 960 Cockpit Sons 930 », 8 000 ft, 160 kt, plan de vol chargé, AP/TRIMS sur ON. Enregistrer : `RUDDER PEDAL POSITION`, `RUDDER POSITION`, `AILERON POSITION`, `ELEVATOR TRIM POSITION`, `PLANE BANK DEGREES`, `AUTOPILOT FLIGHT DIRECTOR BANK`, `PLANE PITCH DEGREES`, `AUTOPILOT FLIGHT DIRECTOR PITCH`, `AUTOPILOT MASTER`, `HEADING LOCK`, `NAV1 LOCK`, `ALTITUDE LOCK`, `VERTICAL HOLD`, `FLIGHT LEVEL CHANGE`, `GPS DRIVES NAV1`, `L:XMLVAR_VNAVButtonValue`, `AUTOPILOT ALTITUDE LOCK VAR:1`.

1. Ne rien toucher : lire le palonnier au repos.
2. AP, HDG, cap à 90° à droite, palonnier tel quel, 60 s.
3. Le même avec le palonnier à 0.
4. Source FMS, NAV, 60 s. Noter la couleur du mode sur le PFD.
5. ALT SEL 2 000 ft plus haut, FLC. Puis VS +1 000.
6. ALT SEL plus bas que la contrainte, VNV, attendre le début de descente.

Lecture : si l'ordre (`FLIGHT DIRECTOR`) est bon et l'avion ailleurs, ce sont les servos ou le palonnier. Si l'ordre est faux ou le mode absent, c'est cette partie-ci.

## Limites

- Personne n'a enregistré l'essai du 26/12 : je ne sais ni quel mode était vert, ni où était le palonnier, ni si le vol a commencé en l'air.
- Le code public lu est la branche `main` ; le G3000 du jeu peut en différer.
- Greffons Navigraph lus par recherche de mots, pas en entier.

## Sources

Code public, préfixe `https://raw.githubusercontent.com/microsoft/msfs-avionics-mirror/main/src/` :
`sdk/autopilot/Autopilot.ts`, `sdk/autopilot/managers/APStateManager.ts`, `sdk/autopilot/managers/AltitudeSelectManager.ts`, `sdk/autopilot/directors/APPitchDirector.ts`, `sdk/instruments/APPublisher.ts`, `garminsdk/autopilot/GarminAPStateManager.ts`, `garminsdk/autopilot/GarminAutopilot.ts`, `garminsdk/autopilot/GarminHeadingSyncManager.ts`, `garminsdk/autopilot/vnav/GarminVNavComputer.ts`, `garminsdk/autopilot/vnav/GarminVNavManager2.ts`, `workingtitle-instruments-g3000/html_ui/MFD/WTG3000MfdInstrument.tsx`, `workingtitle-instruments-g3000/html_ui/MFD/FmsSpeed/FmsSpeedManager.ts`, `workingtitle-instruments-g3000/html_ui/PFD/Input/PfdCourseKnobInputHandler.ts`, `workingtitle-instruments-g3000/ModelBehaviorDefs/BehaviorsV1/Autopilot.xml`.

Documentation :
- https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/systems.cfg/
- https://docs.flightsimulator.com/html/Programming_Tools/Event_IDs/Aircraft_Autopilot_Flight_Assist_Events.htm
- https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/g3000/features/autopilot

Enregistrements : `cockpit_d/jeu/v1.csv` à `v7.csv`, `clics1.csv`, `clics2.csv`, `visite_utilisateur2.csv`. HJet : `HA420_interior.xml`, lecture seule.
