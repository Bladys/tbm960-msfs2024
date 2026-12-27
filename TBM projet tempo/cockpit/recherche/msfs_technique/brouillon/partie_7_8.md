## 7. Pièges, contradictions, questions ouvertes

### 7.1 Pièges connus

| Piège | Ce qu'il faut faire | Source |
|---|---|---|
| `ON_EVENT_INC` et `ON_EVENT_DEC` cassés sur `ASOBO_CT_Knob_Finite_Template` et `ASOBO_CT_Lever_Template` : seul « moins » agit (novembre 2026, « revu par l'équipe ») | passer par `GET_SETTINGS_CONFIG`, ou `VAR_TYPE` et `VAR_NAME`. La molette sans fin n'est pas touchée | [F 18788 équipe] |
| Un écran noir | émissif 3 500, nom de matériau sans espace, bon chemin du fichier HTML | [F 14468, 10750, 16853 équipe] |
| L'avionique tourne deux fois, le pilote automatique devient fou | une pièce est chargée deux fois : regarder « Modular SimObject Graph » | [F 17336 usager] |
| Composants doublés | pas de `IncludeBase` du même fichier dans deux pièces | [F 13150 équipe] |
| Un clic mort dans une pièce attachée à une pièce (la molette de souris marche encore) | tout attacher depuis le préréglage. **Nos cales sont dans ce cas** | [F 16855 usager] [M] |
| Deux commandes identiques partent ensemble | `IE_NAME_UID` | [F 14633 équipe] |
| Commande figée quand elle est appelée par une liste | lire `p1`, pas `p0` | [D:ie] |
| Petites diodes et points qui disparaissent | les fondre dans leur bouton | [F 14624 équipe] |
| Intérieur invisible de dehors | vrais niveaux 1 à 3 ; le niveau 0 est caché dehors | [F 13383 usager] |
| `model.cfg` réécrit par l'éditeur | garder `true` / `false` ; ne pas enregistrer depuis l'éditeur | [F 14832 usager] |
| Chemins relatifs cassés dans un fichier inclus | ne pas écrire de `Revision` ancienne | [D:modele-xml] |
| Formule lancée une fois, dans le menu, avant le vol | attendre l'état de jeu ; dans un instrument HTML, `GameStateProvider` | [F 13292 équipe] |
| Manette réelle qui saute le cran de ralenti | intercepter `THROTTLE_CUT`, `THROTTLE_IDLE`, `THROTTLE_FULL` et l'axe | [F 18029 équipe] |
| État perdu | Alt+F4 ne l'enregistre pas | [F 17228 usager] |
| Le même son lancé à plusieurs nœuds | corrigé dans SU6 (1.8.5.0) | [F 14554 équipe] |
| Même modèle de texte trop long dans une liste | moins de 255 caractères | [D:listes] |
| Reflets de la planche dans le pare-brise la nuit | réglage du matériau, une seule épaisseur de verre | [F 16987, 17291 équipe] |

### 7.2 Contradictions relevées

| Sujet | Source A | Source B | Choix proposé [E] |
|---|---|---|---|
| Dossier des gabarits d'interaction | documentation : `Common\Interior\Utils\Interactions\` | kit : `Common\Shared\Utils\Interaction\` | le kit ; de toute façon inclure `InteriorDefs.xml` |
| Bouton maintenu | documentation : `ON_BUTTON_HELD` | code : `ON_BUTTON_DOWN` | écrire `ON_BUTTON_DOWN` et l'essayer |
| Luminosité minimale d'un écran | documentation : 0,1 | code : 0,001 | la fixer nous-mêmes |
| Interrupteur à 3 positions | page des animations : image 0 en haut | pages des comportements : image 0 en bas | image 0 en bas |
| Jeux de positions | documentation : `ASOBO_ON_NORMAL_Settings` | kit : absent | écrire les nôtres |
| `$` devant le nom de l'écran | page 2024 : non | avion de 2024 sur le forum : oui | sans `$`, puis essayer |
| Module Blender : fusion et pièces attachées | documentation : non géré | équipe : géré avec des collections séparées | rester avec `[SIM_ATTACHMENT.N]` |
| Hauteur de `PILOT_0` | avions de 2020 : à la taille | pages de 2024 : aux pieds | aux pieds |
| Étiquette du siège | texte : `PILOT SEAT` | exemples : `PILOT_SEAT` | `PILOT_SEAT` |
| Signe du tangage d'une caméra | page `cameras.cfg` : positif = vers le bas | page de mise en place : +30 = vers le haut | essayer une fois |
| `taxi.flt` | « électricité coupée » | « tout en marche », même liste | tout en marche |
| Tableau d'instruments moteur | Asobo : `<ColumnsGroup>` | cadre : `<ColumnGroup>` | sans objet si l'EIS est un module |
| Touches du MFD | gabarit : `AS3000_MFD_SOFTKEYS_n` | liste officielle : absent ; lu par le code sans emploi [AV 3.7] | s'en servir dans notre module MFD |
| Version | documentation 1.8.2, kit 1.8.1 | simulateur 1.9.37.0 | chercher un kit plus récent |

### 7.3 Questions ouvertes, à régler par un essai

1. `withInterior_forceFirstLod` s'applique-t-il aux pièces **attachées** à l'intérieur ? Sinon leurs seuils de niveau de détail valent aussi en vue de poste.
2. Peut-on avoir un `PANEL_COLLISION` dans plusieurs pièces, ou un seul pour tout l'intérieur ? La page parle d'un seul nœud. [D:collisions] Prudence : **un seul, dans la coque du poste**. [E]
3. Même question pour l'occulteur et `WINDSHIELD_COLLISION`.
4. Un `<Plugin>` de `panel.xml` marche-t-il si l'écran est déclaré dans une pièce attachée ?
5. Les portes du modèle extérieur se cliquent-elles depuis le poste, vues de l'intérieur ?
6. Le défaut de `ON_EVENT_INC` et `ON_EVENT_DEC` est-il corrigé dans 1.9.37.0 ?
7. Mode secours des écrans, HomeSafe, FADEC, séquenceur de carburant : rien dans le cadre officiel. Que simuler, et jusqu'où ? **Choix de l'utilisateur.**
8. Oxygène : aucune variable trouvée dans les huit pages de variables lues. [D:variables] Tout est à faire soi-même.
9. Mémoire graphique réelle de l'avion actuel : jamais mesurée.
10. Un clic dans une pièce attachée à une pièce marche-t-il aujourd'hui ? À voir tout de suite avec les cales.
11. Rien n'a été essayé dans le simulateur : ni le poste, ni l'avion en général.

### 7.4 Ce que l'utilisateur doit faire ou accepter

| Action | Pourquoi |
|---|---|
| Se connecter avec son compte Xbox pour compiler | exigé par le compilateur du paquet [M] |
| Installer Wwise 2022.1.13 et créer un compte Audiokinetic | sons propres à l'avion ; pas trouvé sur la machine [M] |
| Accepter le téléchargement des bibliothèques d'avionique par npm | affichage moteur, alarmes, synoptiques ; Node.js est déjà là [M] |
| Accepter l'ajout de l'outillage du simulateur à Visual Studio, si un système WASM est choisi | Visual Studio 2022 est déjà là ; le compilateur WASM est aussi dans le kit, `WASM/llvm` [M] |
| Télécharger les avions d'exemple (Cabri G2, DA62) par le menu d'aide du mode développeur | modèles officiels de poste modulaire |
| Regarder l'avion dans le simulateur et dire ce qui ne va pas | aucun essai possible sans lui |

---

## 8. Architecture conseillée pour cet avion [E]

### 8.1 Principe

Garder l'avion actuel. Ajouter des pièces **intérieures**, toutes attachées depuis le préréglage, avec le même décalage `0,0,-1.10`. Une pièce = une zone de travail, un fichier Blender, un modèle, une compilation possible à part.

```
common/model/interior.xml          (vide, inchangé)
   |-- TBM960_Poste                coque, planchers, garnitures, collisions, occulteur, vitres intérieures
   |-- TBM960_Planche              planche, auvent, pare-soleil, panneaux gauche, centre, droite
   |-- TBM960_Plafond              panneau du haut, lampes, oxygène
   |-- TBM960_Console              manette unique, volets, compensateurs, carburant, trappe du train de secours
   |-- TBM960_Disjoncteurs         tableau de droite
   |-- TBM960_Volants              deux volants et quatre pédales
   |-- TBM960_Avionique            écrans, cadres, molettes des écrans, instrument de secours
   |-- TBM960_Cabine               sièges, ceintures posées, tablette, bouches d'air, portes côté intérieur
   |-- Asobo_Tablet_Generic        tablette du simulateur
```

### 8.2 Budget de triangles proposé [E]

| Pièce | Niveau 0 | Niveau 1 | Niveau 2 | Niveaux de détail |
|---|---|---|---|---|
| Poste | 35 000 | 12 000 | 3 000 | 4 |
| Planche | 30 000 | 6 000 | 1 500 | 4 |
| Plafond | 15 000 | 2 000 | 500 | 3 |
| Console | 20 000 | 4 000 | 800 | 4 |
| Disjoncteurs | 12 000 | 800 | 200 | 3 |
| Volants et palonniers | 28 000 | 8 000 | 1 500 | 4 |
| Avionique | 20 000 | 2 000 | 400 | 3 |
| Cabine | 40 000 | 14 000 | 3 500 | 4 |
| **Total** | **200 000** | **48 800** | **11 400** | dernier niveau de chaque pièce : 500 sommets au plus |

Le total du niveau 0 est la valeur officielle pour un petit jet ; il ne laisse aucune marge. Si le poste paraît trop pauvre de près, l'alternative est d'alléger d'abord l'extérieur (moteur 561 573, fuselage 601 354 triangles).

Matériaux : 10 à 12 pour tout l'intérieur, plus un par écran (6). Textures : planche, plafond, console, tableau de disjoncteurs, volants, garnitures, sièges en 2048 ; deux feuilles de gravures en 2048 avec leur émissif en 1024 ; verres et lampes en 512.

### 8.3 Fichier par fichier

**A. Pièce attachée, modèle commun** (`attachments/Rays/TBM960_<Zone>/`)

| Fichier | Contenu |
|---|---|
| `attachment.cfg` | facultatif [D:attachment.cfg] ; les pièces actuelles n'en ont pas [M] |
| `model/model.cfg` | `[models] normal = <zone>.xml` |
| `model/<zone>.xml` | un `guid` neuf ; niveaux de détail ; `<CompileBehaviors Version="2">` ; `<IncludeBase RelativeFile="<zone>_behavior.xml"/>` |
| `model/<zone>_behavior.xml` | composant `CONFIG`, puis un composant par panneau, avec `SOUND_EVENT_GROUP` |
| `model/<zone>_LOD0.gltf` … | export Blender |
| `texture/` | textures de la zone et `texture.cfg` |
| `config/systems.cfg` | circuits et `lightdef` propres à la zone |
| `sound/sound.xml` | `<AnimationSounds>` de la zone, `<MainPackage>` commun |

**B. Fichiers partagés par les pièces** : rangés dans `TBM960_Poste/model/`, appelés par `<Include RelativeFile="..\..\TBM960_Poste\model\TBM960_reglages.xml"/>`. Un chemin de ce genre, d'une pièce à l'autre, marche dans un avion tiers [F 13150 usager] ; `Include` et non `IncludeBase` [F 13150 équipe]

| Fichier | Contenu |
|---|---|
| `TBM960_reglages.xml` | jeux de positions : `TBM_OFF_ON_Settings`, `TBM_OFF_AUTO_ON_Settings`, `TBM_STBY_DEPLOY_Settings`… |
| `TBM960_commandes.xml` | nos gabarits courts : disjoncteur, poussoir lumineux, touche d'écran, interrupteur sous garde, avec sons et info-bulles |
| `TBM960_voyants.xml` | condition de courant, bouton TEST, luminosité |
| `TBM960_circuits.xml` | noms des circuits et des lignes, en macros |

**C. `common`**

| Fichier | À faire |
|---|---|
| `config/systems.cfg` | neuf barres du vrai avion (`MAIN_BUS`, `BATT_BUS`, `ESS_BUS_1`, `ESS_BUS_2`, `BUS_1` à `BUS_5`, la cinquième vide), 85 lignes à disjoncteur (93 avec les options), circuits par nom, `[AUTOPILOT]`, `[RADIOS]`, `[LocalVars_EX1]` ; rendre `LIGHT_LOGO` et `LIGHT_RECOGNITION` |
| `config/aircraft.cfg` | `[PILOT]`, `[VR]`, `[interactionmgr.0]`, `hide_avatar=0`, places |
| `config/cockpit.cfg` | `cockpit_type=0`, puis 7 |
| `config/cameras.cfg` | caméras d'instruments, de listes, `PilotVR` |
| `config/ai.cfg` | `pitchPID`, `rollPID` |
| `config/flight_model.cfg` | postes de chargement du pilote et du copilote à 0 ; interaction avec les portes existantes |
| `panel/panel.xml` | G3000 : instruments, capteurs, radios, vitesses, masses, modules |
| `navigation_graph/` | pilote, passagers, visite extérieure |
| `flt/` | onze situations |
| `localization` du paquet | `AIRCRAFT.TOOLTIPS…` en français et en anglais |

**D. `TBM960_Avionique`**

| Fichier | Contenu |
|---|---|
| `panel/panel.cfg` | `[VCockpit01]` PFD 1, `02` PFD 2, `03` MFD, `04` et `05` tablettes tactiles, `06` instrument de secours, `07` horamètre, `08` gestionnaire invisible si besoin |
| `model/avionique_behavior.xml` | écrans, cadres et molettes en EX1, événements `H:` |
| modules TypeScript (groupe « Copy ») | EIS, alarmes CAS, synoptiques, automanette, ESP, chronomètre |
| `html_ui/Airplanes/TBM960/checklist.xml` | listes normales, anormales, urgences |

**E. Préréglage `presets/Rays/TBM960_Nez`**

| Fichier | À faire |
|---|---|
| `config/attached_objects.cfg` | ajouter les neuf pièces ci-dessus à partir de `[SIM_ATTACHMENT.6]` (0 à 5 sont pris) |
| `panel/panel.xml`, `sound/sound.xml`, `checklist/` | copies vides avec `AutoMerge="1"` |

**F. Module extérieur `TBM960_Fuselage`** : retirer `CABINE_MESH`, `CABINE_PARE_SOLEIL`, `CABINE_PLAFONNIERS` ; déplacer les lampes de cabine vers `TBM960_Plafond` ; garder les portes.

**G. Objets séparés** : `SEAT_TBM960_Pilote`, `SEAT_TBM960_Copilote`, `SEAT_TBM960_Pax_1` à `_4`, puis les ceintures `SEATBELT_TBM960_…`.

### 8.4 Exemple d'entrée du préréglage

```
[SIM_ATTACHMENT.6]
attachment_root="SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Avionique/"
attachment_file="model/TBM960_AVIONIQUE.xml"
attach_to_model="interior"
attach_to_model_minsize=0
attach_offset=0,0,-1.10
always_execute_model_behavior=1
always_execute_associate_js=1
alias="TBM960_AVIONIQUE"
```

Même écriture que les pièces actuelles, qui compilent déjà. [M]

### 8.5 Ordre d'essai conseillé

| Étape | Essai | Ce qu'il tranche |
|---|---|---|
| 1 | Une pièce intérieure vide de décor : un cube, un interrupteur, un rhéostat, un écran PFD | questions 1, 2, 4 ; écran noir ; son de clic ; info-bulle |
| 2 | Les cinq écrans G3000 sur cinq rectangles, `panel.xml` minimal | coût en images par seconde avant tout modelage |
| 3 | Neuf barres, disjoncteurs, trois circuits | logique électrique |
| 4 | Manette avec inversion et cran, manette réelle du joueur | crans |
| 5 | Pilote et entrée par la porte | graphe de navigation |
| 6 | Ensuite seulement : modelage détaillé, zone par zone | |

Les étapes 1 à 5 demandent très peu de modelage. Elles évitent de refaire le poste si une réponse est mauvaise.

---
