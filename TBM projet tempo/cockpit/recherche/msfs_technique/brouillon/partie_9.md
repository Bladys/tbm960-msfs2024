## 9. Sources

Toutes ces pages ont été lues le 23/12/2026. Les textes nettoyés sont dans `recherche/msfs_technique/doc`, `avionique` et `forum` ; chacun commence par une ligne `SOURCE`.

### 9.1 Documentation officielle du kit

Adresse de base : `https://docs.flightsimulator.com/msfs2024/retail/`

| Marque | Sujet | Pages |
|---|---|---|
| aircraft.cfg | `aircraft.cfg` : pilote, réalité virtuelle | `content-configuration/cfg-files/aircraft.cfg` |
| animations | conventions d'animation du poste | `models-and-textures/modeling/aircraft/cockpit/animations/animations-overview` ; `models-and-textures/modeling/aircraft/cockpit/animations/button-knob-and-lever-animation` ; `models-and-textures/modeling/aircraft/cockpit/animations/yoke-wheel-and-collective-animation` ; `models-and-textures/modeling/aircraft/cockpit/animations/peddle-animation` |
| attach | `attached_objects.cfg` | `content-configuration/cfg-files/attached_objects.cfg` |
| attachment.cfg | `attachment.cfg` | `content-configuration/cfg-files/attachment.cfg` |
| blender | module Blender, fusion, pièces attachées | `models-and-textures/modeling/submodel-merging` ; `models-and-textures/modeling/model-attachments` ; `models-and-textures/plugins/blender-plugin/blender-plugin-properties` ; `models-and-textures/plugins/blender-plugin/the-blender-exporter` |
| bulles | info-bulles (page vide) et identifiants de textes | `content-configuration/models/modelbehaviors/usingbehaviours/interactions/creating-interaction-tooltips` ; `content-configuration/models/modelbehaviors/tooltip-text-ids` ; `content-configuration/models/modelbehaviors/help-text-ids` |
| cadrans | cadrans et écrans : modelage | `models-and-textures/modeling/aircraft/cockpit/gauges` |
| cameras | caméras | `content-configuration/cfg-files/cameras.cfg` ; `content-configuration/cfg-files/camera/implementing-cameras` ; `content-configuration/cfg-files/camera/cameras.cfg-examples` ; `content-configuration/cameras/cameras` |
| charter | vols à la demande | `content-configuration/careers/charter-service` |
| cockpit.cfg | `cockpit.cfg` | `content-configuration/cfg-files/cockpit.cfg` |
| collisions | PANEL_COLLISION, WINDSHIELD_COLLISION, occulteur | `models-and-textures/modeling/aircraft/cockpit/cockpit-collision-meshes-and-occluders` |
| debug-feux | fenêtre des lampes | `devmode/editors/simobject-editor/debug/debug-lights` |
| debug-lods | fenêtre des niveaux de détail | `devmode/menus/debug_info/debug-lods` |
| efb | tablette : applications | `programming-apis/efb/electronic-flight-bag-api` ; `programming-apis/efb/efb-notifications` |
| efb-modele | tablette : la poser dans le poste | `models-and-textures/modeling/aircraft/cockpit/adding-an-efb` |
| elec | système électrique modulaire | `content-configuration/cfg-files/system/modular-electrical-system-information` ; `content-configuration/cfg-files/system/electric-system-setup-information` |
| env | variables d'environnement | `programming-apis/environment-variables` |
| feux | lampes `lightdef` | `content-configuration/cfg-files/system/implementing-lights` |
| feux-ext | feux extérieurs, valeurs émissives | `models-and-textures/modeling/aircraft/airframe/exterior-lights` |
| flt | fichiers FLT | `content-configuration/flt-files/flt-file-properties` ; `content-configuration/flt-files/flt-files-general-information` ; `content-configuration/flt-files/flt-additional-information` |
| freq | fréquences de calcul | `content-configuration/models/modelbehaviors/update-frequency-preset-xml-properties` |
| fusion | ordre et règles de fusion des fichiers | `content-configuration/modular-simobjects/modular-simobject-merging` |
| fx | fichiers `.fx` | `content-configuration/cfg-files/system/light-fx-properties` |
| geometrie | poste : alléger la géométrie | `models-and-textures/modeling/aircraft/cockpit/geometry-optimisation` |
| givre | givre | `models-and-textures/modeling/aircraft/airframe/frost-and-ice` |
| ie | événements d'entrée `B:` | `content-configuration/models/modelbehaviors/input-event-xml-properties` |
| interactions | séquences d'interaction toutes prêtes | `content-configuration/navigation-services/interaction-presets` ; `content-configuration/navigation-services/interaction-xml-properties` ; `content-configuration/navigation-services/navigation-services-and-interactions` |
| js | instruments HTML et JavaScript | `programming-apis/javascript/javascript` ; `programming-apis/javascript/baseinstruments.js` ; `programming-apis/javascript/simvar.js` ; `programming-apis/javascript/coherent-gt-debugger` ; `programming-apis/javascript/js-gauge-tutorial/creating-an-html-js-css-instrument` |
| lampes | lampes et gravures du poste | `models-and-textures/modeling/aircraft/cockpit/cockpit-and-cabin-lights` |
| listes | listes de la tablette | `content-configuration/modular-simobjects/aircraft/checklists/checklists` ; `content-configuration/modular-simobjects/aircraft/checklists/creating-a-checklist` ; `content-configuration/modular-simobjects/aircraft/checklists/checklist-xml-properties` ; `content-configuration/modular-simobjects/aircraft/checklists/checklist-flow` ; `content-configuration/modular-simobjects/aircraft/checklists/checklist-best-practices` ; `content-configuration/modular-simobjects/aircraft/checklists/checklist-examples` |
| lod | choix du niveau de détail par le simulateur | `models-and-textures/modeling/lods/lod-selection-system` |
| lod-tech | niveaux de détail, conseils | `models-and-textures/modeling/lods/lod-technical-information` |
| mb | comportements : règles générales | `content-configuration/models/modelbehaviors/model-behaviors` ; `content-configuration/models/modelbehaviors/general-template-xml-properties` ; `content-configuration/models/modelbehaviors/program-template-xml-properties` ; `content-configuration/models/modelbehaviors/usingbehaviours/using-model-behaviors` ; `content-configuration/models/modelbehaviors/usingbehaviours/model-behaviors-component-overview` ; `content-configuration/models/modelbehaviors/usingbehaviours/model-behaviors-parameters` |
| mb-avance | boutons joints, manches, sons de levier | `content-configuration/models/modelbehaviors/usingbehaviours/interactions/advanced-interactions` |
| mb-entrees | liaisons avec les touches du simulateur | `content-configuration/models/modelbehaviors/usingbehaviours/model-behaviors-inputs` |
| mb-gabarits | liste des gabarits importants | `content-configuration/models/modelbehaviors/usingbehaviours/templates/important-templates` ; `content-configuration/models/modelbehaviors/usingbehaviours/templates/default-templates` ; `content-configuration/models/modelbehaviors/usingbehaviours/templates/model-behaviors-templates` |
| mb-maison | écrire ses propres gabarits | `content-configuration/models/modelbehaviors/usingbehaviours/templates/custom-templates` |
| mb-poste | commandes du poste, pas à pas | `content-configuration/models/modelbehaviors/usingbehaviours/interactions/creating-cockpit-interactions` |
| mb-procedures | procédures et interpolations | `content-configuration/models/modelbehaviors/usingbehaviours/interactions/interaction-procedures` |
| mb-reglages | réglages (`GET_SETTINGS_CONFIG`) | `content-configuration/models/modelbehaviors/usingbehaviours/interactions/interaction-configurations` |
| mb-sons | sons des commandes | `content-configuration/models/modelbehaviors/usingbehaviours/interactions/adding-sound-to-interactions` |
| model.cfg | `model.cfg`, options d'affichage | `content-configuration/models/model.cfg` |
| modele-xml | fichier XML du modèle | `content-configuration/models/model-xml-properties` ; `content-configuration/models/simobject-model-xml-and-cfg-setup` |
| notes | notes de version du kit | `introduction/sdk-release-notes` |
| panel | `panel.cfg` | `content-configuration/cfg-files/panel.cfg` ; `content-configuration/cfg-files/panel/panel.cfg-examples` |
| panel.xml | `panel.xml` | `content-configuration/modular-simobjects/aircraft/instruments/panel-xml-properties` ; `content-configuration/modular-simobjects/aircraft/instruments/panel-xml-logic-elements` |
| passagers | passagers, vols commerciaux | `content-configuration/careers/commercial-flights-and-passengers` |
| personnages | personnages (page vide) | `content-configuration/modular-simobjects/simobjects/procedural-characters` |
| pieces | pièces attachées, pièces fournies | `content-configuration/modular-simobjects/simattachments/sim-attachments` ; `content-configuration/modular-simobjects/simattachments/included-attachments/included-attachments` ; `content-configuration/modular-simobjects/simattachments/included-attachments/instrument-attachments` |
| pilote | pilote visible, graphe de navigation, FLT attendus | `content-configuration/careers/general-career-information/spawn-pilot-transversal` |
| poste | poste : principes et budget de triangles | `models-and-textures/modeling/aircraft/cockpit/cockpit-and-cabin-modeling-general-principles` |
| poste-fichiers | poste : découpage du fichier 3D | `models-and-textures/modeling/aircraft/cockpit/file-setup` |
| poste-lod | niveaux de détail du poste | `models-and-textures/modeling/aircraft/cockpit/cockpit-and-cabin-lods` |
| prevol | visite avant vol | `content-configuration/careers/general-career-information/preflight` |
| profil | analyseur : limites officielles | `devmode/menus/tools_info/the-simobject-statistics-profiler` ; `sdk-faqs/simobject-profiler-faq` |
| profils | profils de commandes du joueur | `content-configuration/input/input-profiles` ; `content-configuration/input/aircraft-specific-input-profiles` ; `content-configuration/input/actiondb-xml-properties` ; `devmode/editors/simobject-editor/input/inputs` |
| projet | structure d'un avion modulaire | `content-configuration/modular-simobjects/modular-simobject-project-structure` |
| reflets | capture des reflets du poste | `devmode/editors/simobject-editor/cfgs/cockpit-reflection-cubemap-capture-tool` |
| sieges | sièges logiques, entrée et sortie | `content-configuration/careers/general-career-information/aircraft-seats-and-seatbelts` |
| sieges-modele | modelage des sièges et des ceintures | `models-and-textures/modeling/aircraft/cockpit/seats-and-seatbelts` |
| son | sons et Wwise | `sound/sound` ; `sound/using-wwise` ; `sound/aircraft-audio/setting-up-wwise` ; `sound/aircraft-audio/creating-aircraft-audio` |
| son-limites | nombre de voix | `sound/sound-optimisations` |
| son-modulaire | sons d'un avion modulaire | `sound/sounds-and-modular-simobjects` |
| son-xml | `sound.xml` | `content-configuration/sounds/sound-xml-properties` ; `content-configuration/sounds/sound-xml-examples` ; `sound/aircraft-audio/creating-the-sound.xml` |
| systems.cfg | `systems.cfg` : variables gardées, programmes | `content-configuration/cfg-files/systems.cfg` |
| technique | modélisation : règles techniques | `models-and-textures/modeling/modeling-technical-information` |
| textures | textures : tailles, formats, mémoire | `models-and-textures/textures/texturing-technical-information` ; `models-and-textures/modeling/aircraft/cockpit/textures/cockpit-textures-and-materials` ; `models-and-textures/modeling/aircraft/cockpit/textures/material-mapping` ; `models-and-textures/modeling/aircraft/cockpit/textures/decals-and-detail-maps` ; `models-and-textures/modeling/aircraft/cockpit/textures/ambient-occlusion` ; `models-and-textures/modeling/aircraft/cockpit/textures/translucent-elements` |
| touches | événements `K:` (dix pages) | `programming-apis/key-events/aircraft-autopilot-and-flight-assistance-events` ; `programming-apis/key-events/aircraft-electrical-events` ; `programming-apis/key-events/aircraft-engine-events` ; `programming-apis/key-events/aircraft-flight-control-events` ; `programming-apis/key-events/aircraft-fuel-system-events` ; `programming-apis/key-events/aircraft-general-systems-events` ; `programming-apis/key-events/aircraft-instrumentation-events` ; `programming-apis/key-events/aircraft-miscellaneous-events` ; `programming-apis/key-events/aircraft-radio-navigation-events` ; `programming-apis/key-events/miscellaneous-events` |
| variables | variables `A:` (huit pages) | `programming-apis/simvars/aircraft-simvars/aircraft-autopilot-and-assistant-variables` ; `programming-apis/simvars/aircraft-simvars/aircraft-brake-and-landing-gear-variables` ; `programming-apis/simvars/aircraft-simvars/aircraft-control-variables` ; `programming-apis/simvars/aircraft-simvars/aircraft-electrics-variables` ; `programming-apis/simvars/aircraft-simvars/aircraft-engine-variables` ; `programming-apis/simvars/aircraft-simvars/aircraft-fuel-variables` ; `programming-apis/simvars/aircraft-simvars/aircraft-miscellaneous-variables` ; `programming-apis/simvars/aircraft-simvars/aircraft-system-variables` |
| vitres | pare-brise et vitres | `models-and-textures/modeling/aircraft/airframe/windshield-and-windows` |
| vr | repères pour la réalité virtuelle | `models-and-textures/modeling/aircraft/cockpit/vr-helpers` |
| wasm | programmes WASM | `programming-apis/wasm/webassembly` |
| wasm-debug | fenêtre WASM | `devmode/menus/debug_info/wasm-debug` |
| web-profil | mesure des écrans HTML | `devmode/menus/debug_info/web-view-profiler` |

### 9.2 Documentation du G3000 (Working Title)

Adresse de base : `https://microsoft.github.io/msfs-avionics-mirror/2024/docs/`

| Marque | Sujet | Pages |
|---|---|---|
| balises | `panel.xml` : toutes les balises | `avionics/g3000/panel-xml-tag-documentation` |
| bases | `panel.xml` : principes | `avionics/g3000/panel-xml-basics` |
| cas | alarmes CAS | `framework-systems/cas/cas-system` ; `avionics/g3000/features/cas` |
| cas-xml | alarmes CAS en XML | `framework-systems/cas/defining-cas-alerts-using-panel-xml` |
| esp | protections de vol | `avionics/g3000/features/esp` |
| evenements | événements `H:` | `avionics/g3000/h-event-list` |
| listes | listes électroniques | `avionics/g3000/features/electronic-checklists` |
| mise-en-place | G3000 : écrans et tailles | `avionics/g3000/instrument-setup` ; `avionics/g3000/overview` |
| modules | modules TypeScript | `avionics/g3000/plugin-basics` ; `plugins/creating-plugins` ; `plugins/overview` |
| modules-mfd | modules du MFD, des PFD, des tablettes | `avionics/g3000/mfd-plugins` ; `avionics/g3000/pfd-plugins` ; `avionics/g3000/gtc-plugins` ; `avionics/g3000/display-panes` |
| pilote-auto | pilote automatique, automanette | `avionics/g3000/features/autopilot` |
| sons | alarmes sonores | `avionics/g3000/features/aural-alerts` ; `framework-systems/sounds/aural-alert-system` ; `framework-systems/sounds/soundserver` |

### 9.3 Forum officiel des développeurs

| Sujet | Contenu | Adresse |
|---|---|---|
| 10750 | écrans noirs, noms de matériaux | https://devsupport.flightsimulator.com/t/will-dark-screens-be-fixed-on-2020-planes/10750 |
| 10888 | module Blender : fusion et pièces attachées | https://devsupport.flightsimulator.com/t/msfs-2024-model-attachments-sub-model-merging-blender-plugin-does-not-have-this-functionality/10888 |
| 11222 | les événements ne sont pas des horloges | https://devsupport.flightsimulator.com/t/input-events-slow/11222 |
| 11311 | coût des écrans HTML | https://devsupport.flightsimulator.com/t/coherent-has-a-massive-performance-impact-on-fs24/11311 |
| 13080 | sons d'animation d'une pièce | https://devsupport.flightsimulator.com/t/some-custom-animation-sounds-not-triggering/13080 |
| 13150 | `Include` et `IncludeBase` entre pièces | https://devsupport.flightsimulator.com/t/adding-two-sim-attachment-n-for-interior-causes-flap-handle-to-break/13150 |
| 13292 | `UPDATE_ONCE` | https://devsupport.flightsimulator.com/t/update-once-doesnt-run-when-starting-a-flight/13292 |
| 13383 | niveaux de détail de l'intérieur | https://devsupport.flightsimulator.com/t/plane-interior-lod-problem/13383 |
| 13551 | position du pilote | https://devsupport.flightsimulator.com/t/pilot-avatar-incorrect-position/13551 |
| 14468 | émissif 3 500 des écrans | https://devsupport.flightsimulator.com/t/black-wasm-screen-in-msfs2024-after-updating-from-msfs2020/14468 |
| 14494 | chemin des gabarits du G3000 | https://devsupport.flightsimulator.com/t/g3000-v2-avionics-behavior-files-are-failing-to-load/14494 |
| 14554 | même son à plusieurs nœuds | https://devsupport.flightsimulator.com/t/multiple-simvar-sounds-with-the-same-event-name-use-the-first-definitions-nodename-as-the-position/14554 |
| 14624 | petits objets qui disparaissent | https://devsupport.flightsimulator.com/t/small-cockpit-objects-disappearing/14624 |
| 14633 | `IE_NAME_UID` | https://devsupport.flightsimulator.com/t/simple-interaction-ignoring-dynamic-parameters/14633 |
| 14832 | `model.cfg` : true et false | https://devsupport.flightsimulator.com/t/exterior-and-interior-lodx0-not-showing-in-cockpit-and-showcase-view-respectively/14832 |
| 14869 | fréquence des formules | https://devsupport.flightsimulator.com/t/rpn-update-frequency/14869 |
| 14915 | personnage et nœud animé | https://devsupport.flightsimulator.com/t/character-modelnode-cannot-be-animated/14915 |
| 15417 | épingles de la visite avant vol | https://devsupport.flightsimulator.com/t/cannot-get-pre-flight-visual-assists-to-work-pins/15417 |
| 16853 | panneaux noirs | https://devsupport.flightsimulator.com/t/black-cockpit-panels-in-my-fokker-100/16853 |
| 16855 | clic perdu dans une pièce attachée à une pièce | https://devsupport.flightsimulator.com/t/interaction-bug-using-asobo-it-switch-template-in-nested-simattachment/16855 |
| 16987 | reflets du pare-brise | https://devsupport.flightsimulator.com/t/windshield-reflection-intensity-not-working/16987 |
| 17228 | état non gardé | https://devsupport.flightsimulator.com/t/save-state-is-not-persisted-after-exiting-the-sim-only-works-when-switching-flights-in-session/17228 |
| 17291 | reflets intérieurs des vitres | https://devsupport.flightsimulator.com/t/internal-glass-reflections/17291 |
| 17336 | avionique chargée deux fois | https://devsupport.flightsimulator.com/t/avionics-spawn-twice-sometimes-causing-autopilot-problems/17336 |
| 17492 | variables gardées | https://devsupport.flightsimulator.com/t/persistent-local-vars-localvars-in-system-cfg-not-working-on-msfs2024/17492 |
| 18009 | sens des gouttes de pluie | https://devsupport.flightsimulator.com/t/raindrop-direction-problem/18009 |
| 18029 | crans de la manette | https://devsupport.flightsimulator.com/t/cannot-intercept-throttle-detent-next-or-throttle-detent-prev-key-events/18029 |
| 18347 | configuration minimale du pilote visible | https://devsupport.flightsimulator.com/t/simplest-configuration-to-add-the-avatar-pilot-into-the-cockpit/18347 |
| 18666 | pièces cachées et budget | https://devsupport.flightsimulator.com/t/do-hidden-parts-count-into-the-model-vertex-drawcall-budget/18666 |
| 18788 | `ON_EVENT_INC` cassé | https://devsupport.flightsimulator.com/t/on-event-parameters-broke-for-ct-knob-finite-ct-lever-ex1-templates/18788 |

### 9.4 Sur cette machine

| Quoi | Où |
|---|---|
| Kit 1.8.1 : gabarits 2024 | `C:/MSFS 2024 SDK/ModelBehaviorDefs/Asobo_EX1` ; relevé dans `recherche/msfs_technique/kit/gabarits_du_kit.json` (1 214 noms) et `notices_du_kit.json` (92 notices) |
| Gabarits du G3000 | `C:/MSFS 2024 SDK/ModelBehaviorDefs/WorkingTitle/GlassCockpit/G3000v2/BehaviorsV1` |
| Manuel du TBM 960 | `C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim_txt.txt` |
| Avion actuel | `C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez` ; triangles recomptés par `scripts/compte_triangles.py` |
| Faits voisins | `faits_commandes.md`, `faits_avionique.md`, `faits_systemes.md` dans ce même dossier |
