## 5. Pilote, passagers, sièges, visite extérieure, entrée dans la cabine

### 5.1 Le pilote visible

Tout passe par un **graphe de navigation** : `common/navigation_graph/navigation_graph_pilot.cfg`. Sans lui, le simulateur prend un graphe général prévu pour les anciens avions. [D:pilote]

| Élément | Contenu | Source |
|---|---|---|
| Nœud du pilote | `modelNode = PILOT_0`, `tag = PILOT_SEAT`, `interactiveObject = <titre du siège logique>`, `massSection` | [D:pilote] |
| Nœud du copilote | `PILOT_1`, `COPILOT_SEAT` | [D:pilote] |
| `[MassSection.N]` | `stationLoadName`, `maxMass = 300`, `fillProportion = 1` | [D:pilote] |
| `SPAWN_EXTERIOR` | au sol, près de la porte : où le pilote apparaît dehors | [D:pilote] |
| `SPAWN_EXTERIOR_RTC` | à 2 m de l'avion ; le personnage marche 4 m | [D:pilote] |
| Hauteur du nœud | aux **pieds** du personnage assis, sur le plancher devant le siège | [D:pilote] |
| Masse | `station_load` du pilote à 0 dans `flight_model.cfg` ; environ 85 kg par personne | [D:pilote] |

- Minimum pour voir un pilote, selon l'équipe : graphe avec nœud de siège, objet « siège », graphe propre à ce siège, fichier d'interaction pour l'animation. [F 18347 équipe]
- Nœuds `PILOT_0` et `PILOT_1` à l'échelle 100 %, jamais enfants d'un siège mobile. [F 13551 équipe]
- Un personnage ne suit pas un nœud animé. [F 14915 usager, sans solution] Conséquence : si le siège coulisse (SIE-005), le pilote restera sur place. [E]

**`aircraft.cfg`** [D:aircraft.cfg] :

| Paramètre | Valeur | Effet |
|---|---|---|
| `hide_avatar` | 0 | caché seulement en vue de poste (aujourd'hui 1 : toujours caché) |
| `generated_copilot`, `copilot_behavior`, `cabin_service` | `Copilot`, `COPILOT`, `CopilotService` | copilote ; vide = aucun |
| `pilot_attach_node`, `copilot_attach_node` | `PILOT_0`, `PILOT_1` | le défaut du copilote est `COPILOT` |
| `[VR]` : `yoke_node`, `yoke_anim_x`, `yoke_anim_y`, `yoke_collision_mesh`, et `yoke_2_…` | nœuds et animations des deux volants | préciser gauchissement et profondeur pour le second : ses défauts sont palonnier et gaz |
| `[interactionmgr.0]` | `graph = navigation_graph_preflight.cfg` | visite extérieure |

### 5.2 Les sièges et les ceintures

- Le **siège logique** n'a pas de forme. C'est un petit objet (« Simple SimObject ») : `model/model.cfg` avec `normal=` vide, `sim.cfg` (`category = SimpleObjectSim`, `title`, `[interactionmgr.0] graph`), `navigation_graph/navigation_graph_seat_x.cfg`. [D:sieges]
- Un seul nœud en `0,0,0`, étiquette `PILOT`, `COPILOT` ou `SIT`. [D:sieges]
- Provisoire : `SEAT_DEFAULT_Pilot`, `SEAT_DEFAULT_Copilot`, `SEAT_DEFAULT_Pax`. Pas de ceinture ; le corps peut traverser le siège. [D:sieges]
- Postures : `IDLES_Straight`, `IDLES_Leaned`, `Idle_Lying_01`, `Idle1_PosePropeller`. [D:interactions]
- Le **siège modelé** fait partie de l'intérieur (fixe ou pièce attachée). [D:sieges]
- La **ceinture** est un autre petit objet, créé par le système d'interaction : `SEATBELT_FASTEN` et `SEATBELT_UNFASTEN`. Maille à squelette, 8 formes de corps sur 16 images, 4 niveaux de détail, texture de 1024 au plus. Modèles de corps : `C:\MSFS 2024 SDK\SharedAssets\characters`. [D:sieges-modele]
- Un objet de siège par siège : pilote, copilote, un par passager. Le TBM 960 est un avion de six places. [D PIM p. 608]

### 5.3 Entrer et sortir

1. La porte extérieure porte `ASOBO_CT_Simple_Interaction_Template` : elle met `L:1:ENTER_AIRCRAFT` à 1. [D:sieges]
2. Le siège logique reçoit ce signal (`VARIABLE_TRIGGER:ENTER_AIRCRAFT`). Fichier : `InteractionsPreset\Asobo\Seat\Seat_pilot_open_enter`. [D:interactions]
3. Il ouvre la porte (`ANIMATION_SET:INTERACTIVE POINT GOAL:'Porte'_n`), attend (`ANIMATION_GET:INTERACTIVE POINT OPEN:'Porte'_n`), installe le pilote, referme. [D:interactions]
4. Sortie : poignée intérieure, `L:1:EXIT_AIRCRAFT`, `Seat_pilot_open_exit`, `TAG_TELEPORT:SPAWN_EXTERIOR`. [D:interactions]

- C'est une **téléportation** : aucune page ne décrit une marche dans la cabine. [D, pages « careers » lues] La page « procedural characters » est vide. [D:personnages]
- Le projet a déjà cinq points interactifs dans `common/config/flight_model.cfg` [M] : `PorteCabine`, `PortePilote`, `CoffreAvant`, `IssueSecours`, `PriseParc`. Réemployer ces noms : `INTERACTIVE POINT GOAL:'PortePilote'_n`.
- Deux portes de personnes, donc deux sorties possibles : `SPAWN_EXTERIOR` (porte pilote) et `SPAWN_EXTERIOR_CABINE`. [E]

### 5.4 Visite extérieure

- `navigation_graph_preflight.cfg` dans `common`, déclaré dans `aircraft.cfg`. L'oublier = aucune épingle. [D:prevol] [F 15417 équipe]
- Un nœud par point : `interactiveVolume`, `mouserectLinked = INTERACTIONS:<IN_BASE_NAME>`, `interactionFile.0 = InteractionsPreset\Asobo\Preflight\Simple_preflight_interaction`. Épingle bleue ; jaune pour le nœud `DOOR`. [D:prevol]
- Gabarits : `ASOBO_ET_COMMON_Cover_Interaction_And_Visibility_Template` avec `COVER_FLAG` (`@COVER_ENGINE`, `@COVER_CHOCKS`, `@COVER_PITOT`, `@COVER_STATIC_PORT`, `@COVER_PROPELLER`…) ou `GENERIC_COVER_INDEX` de 1 à 16 ; `ASOBO_CT_Observe_Interaction_Template` pour regarder ; `ASOBO_CT_Rudder_Interaction_Template`, `ASOBO_CT_Aileron_Interaction_Template`, `ASOBO_CT_Elevator_Interaction_Template` pour essayer les gouvernes. [D:prevol]
- Les cales, le groupe de parc, la porte de coffre et les capots sont déjà modelés. [M] La visite peut commencer sans attendre le poste. [E]

### 5.5 Passagers et carrière

- `navigation_graph_passenger.cfg` : nœuds `PAX_…`, étiquette `SIT`, et **un** `PLANE_ENTRANCE` au sol, à gauche, près de la porte. [D:passagers]
- Vol à la demande : seul le pilote (16 sièges `SIT` au plus) ou avec copilote ; avion de moins de 44 092 livres. [D:charter]
- Il faut `ApronWithoutCovers.flt` et deux nœuds `RTC_VIP_EXTERIOR_START_1` et `_2` à 8 à 10 m de l'entrée. [D:charter]
- Aujourd'hui `DISABLE_PASSENGER_BOARDING=1` et 4 places déclarées. [M]

---

## 6. Sons, listes, état, tablette

### 6.1 Sons

| Règle | Source |
|---|---|
| Wwise **2022.1.13 (8454)** exactement ; partir du projet d'exemple `WwiseSampleProject_MFS2024` | [D:son] |
| Installation et compte Wwise : **à faire par l'utilisateur** | [E] |
| Produit : une banque et un fichier `<Nom>.PC.PCK` de même nom | [D:son] |
| Événement : `Play_<Banque>_<Événement>` | [D:son] |
| `sound.xml` : `<MainPackage>`, `<AdditionalPackage>`, `<SharedPackage>` | [D:son-xml] |
| Le paquet principal est dans `common/sound`, mais les lignes `<AnimationSounds>` vont dans le `sound.xml` de **la pièce qui porte les comportements** | [F 13080 équipe] |
| Un son lié à une animation d'une pièce attachée : `Model="Interior"` et `SimAttachmentAlias` | [D:son-modulaire] [D:notes] |
| Déclencheurs : variable, `LocalVarEX1`, `InputEvent`, animation | [D:son-xml] |
| `ViewPoint` : `Inside`, `Outside`, `All` | [D:son-xml] |
| 70 voix réelles, 120 virtuelles | [D:son-limites] |
| `<AvionicSounds>` : le nom doit être celui de `<SoundEvent>` de `panel.xml` ou des alarmes du G3000 | [D:son-xml] |
| `<AcousticParameters>` : `Insulation_ExitClosed`, `Insulation_ExitOpen`, de -24 à 0 dB ; `ReverberationPreset` | [D:son-xml] |

**Sans Wwise, tout de suite** : le paquet partagé `Asobo_Preflight` contient des sons de cales, de caches d'hélice, de moteur, de pitot et de jauge d'huile, déclenchés par `COVER ON:index`. [D:son-xml]

Noms des sons de clic : `<GROUPE>_<GENRE>_TYPE_<N>`. Le groupe se fixe par `SOUND_EVENT_GROUP` sur le composant de la zone. [D:mb-sons]

**Classes de clic proposées pour le TBM** [E] : 1 levier métallique court ; 2 interrupteur plat ; 3 poussoir lumineux ; 4 touche de cadre d'écran ; 5 molette fine ; 6 molette crantée ; 7 rotacteur ; 8 disjoncteur (tiré, enfoncé) ; 9 garde ; 10 manette et gâchette ; 11 palette de train ; 12 poignée de porte ; 13 roue de compensateur.

### 6.2 Listes de vérification du simulateur (tablette)

- Dossier `checklist` : `Library.xml` (points) et `TBM960_Checklist.xml` (étapes). [D:listes]
- Étapes **imposées**, toutes présentes même vides : `PREFLIGHT_GATE`, `PREFLIGHT_PUSHBACK`, `PREFLIGHT_TAXI_OUT`, `FLIGHT_RUNWAY`, `FLIGHT_TAKEOFF`, `FLIGHT_CLIMB`, `FLIGHT_CRUISE`, `FLIGHT_DESCENT`, `LANDING_APPROACH`, `LANDING_APPROACH_VFR`, `LANDING_APPROACH_IFR`, `LANDING_FINAL`, `LANDING_TOUCHDOWN`, `LANDING_GROUNDROLL`, `LANDING_TAXI_IN`, `LANDING_GATE`. [D:listes]
- Un point = sujet, réponse attendue, aide, niveau (`STANDARD`, `ADVANCED`, `PRO`), pièce montrée (`Instrument Id` = `PART_ID`), caméra (`ForceCamera` = `Title`), test, action. [D:listes]
- `PART_ID` vaut `IN_BASE_NAME` si on ne dit rien. [K] Un bon nommage des nœuds suffit donc.
- **L'application de la tablette n'évalue rien toute seule et ne fait rien à votre place** ; pas de rubrique « urgence ». [D:listes]
- Textes de plus de 255 caractères : à éviter. [D:listes]

### 6.3 Listes électroniques du G3000

- Éteintes d'origine. Un fichier XML dans `html_ui/Airplanes/<Avion>/checklist.xml`, déclaré par `<Checklist>`. [G:listes]
- Sept groupes au plus : Normal, Anormal, Urgence… Listes, branches, points (`actionable`, `branch`, `link`…), retraits de 1 à 4. [G:listes]
- C'est la **bonne place pour les urgences et les pannes** du manuel (sections 3 et 4). [E]

### 6.4 Garder l'état du poste entre deux vols

- `[LocalVars_EX1]` dans `systems.cfg` : `LocalVar.N`, `LocalVarDefault.N`, à partir de 1. Lu et écrit par `L:1:NOM`. [D:systems.cfg]
- Le simulateur les range dans `state.cfg` en quittant le vol, et les rend au vol suivant. Elles passent avant le fichier FLT. [D:systems.cfg]
- Fichier : `%APPDATA%\Microsoft Flight Simulator 2024\SimObjects\Airplanes\<avion>\state.cfg`. Un par avion, pas par préréglage. [F 17228 usager]
- Marche depuis SU5 (1.7.9.0) au retour au menu. **Alt+F4 perd l'état.** [F 17228 et 17492 équipe]
- Les variables écrites dans un FLT ne sont pas gardées. [D:flt]
- Autre voie : un programme WASM écrit son propre fichier dans `\work`, le seul dossier permis. [D:wasm] C'est le choix de `faits_systemes.md` (5.5). Les deux se marient : `[LocalVars_EX1]` pour les pièces du poste, le fichier du programme pour les systèmes et l'usure. [E]
- À garder [E] : interrupteurs sans système, positions des pare-soleil, sièges et bouches d'air, horamètre, volets de protection. À ne pas garder : génératrice, démarreur, pannes.

### 6.5 Fichiers FLT

- Un par situation : `Hangar`, `Apron`, `ApronWithoutCovers`, `ApronWithBatteriesWithoutCovers`, `Taxi`, `Runway`, `Climb`, `Cruise`, `Descent`, `Approach`, `Final`. Chacun est complet. Sans eux, des fichiers généraux servent. [D:flt]
- Sections utiles : `[Covers]`, `[Electrical.N]` (`Circuit[nom]`, `Battery[nom]`, `Generator[nom]`, `Line[nom]`, `Breaker[ligne] = Pulled:False`), `[Controls.N]` (volets, train, frein de parc, blocage des commandes), `[LocalVars_EX1.0]`. [D:flt]
- Ctrl+E depuis le parking doit tout mettre en marche. [D:pilote] La séquence de démarrage du FADEC doit donc avoir une version accélérée. [E]
- Contradiction dans la page : pour `taxi.flt`, « électricité coupée » et « tout en marche » sont dans la même liste. [D:pilote] Prendre « tout en marche ». [E]

### 6.6 La tablette du simulateur

- Tous les avions de 2024 en ont une, dans le poste ou en panneau à l'écran. [D:efb]
- Pièce toute prête à attacher : `SimAttachments\Instruments\Asobo_Tablet_Generic\model\TABLET_Generic_8_3.xml` ou `TABLET_Generic_10_9.xml`, avec `attach_to_model="interior"`, un nœud `ATTACH_POINT_EFB`, `attach_to_model_minsize=1`. [D:efb-modele]
- Montrer ou cacher : `ASOBO_IT_EFB_Visibility_Toggle_Template`. [K]
- On peut écrire des applications (TypeScript, Node.js 18.12 ou plus), pas remplacer la tablette. L'application apparaît pour **tous** les avions. [D:efb]
- Le manuel du TBM parle d'une liaison de données (boîtier « DATA LINK », « DATA HUB »), pas d'une tablette fixée au poste. [D PIM p. 799 à 806] Laisser la tablette amovible. [E]

---
