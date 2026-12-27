### 2.14 Messages CAS

Règles [D p102-103, p620-622] :

| Couleur | Sens | Voyant | Son |
|---|---|---|---|
| Rouge | action immédiate | MASTER WARNING, rouge clignotant | carillon répété |
| Ambre | action dès que possible | MASTER CAUTION, ambre fixe | un carillon |
| Blanc | état d'un système | aucun | un carillon à l'apparition selon p620 |

Un appui sur le voyant l'éteint et le réarme. Le message reste tant que la condition dure.
Couleurs du texte dans le manuel [M] : rouge #FF0000, ambre #FFD600, blanc. La couleur de chaque message ci-dessous a été relue dans le PDF, sans écart.
Le manuel renvoie au guide Garmin pour la liste de tous les messages possibles [D p620]. Cette liste n'est donc pas complète.
« Emploi » : N = usage normal, E = dépassement ou erreur, A = automatisme, P = panne [M, mon classement]. La première action du pilote et la donnée à simuler sont dans le fichier JSON.

<!--TABLE_CAS-->

Autres annonces, hors liste CAS :

| Annonce | Où | Source |
|---|---|---|
| DR ou GPS LOI, ambre | HSI, perte des deux GPS | [D p258-259] |
| NO GPS POSITION | centre des cartes | [D p259] |
| HDG, PIT, ROL, IAS, ALT (écart entre les deux côtés) | fenêtre du comparateur, PFD | [D p264-266] |
| Seuils du comparateur sur le 930 | ALT > 200 ft ; IAS > 10 kt au-dessus de 35 kt, > 7 kt au-dessus de 80 kt ; HDG > 6° ; PIT > 5° ; ROL > 6° ; VDI > 50 ft. Même sigle si la donnée manque d'un côté | [G930 p187] |
| BOTH ON AHRS1/2, BOTH ON ADC1/2, BOTH ON GPS1/2 | fenêtre des capteurs, PFD | [D p55, p264-266] |
| USING ADC1/2, USING AHRS1/2, USING GPS1/2 (capteurs croisés) | même fenêtre, sur le 930 | [G930 p188] |
| LNAV, LNAV+V, L/VNAV, LPV, VISUAL en magenta ; ambre pendant un déclassement | HSI | [D p876-881] |
| NO GP | échelle verticale | [D p261] |
| P2.5 HI, P3 | indicateur moteur | [D p828] |

### 2.15 Givrage, carburant, démarrage : ce que l'avionique doit montrer

| Système | Logique | Source |
|---|---|---|
| Givrage, mode AUTO | tout coupé ; givre détecté = tout en marche et ICE DETECTED | [D p862-863] |
| Givrage, mode MAN | le passage en MAN met tout en marche, puis réglage un par un ; 60 s sans givre = NO ICE DETECTED | [D p863] |
| Voyants DE ICE | blanc = arrêt, bleu = marche en AUTO, vert = marche en MAN, rouge = panne | [D p862-866] |
| Cycles | boudins 67 s, hélice 180 s, pare-brise coupé à 45 °C et repris à 30 °C | [D p864-865] |
| Séquenceur carburant | change de réservoir toutes les 75 s au sol et 5 min en vol ; voyant bleu AUTO, vert MAN | [D p783-786] |
| Pressurisation | LFE automatique depuis le plan de vol, ou à la main | [D p830] |

Démarrage vu des écrans [D p334-336, p339-342, p750-752, p756-758] :

| Ordre | Écran ou voyant |
|---|---|
| 1 | DISPLAY BACKUP pressé : PFD gauche en mode composite |
| 2 | manette au ralenti ; sinon SET PWR TO IDLE |
| 3 | IGNITION AUTO (voyant bleu), AUX BP AUTO : AUX BP ON s'allume, FUEL PRESS s'éteint |
| 4 | STARTER 2 s puis relâché : STARTER (blanc) et MAIN GEN (ambre) ; cadran ITT, cartouche « STARTING », minuterie |
| 5 | Ng > 8 % : IGNITION (ambre) |
| 6 | Ng > 45 % : STARTER et AUX BP ON s'éteignent. MAIN GEN s'éteint en même temps que STARTER ; sinon monter Ng au-dessus de 70 % [D p339] |
| 7 | Ng > 55 % : IGNITION s'éteint ; ralenti vers 58,5 % (55 à 63) ; cadran TRQ |
| 8 | manette au ralenti 2 min ; AP/TRIMS sur ON : initialise AP et AT ; puis les trois écrans repassent en mode NORMAL [D p341] |
| Abandon | automatique, au sol seulement : ITT > 945 °C, pas d'allumage en 13 s, ou Ng qui ne monte pas. À la main si ITT > 850 °C : STARTER sur ABORT 2 s. Dans les deux cas ABORTING START, puis 30 s de brassage, hélice en rotation [D p335-336, p757-758] |
| Arrêt par temps chaud | le FADEC peut commander 15 s de brassage [D p758] |

### 2.16 Approches, GPS, radar, checklists

| Sujet | Faits | Source |
|---|---|---|
| Approches | LNAV, LNAV+V, L/VNAV, LPV, Baro-VNAV (compensation de température), visuelles STRAIGHT et VECTORS (finale 3,5 NM, alignement 6 NM, pente en général 3°), VOR et NDB avec +V | [D p876-881] |
| GPS | 2 récepteurs SBAS ; perte des deux : DR à plus de 30 NM, 20 min au plus ; sinon LOI | [D p52, p258-259] |
| Radar | visible sur PFD 1, PFD 2 et MFD ; WEATHER, STAB, TILT, BEARING, SECTOR SCAN, GAIN, échelle HEAVY/LIGHT ; coupé au sol | [D p59, p869-872] |
| Checklists | texte disponible dans le manuel : 53 procédures d'urgence (p98-181), 69 anormales (p182-277), 59 normales (p278-409) ; environ 1 480 lignes d'action, versions courtes et détaillées comprises | [D], comptage [M] |

### 2.17 Pannes d'écrans et affichage de secours

| Panne | Effet | Geste | Source |
|---|---|---|---|
| PFD gauche | trafic perdu | DISPLAY BACKUP gauche, AT coupée, XFR à droite puis à gauche | [D p263] |
| MFD | PFD 2 passe en écran partagé au bout de quelques secondes | DISPLAY BACKUP gauche, disjoncteur MFD | [D p267] |
| AHRS 1 ou 2 | AP perdu ; directeur et AT restent | touches Sensors | [D p264-265] |
| ADC 1 ou 2 | AP et AT restent | touches Sensors | [D p266] |
| Deux GPS | DR ou LOI, TAWS coupé | autres moyens | [D p258-259] |
| Sortie de HomeSafe | MFD indisponible jusqu'à 1 min | DISPLAY BACKUP gauche | [D p169, p883] |

Le mode composite montre au moins les instruments de vol, le moteur et les messages CAS sur un même écran [D p169, p334]. Son dessin exact sur le 960 n'a pas été trouvé.
Modèle officiel le plus proche : la figure « EICAS Display (Reversionary Mode) » du 930 [G930 p34, p37-38], copiée dans `g930_eicas_33_34.png`. C'est la même bande à deux colonnes, environ 7 % moins haute [M]. Toutes les jauges restent. La zone CAS est plus courte. Les compensateurs de direction et d'ailerons disparaissent. Les volets passent en texte (UP, T/O, LDG).

### 2.18 Alimentation de chaque appareil

| Barre | Avionique alimentée |
|---|---|
| ESS BUS 1 | PFD 1, COM 1, GPS/NAV 1, ADC 1, ENGINE AIRFRAME 1 (huile, couple, hélice), ENGINE AIRFRAME 2 (Ng, débit, ITT), FUEL GAGE 1 et 2, FADEC canal A |
| ESS BUS 2 | MD302 (STBY INSTR), AUDIO, GTC 1 (TOUCH CTRL 1), XPDR 1, AHRS 1, LDG SIG, CPCS PWR1, CAB BLEED, IGNITION |
| BUS 1 | AP SERVOS, AP CTRL, PFD 2, COM 2, GPS/NAV 2, ADC 2, XPDR 2, AHRS 2, GTC 2 (TOUCH CTRL 2), SHAKER, HOME SAFE, STORM, VDL, PITOT L |
| BUS 2 | MFD, FADEC canal B, WXR, TAS, DATA LINK, ICE DETEC, PROP DE ICE, CPCS PWR2, AIR COND, SATCOM |
| BUS 3 | AOA, RADIO ALTI, DME, ADF, FUEL SEL, AUX BP, PITOT R & STALL, OXYGEN PRESS |
| BATT BUS | EPS, EMER LIGHT, ACCESS, LDR, DCTU |

Source [D p799-807, p874-875]. L'interrupteur ESS BUS TIE sur EMER ne garde que les deux barres essentielles et la barre batterie : il reste PFD 1, GTC 1, MD302, COM 1 et GPS/NAV 1 [D p807].

### 2.19 Options à trancher

| Équipement | Statut dans le manuel | Remarque |
|---|---|---|
| Radioaltimètre, TAWS, SVT, TAS, stormscope, ChartView | option [D p884] | visibles ou cités sur les avions vendus [E annonces] |
| 2e transpondeur, DME, ADF, VDL (CPDLC), SATCOM, Data Link | « si posé » [D p800-802] | |
| SurfaceWatch | cité par la page commerciale du 960 [D commercial] et les annonces [E] | absent du PIM. Alertes sur le 930 [G930 p201-202] : TWY TAKEOFF et TWY LANDING (« Taxiway »), RWY TOO SHORT (« Runway too short »), CHECK RUNWAY (« Check runway ») |
| Pulse lights | « si posé » [D p802] | hors avionique |

### 2.20 Ce qui est propre au 960, ce qui vient d'un autre modèle

| Sujet | TBM 930 (guide Garmin, 2020) | TBM 940 (presse) | TBM 960 (PIM, 2023) |
|---|---|---|---|
| Messages CAS | 62 : 19 rouges, 38 ambres, 5 blancs [M, G930 p203-205] | non trouvé | 86 : 27, 53, 6 [M] |
| Moteur à l'écran | 4 cadrans : TRQ 0-130 %, PROP RPM 0-2 200, NG 0-120 %, ITT ; huile en deux barres horizontales [G930 p33-36] | non trouvé | un seul cadran, Np en chiffres [D p750-752] ; huile en deux barres verticales [M photo p632] |
| ITT, démarrage | rouge > 1 000 °C, 870 °C (5 s), 840 °C (20 s) [G930 p203] | non trouvé | rouge > 1 000 °C, 900 °C (5 s), 850 °C (20 s) [D p752] |
| ITT, en marche | rouge > 840 °C [G930 p203] | non trouvé | rouge > 900 °C, ou 850 °C (20 s) [D p752] |
| Prélèvement d'air | « BLEED HI » [G930 p35] | non trouvé | « P2.5 HI » et « P3 » [D p828] |
| Automanette | aucune mention [M] | oui [E] | oui [D p766] |
| HomeSafe | aucune mention [M] | oui [E] | oui [D p881-884] |
| Détection de givre | aucune mention [M] | non vérifié | oui [D p862] |
| FADEC, démarrage automatique, GND FEATHER | aucun message [M] | non vérifié | oui [D p334-339, p743-745] |
| Survitesse | 265 kt [G930 p206] | non trouvé | 269 ± 3 kt [D p621] |
| Radar | GWX 70 [G930 p204] | GWX 70 [E] | GWX 8000 ou GWX 70 [E] |

Bilan des messages CAS [M, `comparer_930.py`] : 55 communs, 31 nouveaux, 7 disparus.

| Groupe | Messages |
|---|---|
| Nouveaux, rouges (10) | FADEC FAIL, FEATHER, FUEL CLOGGING, HOMESAFE RQST, HS CONFIG MODE, NG, NO DISPATCH, OIL TEMP, PROP, THROTTLE FAIL |
| Nouveaux, ambres (18) | ACFT CONF MISM, AFRM DEICE FAIL, ECS DEGRADED, ENG OP DEGRADED, ENG PROT ACTIVE, EXCEEDANCE, FADEC COM 1 CHL, FADEC FAULT, FEATHER MISMATCH, FUEL CLOGGING, HS ABN BRAKES, ICE DETECTED, ICE DETECTION FAIL, ITT HI, LDG GEAR UP, LMTD DISPATCH, NP 2000 MAX, SET PWR TO IDLE |
| Nouveaux, blancs (3) | ABORTING START, FEATHER SECURED, NO ICE DETECTED |
| Du 930 seulement (7), à ne pas mettre | ELEC FEATH FAULT, FIRE, GAS DEGRADED, GAS EVENT, NG HI, EDM OVERRIDE, MAX DIFF MODE |
| Nom changé (2) | AURAL WARN 1 CHNL devenu AURAL WRN 1 CHL ; AUX BOOST PMP ON devenu AUX BP ON |

« Nouveau » veut dire absent du guide du 930. Plusieurs existaient sans doute déjà sur le 940 [E].

## 3. Ce que MSFS 2024 fournit

### 3.1 Paquets

| Version | Pour qui | Source |
|---|---|---|
| G3000 v1 | copie de MSFS 2020, pour les anciens avions non mis à jour | [D WT] |
| G3000 v2 (`NavSystems/WTG3000v2`) | recommandée pour tout nouvel avion MSFS 2024 | [D WT] |

Limites : 1 ou 2 PFD, exactement 1 MFD, autant de GTC qu'on veut. Chaque écran en plus coûte en mémoire et en calcul [D WT].
Le simulateur contient déjà ce paquet : on l'appelle par son adresse, on ne le recopie pas [D WT].

### 3.2 Licence du dépôt public (microsoft/msfs-avionics-mirror)

| Point | Fait |
|---|---|
| Texte | Licence MIT : utiliser, copier, modifier, publier, distribuer, vendre, en gardant la mention de droits [D, fichier LICENSE relu le 23/12/2026] |
| Clause ajoutée | le code et ce qui en dérive sont permis seulement pour Microsoft Flight Simulator [D] |
| Garantie | aucune [D] |
| Nature | copie de consultation ; pas de contributions ; les images d'icônes ne sont pas fournies [D] |
| Marques | elles restent à leurs propriétaires (Garmin, Daher, etc.) [D] |
| État | branche principale pour 2024, étiquette framework-v2.4.3, dernier envoi le 01/05/2026 [D] |

### 3.3 Fichiers nécessaires

| Fichier | Contenu | Obligatoire |
|---|---|---|
| `panel/panel.cfg` | 5 entrées VCockpit (ci-dessous) | oui |
| `panel/panel.xml` | réglages de l'avion, un par avion | oui |
| `systems.cfg` | `autopilot_available = 1`, `flight_director_available = 1`, `autothrottle_available = 0`, `pitch_pid_reset_mode = 2`, `roll_pid_reset_mode = 2`, puis réglages d'assiette et d'inclinaison ; barres et circuits électriques | oui |
| `ai.cfg` | `pitchPID`, `rollPID` à régler en vol | oui |
| `sound.xml` | sons demandés par la base | oui pour entendre les alarmes |
| Greffons `.js` | un pour les PFD, un pour le MFD, un pour les GTC | oui pour la bande moteur |
| Checklists `.xml` | sous `html_ui` | non |
| Modèle intérieur | 5 matériaux d'écran dont le nom = `texture` du panel.cfg | oui |

Entrées du panel.cfg [D WT] :

| Écran | Fichier | Taille | Indice |
|---|---|---|---|
| PFD gauche | `NavSystems/WTG3000v2/PFD/WTG3000_PFD.html` | 1280 × 800 | `?Index=1` |
| PFD droit | idem | 1280 × 800 | `?Index=2` |
| MFD | `NavSystems/WTG3000v2/MFD/WTG3000_MFD.html` | 1280 × 800 | aucun |
| GTC gauche | `NavSystems/WTG3000v2/GTC/WTG3000_GTC.html` | 1280 × 768 | `?Index=1` |
| GTC droit | idem | 1280 × 768 | `?Index=2` |

Fond 42,42,40. Total 5,04 millions de pixels à dessiner [M]. Cadence par défaut 18 Hz, réglable [D SDK].
`NO_TEXTURE` crée un instrument invisible : utile pour une logique sans écran [D SDK]. `[VPaintingNN]` sert à la plaque d'immatriculation [D SDK].

Dans `panel.xml`, deux blocs sont indispensables [D WT] : `<Performance><Weights>` (masses) et `<GtcConfig>` sur chaque GTC. Autre piège : `<PfdLayout softkeys>` vaut faux par défaut ; il faut le mettre à vrai pour avoir les touches.

### 3.4 Sans code : réglages du panel.xml

161 sections de réglage documentées [M]. Celles qui servent au TBM 960 :

| Sujet | Réglages |
|---|---|
| Structure | type d'avionique, écrans, calculateurs, capteurs (ADC, AHRS, incidence, radioaltimètre, radar) avec leur circuit électrique |
| Radios | DME et ADF : 0 à 2 |
| Pilote automatique | limites de tangage et d'inclinaison, mode demi-inclinaison (touche BANK), accélération de ALT SEL |
| Automanette | seulement « présente ou non » |
| Vitesses | limites de vitesse, vitesses de configuration, programmes de montée, croisière et descente (RCR, MXCR, LRCR possibles) |
| Affichage de vitesse | plages de couleur, survitesse, sous-vitesse, vitesses V |
| Incidence | cadran d'incidence, et limite d'assiette sur l'horizon (`<PitchLimit>`) |
| Approches visuelles | distances ; défaut 2,5 et 2,5 NM ; valeurs du 960 : 3,5 et 6 NM |
| Terrain | TAWS-A ou B, annonces de hauteur |
| Trafic, cartes, chartes, météo | types et options |
| Masse et centrage, décollage et atterrissage | stations, limites, options |
| CAS | messages simples possibles en XML ; affichage sur le PFD possible |
| Alarmes sonores | possibles en XML, avec une seule voix |
| Écran de démarrage, checklists | texte et fichier |

Conseil du fabricant : couper `<PersistentUserSettings>` pendant le développement, car les clés écrites dans le nuage ne peuvent plus être effacées [D WT].

### 3.5 Avec du code : les greffons

| Point d'entrée | Ce qu'il permet | Pour le TBM |
|---|---|---|
| `renderEis()` (MFD) | dessine la bande gauche ; la base n'y met rien | bande moteur, SEI, CAS |
| `registerDisplayPaneViews()` (PFD, MFD) | ajoute ou remplace une page | synoptiques ; vue composite |
| `registerGtcViews()` (GTC) | ajoute ou remplace une page tactile | Aircraft Systems, accueil avec Services |
| `registerSoftkeyMenus()` (PFD) | ajoute ou remplace un menu de touches | WX Radar Controls, capteurs |
| `renderToPfdInstruments()` | dessine par-dessus l'écran pilote | comparateurs, BOTH ON…, USP |
| `renderToDisplayOverlay()` | couche qui peut cacher tout l'écran | HomeSafe |
| `getAutopilotOptions()` (MFD) | ajoute des modes au directeur de vol ; ne remplace jamais un mode existant | EDM, HomeSafe |
| `getAfcsStatusBoxOptions()` (PFD) | nomme ces modes ajoutés | EDM |
| `getEspDefinition()` (MFD) | active et règle l'ESP | seuils du TBM |
| `getToldModule()`, `getInitializationProcess()` | calculs de décollage, page d'initialisation | PERF |
| `getStartupScreenRows()` | lignes de l'écran de démarrage | version, bases |

Règles utiles [D WT] : une page enregistrée sous la clé d'une page de base la remplace. Les tailles sont MFD entier 995 × 748, MFD moitié 495 × 748, PFD moitié 508 × 778, GTC 990 × 768 pour les pages. Les instruments de vol sont eux-mêmes une page remplaçable.
Adresse conseillée des greffons : `SimObjects/Airplanes/<avion>/panel/Instruments/G3000/Plugins/` [D WT].

### 3.6 Noms de pièces attendus par les gabarits du kit

Gabarits installés dans `C:/MSFS 2024 SDK/ModelBehaviorDefs/WorkingTitle/GlassCockpit/G3000v2/BehaviorsV1` [D, lus sur le disque]. Les noms sont des valeurs par défaut : on peut les changer, mais les garder évite du travail.

| Pièce | Gabarit | Nœud et animation par défaut |
|---|---|---|
| Écrans PFD, MFD | `WT_G3000_PFD_Template`, `WT_G3000_MFD_Template` | `AS1000_PFD_1`, `AS1000_PFD_2`, `AS1000_MFD` |
| Touches | mêmes gabarits | `AS3000_Push_L_01` à `12`, `_R_`, `_M_` |
| GTC | `WT_G3000_GTC_Template`, ORIENTATION = Horizontal | `AS3000_TSC_1`, `AS3000_TSC_2` |
| Touches du GTC | idem | `AS580_Push_01_` … `03_` + L ou R |
| Boutons du GTC | idem | `AS580_KNOB_01_x`, `AS580_KNOB_01_SMALL_x`, `AS580_KNOB_02_x` ; appuis `AS580_Push_KNOB_01_SMALL_x`, `AS580_Push_KNOB_02_x` |
| HDG | `WT_G3000_Knob_Heading_Template` | `AUTOPILOT_Knob_Heading`, appui `…_push` ; 36 crans |
| ALT SEL | `WT_G3000_Knob_Altitude_Template` | `AUTOPILOT_Knob_Altitude`, appui `…_Push` |
| SPD et bague | `WT_G3000_Knob_Speed_Template` | `AUTOPILOT_Knob_Speed`, `AUTOPILOT_Knob_Speed_Push`, `AUTOPILOT_Knob_Speed_Mode` |
| Molette | `WT_G3000_Knob_VerticalSpeed_Template` | `AUTOPILOT_Knob_VerticalSpeed`, zones `…_UP` et `…_DN` ; 36 crans, 100 ft/min |
| CRS 1 et 2 | `WT_G3000_Knob_Course_Template` | `AUTOPILOT_Knob_Course_1`, `_2`, appui `_push` ; 72 crans |
| BARO 1 et 2 | `WT_G3000_Knob_Baro_Template` | `AUTOPILOT_Knob_Baro_1`, `_2`, appui `_push` ; 36 crans |
| TO/GA | `WT_G3000_Button_Toga_Template` | `ENGINE_Push_TOGA_1` |
| NAV, APR | `WT_G3000_Push_Autopilot_Nav_Template`, `…_Approach_Template` | poussoirs |
| ESP | gabarits d'axes tangage et roulis | pas de pièce |

Dans ce tableau, « x » et la fin des touches du GTC valent L ou R (paramètre DISPLAY_POS). Le gabarit règle aussi des nœuds lumineux de boutons : `AS580_KNOB_01_BACKLIGHT_L` par exemple [D].
Rétroéclairage : `L:1:WTG3000_Pfd_Backlight_1`, `_2`, `L:1:WTG3000_Mfd_Backlight_1`, `L:1:WTG3000_Gtc_Backlight_1`, `_2` ; luminosité 0,02 à 1, courbe 2,2 [D].
Sans gabarit dédié : touches HDG, BC, FD, BANK, AP, YD, AT, XFR, ALT, VS, VNV, FLC (gabarits généraux d'Asobo), LVL, HomeSafe, DISPLAY BACKUP, MASTER, MD302, horamètre.

### 3.7 Événements et variables utiles

| Rôle | Nom |
|---|---|
| Touches d'écran | `H:AS3000_PFD_1_SOFTKEYS_1` … `12`, `H:AS3000_PFD_2_SOFTKEYS_n`, `H:AS3000_MFD_SOFTKEYS_n` (ce dernier est lu par le code mais n'a pas d'emploi dans la base [M]) |
| GTC | `H:AS3000_TSC_Horizontal_1_TopKnob_Large_INC` / `DEC`, `…_TopKnob_Small_INC` / `DEC`, `…_TopKnob_Push`, `…_TopKnob_Push_Long`, `…_SoftKey_1` à `3`, `…_BottomKnob_Small_INC` / `DEC`, `…_BottomKnob_Push` |
| Calage et route | `H:AS3000_PFD_1_BARO_INC` / `DEC` / `PUSH`, `H:AS3000_PFD_1_CRS_INC` / `DEC` / `PUSH` |
| Cap | `H:Garmin_AP_HDG_Sync` |
| Voyants généraux | `L:Generic_Master_Warning_Active`, `L:Generic_Master_Caution_Active` ; acquittement `MASTER_WARNING_ACKNOWLEDGE`, `MASTER_CAUTION_ACKNOWLEDGE` |

Sources [D WT, gabarits du kit].

### 3.8 Absent du code publié

Recherche dans les 1 282 fichiers du G3000 et de la bibliothèque Garmin [M] :

| Fonction | Résultat |
|---|---|
| Synoptiques, LFE, brassage moteur | aucun ; le bouton Aircraft Systems ouvre une page qui n'existe pas |
| EDM, USP, Autoland | aucun |
| Affichage de secours | aucun ; seulement deux remarques de code |
| Comparateurs, BOTH ON | aucun |
| Alertes d'état du pilote automatique (AIL, ELE, RUD, PTRM, YTRM, PFT) | aucune |
| Touche XFR (choix du côté) | aucune |
| CWS | aucun dans le G3000 ; à faire avec les commandes du simulateur |
| SurfaceWatch | une balise vide qui ouvre les pages de performance, pas d'alerte |
| SafeTaxi | un bouton sans effet |
| Compensation de température des minimums | bouton désactivé |
| Plan de vol de réserve, route parallèle, attente à la position présente | boutons désactivés |
| Services, Presets, Pilot Isolate, Pilot Mute, Intercom, Play | boutons inactifs (« Services » s'appelle « Music ») |
| Radar : balayage par secteur, veille, stabilisation coupée | boutons désactivés |
| Touche « WX Radar Controls » du PFD | inactive |
| Deuxième transpondeur | choix neutralisé dans le code |

Présent et utile, à ne pas refaire : mode LVL, TO, GA, demi-inclinaison, DR et GPS LOI sur le HSI, vitesses FMS, pages GPS, TAWS-A et B avec annonces, minimums baro et radio, croix rouges de panne de l'horizon, annonces de l'AT dans le bandeau, voix « Vertical track ».

### 3.9 Exemples publiés et tailles [M, environ 42 caractères par ligne]

| Code | Fichiers | Lignes | Intérêt |
|---|---|---|---|
| G3000 de base | 805 | 134 123 | ce que l'on n'a pas à écrire |
| Bibliothèque Garmin | 477 | environ 100 000 | idem |
| Greffon SR22T (G1000 NXi) | 176 | 20 200 | bande moteur 1 200 ; page moteur 5 800 ; checklists 4 400 ; CAS 357 ; calculateur moteur 690 ; affichage de secours 440 |
| Greffon CJ4 (autre avionique) | 86 | 6 300 | moteur 2 700 ; systèmes 620 ; FADEC 282 ; performances 700 |

Classes réutilisables [D WT] : `TurbopropFadec`, `ThrottleLeverManager`, `TurbopropAutothrottle` (2 015 lignes avec sa classe mère : cibles de vitesse et de puissance, protections de survitesse, sous-vitesse et surpuissance), modules ESP, interface de checklists, serveur de sons, `G3000CASDisplay2`.
Il n'existe pas de greffon publié pour un TBM, ni de MD302, ni d'Autoland [M].

### 3.10 Outils

| Outil | État |
|---|---|
| Node 24.22.1, npm 11.19.1, VS Code | déjà installés sur ce PC [M] |
| Paquets npm `@microsoft/msfs-sdk`, `msfs-types`, `msfs-garminsdk`, `msfs-wtg3000-common`, `-pfd`, `-mfd`, `-gtc`, TypeScript, Rollup | à télécharger : demander l'accord de la personne |
| Kit MSFS 2024 | version 1.8.1 installée ; pas de dossier d'exemples [M] |

### 3.11 Paquet actuel de l'avion [M]

| Élément | État |
|---|---|
| `panel.cfg` commun et de la version | vides |
| Pilote automatique et directeur | à 0 |
| Électricité | 1 barre, 1 batterie 24 V 42 Ah, 13 circuits dont un seul pour l'avionique |
| Radios | COM 2, NAV 2, ADF 0, transpondeur 1 |
| Sons | aucun dossier |
| Intérieur | fichier d'origine sans modèle |

Travail préalable : une barre principale et 7 barres (ESS BUS 1 et 2, BUS 1 à 4, BATT BUS), puis un circuit par écran et par capteur. Le tableau des disjoncteurs du manuel donne 36 circuits d'avionique, de mesure moteur et de FADEC, dont 9 en option [M, p799-802]. SHAKER, OXYGEN PRESS et SATCOM HEATER ne sont pas comptés.

## 4. Tableau : vrai avion / G3000 de Working Title / à faire

Légende : « oui » = présent ; « moteur » = la mécanique existe, le contenu manque ; « non » = absent.

### 4.1 Écrans pilotes

| Fonction du 960 | Dans Working Title | À faire | Taille |
|---|---|---|---|
| Horizon, bandes, vario, HSI | oui | vitesses V, limites, couleurs | Réglage |
| Vision synthétique (option) | oui, sans chemins ni panneaux | activer | Réglage |
| Cadran d'incidence | oui | valeurs de calage et de décrochage | Réglage |
| Radioaltimètre et minimums | oui | activer | Réglage |
| Écran partagé, touches | oui | activer les touches | Réglage |
| Touche WX Radar Controls | inactive | menu de remplacement | Petit |
| Comparateurs, BOTH ON, choix des capteurs | menu présent, comparateurs absents | affichage et logique ; seuils du 930 connus (2.14) | Petit à moyen |
| DR, GPS LOI | oui | rien | — |
| Mode composite (DISPLAY BACKUP) | non | vue moteur + CAS sur le PFD (dessin du 930 connu), bascule automatique, pannes d'écran | Moyen (simple), gros (complet) |
| Transfert XFR | non | état et flèche ; tout le directeur reste commun | Petit (simplifié) |

### 4.2 Écran central

| Fonction du 960 | Dans Working Title | À faire | Taille |
|---|---|---|---|
| Cartes, météo, trafic, terrain, pages GPS | oui | réglages | Réglage |
| Radar météo | oui | réglages ; secteur et veille absents | Réglage |
| Bande moteur et SEI | non (zone vide 280 × 800) | tout dessiner | Gros |
| Liste CAS dans la bande | moteur | placer le composant, 86 messages | Moyen |
| Synoptique Fuel and Powerplant | non | dessin et données | Moyen |
| Synoptique électrique | non | dessin et données, modèle : 930 | Moyen |
| Synoptique avion (portes, sondes, dégivrage) | non | dessin et données, modèle : 930 | Moyen |
| Checklists électroniques | moteur | recopier les procédures en XML, 7 groupes au plus | Texte (2 000 à 4 000 lignes) |
| Écran de démarrage | oui | lignes propres à l'avion | Petit |
| Masse et centrage | oui | bras, limites, sièges | Réglage |
| Cartes d'aérodrome | oui, FAA et LIDO | choisir la source | Réglage |

### 4.3 Contrôleurs tactiles

| Fonction du 960 | Dans Working Title | À faire | Taille |
|---|---|---|---|
| Accueil PFD, MFD, NAV/COM, radios, transpondeur | oui | réglages | Réglage |
| Plan de vol, procédures, VNAV, attentes sur repère | oui | réglages | Réglage |
| Aircraft Systems (menu) | bouton sans page | page de 7 boutons environ | Petit |
| Engine Crank | non | page et ordre au FADEC | Petit |
| LFE manuelle | non | page et lien avec la pressurisation | Petit |
| Lighting Config, Maintenance | non | pages simples ; contenu inconnu sur le 960 | Petit |
| PERF, décollage et atterrissage | moteur | tables du manuel (chapitre 5) à recopier et calculer | Moyen |
| Programmes de croisière RCR, MXCR, LRCR et repères de couple | programmes oui, couple non | tables de couple | Moyen |
| Stability & Protection | oui si ESP | rien | — |
| Services (téléphone, texto, SiriusXM) | bouton « Music » inactif | remplacer l'accueil pour le bon nom ; service hors de portée | Petit (décor) |

### 4.4 Pilotage automatique et protections

| Fonction du 960 | Dans Working Title | À faire | Taille |
|---|---|---|---|
| GFC 700 : HDG, NAV, APR, BC, ALT, VS, VNV, FLC, BANK, YD | oui | réglage en vol, dépend du modèle de vol | Réglage long |
| LVL, TO, GA | oui | bouton et assiettes | Réglage |
| Automanette | moteur | modes du TBM (paragraphe 2.10), seuils, manette animée | Gros |
| FADEC | moteur | couple maximal, protections, démarrage | Moyen |
| ESP | moteur | seuils (à prendre sur le 930), gabarits | Petit à moyen |
| USP | non ; repère de limite d'assiette oui | logique avec l'AP, message | Moyen |
| EDM | non | mode ajouté, déclenchement, AT | Moyen |
| HomeSafe complet | non | écrans, choix du terrain, voix, radio, approche, freinage | Très gros |
| HomeSafe simplifié | non | écrans propres, terrain le plus proche avec approche RNAV, pilotage par les modes existants | Gros |
| SurfaceWatch | non | logique de piste et voix ; 4 alertes connues (2.19) | Moyen |
| Alertes d'état de l'AP (AIL, ELE, RUD, PTRM, PFT) | non | sigles dans le bandeau et logique | Petit |

### 4.5 Alarmes

| Fonction du 960 | Dans Working Title | À faire | Taille |
|---|---|---|---|
| Moteur CAS, MASTER, carillons | oui | 86 messages | Moyen |
| Voix communes (trafic, terrain, minimums, altitude) | logique oui, sons non | 79 sons pour une voix [M, code] : 43 trafic, 30 terrain et hauteurs, 6 autres. 13 servent au TCAS II, que l'avion n'a sans doute pas [E] : il en reste 66 | Son |
| Voix du TBM | non | 7 sons et leur logique : Landing gear, Check gear, Stall, Overspeed, Autothrottle, Use oxygen mask, carillon AP. Plus 2 voix connues sur le 930 : Airspeed, Engaging Autopilot | Petit |

### 4.6 Surveillance et communications

| Fonction du 960 | Dans Working Title | À faire | Taille |
|---|---|---|---|
| Trafic TAS et ADS-B | oui | choix du type | Réglage |
| TAWS-B ou A | oui | choix, sons | Réglage |
| Deux transpondeurs, pannes | un seul ; le choix XPDR2 est neutralisé dans le code [M] | page de remplacement et logique | Petit |
| Foudre (stormscope) | non | hors de portée utile ; carte météo du simulateur | — |
| CPDLC, SATCOM, Connext réel | non | hors de portée | — |

### 4.7 Dépendances hors avionique

L'écran n'invente rien : il montre ce que les systèmes calculent. Avant de croire un message ou un synoptique, il faut simuler sa donnée.

| Bloc d'écran | Données à fournir par d'autres systèmes |
|---|---|
| SEI | couple, Ng, ITT, Np, huile, couple maximal du FADEC, prises P2.5 et P3 |
| Carburant | deux réservoirs, sélecteur, séquenceur, pompe, pression, filtre |
| Cabine | altitude cabine, taux, différence de pression, LFE |
| Électricité | tension et courant de deux génératrices et de la batterie, 7 barres |
| Givrage | détecteur, 6 systèmes et leurs voyants |
| Portes | cabine, pilote, soute avant, trappe de parc |
| Pannes | 34 messages CAS n'existent que si une panne est simulée |

### 4.8 Répartition des 86 messages CAS

| Emploi | Rouge | Ambre | Blanc | Total |
|---|---|---|---|---|
| Usage normal | 7 | 16 | 5 | 28 |
| Dépassement ou erreur | 7 | 10 | 0 | 17 |
| Automatisme | 3 | 3 | 1 | 7 |
| Panne simulée | 10 | 24 | 0 | 34 |
| Total | 27 | 53 | 6 | 86 |

Avec les variantes gauche/droite et 1/2 : 96 textes affichés. On peut livrer d'abord les 28 + 17 = 45 messages qui ne demandent pas de système de pannes [M].

### 4.9 Impossible ou hors de portée

| Sujet | Raison | Solution |
|---|---|---|
| Copie exacte du logiciel Garmin du 960 | logiciel fermé, guide non public | imiter d'après les photos du manuel et le guide du 930 |
| Cartes Jeppesen ChartView | données payantes | cartes FAA et LIDO du simulateur |
| Mises à jour de bases par carte SD, Database Status | base de navigation du simulateur | page fixe, ou rien |
| Météo Connext réelle, SiriusXM, téléphone, texto, CPDLC | abonnements et réseaux réels | météo du simulateur sur les cartes ; boutons inactifs |
| Voix d'origine Garmin et Daher | enregistrements protégés | voix propres |
| Films HomeSafe d'origine | images protégées | dessins propres |
| Choix du terrain par HomeSafe comme le vrai | logique non publiée | règle simple et annoncée comme telle |
| Page des pneus | n'existe pas sur l'avion | ne pas la faire |
| Volume 3D du radar GWX 8000 | radar du simulateur plus simple | radar de base |

## 5. Les autres afficheurs

### 5.1 MD302 (instrument de secours)

| Sujet | Faits | Source |
|---|---|---|
| Place | en haut à gauche de la planche, à l'horizontale | [D p619, p861], [M photos] |
| Écran gauche | horizon bleu et brun, roulis, assiette, cap magnétique | [D p861] |
| Écran droit | vitesse et altitude | [D p861] |
| Taille | 2,4 × 5,5 po (61 × 140 mm) | [E, fiche de vente] ; la presse dit 2 × 5 po |
| Roulis | repères 0, 10, 20, 30, 45, 60° | [E, guide MD302 recopié] |
| Assiette | un trait tous les 5° ; chevrons rouges au-delà de ± 45° | [E, idem] |
| Bille | entre deux traits blancs | [E, idem] |
| Altitude | chiffres roulants par 20 ft, nombres tous les 100 ; fenêtre BARO en haut ; barre magenta de tendance à 6 s | [E, idem] |
| Vitesse | nombres tous les 10 ou 20 ; bandes de couleur réglées à l'installation | [E, idem] ; bandes du 2.7 [D p68, valables aussi pour l'instrument de secours] |
| Bouton | 16 crans : tourner = calage ; appui court = luminosité ; appui 2 s = menu ; menu fermé après environ 10 s | [E, idem] |
| Mise en route | écran d'accueil environ 5 s, puis essai | [E, idem] |
| Batterie interne | 1 h ; message si moins de 60 min : ne pas partir en vol aux instruments | [D p36] |
| Coupure | seul en 60 s après la coupure électrique ; ou appui 2 s | [D p376] |
| Pannes | croix rouge sur la donnée perdue, « --- » pour le cap | [E, idem] |
| Capteurs | pitot gauche, statique 1 ou de secours, magnétomètre MD32 | [D p151, p861] |
| Alimentation | ESS BUS 2, disjoncteur STBY INSTR | [D p800, p861] |

Dans MSFS 2024 : aucun MD302 fourni dans les quelque 120 instruments prêts à poser [M]. À écrire comme instrument JavaScript séparé : Moyen (environ 600 à 1 200 lignes [E]). Un seul écran de rendu 2 × 1 suffit pour les deux afficheurs [E].

### 5.2 Horamètre

| Sujet | Faits | Source |
|---|---|---|
| Place | sous le PFD gauche, au-dessus du panneau DE ICE, entre la commande d'éclairage des disjoncteurs (à gauche) et MICRO/MASK (à droite) | [D p619, p627, p639], [M photos p628, p640] |
| Aspect | plaque « HOURMETER » ; à gauche poussoir rond lumineux « DISPLAY » ; à droite fenêtre rectangulaire sombre, sans chiffres quand il est éteint | [M photo, `zoom_horametre.png`] |
| Fonction | non décrite dans le PIM. Une annonce dit « compteur d'heures de vol numérique » | [E] |
| À faire | poussoir qui allume les chiffres ; compteur gardé d'un vol à l'autre | Petit |

Le simulateur a deux horamètres prêts à poser (`Asobo_Hourmeter_01` et `_02`) [D SDK]. Leur dessin ne correspond pas forcément.

### 5.3 Panneau ECS et PRESSURIZATION

Il n'a **aucun afficheur** [D p837-838] : BLEED (AUTO, OFF/RST), DUMP protégé avec légende NORM, TEMP, FAN (OFF, AUTO, vitesses), poussoirs lumineux CABIN CTRL et DEFOG (10 min). Les valeurs de cabine sont dans la bande gauche du MFD.

### 5.4 Écran tactile des passagers

| Sujet | Faits | Source |
|---|---|---|
| Contenu | vitesse du ventilateur, AUTO, OFF, arc de température, lumière d'ambiance | [D p834, p837-838] |
| Reprise par le pilote | CABIN CTRL : l'écran affiche « PILOT IN CONTROL » | [D p834] |
| À faire | décor dans la cabine, ou petit écran | Petit |

### 5.5 Autres petits écrans et voyants

| Élément | Faits |
|---|---|
| Panneau ELT | voyant rouge, clignote pendant l'émission [D p873] |
| Micro LDR | trous dans la planche, sans voyant [D p874] |
| Plaque d'immatriculation | au-dessus du panneau AFCS ; texte dynamique possible par `[VPainting]` avec `location=interior` [D SDK] |

## 6. Ordre, prix et dépendances

Chaque étape doit laisser l'avion utilisable. Tailles [E], calées sur 3.9.

| Étape | Contenu | Demande avant | Taille | Preuve attendue |
|---|---|---|---|---|
| A1 | 3 écrans et 2 GTC modélisés, 97 pièces mobiles nommées, `panel.cfg`, `panel.xml`, barres et circuits | modèle du cockpit | Réglage (300 à 500 lignes de XML) | les 5 écrans s'allument avec leur disjoncteur |
| A2 | Touches et boutons reliés aux gabarits, rétroéclairage | A1 | Réglage | chaque bouton tourne et agit |
| A3 | Pilote automatique réglé, LVL, TO/GA | modèle de vol correct | Réglage long | vol stabilisé, approche ILS et LPV |
| B1 | Bande moteur et SEI | A1, moteur simulé | 1 500 à 3 000 lignes | démarrage complet lisible |
| B2 | CAS : 45 messages d'usage, MASTER, carillons | A1, systèmes de base | 600 à 1 200 | liste au repos identique à la photo du manuel |
| B3 | DISPLAY BACKUP simple : moteur et CAS sur une moitié du PFD gauche | B1, B2 | 300 à 800 | démarrage fait en mode composite |
| C1 | FADEC : limites, protections, démarrage, abandon | B1 | 600 à 1 500 | durées et seuils du manuel |
| C2 | Automanette | C1, A3 | 1 500 à 2 500 | tableau 2.10 vérifié mode par mode |
| D1 | GTC Aircraft Systems : LFE, Engine Crank | C1, pressurisation | 500 à 1 000 | brassage à la main |
| D2 | 3 synoptiques | systèmes carburant, électricité, portes, givrage | 1 500 à 3 000 | couleurs justes pour chaque état |
| D3 | Voix du TBM et sons communs | sons enregistrés | 100 à 300, et environ 75 sons | chaque alarme du 2.13 |
| D4 | Checklists électroniques | texte du manuel | 2 000 à 4 000 lignes de texte XML | validation au volant |
| E1 | ESP, USP | A3, C2 | 500 à 1 200 | retour automatique, message |
| E2 | EDM | E1, pressurisation | 300 à 800 | descente à 15 000 ft |
| E3 | PERF et repères de couple | tables du manuel | 700 à 1 500 | valeurs du chapitre 5 |
| F1 | 41 autres messages CAS, pannes, comparateurs, secours complet | système de pannes | 1 500 à 3 000 | chaque procédure anormale jouable |
| F2 | MD302, horamètre | A1 | 700 à 1 400 | vol aux instruments de secours |
| G1 | SurfaceWatch (si choisi) | D3 | 500 à 1 500 | annonces de piste |
| G2 | HomeSafe simplifié | A3, C2, E2, freins | 2 000 à 4 000 | atterrissage automatique sur une piste avec approche RNAV |

Total sans G1 ni G2 : environ 10 000 à 21 000 lignes de code, plus 2 000 à 4 000 lignes de texte de checklists et 300 à 500 lignes de réglages [E].

Trois points qui commandent le reste :

1. Les noms des nœuds d'écran et de bouton (3.6) se décident pendant la modélisation, pas après.
2. La bande moteur et le CAS passent avant les synoptiques : le démarrage en dépend, donc l'animation de l'hélice aussi.
3. L'automanette dépend du FADEC, qui dépend du modèle de moteur.

Lien avec l'hélice : Np, Ng, couple et ITT affichés doivent venir de la même source que l'animation. Repères utiles : allumage vers Ng 8 %, démarreur coupé à 45 %, ralenti 58,5 %, Np 1 905 à 1 955 en vol, drapeau commandé par GND FEATHER [D p71, p334-339].

## 7. Contradictions entre sources

| Sujet | Source 1 | Source 2 |
|---|---|---|
| Chemin de la LFE sur le GTC | MFD Home, Aircraft Systems, Pressu, Manual [D p830] | HOME, AIRCRAFT SYSTEMS, LFE, MANUAL [D p345] |
| Pression des pneus | étiquettes : 94 psi avant, 130 psi principal [D p86, p938] | texte : 98 et 135 psi [D p910] |
| Alarme de pression cabine | > 6,4 psi [D p831] | > 6,4 ± 0,2 psi [D p156] ; trait rouge à 6,2 psi [D p68] |
| Jauge de température d'huile | tableau : 104 °C [D p80] | figure : 105 °C [D p80] |
| Mode LOI du GPS | selon la distance à la destination [D p258] | à moins de 30 NM du départ [D p259] |
| Durée d'appui STARTER | 2 s, coupure à 45 % [D p334-336] | 3 s, coupure à 50 % [E presse 2022] |
| Survitesse | 269 ± 3 kt sur le 960 [D p621] | 265 kt sur le 930 [G930] |
| EDM | après CABIN ALTITUDE (10 000 ft cabine) et 45 s [D p155] | 940 : cabine au-dessus de 11 500 ft [E presse 2019] ; 930 : avion au-dessus de 15 000 ft [G930] |
| Radar | GWX 8000 [D commercial, E annonce] | GWX 70 [E annonce 2024] |
| GIA | 64W [E annonce 2023] | 64E [E annonce 2022] |
| GTC | 580 [E annonces] | 585 [E annonce 2025] |
| Résolution des écrans | 1280 × 800 [D WT] | « WUXGA » dans une annonce [E] |
| NOTAM et HomeSafe | non vérifiés [D FAA] | pris en compte [E presse] |
| MD302 | 2,4 × 5,5 po [E fiche] | 2 × 5 po [E presse] ; 10 W ou 6 W selon la fiche |
| Nom du son « moins d'un mille » | documentation : `aural_zero_miles` [D WT] | code : `aural_less_than_one_mile` [M] ; suivre le code |
| Seuil de FUEL LOW | ≤ 9 USG [D p786] | ≤ 9,1 USG sur le 930 [G930 p204] |

## 8. Ce qui reste inconnu

1. Le guide Garmin du TBM 960 (190-02923-00) : non public. Il manque la liste complète des CAS, les seuils ESP, USP et AT, et les images des pages.
2. Dessin exact des synoptiques électrique et avion du 960, et de la page Aircraft Systems du GTC.
3. Dessin du mode composite du 960 : place du moteur et des CAS sur le PFD. Seule la bande du 930 est connue.
4. Cotes officielles des cadres d'écran et des GTC, et inclinaison des GTC (estimée à 25-30° de plus que les écrans [E]).
5. Horamètre : ce qu'il compte, taille et couleur des chiffres.
6. Réglage du MD302 sur le TBM : bandes de vitesse, unités.
7. Détection incendie : citée « si posée » [D p618], mais aucun message FIRE dans le manuel.
8. Voix homme ou femme sur le TBM. Le code gère les deux ; une seule suffit [D WT].
9. Comportement du G3000 du TBM 930 livré avec le simulateur : non étudié ; la presse le dit sans automanette [E].
10. Documents publics trouvés mais non téléchargés, faute d'accord pour un fichier de cette taille :

| Document | Adresse | Taille | Utilité |
|---|---|---|---|
| Guide pilote G3000 du TBM 930 | https://static.garmin.com/pumac/190-02046-02_a.pdf | 44 Mo | seuils ESP et USP, dessins des pages |
| Essential Guide TBM 960/910 | https://www.tbm.aero/documents/file/135 | 25 Mo | vues officielles du 960 |
| Essential Guide 2024 | https://www.tbm.aero/medias_front/pages/0912372024_essential_guide_tbm.pdf | 23 Mo | idem |
| Essential Guide TBM 940 | https://www.tbm.aero/documents/file/32 | 11 Mo | automanette, HomeSafe |

Avec l'accord de la personne, le premier est le plus utile : il lèverait les points 1 à 3 en grande partie [E].

## 9. Sources lues

| Source | Contenu |
|---|---|
| PIM TBM 960, DMMPIPYEE0EN rév. 04 (sur le disque) | manuel officiel : planche, CAS, moteur, automanette, HomeSafe, électricité |
| https://static.garmin.com/pumac/190-02047-02_a.pdf | guide de poste Garmin du TBM 930 : synoptiques, CAS, EDM |
| https://microsoft.github.io/msfs-avionics-mirror/2024/docs/ | documentation officielle du G3000 : installation, panel.xml, greffons, CAS, sons, ESP |
| https://github.com/microsoft/msfs-avionics-mirror | code publié et licence |
| https://docs.flightsimulator.com/msfs2024/retail/ | kit MSFS 2024 : panel.cfg, instruments à poser, checklists, gabarits |
| Gabarits du kit installé (`C:/MSFS 2024 SDK`) | noms de pièces et animations |
| https://tbm.aero/page/tbm960 | page commerciale du TBM 960 |
| https://www.faasafety.gov/SPANS/noticeView.aspx?nid=11667 | note FAA sur Garmin Autoland |
| https://www.aopa.org/news-and-media/all-news/2016/june/pilot/tbms-930-joins-the-flock | essai du TBM 930 : ESP et USP |
| https://www.aopa.org/news-and-media/all-news/2022/june/pilot/tbm-960-takes-off | essai du TBM 960 |
| https://planeandpilotmag.com/we-fly-the-daher-tbm-940/ | démonstration de HomeSafe |
| https://flyingmag.com/we-fly-daher-tbm-960 | essai du TBM 960 |
| https://www.airframer.com/news/release/garmin-unveils-new-gtc-580-landscape-touchscreen-controller | communiqué du GTC 580 |
| https://elliottjets.com/aircraft/15380/ | annonce, liste d'équipements (n° 1471) |
| https://www.globalplanesearch.com/aircraft/4226521-2024-daher-tbm-960-for-sale-in-moline-il | annonce 2024 |
| https://www.readkong.com/page/meet-pilot-s-guide-md302-standby-attitude-module-5851365 | texte du guide du MD302 |
| https://aircraftspruce.com/catalog/pnpages/10-05081.php | fiche du MD302 |
