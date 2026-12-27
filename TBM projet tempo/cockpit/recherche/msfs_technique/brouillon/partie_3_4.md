## 3. L'éclairage

### 3.1 Deux choses distinctes

| | Ce qui **paraît** allumé | Ce qui **éclaire** autour |
|---|---|---|
| Moyen | texture émissive sur le matériau | lampe `lightdef.N` dans `systems.cfg` |
| Unité | candela par mètre carré (multiplicateur émissif) | candela (paramètre `Intensity` du fichier `.fx`) |
| Commande | gabarit EX1 (`GET_EMISSIVE`) | circuit et potentiomètre |
| Source | [D:feux-ext] | [D:fx] |

### 3.2 Textures émissives

- Fichier séparé, même nom que la couleur, avec `_emis` à la place de `_albd`. Il peut être plus petit que la texture de couleur. [D:lampes]
- Gravures, repères et textes : matériau `Decal`. Lampes : matériau `Standard`. [D:lampes]
- Avec une texture émissive, la couleur du matériau est ignorée : seul le multiplicateur compte. La carte est blanche là où ça brille. [D:feux-ext]
- Plusieurs petites textures valent mieux qu'une très grande. [D:lampes]
- Le multiplicateur s'exporte ainsi : couleur × échelle du module Blender. [M, module Blender] Il existe aussi un facteur de jour et un facteur de nuit (`msfs_emissive_day_multiplier`, `msfs_emissive_night_multiplier`). [M] [D:notes]

**Valeurs connues, en candela par mètre carré**

| Élément | Valeur | Source |
|---|---|---|
| Écran d'un G1000 du simulateur | **3 500** ; avec 1 (valeur de 2020) l'écran reste noir | [F 14468 équipe] |
| Phare d'atterrissage | environ 765 000 | [D:feux-ext] |
| Phare de roulage | environ 90 000 | [D:feux-ext] |
| Lampe de cabine actuelle du projet | 4 000 | [M] |
| Lampe du coffre actuelle | 6 000 | [M] |
| Voyant du groupe de parc actuel | 2 500 ; étiquettes 450 ; écran 60 | [M] |

Aucune valeur officielle n'existe pour des gravures. Point de départ : quelques centaines, à régler à l'œil. [E]

### 3.3 Lampes du poste (`lightdef.N`) [D:feux]

```
lightdef.N = Name:NOM #Type:T #Index:I #LocalPosition:z,x,y #LocalRotation:x,y,z #EffectFile:FX #Node:"" #PotentiometerIndex:P #EmMesh:"" #EmMeshMaterialName:LIGHTS
```

| Champ | Sens |
|---|---|
| `Type` | intérieur : 4 = planche (Panel), 10 = cabine (Cabin), 11 = console (Pedestal), 12 = auvent (Glareshield), 13 = ambiance (Ambient) |
| `Index` | rang parmi les circuits du même type ; 0 = circuit général |
| `LocalPosition` | en pieds : avant, droite, haut |
| `PotentiometerIndex` | rhéostat ; 0 = aucun |
| `EmMesh` | **laisser `""`** pour une lampe d'intérieur commandée par les comportements, sinon l'émissif ne marche plus |

- Une lampe d'ambiance (13) n'est liée à aucun circuit : elle suit seulement son potentiomètre. Il faut donc l'éteindre soi-même sans courant : `ASOBO_IT_Ambient_Update_Template` (`POTENTIOMETER_ID`, `GET_AMBIENT`, `TEST_NO_FAILURE`). [D:feux] [K]
- Fichier `.fx` dans le dossier `effects` : `Type` (`omni`, `spot`), `Range` (m), `Intensity` (candela), `Softness` (0 à 1), `SpotInner`, `SpotOuter` (degrés), `ChannelInterior`, `ChannelExterior`, couleurs de 0 à 255, `Blend Mode` = 2. [D:fx]
- Fichiers prêts : `LIGHT_ASOBO_CockpitSpot`, `…SpotLarge`, `…SpotNarrow`, `…SpotWideShort`, `LIGHT_ASOBO_CabinBounce`, `LIGHT_ASOBO_Glareshield`, `LIGHT_ASOBO_Gauge`, `LIGHT_ASOBO_ScreenBlue`, `LIGHT_ASOBO_CockpitMinimalAmbiant`. [D:fx]
- Recette officielle [D:lampes] : à chaque projecteur, ajouter une lampe ronde très faible à mi-distance pour la lumière renvoyée. Sous l'auvent : plusieurs projecteurs et une lampe ronde. Devant chaque écran : un projecteur faible, de la couleur dominante de l'écran.
- La lampe du module Blender « advanced light » a un canal `interior`, mais la page demande de placer les lampes d'intérieur par `lightdef`. [D:lampes]
- Vérifier : fenêtre « User Lights » et menu de débogage « Lights ». [D:feux] [D:debug-feux]

### 3.4 Rhéostats

- `LIGHT POTENTIOMETER:n` (0 à 100), événement `K:2:LIGHT_POTENTIOMETER_SET`. [K] [D:variables]
- Réglage prêt : `ASOBO_Panel_Light_Intensity_Settings_Config` et ses frères. Paramètres : `LIGHT_ID`, `LIGHT_POTENTIOMETER`, `HAS_AUTHORITY_OVER_SWITCH_STATE`, `START_AT_DEFAULT_LIGHT_INTENSITY`, `DEFAULT_LIGHT_INTENSITY` (50). [K:Lighting_Interactions.xml]
- Un circuit peut varier : `ResistanceMin` et `ResistanceMax` du consommateur. [D:elec]
- Orthographe historique : la variable et l'événement s'écrivent `LIGHT PEDESTRAL`, `PEDESTRAL_LIGHTS_SET`. [D:touches] [K]

### 3.5 L'éclairage réel du TBM 960 [D PIM p. 813 à 820] et sa traduction [E]

| Éclairage réel | Commande | Barre | Dans le simulateur |
|---|---|---|---|
| Panneaux rétroéclairés, éclairage de la console | rhéostat PANEL (haut) | BUS 2 (`PANEL LIGHT`) | circuit `LIGHT_PANEL`, potentiomètre 3 ; gravures `ASOBO_Panel_Emissive_Parameters` ; lampe console type 11 |
| Liseuses : 2 avant, 6 arrière, tactiles et réglables | toucher la lampe ; interrupteur CABIN | BUS 2 (`CABIN`) | circuits `LIGHT_CABIN`, un potentiomètre par lampe avant |
| Accès : 2 lampes poste et cabine, 2 dans le coffre | bouton ACCESS | BATT BUS (`ACCESS`) | circuit `LIGHT_CABIN` n° 2 ; coupure après 3 min si la manette d'arrêt général est en bas |
| Tableau des disjoncteurs | poussoir CB LIGHT, à gauche de la planche [D PIM p. 639 et 813] | non dite dans le manuel | circuit propre, une lampe type 4 |
| Secours : 2 projecteurs orientables | rhéostat au plafond | BATT BUS (`EMER LIGHT`) | circuit `LIGHT_GLARESHIELD` ; lampes attachées aux deux nœuds orientables |
| Écrans | réglage dans les tablettes | chaque écran | 3.6 |

Avant de commencer, rendre `LIGHT_LOGO` et `LIGHT_RECOGNITION` à leur vrai rôle : les feux de reconnaissance existent sur l'avion et s'allument seuls au sol. [D PIM p. 808 à 812]

### 3.6 Luminosité des écrans

- Gabarit `ASOBO_IT_Screen_Brightness_Template` : `EMISSIVE_CODE` de 0 à 100, gamma 2,2. Minimum : 0,1 selon la documentation, **0,001 dans le code**. [D:mb-gabarits] [K:Emissive_Templates.xml]
- Le G3000 donne sa propre valeur de rétroéclairage, de 0 à 1 : `L:1:WTG3000_Pfd_Backlight_1`, `_2`, `L:1:WTG3000_Mfd_Backlight_1`, `L:1:WTG3000_Gtc_Backlight_1`, `_2`. [K:WorkingTitle/G3000v2]
- Donc, dans nos cadres en EX1 : `(L:1:WTG3000_Pfd_Backlight_1) 100 *` comme `EMISSIVE_CODE`, sur le matériau de l'écran à 3 500. [E]
- Luminosité automatique : `A:GLASSCOCKPIT AUTOMATIC BRIGHTNESS`. [D:feux]
- Lampe faible devant l'écran : la même valeur vers le potentiomètre d'une lampe d'ambiance. [D:feux]

---

## 4. Les écrans

### 4.1 `panel.cfg` [D:panel]

```
[VCockpit01]
size_mm          = 1280,800
pixel_size       = 1280,800
texture          = TBM_ECRAN_PFD1
background_color = 42,42,40
htmlgauge00      = NavSystems/WTG3000v2/PFD/WTG3000_PFD.html?Index=1, 0,0,1280,800
```

| Paramètre | Règle |
|---|---|
| Fichier | obligatoire pour un avion du joueur ; numéros à partir de 01, sans trou ; au moins un instrument par écran |
| `texture` | **nom du matériau** de l'écran, sans `$` d'après la page 2024. Un avion de 2024 vu sur le forum écrit encore `$PFD,$PFD2`. [F 17336 usager] Plusieurs matériaux séparés par une virgule sont permis |
| `emissive` | 1 d'origine |
| `backlight` | 0, 1 ou 2 ; 2 = réglable par les comportements |
| `texture = NO_TEXTURE`, taille 1,1 | instrument invisible, pour un gestionnaire |
| `update_rate` d'un `[WindowNN]` | 18 Hz d'origine |
| `[EFB]`, `[VPaintingN]` | tablette du simulateur, immatriculation |

- La page ne donne aucune limite au nombre d'écrans. [D:panel]
- **Où mettre `panel.cfg` ?** Une pièce attachée peut porter des `[VCockpitN]`. [D:pieces] Exemple réel d'un avion tiers de 2024 : un `panel.cfg` dans la pièce `Function_Interior` et un seul `panel.xml` dans `Common\panel`. [F 17336 usager] C'est le montage à reprendre. [E]
- La pièce des écrans : `always_execute_associate_js=1`. [D:attach]
- Une pièce chargée deux fois fait tourner l'avionique deux fois. [F 17336 usager]

### 4.2 Le verre de l'écran

- Matériau de l'écran : `Standard`, couleur blanche, émissif 3 500. [F 14468 équipe]
- Devant : une vitre en matériau `Glass`, ordre de dessin réglé. [D:cadrans]
- Le quadrilatère de l'écran remplit tout l'espace de texture, de 0 à 1. [D:cadrans]

### 4.3 Le G3000 v2 officiel

Livré avec le simulateur, conseillé pour tout avion neuf de 2024. [G:mise-en-place] On ne le copie pas : on l'appelle.

| Écran | Fichier | Taille | TBM 960 |
|---|---|---|---|
| PFD | `NavSystems/WTG3000v2/PFD/WTG3000_PFD.html?Index=1` et `2` | 1280 × 800 | 2 |
| MFD | `NavSystems/WTG3000v2/MFD/WTG3000_MFD.html` | 1280 × 800 | 1 |
| Tablette tactile horizontale | `NavSystems/WTG3000v2/GTC/WTG3000_GTC.html?Index=1` et `2` | 1280 × 768 | 2 |

- Deux PFD au plus, un seul MFD, autant de tablettes tactiles que voulu. Chaque écran de plus coûte de la mémoire et des images. [G:mise-en-place]
- **Le TBM 960 a deux tablettes horizontales côte à côte sous le MFD**, chacune avec une molette double en haut, trois touches de cadre et une molette en bas à droite. [D PIM p. 644, figure 7.3.7, regardée] C'est le modèle « GTC horizontal (580) ». Les PFD et le MFD ont douze touches sous l'écran.

**`panel.xml`** [G:balises] [D:panel.xml] — un seul pour l'avion, dans `common/panel`, et sa copie dans le préréglage :

| Balise | Rôle pour le TBM 960 |
|---|---|
| `<Instrument><Name>WTG3000_PFD_1</Name><Electric>` | alimentation de chaque écran : `CIRCUIT ON:'PFD_1'_n` ; noms `WTG3000_PFD_1`, `_2`, `WTG3000_MFD`, `WTG3000_GTC_1`, `_2` |
| `<GtcConfig orientation="horizontal" control-setup="..." pfd-control-index="..." pane-control-side="...">` | **obligatoire par tablette** |
| `<PfdLayout softkeys="true">` | douze touches sous le PFD |
| `<Sensors adc-count="2" ahrs-count="2">`, `<Aoa>`, `<RadarAltimeter>`, `<WeatherRadar>`, `<MarkerBeacon>` | capteurs et leur courant |
| `<IauDefs count="2">`, `<GduDefs>`, `<Radios>`, `<Fms>`, `<VNAV>` | boîtiers et navigation |
| `<Autopilot>`, `<Autothrottle>`, `<Esp>`, `<VSpeeds>` | conduite et protections |
| `<Traffic>`, `<Terrain>`, `<Map>`, `<Horizon>`, `<Charts>` | trafic, sol, cartes |
| `<Performance>` : `<Weights>` (six masses obligatoires), `<WeightBalance>`, `<TOLD>` | masses, centrage, performances |
| `<CAS>`, `<Message>`, `<AuralAlerts>`, `<Annunciations>` | alarmes |
| `<AirspeedIndicator>`, `<Altimeter>`, `<Vsi>`, `<AoaIndicator>` | échelles et arcs de couleur |
| `<Checklist><File>` | listes électroniques, 6.3 |
| `<Plugin>` dans chaque `<Instrument>` | nos modules, 4.4 |

Une balise obligatoire absente = erreur JavaScript, écran arrêté. [G:bases]

### 4.4 Ce que le G3000 de base ne fait pas

Vue du côté technique. Le détail fonction par fonction est dans `faits_avionique.md`, parties 3 et 4.

| Manque | Solution | Source |
|---|---|---|
| **Affichage moteur (EIS)** : rien n'est dessiné | module du MFD, fonction `renderEis()`, 280 × 800 pixels à gauche | [G:modules-mfd] |
| **Alarmes CAS** : aucune n'est définie | module, `CasRegistrationManager`, un enregistrement par message | [G:cas] |
| Synoptiques (carburant, électricité, givrage) | module, `registerDisplayPaneViews` ; demi-écran MFD 495 × 748, PFD 508 × 778 | [G:modules-mfd] |
| Automanette | `autothrottle_available=0` dans `systems.cfg` ; automanette par module seulement | [G:pilote-auto] |
| ESP (protections de vol) | `<Esp>` et `getEspDefinition()` | [G:esp] |
| Liste des alarmes sonores | l'avion fournit les sons aux noms attendus (suffixes `_m`, `_f`) | [G:sons] |
| Page de mise en route | `<StartupScreen>` ; `getStartupScreenRows()` | [G:balises] |
| Mode secours des écrans (DISPLAY BACKUP) | **rien dans la documentation ni dans le code publié** ; à écrire | [G, recherche dans les 32 pages lues] [AV 3.8] |
| HomeSafe (atterrissage automatique) | **rien dans la documentation** ; à écrire ou à laisser inerte | [G, même recherche] |
| Instrument de secours MD302 | absent du kit ; instrument HTML à écrire | [E] |

- Un module est du TypeScript compilé en un fichier `.js`, appelé par `<Plugin>coui://…</Plugin>`. Bibliothèques : `@microsoft/msfs-sdk`, `msfs-garminsdk`, `msfs-wtg3000-common`, `-pfd`, `-mfd`, `-gtc`. [G:modules] Node.js 24.22.1 est déjà sur cette machine. [M] Les bibliothèques se téléchargent par npm : demander l'accord de l'utilisateur. [E]
- Ne jamais créer un second `CasSystem` : chaque PFD et le MFD ont déjà le leur. [G:cas]
- Alarmes du PFD : 11 lignes avec touches, 12 sans. [G:balises]
- État des alarmes générales : `L:Generic_Master_Warning_Active`, `L:Generic_Master_Caution_Active` ; acquittement : `K:MASTER_WARNING_ACKNOWLEDGE`, `K:MASTER_CAUTION_ACKNOWLEDGE`. [G:cas] Les variables `MASTER WARNING ACTIVE` du simulateur sont sans effet sur la simulation. [D:variables]
- `<Annunciations>` de `panel.xml` : plus simple, mais une seule priorité, pas de délai, pas d'inhibition. [G:cas-xml] Les 86 messages du TBM demandent la voie du module. [E]
- Réglages gardés dans le nuage : une clé créée ne s'efface plus. Couper l'enregistrement pendant le développement : `<PersistentUserSettings disable="true">`. [G:balises]

### 4.5 Événements `H:` des cadres et molettes [G:evenements] [K:G3000v2]

| Commande | Événements |
|---|---|
| Touches du PFD n | `H:AS3000_PFD_n_SOFTKEYS_1` à `_12` |
| Calage du PFD n | `H:AS3000_PFD_n_BARO_INC`, `_DEC`, `_PUSH` |
| Route du PFD n | `H:AS3000_PFD_n_CRS_INC`, `_DEC`, `_PUSH` |
| Manette d'écran du PFD n | `H:AS3000_PFD_n_RANGE_INC`, `_DEC`, `_JOYSTICK_UP`, `_DOWN`, `_LEFT`, `_RIGHT`, `_PUSH` |
| Tablette horizontale n, molette double | `H:AS3000_TSC_Horizontal_n_TopKnob_Large_INC`, `_DEC` ; `_TopKnob_Small_INC`, `_DEC` ; `_TopKnob_Push`, `_TopKnob_Push_Long` |
| Tablette n, trois touches | `H:AS3000_TSC_Horizontal_n_SoftKey_1` à `_3` (haut, milieu, bas) = PFD, MFD, NAV/COM |
| Tablette n, molette du bas | `H:AS3000_TSC_Horizontal_n_BottomKnob_Small_INC`, `_DEC`, `_BottomKnob_Push` |
| Recalage du cap | `H:Garmin_AP_HDG_Sync` |
| Touches du MFD | `H:AS3000_MFD_SOFTKEYS_1` à `_12` : envoyés par le gabarit officiel, **absents de la liste officielle**. Le code du G3000 les lit, mais la base n'en fait rien [AV 3.7] : c'est notre module MFD qui doit les employer |

**Les gabarits d'écran livrés (`WT_G3000_…`) sont d'ancien style** : ils incluent `Asobo\Generic.xml`. [K:WorkingTitle/G3000v2] Ils ne vont pas dans un fichier `CompileBehaviors Version="2"`. Deux voies [E] :

1. **Conseillée** : refaire les cadres en EX1 et envoyer les événements ci-dessus.
2. Repli : une pièce à part, en `<Behaviors>`, avec les gabarits de Working Title. Chemin du fichier : celui du kit pour un paquet compilé, `WT\G3000v2\BehaviorsV1\G3000.xml` sinon. [F 14494 équipe]

**Pilote automatique** [K:Autopilot.xml de Working Title] : cap `K:2:HEADING_BUG_SET` ; altitude `K:2:AP_ALT_VAR_INC`, `_DEC` avec 0 en premier paramètre (le G3000 accélère lui-même) ; vitesse `K:AP_SPD_VAR_SET` ou `K:AP_MACH_VAR_SET` ; couronne FMS/MAN `L:XMLVAR_SpeedIsManuallySet` (1 = MAN) ; molette verticale `K:2:AP_VS_VAR_SET_ENGLISH` ou `K:AP_PITCH_REF_SET`.
`systems.cfg` : `autopilot_available=1`, `flight_director_available=1`, `autothrottle_available=0`, `pitch_pid_reset_mode=2`, `roll_pid_reset_mode=2`. `ai.cfg` : `pitchPID`, `rollPID`. [G:pilote-auto]

### 4.6 HTML et JavaScript, WASM

| | HTML / JavaScript | WASM |
|---|---|---|
| Usage | écrans, G3000, modules | instruments en C++, **systèmes** de l'avion |
| Appel | `htmlgaugeNN = Dossier/x.html?param, X,Y,L,H` | `htmlgauge00=WasmInstrument/WasmInstrument.html?wasm_module=X.wasm&wasm_gauge=Nom, …` ; ou `[WASM_SYSTEM.N]` dans `systems.cfg`, sans écran |
| Fichiers | `html_ui\Pages\VCockpit\Instruments\<Dossier>\` ; groupe « Copy » | `panel` ou `wasm` ; Visual Studio 2019 ou 2022 |
| Classe | `extends BaseInstrument`, `registerInstrument` à la fin | API « Vars » et « Event » ; l'ancienne API Gauge est dépréciée |
| Débogage | `CoherentGT Debugger` du kit, adresse locale 19999, « Ignore Cache » | fenêtre WASM Debug |
| Mémoire entre deux vols | réglages du cadre, `L:1:` | dossier `\work` |
| Source | [D:js] | [D:wasm] |

**Conseil** [E] : écrans et EIS en TypeScript ; carburant, électricité, FADEC, pressurisation dans un seul système WASM **ou** un instrument HTML invisible ; pas les deux.

### 4.7 Coût en images par seconde

Aucun chiffre officiel. Mesures lues sur le forum :

| Cas | Temps de Coherent par image | Source |
|---|---|---|
| Gros avion, 33 instruments HTML, cadence haute | 40 à 50 ms (environ 50 images par seconde deviennent 25) | [F 11311 usager] |
| Même avion, cadence moyenne | environ 20 ms | [F 11311 usager] |
| Même avion, cadence basse | environ 15 ms ; 11,2 ms en 2020 | [F 11311 usager] |
| Avion surtout en WASM | 5,5 ms ; 1,5 ms en 2020 | [F 11311 usager] |

- Le dessin en WASM fait attendre le fil principal : colonne « Time waiting draw ». [D:wasm-debug]
- Mesurer avec le « Web View Profiler » (global, par vue, mémoire). [D:web-profil]
- Règles : créer la page une fois, ne plus ajouter ni retirer d'éléments, réduire la cadence de ce qui bouge peu, regrouper les instruments. [F 11311 usager]
- Pour le TBM : cinq écrans G3000 et un instrument de secours. **Il ne faut pas un instrument HTML par voyant ou par panneau.** [E]

---
