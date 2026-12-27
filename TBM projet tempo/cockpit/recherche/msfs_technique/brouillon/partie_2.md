## 2. Les gabarits de comportements

### 2.1 Règles de base

- Deux familles dans le kit : `Asobo_EX1` = 2024, `Asobo` = 2020. [K:ModelBehaviorDefs] Le TBM doit employer la première partout. Un fichier `CompileBehaviors Version="2"` n'accepte qu'elle. [D:mb]
- Fichier à inclure pour le poste : `<Include ModelBehaviorFile="ASOBO_EX1\InteriorDefs.xml"/>`. [D:mb-poste]
- **Premier composant obligatoire** de chaque modèle, sinon les gabarits n'ont pas leurs réglages communs [D:mb-poste] :

```xml
<Component ID="CONFIG">
  <Parameters Type="Override">
    <UseParametersFn Name="ASOBO_Configure_Global_Parameters"/>
  </Parameters>
</Component>
```

- Découpage conseillé par l'exemple officiel Cabri G2 : `poste.xml` (niveaux de détail), `poste_behavior.xml` (composants), puis des fichiers de gabarits et de réglages. [D:mb-poste]
- Un composant par zone. Les identifiants sont uniques dans leur zone. [D:mb]
- `IncludeBase` : seulement pour le fichier de comportements du modèle. Pour des gabarits communs à plusieurs pièces : `Include`. Le même `IncludeBase` dans plusieurs pièces double les composants. [F 13150 équipe]
- Un fichier de gabarits à nous a `<CompileBehaviors>` pour racine, puis ses `<Include>`. [D:mb-maison]
- Ne jamais modifier un gabarit d'Asobo : le copier et le renommer. [D:mb]
- En version 2 : noms d'événements limités à lettres, chiffres, `_`, `-`, `[`, `]`. `<StringEqual>` et `<Value>` interdits. `<OverrideBaseEmissive>` ignoré. [D:mb]
- Boucle `While` : 64 tours au plus, sauf avec `<To>`. [D:mb]
- Réglages d'ensemble : `Global_Default_Button_Interaction_Config`, `…_Switch_…`, `…_Lever_…`, `…_Knob_…`, `…_Tooltips_Config`… Il y en a 19. Un seul paramètre enregistré change le défaut de tous les boutons (son, info-bulle, durée). [K:Interaction_ParametersFn.xml]

**Portée des variables** [D:mb] :

| Écriture | Portée |
|---|---|
| `O:NOM` | le composant |
| `I:NOM` | la racine du modèle |
| `L:1:NOM` | cet avion seulement (à préférer) |
| `L:NOM` | tout le simulateur |
| `B:NOM` | événement d'entrée |
| `O:CHEMIN@alias:NOM` | composant d'une autre pièce attachée (kit 1.7.3 et plus) [D:notes] |

### 2.2 Un gabarit pour chaque genre de commande

Tous les noms de ce tableau existent dans le kit installé [K, contrôlé par script]. Chaque `ASOBO_CT_…` a un alias `ASOBO_IT_…`.

| Commande | Gabarit 2024 | Paramètres utiles |
|---|---|---|
| Interrupteur 2 ou 3 positions | `ASOBO_CT_Switch_Template` | `IN_BASE_NAME` (ou `NODE_ID` et `ANIM_NAME`), `IE_TYPE`, `IE_NAME`, `GET_SETTINGS` (positions), `GET_SETTINGS_CONFIG` (effet), `AXIS` (Y d'origine, X possible), `SOUND_EVENT_TYPE_ID`, `USE_SIMPLE_TOGGLE_INTERACTION` |
| Interrupteur à rappel | le même | `POS_<NOM>_MOMENTARY_RELEASE_TARGET`, `POS_<NOM>_MOMENTARY_MIN_DURATION` (0,75 s), `POS_<NOM>_MOMENTARY_CONDITION` |
| Poussoir | `ASOBO_CT_Button_Template` | `ON_EVENT`, `ON_RELEASE`, `ON_LONG_PRESS_EVENT` avec `LONG_PRESS_DURATION` (2 s), `ON_SHORT_PRESS_EVENT`, `ON_BUTTON_DOWN`, `GET_MOMENTARY_SETTINGS`, `TOGGLEABLE`, `BUTTON_TYPE` (`Push` ou `Pull`) |
| Poussoir à deux états | `ASOBO_CT_Toggleable_Button_Template` | comme l'interrupteur, avec le son d'un bouton |
| Rotacteur à crans | `ASOBO_CT_Knob_Template` | `GET_SETTINGS` ; axe X d'origine |
| Potentiomètre borné | `ASOBO_CT_Knob_Finite_Template` | `IE_GET_STATE`, `IE_SET_STATE`, `MIN_VALUE`, `MAX_VALUE`, `VALUE_TYPE` ; ou `VAR_TYPE` et `VAR_NAME` |
| Molette sans fin | `ASOBO_CT_Knob_Infinite_Template` | `ON_EVENT_INC`, `ON_EVENT_DEC`, `INFINITE_ANIM_SCALE_FACTOR` (10), `ANIM_WRAP` |
| Roue de compensateur, volant de réglage | `ASOBO_CT_Wheel_Template` | bâti sur la molette sans fin ; `REPEAT_ANIM` (3) |
| Levier continu | `ASOBO_CT_Lever_Template` | la souris suit la trajectoire de l'animation ; aucun cran d'origine |
| Manette à crans | le même, avec `PLOAD_AXIS_CURVE` et `PLOAD_AXIS_CURVE_CONFIG` | voir 2.10 |
| Commande à 4 directions | `ASOBO_CT_Joystick_Template` | `POS_NEUTRAL_CODE`, `POS_L_CODE`, `POS_R_CODE`, `POS_UP_CODE`, `POS_DN_CODE` |
| Volet de protection | fonction `ASOBO_Add_Cover_Helper` | `<SaveParameters ID="Append_With_Cover">` : nom **exact** ; `FORCE_POSITION_WHEN_COVER_CLOSED` |
| Bouton posé sur une molette ou un levier | fonction `ASOBO_Add_Button_Helper` | `<SaveParameters ID="Append_With_Button">` : nom **exact** ; deux boutons joints au plus |
| Zone cliquable sans animation | `ASOBO_CT_Simple_Interaction_Template` | cacher le volant, retirer une goupille |
| Porte, trappe | `ASOBO_CT_Interactive_Point_Toggle_Template` (clic), `ASOBO_CT_Interactive_Point_Drag_Template` (glisser) | `POINT_ID` = `'PortePilote'_n` ; déjà employé sur les quatre ouvrants actuels [M] |
| Volants liés | `ASOBO_IT_HANDLING_Double_Yoke_Template` | réglages enregistrés `Common_Parameters_Yoke_Pilot` et `_Copilot` |
| Palonniers liés | `ASOBO_IT_HANDLING_Double_Rudder_Pedals_Template` | `NODE_ID_LEFT`, `NODE_ID_RIGHT`, `USE_BRAKES` |
| **Disjoncteur** | **aucun gabarit dédié** : `ASOBO_CT_Toggleable_Button_Template` | `GET_SETTINGS_CONFIG` = `ASOBO_Line_Breaker_Settings_Config`, `LINE_ID` |
| Voyant | `ASOBO_IT_Info_Emissive_Template`, `ASOBO_IT_Caution_Emissive_Template`, `ASOBO_IT_Warning_Emissive_Template` | `INFO_ID`, `CAUTION_ID` ou `WARNING_ID` ; `EMISSIVE_CODE` ; `CIRCUIT_ID` |
| Élément éclairé dépendant du courant | `ASOBO_IT_Power_Dependant_Emissive_Template` | `CIRCUIT_ID`, `EMISSIVE_CODE` |
| Gravure rétroéclairée | `ASOBO_IT_Emissive_Brightness_Template` | `GET_EMISSIVE` |
| Écran | `ASOBO_IT_Screen_Brightness_Template` | `MIN_SCREEN_BRIGHTNESS`, `MAX_SCREEN_BRIGHTNESS`, `SCREEN_GAMMA` (2,2), `EMISSIVE_CODE` de 0 à 100 |
| Écran à luminosité automatique | `ASOBO_IT_Screen_With_Automatic_Brightness_Template` | décalage dans `L:1:XMLVAR_SCREEN_BRIGHTNESS_OFFSET` |
| Aiguille | `ASOBO_IT_Gauge_Template` | `ANIM_NAME`, `GAUGE_VALUE` ou `GET_GAUGE_VALUE`, `GAUGE_MIN`, `GAUGE_MAX`, `ANIM_LAG`, `ANIM_WRAP` |
| Horamètre | `ASOBO_IT_Hourmeter_Indicator_Template`, `ASOBO_IT_Hobbs_Hourmeter_Indicator_Template` | |
| Pièce visible ou non | `ASOBO_GT_Component_Visibility_Template`, `ASOBO_CT_Swapable_Mesh_Template` | `MESH_VISIBLE_WHEN_TRUE`, `MESH_VISIBLE_WHEN_FALSE`, `IS_VISIBLE` |
| Pièce animée sans clic | `ASOBO_GT_Component_Anim_Template` | |
| Pièce sans clic, citée par une liste | `ASOBO_PartId_Template` | `PART_ID` |

**Les jeux de positions ne sont pas fournis.** La documentation cite `ASOBO_ON_NORMAL_Settings`, mais le kit installé ne contient qu'un seul jeu tout prêt : `ASOBO_CLOSED_OPEN_Settings`. [K, recherche dans tout `Asobo_EX1`] Il faut donc écrire les nôtres : `TBM_OFF_ON_Settings`, `TBM_OFF_AUTO_ON_Settings`, `TBM_OFF_BATT_GPU_Settings`, etc.

### 2.3 Positions et effets

Deux fonctions distinctes : les **positions** (`GET_SETTINGS`) et l'**effet** (`GET_SETTINGS_CONFIG`). [D:mb-poste] [D:mb-reglages]

- Ordre des positions : de bas en haut, ou de gauche à droite. [D:mb-poste]
- Position de l'animation : répartie également, sauf `POS_<NOM>_ANIM_PERCENT`. [D:mb-poste]
- Crans entre les positions : actifs d'origine, sauf pour les leviers. `POS_<NOM>_GATE_DIRECTION` = `Both`, `Inc` ou `Dec`. [D:mb-poste] Le cran sert pour « tirer puis tourner » : génératrice ST-BY, sélecteur de carburant OFF, BLEED OFF/RST. [E]
- Effet : `POS_<NOM>_CODE` (écrire) et `POS_<NOM>_CHECK` (relire). [D:mb-reglages]
- Surveiller une variable pour relire l'état : `ASOBO_Watch_Simvar_Helper`, `ASOBO_Watch_LocalVar_Helper`. [D:mb-reglages]
- Sans fonction d'effet, l'état reste dans `O:XMLVAR_<IE>_Value`. **Une commande sans système derrière est donc déjà animée, cliquable et sonore.** [K:Interaction_ParametersFn.xml] Pour garder l'état entre deux vols : `VAR_TYPE` = `L:1` et `VAR_NAME`.
- Unités : `U16K`, `S16K`, `M16K` (gaz avec inversion), `PERCENT`, `NUMBER`. [D:mb-reglages]
- Sensibilité à la souris : `PFN_DELTA_THRESHOLD_VALUES` = une des fonctions `ASOBO_Drag_Threshold_Extremely_Small` … `_Very_Large`, `_States`, `_States_No_Gates`. [D:mb-reglages] `NB_INCREMENT_FOR_FULL_RANGE` : 500 d'origine ; 50 va dix fois plus vite. [D:mb-reglages]
- Durée du mouvement, `ANIM_LAG` : 300 pour deux états, 100 pour un levier continu, 360 pour une molette sans fin, 0 pour une roue. [K:Interaction_ParametersFn.xml]

### 2.4 Événements d'entrée (`B:`)

- Nom : `B:<IE_TYPE>_<IE_NAME>` ou `B:<IE_TYPE>_<IE_NAME>_<ID>`. [D:ie] [D:mb-entrees]
- Le gabarit crée `_Set`, `_Inc`, `_Dec`, et un alias par position : `_ON`, `_OFF`, `_Toggle`. [D:mb-entrees]
- `IE_TYPE` : `AUTOPILOT`, `AUXILIARY`, `DEICE`, `ELECTRICAL`, `ENGINE`, `ROTOR`, `FUEL`, `HANDLING`, `HYDRAULIC`, `INSTRUMENT`, `LANDING`, `LIGHTING`, `PNEUMATICS`, `RADIO`, `AUDIO`, `SAFETY`, `COMMON`, `PROCEDURE`, `VARIABLE`, `UNKNOWN`. [D:mb-poste]
- Deux copies d'une commande avec le même `IE_NAME` partent ensemble. Mettre `IE_NAME_UID`. [F 14633 équipe]
- Un événement peut intercepter une touche du simulateur : `ASOBO_Add_Inc_Binding_Helper`, `…_Dec_…`, `…_Set_…`. [D:mb-entrees] C'est ainsi que le clavier et les manettes réelles font bouger la pièce.
- Dans une liaison, `p0` est la valeur brute du matériel et `p1` le paramètre. **Appelé depuis une liste, `p0` vaut toujours 0 : lire `p1`.** [D:ie]
- Une valeur d'événement n'est calculée que si on la lit. Lire `(B:NOM)` dans une animation coûte moins cher que recalculer une formule à chaque image. [D:ie]
- Ce ne sont pas des horloges : pour un calcul continu, prendre un composant `Update` ou `ASOBO_Tick_Every_Frame_Helper`. [F 11222 équipe]
- Les événements s'exportent vers les réglages de commandes du joueur (« Build ActionDB », puis profils par appareil). [D:profils]

### 2.5 Info-bulles

- Titre cherché d'office : `COCKPIT.TOOLTIPSV3.TITLE.<IE_TYPE>_<IE_NAME>`. Position : `.STATE.<POSITION>`. Geste : `.ACTION.<BUTTON ou POSITION>_<PUSH, PULL, SET, TOGGLE, ADJUST>`. [K:DefaultConfig.xml] [K:Interaction_ParametersFn.xml]
- Textes à nous : fichiers `.loc` du paquet et macro `@TT_Package_Project`, qui vaut `AIRCRAFT.TOOLTIPS`. [K:DefaultConfig.xml] [D:prevol]
- Texte direct, sans fichier de langue : `<SaveParameters ID="Interaction_Parameters">` avec `TOOLTIPS_TITLE` = `'texte'` et `TOOLTIPS_TITLE_IS_DYNAMIC` = `True`. [K:Interaction_ParametersFn.xml]
- `IE_VALUE_UNITS`, `TOOLTIP_VALUE_FORMAT` : valeur affichée. `TOOLTIPS_DISABLED` : aucune info-bulle. [K]
- La page officielle « Creating Interaction Tooltips » est une ébauche vide : tout ce qui précède vient du kit. [D:bulles]
- Français et anglais dans le même fichier `.loc` : prévoir deux langues dès le départ. [E]

### 2.6 Verrouillage, ancien mode, réalité virtuelle

- Les gabarits EX1 fabriquent les deux modes : « verrouillage » (`DRAG_IM`) et « ancien » (`DEFAULT_IM`). Rien à écrire en double. [K:Interaction_ParametersFn.xml]
- En mode verrouillé, sur une molette avec deux boutons joints : premier bouton = clic droit, second = clic du milieu. À la manette de jeu : bouton 1, bouton 2. [D:mb-avance]
- En ancien mode : le centre de la molette sert de poussoir. [D:mb-avance]
- Réglages de la zone de souris : `MOUSERECT_LOCK_ENABLED`, `MOUSERECT_DISABLED_IN_VR` (faux), `MOUSERECT_DISABLED_WITH_MOTION_CONTROLLERS` (faux), `MOUSERECT_IGNORE_ZTEST`, `MOUSERECT_HIGHLIGHT_NODE_ID`. [K]
- `(O:_Interaction_Is_Locked)` : vrai quand le joueur tient la commande. [K]
- `CALLBACK_DRAG_SCALAR_BOOST` et `INVERT_DRAG_SCALAR` : vitesse et sens. [K]
- `E:IS IN VR`, `E:IS USING MOTION CONTROLLERS`, `E:IS USING JOYSTICK THROTTLE` : variables d'environnement. [D:env]

### 2.7 Sons de clic

- Nom envoyé à Wwise : `<GROUPE>_<GENRE>_TYPE_<SOUND_EVENT_TYPE_ID>`, avec un suffixe possible, `_Forward` ou `_Backward`. `GENRE` : `SWITCH`, `BUTTON`, `KNOB`, `COVER`, `LEVER`. [D:mb-sons]
- Une molette envoie 36 événements par tour. [K:Interaction_Drag_Axis_ParametersFn.xml]
- **Un levier continu n'a aucun son automatique** [K] : ajouter `ASOBO_Add_Sound_Event_Helper` (`WWISE_EVENT_NAME`, `WWISE_EVENT_NORMALIZED_TIME`, `WWISE_EVENT_DIRECTION`, `WWISE_EVENT_COUNT`). [D:mb-avance]
- `AUTO_CREATE_SOUND_EVENTS` = `False` : pas de son. [K]
- Il suffit donc de classer les commandes par toucher réel (levier métallique, touche plate, poussoir lumineux, molette fine, disjoncteur, garde) et de donner un numéro par classe. [E]

### 2.8 Voyants et courant

- Condition d'origine d'un voyant : `(A:CIRCUIT ON:#CIRCUIT_ID#, Bool)` si `CIRCUIT_ID` est donné, sinon `(A:CIRCUIT GENERAL PANEL ON, Bool)`. [K:Emissive_ParametersFn.xml]
- `EMISSIVE_CODE` : la condition du voyant. `INDICATOR_LIGHT_ON_FACTOR` : intensité. `ON_STATE_CHANGED` : action au changement. [K]
- Chaque voyant `INFO`, `CAUTION` ou `WARNING` écrit `L:1:XMLVAR_INDICATOR_<Niveau>_<ID>`. [K] Une liste, un son ou l'essai des voyants peuvent la lire.
- **Bouton TEST du TBM** : ajouter `(L:1:TBM960_TEST) or` à chaque condition. [E]
- **Un disjoncteur réel = une ligne** de `systems.cfg` avec un composant disjoncteur. L'état « tiré » appartient à la ligne, pas au disjoncteur. [D:elec] Un composant n'accepte qu'une ligne, sauf une barre. [D:elec] Si un disjoncteur nourrit deux circuits (NAV/RECOG LIGHT), il faut donc une petite barre derrière lui. [E] Exemple, écriture officielle, valeurs à nous [E] :

```
bus.3      = Name:ESS_BUS_1
breaker.1  = Name:Calibre_5A #RatedCurrent:5 #TripCurveType:IEC_Vinv
consumer.9 = Name:Conso_PFD #Voltage:28 #Amperage:4 #MinVoltage:18
circuit.20 = Name:PFD_1 #Type:CIRCUIT_PFD #ConsumerCfg:Conso_PFD
line.20    = Name:Ligne_PFD_1 #Components:Calibre_5A #Connection:ESS_BUS_1,PFD_1
```

- Noms sans espace ni caractère spécial. [D:elec]
- Certains types de circuit **ne font rien** dans le simulateur : `CIRCUIT_PFD`, `CIRCUIT_MFD`, `CIRCUIT_ADC_AHRS`, `CIRCUIT_ADF_DME`, `CIRCUIT_INTERACTIVE_POINT`. Ils servent seulement de drapeau, à lire dans `panel.xml` et dans nos comportements. [D:elec] `CIRCUIT_DEICE` ne vaut que pour un dégivrage électrique de type 4, et seul le premier compte. [D:elec]
- Voyants tout prêts : `ASOBO_Gear_Position_Indicators_Template`, `ASOBO_Gear_Unsafe_Position_Indicator_Template` (`GEAR_IDs`), `ASOBO_Flaps_Position_Indicators_Template`. [K]
- Gravures : `GET_EMISSIVE` = `ASOBO_Panel_Emissive_Parameters`, `ASOBO_Glareshield_…`, `ASOBO_Pedestal_…` ou `ASOBO_Cabin_…`. Valeur de 0 à 1, zéro si le circuit est coupé. [K]

### 2.9 Réglages prêts à l'emploi (`GET_SETTINGS_CONFIG`)

170 fonctions `*_Settings_Config` et 28 fonctions `*_Config_Parameters`. [K, compté] Celles qui servent au TBM :

| Système | Fonctions |
|---|---|
| Manette | `ASOBO_Throttle_With_Reverser_Settings_Config_Parameters`, `ASOBO_Throttle_Settings_Config` |
| Démarrage | `ASOBO_Engine_Starter_Momentary_Settings_Config`, `ASOBO_Ignition_Off_Auto_On_Settings_Config_Parameters` (OFF, AUTO, ON) |
| Électricité | `ASOBO_Battery_State_Settings_Config`, `ASOBO_External_Power_State_Settings_Config`, `ASOBO_Generator_State_Settings_Config`, `ASOBO_Circuit_Switch_Settings_Config`, `ASOBO_Line_Connection_Settings_Config`, `ASOBO_Line_Breaker_Settings_Config`, `ASOBO_Multiple_Line_Breaker_Settings_Config` |
| Dégivrage | `ASOBO_Deice_Windshield_Settings_Config`, `ASOBO_Deice_Structural_Settings_Config`, `ASOBO_Deice_Pitot_Settings_Config`, `ASOBO_Engine_Deice_Settings_Config`. **Rien pour l'hélice** : écrire le nôtre avec `K:TOGGLE_PROPELLER_DEICE` |
| Train, frein | `ASOBO_Gears_Settings_Config` (UP, DOWN), `ASOBO_Parking_Brake_Settings_Config` (RELEASED, ON), `ASOBO_Emergency_Gears_Settings_Config` |
| Volets, compensateurs | `ASOBO_Flaps_Settings_Config`, `ASOBO_Elevator_Trim_Settings_Config`, `ASOBO_AILERON_Incremental_TRIM_Settings_Config`, `ASOBO_ELEVATOR_Incremental_TRIM_Settings_Config`, `ASOBO_RUDDER_Incremental_TRIM_Settings_Config`, `ASOBO_LONGITUDINAL_LATERAL_Incremental_TRIM_Settings_Config` |
| Carburant | `ASOBO_Fuel_Pump_Settings_Config` (seulement OFF et ON), `ASOBO_Fuel_Valve_Settings_Config` |
| Air | `ASOBO_Pneumatics_Engine_Bleed_Settings_Config`, `ASOBO_Pneumatics_Valve_Switch_Settings_Config`, `ASOBO_PNEUMATICS_AREA_TEMPERATURE_SELECT_Settings_Config`, `ASOBO_PNEUMATICS_PACK_SWITCH_Settings_Config`, `ASOBO_Pneumatics_Alternate_Static_Source_Settings_Config` |
| Éclairage | interrupteurs `ASOBO_<TYPE>_Light_State_Settings_Config`, rhéostats `ASOBO_<TYPE>_Light_Intensity_Settings_Config` ; `<TYPE>` = Beacon, Strobe, Navigation, Panel, Landing, Taxi, Recognition, Wing, Logo, Cabin, Pedestal, Glareshield |
| Pilote automatique | `ASOBO_Autopilot_AP_Master_Config_Parameters`, `…_Flight_Director_…`, `…_YawDamper_…`, `…_Heading_Mode_…`, `…_Heading_Setting_…`, `…_Navigation_…`, `…_Approach_…`, `…_BackCourse_…`, `…_Altitude_Mode_…`, `…_Altitude_Setting_…`, `…_VerticalSpeed_Mode_…`, `…_Vertical_Navigation_…`, `…_FlightLevelChange_…`, `…_Leveler_…` ; `ASOBO_AP_Trim_Disconnect_Settings_Config` |
| Sécurité, radio | `ASOBO_ELT_State_Settings_Config` (ON, ARMED, TEST), `ASOBO_Transponder_Ident_Event_Settings_Config`, `ASOBO_COM_Volume_Settings_Config` |
| Portes | `ASOBO_Door_Settings_Config`, `ASOBO_Door_Toggle_Settings_Config`, `ASOBO_Exit_Door_Settings_Config` |

**Disjoncteur, sens exact** [K:Electrical_ParametersFn.xml] : variable `LINE BREAKER PULLED`, événement `K:ELECTRICAL_LINE_BREAKER_TOGGLE`. Position **ON = tiré** (circuit coupé), **OFF = enfoncé** (circuit alimenté).

### 2.10 Manette des gaz unique du TBM 960

- `ASOBO_Throttle_With_Reverser_Settings_Config_Parameters` crée un cran `Idle` tout seul : `HAS_IDLE_GATE` = `True`, `IDLE_ANIM_PERCENT` = 50, `IDLE_GATE_DIRECTION` = `Both`. [K:Engine_Interactions.xml] Il suffit de donner le pourcentage vrai de l'animation où se trouve IDLE.
- D'autres crans s'ajoutent par `PLOAD_AXIS_CURVE` (liste `POINT_0`, `POINT_1`…) et `PLOAD_AXIS_CURVE_CONFIG` (`<NOM>_IE_PERCENT_SET`, `<NOM>_ANIM_PERCENT`, `<NOM>_GATE_DIRECTION`). [D:mb-reglages]
- `VALUE_TYPE` = `M16K` avec inversion. [D:mb-reglages]
- Pour que la manette réelle du joueur et ses touches respectent les crans : procédure `Intercept_Key_Events`, fonction `ASOBO_Get_Throttle_Key_Events_To_Intercepts`, listes `Throttles` et `Input_Detents` (`DETENT_0`…). [D:mb-procedures] [K]
- `THROTTLE_DETENT_NEXT` et `THROTTLE_DETENT_PREV` ne sont que des alias de « couper » et « plein gaz ». [F 18029 équipe]
- La gâchette d'inversion est une pièce enfant de la manette. Sa levée se met dans une seconde animation (`ASOBO_Add_Animation_Helper`, `<SaveParameters ID="Append_With_Animation">`). [D:mb-avance]
- Rappel des faits de l'avion [D PIM p. 745 à 748] : une seule manette électromécanique ; gâchette pour passer sous IDLE ; ralenti différent au sol et en vol ; l'automanette déplace la manette par un servomoteur. Donc l'animation doit **suivre la puissance commandée**, et pas seulement la souris. [E]

### 2.11 Procédures (logique dans le modèle)

| Besoin | Outil | Source |
|---|---|---|
| Séquence qui dure (séparateur 40 s, séquenceur de carburant) | `ASOBO_Procedure_Template` avec `PROCEDURE_ID`, fonction `Get_Procedure_<ID>_Parameters` ; `TICK_EVERY_FRAME`, `@TICK_Get_Delta_Time` | [D:mb-procedures] |
| Valeur qui rejoint une cible à vitesse finie | `ASOBO_Get_Procedure_Interpolate_Over_Time_Parameters` : `MIN_TO_MAX_SECONDS`, `MAX_TO_MIN_SECONDS`, `GET_TARGET_VALUE`, `SET_VALUE` | [D:mb-procedures] |
| Drapeau ou nombre partagé | `ASOBO_Bool_Variable_Template`, `ASOBO_Number_Variable_Template` : donnent `B:VARIABLE_<ID>` | [D:mb-procedures] |
| Fréquence | de chaque image à une image sur trente, `UpdateFrequency` | [D:freq] |

- Une formule est calculée huit fois par image au plus. [F 14869 équipe]
- Une logique lourde (FADEC, protections électriques, séquence de démarrage) va mieux dans un **système WASM** ou un module TypeScript que dans des formules. [E]

### 2.12 Conventions d'animation

| Pièce | Images | Source |
|---|---|---|
| Poussoir | 0 = sorti, 1 = enfoncé | [D:animations] |
| Interrupteur 2 positions | 0 = bas, 1 = haut | [D:animations] |
| Interrupteur 3 positions | **contradiction** : page des animations 0 haut, 1 milieu, 2 bas ; pages des comportements, image 0 en bas ou à gauche | [D:animations] [D:mb-poste] |
| Molette sans fin | 0, 12, 24, 36 = 0, 120, 240, 360 degrés | [D:animations] |
| Rotacteur | une image par position | [D:animations] |
| Levier | 0 et 1 ; de l'arrière vers l'avant sur la console, de poussé vers tiré sur une paroi | [D:animations] [D:mb] |
| Train : tirer puis déplacer | 10 %, 80 %, 10 % (images 0, 1, 9, 10) | [D:animations] |
| Volant | exporter les images 1 à 3 : 1 = gauche ou avant, 2 = neutre, 3 = droite ou arrière ; roue de volant ±90 degrés | [D:animations] |
| Noms du volant | `HANDLING_Yoke_N`, `HANDLING_YOKE_N_Lever_StickLR`, `HANDLING_YOKE_N_Lever_StickForeAft` ; aux niveaux 0 et 1 | [D:animations] |
| Palonniers | un groupe `HANDLING_RudderPedals`, images 1 à 3 | [D:animations] |
| Freins | 2 images, environ 15 degrés : `HANDLING_RudderPedals_Brake_l`, `HANDLING_RudderPedals_Brake_r` | [D:animations] |

- Animation linéaire, le moins d'images possible. Le nom de l'animation est celui du nœud. [D:animations] [D:mb]
- Pour lever le doute sur l'interrupteur à trois positions : fixer **bas = image 0** partout, comme les gabarits que nous employons. [E]
- Le poussoir suit la règle « 0 = éteint, dernière image = allumé ». [D:mb]

### 2.13 Exemples courts, écrits pour cet avion (non essayés)

```xml
<!-- Jeux de positions communs : fichier TBM960_reglages.xml -->
<ParametersFn Name="TBM_OFF_ON_Settings">
  <ReturnParameters>
    <UseParametersFn Name="ASOBO_Auto_Define_Positions_And_Tooltips_Helper">
      <POS_0>OFF</POS_0><POS_1>ON</POS_1>
    </UseParametersFn>
  </ReturnParameters>
</ParametersFn>

<!-- Interrupteur : feux à éclats (SUP-005) -->
<UseTemplate Name="ASOBO_CT_Switch_Template">
  <IN_BASE_NAME>PLAFOND_INTER_STROBE</IN_BASE_NAME>
  <IE_TYPE>LIGHTING</IE_TYPE><IE_NAME>STROBE</IE_NAME>
  <GET_SETTINGS>TBM_OFF_ON_Settings</GET_SETTINGS>
  <GET_SETTINGS_CONFIG>ASOBO_Strobe_Light_State_Settings_Config</GET_SETTINGS_CONFIG>
  <SOUND_EVENT_TYPE_ID>1</SOUND_EVENT_TYPE_ID>
</UseTemplate>

<!-- Rhéostat : gravures de la planche (SUP-006) -->
<UseTemplate Name="ASOBO_CT_Knob_Finite_Template">
  <IN_BASE_NAME>PLAFOND_RHEO_PANNEAU</IN_BASE_NAME>
  <IE_TYPE>LIGHTING</IE_TYPE><IE_NAME>PANEL</IE_NAME>
  <GET_SETTINGS_CONFIG>ASOBO_Panel_Light_Intensity_Settings_Config</GET_SETTINGS_CONFIG>
  <LIGHT_POTENTIOMETER>3</LIGHT_POTENTIOMETER>
</UseTemplate>
<UseTemplate Name="ASOBO_IT_Emissive_Brightness_Template">
  <NODE_ID>PLANCHE_GRAVURES</NODE_ID>
  <GET_EMISSIVE>ASOBO_Panel_Emissive_Parameters</GET_EMISSIVE>
</UseTemplate>

<!-- Manette unique avec inversion (CON-001) -->
<UseTemplate Name="ASOBO_CT_Lever_Template">
  <IN_BASE_NAME>CONSOLE_MANETTE</IN_BASE_NAME>
  <IE_TYPE>ENGINE</IE_TYPE><IE_NAME>THROTTLE</IE_NAME><ID>1</ID>
  <GET_SETTINGS_CONFIG>ASOBO_Throttle_With_Reverser_Settings_Config_Parameters</GET_SETTINGS_CONFIG>
  <IDLE_ANIM_PERCENT>50</IDLE_ANIM_PERCENT>
</UseTemplate>

<!-- Disjoncteur (DIS-010) : ON = tiré -->
<UseTemplate Name="ASOBO_CT_Toggleable_Button_Template">
  <IN_BASE_NAME>DISJ_PFD_1</IN_BASE_NAME>
  <IE_TYPE>ELECTRICAL</IE_TYPE><IE_NAME>BREAKER_PFD_1</IE_NAME>
  <GET_SETTINGS>TBM_OFF_ON_Settings</GET_SETTINGS>
  <GET_SETTINGS_CONFIG>ASOBO_Line_Breaker_Settings_Config</GET_SETTINGS_CONFIG>
  <LINE_ID>'Ligne_PFD_1'_n</LINE_ID>
</UseTemplate>

<!-- Interrupteur sous garde (SUP-033 et SUP-034) -->
<UseTemplate Name="ASOBO_CT_Switch_Template">
  <IN_BASE_NAME>PLAFOND_INTER_O2_PASSAGERS</IN_BASE_NAME>
  <IE_TYPE>SAFETY</IE_TYPE><IE_NAME>PASSENGER_OXYGEN</IE_NAME>
  <GET_SETTINGS>TBM_STBY_DEPLOY_Settings</GET_SETTINGS>
  <VAR_TYPE>L:1</VAR_TYPE><VAR_NAME>TBM960_O2_PASSAGERS</VAR_NAME>
  <UseParametersFn Name="ASOBO_Add_Cover_Helper">
    <SaveParameters ID="Append_With_Cover">
      <IN_BASE_NAME>PLAFOND_GARDE_O2_PASSAGERS</IN_BASE_NAME>
    </SaveParameters>
  </UseParametersFn>
  <FORCE_POSITION_WHEN_COVER_CLOSED>STBY</FORCE_POSITION_WHEN_COVER_CLOSED>
</UseTemplate>

<!-- Molette et poussoir d'un écran (GAU-002) -->
<UseTemplate Name="ASOBO_CT_Knob_Infinite_Template">
  <IN_BASE_NAME>PFD1_MOLETTE_BARO</IN_BASE_NAME>
  <IE_TYPE>INSTRUMENT</IE_TYPE><IE_NAME>BARO_1</IE_NAME>
  <ON_EVENT_INC>(&gt;H:AS3000_PFD_1_BARO_INC)</ON_EVENT_INC>
  <ON_EVENT_DEC>(&gt;H:AS3000_PFD_1_BARO_DEC)</ON_EVENT_DEC>
  <UseParametersFn Name="ASOBO_Add_Button_Helper">
    <SaveParameters ID="Append_With_Button">
      <IE_NAME>BARO_1_PUSH</IE_NAME>
      <ANIM_NAME>PFD1_MOLETTE_BARO_PUSH</ANIM_NAME>
      <ON_EVENT>(&gt;H:AS3000_PFD_1_BARO_PUSH)</ON_EVENT>
    </SaveParameters>
  </UseParametersFn>
</UseTemplate>
```

### 2.14 Attribution : chaque commande du TBM 960 et son gabarit

Établie à partir de `faits_commandes.json` (354 éléments). La liste complète, avec les notes, est dans **`faits_msfs_technique.json`** (clés `commandes`, `disjoncteurs`, `disjoncteurs_en_option`). Le script `recherche/msfs_technique/scripts/attribue_gabarits.py` la refait si la liste change. Il contrôle que chaque gabarit et chaque réglage existent dans le kit, et que chaque événement `K:` existe dans la documentation : **aucun nom absent**. [K]

@@TABLEAU_ATTRIBUTION@@

---
