# Le poste de pilotage dans Microsoft Flight Simulator 2024 : faits techniques

Avion : Daher TBM 960, avion modulaire. Relevé du 23/12/2026. Rien n'a été essayé dans le simulateur.

## 0. Lire ce document

### 0.1 Marques

| Marque | Sens |
|---|---|
| [D:nom] | Documentation officielle du kit MSFS 2024. Le nom renvoie au tableau des sources, partie 9 |
| [D PIM p. N] | Manuel du TBM 960 (PIM), page N du fichier PDF |
| [G:nom] | Documentation officielle du cadre d'avionique de Working Title (G3000), livré avec le simulateur |
| [K:fichier] | Lu dans le kit installé, `C:/MSFS 2024 SDK` (compte comme [M]) |
| [M] | Mesuré ou relevé sur les fichiers de cette machine |
| [F n équipe], [F n usager] | Forum officiel, sujet n ; réponse de l'équipe du kit, ou d'un autre auteur (moins sûr) |
| [E] | Estimé, déduit ou proposé. À essayer |
| [AV], [SY], [CO] | Repris des fichiers voisins `faits_avionique.md`, `faits_systemes.md`, `faits_commandes.md` |

### 0.2 Versions

| Élément | Version | Marque |
|---|---|---|
| Simulateur installé | 1.9.37.0 | [M] paquet Windows |
| Kit installé | 1.8.1, compilation 2603316 | [M] `version.txt` |
| Documentation en ligne lue | celle du kit 1.8.2 | [D:notes] |
| Module d'export Blender | `io_scene_gltf2_msfs_2024` 8.4.1 | [M] |
| Wwise demandé | 2022.1.13, compilation 8454 ; **pas trouvé sur cette machine** | [D:son] [M, dossiers habituels] |
| Node.js | 24.22.1, déjà installé | [M] |
| Visual Studio | 2022 Community, déjà installé, sans l'outillage du simulateur | [M] [SY] |

Le kit est donc plus ancien que le simulateur. Il faut regarder dans le mode développeur s'il existe un kit plus récent avant de commencer. [E]

### 0.3 L'essentiel en dix lignes

1. Le poste se fait en **pièces attachées** au modèle intérieur, comme les pièces extérieures actuelles. Le modèle commun reste vide.
2. Les comportements se font avec les gabarits **`Asobo_EX1`** (2024) et non `Asobo` (2020). Les deux ne se mélangent pas dans un même fichier.
3. Budget officiel du poste au niveau 0 : **150 000 triangles** (petit avion) à **200 000** (petit jet).
4. L'extérieur pèse déjà **1 692 721 triangles** au niveau 0. Il reste affiché en vue de poste.
5. Un poste simplifié (`CABINE_*`, environ 118 000 triangles) est déjà dans le fuselage extérieur. Il fera double emploi.
6. Chaque commande a un gabarit : interrupteur, poussoir, molette, rotacteur, levier, roue, manche. Les disjoncteurs n'en ont pas : poussoir à deux états et réglage `ASOBO_Line_Breaker_Settings_Config`.
7. Les écrans existent : **G3000 v2** officiel. L'affichage moteur, les alarmes, l'automanette et les synoptiques sont à écrire en TypeScript.
8. Un écran a besoin d'un facteur émissif de **3 500**, sinon il est noir.
9. L'avion actuel n'a qu'**une** barre électrique et pas de pilote automatique. Le vrai en a neuf.
10. L'état du poste se garde entre deux vols par `[LocalVars_EX1]`, sans programme.

---

## 1. Ajouter un intérieur à l'avion modulaire

### 1.1 Où on en est [M]

Paquet `rays-aircraft-tbm960-nez` 0.3.0. Objet `Rays_TBM960_Nez`. Groupe `ModularSimObject`.

| Élément | État actuel |
|---|---|
| `common/model/model.cfg` | `exterior.xml` et `interior.xml` ; les quatre options d'affichage sont à `true` |
| `interior.xml` | même glTF vide que l'extérieur (`TBM960_ORIGINE.gltf`) ; aucun comportement |
| `attached_objects.cfg` (préréglage `TBM960_Nez`) | 6 pièces, sections 0 à 5 : hélice, capot, moteur, train, fuselage, groupe de parc. Toutes `attach_to_model="exterior"`, `attach_to_model_minsize=0`, `attach_offset=0,0,-1.10` (l'hélice s'accroche au nœud `TBM960_AXE_HELICE`). **Premier numéro libre : 6** |
| Cales avant | septième pièce, attachée au **train** par son propre `attached_objects.cfg` |
| `panel.cfg` | seulement `[Version]` et `[Color]` : aucun écran |
| `panel.xml` | absent |
| `cameras.cfg` | œil du pilote -14.875, -0.95, 2.10 pieds ; 4 caméras de pilote, 8 vues rapides, 14 vues extérieures ; aucune caméra d'instrument, de liste ni de réalité virtuelle ; zoom 0.35 |
| `cockpit.cfg` | `cockpit_type = 0` |
| `aircraft.cfg` | `[PILOT]` : `hide_avatar=1`, `generated_copilot=""` ; `[SERVICES]` : seulement le groupe de parc |
| `systems.cfg` | système électrique 2.3, **une** barre `BusPrincipal`, 13 circuits ; `autopilot_available=0` |
| Graphe de navigation, FLT, listes, sons, textes d'info-bulles | absents |

Deux circuits sont empruntés : `LIGHT_LOGO` pour la lampe du coffre et `LIGHT_RECOGNITION` pour les lampes de cabine. [M] La raison : un feu de type « cabin » n'éclaire que le modèle intérieur. Avec un vrai intérieur, il faudra les rendre à leur rôle.

**Poids de l'extérieur, niveau 0** [M, compte exact dans les fichiers glTF exportés] :

| Module | Triangles |
|---|---|
| Fuselage | 601 354 (599 359 sommets, 16 matériaux, 162 nœuds) |
| Moteur | 561 573 |
| Train | 184 616 |
| Capot | 119 935 |
| Hélice | 102 328 |
| Groupe de parc | 74 217 |
| Cales (3 paires ; seule la paire avant, 16 218, est attachée aujourd'hui) | 48 698 |
| **Total** | **1 692 721**, 53 matériaux, sans les ailes |

Fuselage, niveaux suivants : 88 093, 26 260, 11 679, 6 350 triangles ; seuils 155.8, 46.3, 16.5, 7.1, 0.

**Poste simplifié déjà présent dans le fuselage** [M] :

| Pièce | Triangles |
|---|---|
| `CABINE_MESH` | 116 490 |
| `CABINE_PARE_SOLEIL` | 1 016 |
| `CABINE_PLAFONNIERS` | 792 |
| Portes : `PORTE_CABINE_MESH`, `PORTE_PILOTE_MESH` (faces intérieures comprises, matériau `CABINE`) | 41 781 et 29 285 |

Comme `withInterior_showExterior=true`, cette cabine restera visible en vue de poste et traversera le nouvel intérieur. Il faudra la retirer du module extérieur, ou la réemployer comme niveau 1 du nouvel intérieur. [E] Les faces intérieures des portes peuvent rester où elles sont : elles bougent avec les portes. [E]

### 1.2 Ce qu'une pièce attachée peut contenir

- Seuls `common` et `presets` sont obligatoires. `attachments` et `liveries` sont facultatifs. [D:projet]
- Une pièce attachée peut avoir ces dossiers : `checklist`, `config`, `effects`, `flt`, `input`, `interactions`, `loads`, `localization`, `model`, `navigation_graph`, `panel`, `rtc`, `sound`, `soundai`, `texture`, `thumbnail`, `wasm`. [D:projet]
- Ordre de fusion : `common`, puis `attachments`, puis `presets`. [D:fusion]
- Les listes numérotées des pièces attachées (circuits, feux, écrans) sont **ajoutées et renumérotées**. Il faut donc citer un circuit par son **nom** : `(A:CIRCUIT ON:'NOM'_n, percent)`. [D:fusion]
- Pour `checklist`, `panel.xml` et `sound.xml`, une copie doit exister dans le préréglage, même vide, avec `AutoMerge="1"` sur la racine. [D:fusion]
- Une pièce peut être réglée de l'extérieur : `cfg_parameter.N`, `behavior_parameter.N`, `vcockpit_parameter.N`, `vpainting_parameter.N`. Pas d'espace après la virgule. [D:attach]
- Une pièce peut porter d'autres pièces. [D:pieces] Mais un interrupteur posé dans une pièce elle-même attachée à une autre a perdu son **clic** ; la molette de la souris marchait encore. Signalé en version 1.5.27.0, fermé sans solution. [F 16855 usager] Conseil : tout attacher **depuis le préréglage**. [E]
- **Nos cales sont dans ce cas** : elles portent deux zones de clic et sont attachées au train. [M] Si leur clic ne prend pas dans le simulateur, voilà la première cause à essayer. [E]

### 1.3 `attached_objects.cfg` [D:attach]

| Paramètre de `[SIM_ATTACHMENT.N]` | Valeur | Pour le poste |
|---|---|---|
| `attachment` ou `attachment_root` + `attachment_file` | chemin de la pièce | comme les pièces actuelles : `attachment_root="SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/<Pièce>/"`, `attachment_file="model/<PIÈCE>.xml"` [M] |
| `attach_to_model` | `"interior"` ou `"exterior"`, **obligatoire** | `"interior"` |
| `attach_to_model_minsize` | taille à l'écran ; défaut **10** | 0 |
| `attach_to_node` | nœud d'accrochage | vide, ou un nœud pour la tablette |
| `attach_offset`, `attach_pbh`, `attach_scale` | mètres, degrés, échelle | 0,0,-1.10 comme les autres |
| `alias` | nom court | **toujours** : sert aux sons, aux animations et aux variables d'une pièce à l'autre |
| `always_execute_model_behavior` | défaut 0 | 1 pour les pièces qui portent de la logique |
| `always_execute_associate_js` | défaut 0 | 1 pour la pièce des écrans |
| `texture`, paramètres de réglage | | selon besoin |

Avant le kit 1.5.7, une pièce cachée par son niveau de détail cessait d'exécuter ses comportements. C'est corrigé. [D:notes] La logique de l'avion ne doit pas en dépendre : la mettre dans une pièce avec `always_execute_model_behavior=1`. [E]

`[MERGE_MODEL.N]` (fusion d'un sous-modèle) existe aussi. Le module Blender ne le gère pas d'après la page officielle, mais l'équipe dit que oui si les objets sont dans des collections séparées. [D:blender] [F 10888 équipe] Le projet n'en a pas besoin.

### 1.4 `model.cfg` [D:model.cfg]

| Option | Défaut | Effet | Conseil |
|---|---|---|---|
| `withExterior_showInterior` | false | l'intérieur se voit de dehors | true |
| `withExterior_showInterior_hideFirstLod` | false | cache le niveau 0 de **tous** les modèles intérieurs, sauf les modèles vides | true |
| `withInterior_forceFirstLod` | **true** | en vue de poste, seul le niveau 0 de l'intérieur se voit | true |
| `withInterior_showExterior` | false | l'extérieur reste visible en vue de poste | true |

- Garder l'écriture `true` / `false`. L'éditeur du simulateur les a réécrites en 1 / 0, et l'affichage a cassé. [F 14832 usager] Ne pas enregistrer ce fichier depuis l'éditeur. [M, consigne du projet]
- **Question ouverte** : la racine de l'avion du joueur est toujours au niveau 0, mais « toute pièce attachée obéit à la sélection des niveaux de détail ». [D:lod] La page ne dit pas si `withInterior_forceFirstLod` l'emporte pour les pièces intérieures. **Premier essai à faire.**

### 1.5 Fichier XML du modèle

- `<ModelInfo>` contient `<LODS>` puis `<CompileBehaviors Version="2">`. [D:modele-xml]
- `Version="2"` n'accepte que les gabarits `Asobo_EX1`. `<Behaviors>` reste possible pour l'ancien. [D:modele-xml]
- Ne pas écrire `Revision` : la plus récente s'applique. Depuis la révision 1, un chemin relatif part du fichier lu. Depuis la révision 2, un paramètre enregistré est remplacé au lieu d'être ajouté à la suite. [D:modele-xml]
- Comportements dans un fichier à part, appelé par `<IncludeBase RelativeFile="..."/>`. [D:mb]

### 1.6 Niveaux de détail

**Correspondance officielle entre l'intérieur et l'extérieur** [D:poste-lod] :

| Intérieur | Extérieur | Rôle |
|---|---|---|
| x0 | x0 | vue du poste |
| x1 | x0 | premier niveau vu de dehors ; géométrie très réduite |
| x2 | x1 | |
| x3 | x2 | silhouette et profondeur |
| x4 | x3 | |
| x5 | x4 | |
| aucun | x5, x6 | |

- Un petit avion peut se passer des niveaux x3 et suivants. [D:poste-lod]
- Volant, manette et grandes pièces mobiles s'animent aussi en x1. Boutons et petits cadrans : non. [D:poste-lod]
- Les encadrements de fenêtres intérieurs et extérieurs doivent coïncider à chaque niveau. [D:poste-lod]
- Sept niveaux au plus. Chaque niveau garde au plus 50 % du précédent, le plus souvent 30 à 40 %. [D:lod-tech]

**Nombre de sommets et taille minimale à l'écran** (en %, selon la qualité Ultra / Haute / Moyenne / Basse) [D:lod] :

| Sommets | Ultra | Haute | Moyenne | Basse |
|---|---|---|---|---|
| 30 000 | 8,5 | 12 | 17 | 24 |
| 60 000 | 17 | 24 | 33,9 | 48 |
| 150 000 | 42,4 | 60 | 84,9 | 120 |
| 250 000 | 70,7 | 100 | 141,4 | 200 |
| 500 000 | 100 | 141,4 | 199,9 | 282,7 |
| 1 000 000 | 141,2 | 199,7 | 282,5 | 399,5 |

- Le seuil réel est le plus grand des deux : celui du fichier XML et celui de ce tableau. [D:lod]
- Un modèle au-dessus de sa limite **n'est pas dessiné**, à l'intérieur aussi. [F 13383 usager] Il faut donc de vrais niveaux bas ; le dernier à 500 sommets au plus. [F 13383 usager]
- Une pièce attachée vide reçoit un seuil de 0,0005 % et une sphère d'un mètre. [D:lod]
- Les très petits objets disparaissent même au niveau 0, c'est voulu : un point de voyant ou une petite diode séparés s'effacent. Il faut les fondre dans leur bouton, avec un second matériau. [F 14624 équipe]
- Fenêtre « Debug LODs » : « Force User LOD 0 » est coché d'origine. Il faut le décocher pour voir la réalité. [D:debug-lods]

### 1.7 Budgets

**Triangles de l'intérieur, niveau 0** [D:poste] :

| Classe d'avion | Triangles |
|---|---|
| Très grand (gros porteur) | 500 000 |
| Grand (avion de ligne) | 400 000 |
| Moyen (petit jet) | 200 000 |
| Petit (une ou deux places) | 150 000 |

Le TBM 960 est entre les deux dernières lignes. **Cible conseillée : 200 000 triangles au plus, poste et cabine compris.** [E]

**Limites de l'analyseur du simulateur, avion entier, tout ce qui est à l'écran** [D:profil] :

| Mesure | Orange | Rouge |
|---|---|---|
| Sommets, faces, sommets d'ombre, faces d'ombre | 10 millions chacun | 20 millions |
| Matériaux | 450 | 500 |
| Mémoire graphique | 1 Go | 2 Go |
| Mémoire des programmes WASM | 460 Mo | 512 Mo |

- Trois mesures : dehors à 150 %, et au poste avec la tête à -30 et +30 degrés. [D:profil]
- Une face peut compter cinq fois : une fois dans l'image, quatre fois dans les ombres. [D:profil]
- Le dernier niveau doit tenir en une seule texture, avec un seuil de 1 au plus. L'avant-dernier : 10 au plus. [D:profil]
- Le coût des écrans (JavaScript, WASM) n'est pas mesuré par cet outil. [D:profil]
- Ces limites ne bloquent la vente que pour la PS5 aujourd'hui. [D:profil] Une pièce cachée n'est pas comptée. [F 18666 équipe]

**Textures** [D:textures] :

- 150 Mo (petit avion) à 600 Mo (grand) pour l'avion entier, poste compris. Le fichier `.ktx2` sur le disque a la taille qu'il prendra en mémoire.
- Réduction selon la qualité (couleur / autres) : Ultra 1 et 1 ; Haute 1 et 0,5 ; Moyenne 0,5 et 0,5 ; Basse 0,5 et 0,25.
- Côtés multiples de 4, au moins 8 pixels. PNG 16 bits conseillé pour la carte occlusion-rugosité-métal.
- Exemples donnés : 7 à 10 matériaux en 2048 pour un poste, décalcomanies en 1024 ou 2048.
- Le paquet actuel fait déjà 945 Mo sur le disque. [M] Il faut mesurer sa mémoire graphique avant d'ajouter le poste. [E]

### 1.8 Règles de modélisation

- Fondre toutes les pièces fixes en une coque. Chaque objet séparé est un nœud et au moins un appel de dessin. [D:poste]
- Garder séparés : commandes, volants, palonniers, portes, ceintures, pare-soleil, pare-brise, lampes, verres, collisions, décalcomanies, occulteur. [D:poste-fichiers]
- Appels de dessin, à peu près : nombre d'objets multiplié par nombre de matériaux. [D:technique]
- Pas de nœud d'aide pour un cadran ou un interrupteur : l'origine de la pièce doit être sur son axe. [D:geometrie]
- Pièces identiques en copies liées (instances) : seulement sans squelette. [D:technique]
- Pas d'espace dans les noms de nœuds, matériaux et lampes. [F 10750 équipe]
- Coordonnées de texture entre 0 et 1 pour la précision (nombres de 16 bits). [D:technique]
- La cabine peut être un groupe à part (`x0_Cabin`). [D:poste-fichiers]
- Nœuds du pilote : `PILOT_0` et `PILOT_1` sur les sièges. [D:poste-fichiers]

**71 disjoncteurs montés au tableau de droite**, plus 8 emplacements d'option ; 12 autres sont en cabine et 2 en soute. [CO] Trop petits et trop nombreux pour des formes riches : une seule forme simple, copiée en instances, avec la gravure en décalcomanie, suffit. [E]

### 1.9 Collisions, occulteur, réalité virtuelle

| Objet | Règle | Source |
|---|---|---|
| `PANEL_COLLISION` | matériau `Invisible` avec la case « Collision » ; suit la planche de près ; **obligatoire** pour une bonne souris et la réalité virtuelle | [D:collisions] |
| `WINDSHIELD_COLLISION` | boîte ouverte, sans plancher ni fond, faces vers l'intérieur ; sert à la caméra intelligente | [D:collisions] |
| Occulteur | matériau `EnvironmentOccluder` ; entoure poste et cabine, faces vers l'extérieur ; arrête pluie, neige et végétation | [D:collisions] |
| Où | niveau 0 seulement, un seul matériau par objet | [D:collisions] |
| Vérifier | menu Debug, Aircraft, Environment occluder (kit 1.7.3 et plus) | [D:notes] |
| Volant en réalité virtuelle | nœuds `HANDLING_Yoke_1_Hand_Left`, `_Hand_Right`, `_Wheel_Center`, enfants du volant ; maille invisible `HANDLING_Yoke_1_COLLISION` ; `_2_` pour le copilote | [D:vr] |

### 1.10 Caméras [D:cameras]

| Caméra | Règle |
|---|---|
| 0 | obligatoirement une vue « Pilot » du poste |
| Pilote | quatre vues, zoom 0.35 ; haut de l'auvent environ 2 cm sous l'horizon |
| Vues rapides | huit |
| Instruments | zoom proche de 0.3 ; ordre PFD, MFD, pilote automatique, console, éclairage ; dix raccourcis au plus |
| Liste de vérification | nombre libre ; `Title` cité par la liste |
| Réalité virtuelle | `SubCategoryItem = "PilotVR"` |
| Plan fixe | quatre au moins |

- Champ de vision = arc tangente de (zoom initial × 3,3125). [D:cameras]
- `VarToggle` et `VarToggle_EX1` écrivent une variable quand la vue s'ouvre : par exemple cacher le volant. [D:cameras]
- `[CAMERA_RAY_NODE_COLLISION]` (dix nœuds au plus) permet de savoir quel écran on regarde. [D:cameras]
- `Origin` existe depuis le kit 1.8.0. [D:notes]

**Caméras à prévoir pour le TBM 960** [E] : PFD 1, MFD, PFD 2, console et deux tablettes tactiles, panneau du haut, panneau de dégivrage, panneau de train, panneau d'air, instrument de secours, tableau de disjoncteurs, console de manette, sol (pompe de secours du train).

### 1.11 Vitres, pluie, givre, reflets

| Sujet | Règle | Source |
|---|---|---|
| Pare-brise | matériau `Windshield`, réservé au pare-brise ; « Receive Rain » | [D:vitres] |
| Face intérieure | cocher « Rain On Backface » pour voir la pluie du poste | [D:vitres] |
| Verre d'instrument, pare-soleil teinté | matériau `Glass` : opacité 0,01, rugosité 0, métal 0 | [D:cadrans] |
| Givre | opacité peinte sur les sommets, et texture à trois couches (détails 1, givre, détails 2) ; fichiers `GLASS_DetailMap01_mask.png` et `Frost_Detail_norm.png` fournis dans `SharedAssets` | [D:givre] |
| Rayures et traces de doigts | rouge et bleu des sommets | [D:vitres] |
| Portails de ciel | un par vitre | [D:vitres] |
| Rotations | les appliquer avant export, sinon les gouttes remontent | [F 18009 équipe] |
| Reflets de nuit trop forts de la planche | option « SSR Attenuation » et rugosité, depuis la mise à jour SU6 ; une seconde épaisseur de verre aggrave | [F 16987 et 17291 équipe] |

- **Masque d'essuie-glace : inutile.** Le texte du manuel ne cite aucun essuie-glace. [D PIM, recherche dans tout le texte] Le pare-brise a deux parties dégivrées électriquement. [D PIM p. 659 et 865] C'est la zone chauffée qu'il faut montrer : opacité du givre plus faible, une zone à gauche, une à droite. [E]
- Reflets d'ensemble du poste : `cockpit_type`. 0 = poste ouvert vers une cabine vitrée, 1 = fermé, 2 = verrière, 3 = hélicoptère, 7 = image faite soi-même (`cockpit_reflection_file` en `.dds`, 256 pixels par face, et `cockpit_reflection_position`). [D:cockpit.cfg] [D:reflets] Rester à 0 ; passer à 7 quand la planche est finie. [E]

### 1.12 Ombres

- La propriété « No Cast Shadow » du matériau supprime l'ombre d'une pièce. [M, module Blender]
- Si toutes les faces projettent une ombre, les ombres font 80 % du compte de faces. [D:profil]
- À couper [E] : gravures, touches, capots de disjoncteurs, vis, joints, verres. À garder : auvent, volants, sièges, pare-soleil.
- L'occlusion ambiante se calcule hors du simulateur et se met dans la couche rouge de la carte occlusion-rugosité-métal. [D:textures]

---
