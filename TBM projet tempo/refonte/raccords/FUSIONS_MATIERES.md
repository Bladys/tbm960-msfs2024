# Matières du dehors à fusionner (integration du cockpit, 25/12/2026, 8 h 57)

Pour l'équipe d'assemblage. **Rien n'est fait** : je n'ai touché à aucun modèle ni à aucune image de `refonte`. Modules lus : `cockpit_d/integration/final/projet` (avion d'aujourd'hui, fuselage en quatre) et `refonte/decoupe/projet_futur` (fuselage refait).

## 1. Le compte
| | Matières (par nom, sans doublon) |
|---|---|
| Avion d'aujourd'hui, fuselage en quatre, poste neuf | 80 |
| Avec le fuselage refait : 18 matières y deviennent 37 au moins | **99** |
| Après les fusions A à E (−17) | **82** |
| Avec le Guinault à 5 matières au plus, au lieu des 11 de l'ancien groupe | **76** |

**65 n'est donc pas atteignable avec ces seules fusions.** Ce qui reste au-dessus vient de la refonte : 8 variantes de grain (`_CUIR`, `_GARNITURE`, `_PEINTURE`, `_MOQUETTE`) et 4 matières répétées (`BANDES`, `COUTURES`, `MOQUETTE`, `CARBONE`). Les fondre ferait perdre le grain fin demandé. Je ne le propose pas.

Repères lus dans la documentation : 65 est le plafond conseillé de la page « principes » ; l'analyseur du jeu ne passe à l'orange qu'à 450 matières (`refonte/budget/CAHIER.md`, lignes 100 et 106).

**Ce qu'on y gagne vraiment : presque rien en vitesse.** Chaque lampe et chaque vitre est déjà une pièce séparée, donc un appel de dessin, avant comme après. La fusion baisse le compte affiché, pas le travail de la carte. À faire si le temps le permet, pas au prix d'un risque.

## 2. Les fusions, de la plus sûre à la plus risquée

### A. Zones de clic invisibles : −3
- `TBM960_CLIC` (4 modules de cales), `TBM960_TABLETTE_CLIC` (tablette), `TBM960_ZONE_DE_CLIC` (portes, `ISSUE_BAIE_MESH`), `CKP_PRISE` (poste) → **`TBM960_CLIC`**.
- Contenu identique à la virgule près : c'est un simple changement de nom, sans image.
- Peut casser : les outils qui reconnaissent la zone à son nom. `refonte/avion/src/baie_issue.py` ligne 13 l'écrit ; `refonte/livree/outils/avion.py` ligne 82 écarte `TBM960_ZONE_DE_CLIC` ; `raccords/outils/retouche_preuve.py` ligne 10 l'admet. `CKP_PRISE` : je m'en charge côté poste.
- À vérifier : clic sur l'issue de secours, les cales et la tablette.

### B. Collisions : −1
- `TBM960_COLLISION` (11 modules) et `CKP_COLLISION` (poste) → `TBM960_COLLISION`. Je m'en charge côté poste, après comparaison des étiquettes de collision (`ASOBO_tags`). Rien à faire dehors.

### C. Lampes : −10
Onze matières sans image, chacune portée par une seule pièce par module → une seule, **`TBM960_LAMPES`**.

| Matière | Pièce (`EmMesh`) | Module | Lampe dans `systems.cfg` | Force (émission) |
|---|---|---|---|---|
| `TBM960_AILE_PHARE` | `SAUMON_LUMIERE_PHARE_D`, `_G` | ailes | `PhareAtterrissageDroit`, `Gauche` | 200 000 |
| `TBM960_AILE_ROULAGE` | `SAUMON_LUMIERE_ROULAGE_D`, `_G` | ailes | `PhareRoulageDroit`, `Gauche` | 120 000 |
| `TBM960_AILE_ECLAT` | `SAUMON_LUMIERE_ECLAT_D`, `_G` | ailes | `FeuEclatsDroit`, `Gauche` | 150 000 |
| `TBM960_AILE_RECONNAISSANCE` | `SAUMON_LUMIERE_RECONNAISSANCE_D`, `_G` | ailes | `FeuReconnaissanceDroit`, `Gauche` | 16 000 |
| `TBM960_AILE_NAV_VERTE` | `SAUMON_LUMIERE_NAV_VERTE_D` | aile droite | `FeuNavigationDroit` | 20 000 |
| `TBM960_AILE_NAV_ROUGE` | `SAUMON_LUMIERE_NAV_ROUGE_G` | aile gauche | `FeuNavigationGauche` | 20 000 |
| `TBM960_FEU_ARRIERE` | `QUEUE_FEU_DIODES` | empennage | `FEU_QUEUE` | 20 000 |
| `TBM960_FEU_ECLATS` | `QUEUE_FEU_ECLATS` | empennage | `FEU_ECLATS_QUEUE` | 150 000 |
| `TBM960_FEU_GIVRE` | `PP_PHARE_DIODES` | portes | `FEU_GIVRE` | 60 000 |
| `TBM960_LAMPE_COFFRE` | `SOUTE_ECLAIRAGE` | portes | `FEU_SOUTE` | 6 000 |
| `TBM960_LAMPE_CABINE` | `CABINE_PLAFONNIERS` | cabine | `CABINE_FEU_SOUTE_D`, `_G` | 4 000 |

Comment :
1. Une petite image (64 × 64) de carrés unis, couleur et émission, un carré par lampe. Émission commune à 200 000 ; chaque carré porte la couleur multipliée par sa propre force divisée par 200 000. Les coordonnées de texture de chaque lampe se réduisent au centre de son carré.
2. Image en qualité haute (`QUALITYHIGH`) : les lampes faibles tombent à 2 % de l'échelle, et la compression ordinaire y ferait des écarts de l'ordre de 20 % (calculé, non essayé).
3. Dans les cinq `systems.cfg` (deux ailes, empennage, portes, cabine), remplacer `#EmMeshMaterialName:` ; **`#EmMesh:` ne change pas**.

Peut casser :
- **L'allumage** : si une ligne de `systems.cfg` garde l'ancien nom, la lampe éclaire mais sa pièce reste éteinte.
- **Le nom `LIGHTS` est interdit pour cette fusion** : le jeu allume d'office toutes les pièces qui portent ce nom. Dans la cabine, `CABINE_FEU_ACCES_D` et `_G` citent `LIGHTS` avec un `EmMesh` vide : elles allumeraient les plafonniers.
- Deux lampes d'un même module qui partagent la matière doivent s'allumer séparément. L'exemple de la documentation le fait (`COCKPIT_Spot_Overhead_01` à `03`, même matière `LIGHTS_02`, `EmMesh` différents), mais nous ne l'avons **jamais essayé**. Essai : éclats seuls, puis phares seuls.
- **Les niveaux lointains** : ils gardent exprès leurs lampes. Changer la matière aux cinq niveaux, pas seulement au premier.
- Livrées : aucun risque, elles ne peignent pas ces lampes.
- À laisser à part : `LIGHTS` du train avant (`PHARE_TRAIN_DIODES`, 3 664 triangles). Elle utilise la planche `TBM960_TRAIN`.

### D. Étiquettes : −2
- `TBM960_ETIQUETTES` (4096 ; fuselage, portes, cabine), `TBM960_AILE_ETIQUETTES` (2048 ; ailes et trains principaux, 20 pièces mobiles plus les deux ailes), `TBM960_CALES_ETIQUETTES` (2048 ; 3 cales, 8 triangles chacune) → une feuille `TBM960_ETIQUETTES`. Gain possible : 11 Mo.
- Peut casser, et c'est la fusion la plus touchante :
  - **Les livrées** : `Blanc_Neutre`, `Noir_Integral` et `Raystudio_N530VX` ont chacune leur `TBM960_ETIQUETTES_ALBD.png` **et** leur `TBM960_AILE_ETIQUETTES_ALBD.png`. Six images à refaire en trois. Une ancienne image oubliée ne sert plus, sans message d'erreur.
  - Les outils de livrée : `livree.py` lignes 119 et 120 (logos « TBM » et « 960 » des ailettes effacés), `fige.py` ligne 8, `avion.py` ligne 42, et `verifier_accord_textures.py` ligne 15.
  - **La lecture** : une lettre doit garder 3 pixels de trait. Ne pas réduire pour faire tenir : si la place manque, laisser les ailes à part.
  - L'ordre des transparences ne change pas : ce sont des décalcomanies posées sur leur support, avec les mêmes réglages.
- `TBM960_GPU_ETIQUETTES` part avec l'ancien groupe de parc.

### E. Glaces : −1
- `TBM960_GLACE_PHARE` (`PHARE_TRAIN_GLACE`, 480 triangles, phare du train avant) → `TBM960_GLACE_FEUX`.
- Peut casser : la teinte et la transparence. `GLACE_PHARE` est presque noire (0,02 ; opacité 0,12), l'autre est claire. Passer à la claire va dans le sens du constat de ce matin : un verre foncé tue la lumière.
- **Attention, doublon caché** : `TBM960_GLACE_FEUX` n'a pas le même contenu dans tous les modules. Le fuselage refait en a une version en vrai verre (`glass_v2`), les ailes l'ancienne. Même nom, deux rendus : à accorder d'abord.
- **Ordre des transparences** : ne jamais fondre ces glaces avec `TBM960_HUBLOTS` ou `TBM960_PARE_BRISE` (matière de pare-brise, avec la pluie), ni avec une décalcomanie.

## 3. À ne pas fusionner
| Matières | Pourquoi |
|---|---|
| `Registration_Number` et `Registration_Number_Derive` | même contenu, mais deux surfaces où le jeu écrit l'immatriculation séparément (`[VPainting01]` et `[VPainting02]`) |
| `TBM960_CONE` et `TBM960_CONE_OMBRE`, `TBM960_HELICE` et `TBM960_HELICE_ROTATION` | mêmes images, réglages d'hélice et d'ombre différents |
| Les sept `TBM960_ECRAN_*` du poste et `TBM960_ECRAN_T` | chaque écran reçoit sa propre image |
| `TBM960_TOLE` et `TBM960_TOLE_NOIRE` | la première laisse passer la couleur de la livrée, la seconde porte la sienne |

## 4. Ce qui n'est pas sûr
- Le compte de 37 pour le fuselage refait vient d'un modèle sans les sièges : j'ai ajouté `TBM960_SIEGES` et une variante de cuir, et retiré `TBM960_CABINE`. Il peut y en avoir 1 à 3 de plus.
- Le Guinault n'a pas encore de modèle : 5 est un objectif, pas une mesure.
- Rien de tout cela n'a été vu dans le jeu.
