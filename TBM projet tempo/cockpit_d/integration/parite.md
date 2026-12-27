# Parité : l'ancien poste (0.7.0) et le nouveau

Écrit par `outils/parite.py` le 25/12/2026 11 h 35, à partir des deux fichiers XML. Ne pas corriger ce fichier : corriger `outils/parite_texte.md` ou `outils/parite_relu.json`, puis relancer.

**Bilan : 77 composants dans l'ancien poste : 40 repris à l'identique, 35 repris avec un changement relu, 2 à relire, 0 qui manquent.**

« À l'identique » veut dire : même code, une fois mis à part les noms des nœuds, les sons, les bulles d'aide et les pourcentages d'animation. Tout est comparé hors du jeu ; aucun clic n'a été essayé dans le simulateur.

## 1. Les composants

### Vol

| Ancien composant | Fonction | Nouveau | Nœud | État |
|---|---|---|---|---|
| `VOLANTS` | Volants : roulis et tangage | `VOLANTS, VOLANT_D` | `VOL_001_COLONNE`, `VOL_012_COLONNE` | repris sous d'autres noms |
| `PALONNIERS` | Palonniers et freins des quatre pédales | `PALONNIER_GG, PALONNIER_GD, PALONNIER_DG, PALONNIER_DD` | `PAL_001`, `PAL_003`, `PAL_006`, `PAL_008` | repris sous d'autres noms |
| `MASQUE_VOLANT_G` | Clic au pied du volant pilote : le masquer ou le montrer | même nom | `VOL_001_FIXE` | repris à l'identique |
| `MASQUE_VOLANT_D` | Même chose, volant de droite | même nom | `VOL_012_FIXE` | repris à l'identique |
| `VOLANT_G_VISIBLE` | Volant pilote masqué (aussi par les vues 29 et 32) | même nom | `VOL_001_COLONNE` | repris à l'identique |
| `VOLANT_D_VISIBLE` | Volant de droite masqué | même nom | `VOL_012_COLONNE` | repris à l'identique |
| `FREIN_SOURIS_GG` | Frein gauche au clic, pédale pilote gauche | même nom | `PAL_002` | repris à l'identique |
| `FREIN_SOURIS_GD` | Frein droit au clic, pédale pilote droite | même nom | `PAL_004` | repris à l'identique |
| `FREIN_SOURIS_DG` | Frein gauche au clic, place droite | même nom | `PAL_007` | repris à l'identique |
| `FREIN_SOURIS_DD` | Frein droit au clic, place droite | même nom | `PAL_009` | repris à l'identique |
| `FREINS_SOURIS` | Montée progressive du freinage à la souris (0,7 s) | même nom | — | repris à l'identique |
| `COMPENSATEURS_VOLANT_G` | Chapeau du volant pilote : compensateurs de profondeur et de direction | même nom | `VOL_002` | repris à l'identique |
| `COMPENSATEURS_VOLANT_D` | Chapeau du volant de droite | même nom | `VOL_013` | repris à l'identique |
| `DISC_VOLANT_G` | AP/TRIM DISC, volant pilote | même nom | `VOL_003` | repris, coupe aussi l'amortisseur de lacet, l'automanette et HOMESAFE |
| `DISC_VOLANT_D` | AP/TRIM DISC, volant de droite | même nom | `VOL_014` | repris, coupe aussi l'amortisseur de lacet, l'automanette et HOMESAFE |
| `COMPENSATEUR_PROFONDEUR` | Grande molette de profondeur | même nom | `CON_006` | repris, zone de clic sur un petit pavé à part (`_PRISE`) ; glissement et surlignage restent sur la pièce visible, effet inchangé |
| `COMPENSATEUR_AILERONS` | Interrupteur du compensateur d'ailerons | même nom | `CON_007` | repris à l'identique |
| `COMPENSATEURS` | Vitesse des compensateurs électriques (20 fois par seconde) | même nom | — | repris, chaque compensateur a son circuit et son disjoncteur ; la profondeur électrique demande AP/TRIMS sur ON |

### Moteur et hélice

| Ancien composant | Fonction | Nouveau | Nœud | État |
|---|---|---|---|---|
| `MANETTE` | Manette des gaz, butée de ralenti et inversion | même nom | `CON_001` | repris, zone de clic sur un petit pavé à part (`_PRISE`) ; glissement et surlignage restent sur la pièce visible, effet inchangé |
| `GACHETTE` | Gâchette d'inversion | même nom | `CON_002` | repris à l'identique |
| `GND_FEATHER_GARDE` | Cache de GND FEATHER | même nom | `CON_009` | repris, zone de clic sur un petit pavé à part (`_PRISE`) ; glissement et surlignage restent sur la pièce visible, effet inchangé |
| `GND_FEATHER` | GND FEATHER : hélice en drapeau au sol | même nom | `CON_008` | **À RELIRE** |
| `LEGENDE_GND_FEATHER` | Inscription ON | même nom | `CON_008_LUM` | repris, la plaque lumineuse est cachée quand elle est éteinte (même calcul que sa lumière), pour montrer l'inscription peinte derrière |
| `CAPOT_MOTEUR` | Cache de ENGINE MODE | même nom | `SUP_015` | repris, zone de clic sur un petit pavé à part (`_PRISE`) ; glissement et surlignage restent sur la pièce visible, effet inchangé |
| `ENGINE_MODE` | ENGINE MODE : arrêt du moteur | même nom | `SUP_014` | **À RELIRE** |
| `DEMARREUR` | STARTER : départ, abandon, ventilation | même nom | `SUP_020` | repris à l'identique |
| `ALLUMAGE` | IGNITION : AUTO ou ON | même nom | `SUP_016` | repris à l'identique |
| `LEGENDE_ALLUMAGE_AUTO` | Inscription AUTO | même nom | `SUP_016_LUM_BLEU` | repris, la plaque lumineuse est cachée quand elle est éteinte (même calcul que sa lumière), pour montrer l'inscription peinte derrière |
| `LEGENDE_ALLUMAGE_ON` | Inscription ON | même nom | `SUP_016_LUM_VERT` | repris, la plaque lumineuse est cachée quand elle est éteinte (même calcul que sa lumière), pour montrer l'inscription peinte derrière |
| `AUTO_MOTEUR` | Position des commandes du moteur suivie par le simulateur | même nom | — | repris, signale en plus le départ automatique du simulateur |

### Carburant

| Ancien composant | Fonction | Nouveau | Nœud | État |
|---|---|---|---|---|
| `SELECTEUR_CARBURANT` | Sélecteur de réservoir, avec le verrou de OFF | même nom | `CON_010` | repris à l'identique |
| `AUX_BP` | AUX BP : pompe électrique | même nom | `SUP_017` | repris à l'identique |
| `FUEL_SEL` | FUEL SEL : AUTO ou MAN | même nom | `SUP_018` | repris à l'identique |
| `SHIFT` | SHIFT : changer de réservoir | même nom | `SUP_019` | repris à l'identique |
| `LEGENDE_FUEL_AUTO` | Inscription AUTO | même nom | `SUP_018_LUM_BLEU` | repris, alimentée par son propre circuit, FUEL SEL ; la plaque lumineuse est cachée quand elle est éteinte (même calcul que sa lumière), pour montrer l'inscription peinte derrière |
| `LEGENDE_FUEL_MAN` | Inscription MAN | même nom | `SUP_018_LUM_VERT` | repris, alimentée par son propre circuit, FUEL SEL ; la plaque lumineuse est cachée quand elle est éteinte (même calcul que sa lumière), pour montrer l'inscription peinte derrière |
| `AUTO_CARBURANT` | Changement automatique (75 s au sol, 300 s en vol) et pompe AUTO | même nom | — | repris, alimenté par son propre circuit, FUEL SEL ; écrit lui-même l'heure de son compteur : dans l'ancien poste, le train l'écrivait juste avant, et le changement automatique risquait de ne jamais venir |

### Électricité

| Ancien composant | Fonction | Nouveau | Nœud | État |
|---|---|---|---|---|
| `BARRE_SECOURS` | Barre de coupure jaune | même nom | `SUP_011` | repris, zone de clic sur un petit pavé à part (`_PRISE`) ; glissement et surlignage restent sur la pièce visible, effet inchangé |
| `SOURCE` | SOURCE : OFF, BATT, GPU | même nom | `SUP_012` | repris à l'identique |
| `GENERATRICE` | GENERATOR : OFF, MAIN, ST-BY | même nom | `SUP_013` | repris à l'identique |
| `RESET_MAIN` | Réarmement MAIN | même nom | `SUP_009` | repris à l'identique |
| `RESET_STBY` | Réarmement ST-BY | même nom | `SUP_010` | repris, réarme vraiment la génératrice de secours (l'ancien bouton ne faisait que bouger) |
| `AP_TRIMS` | AP/TRIMS : OFF, AP OFF, ON | même nom | `SUP_021` | repris à l'identique |
| `AUTO_ELECTRICITE` | Réseau suivi par les positions des commandes | même nom | — | repris à l'identique |

### Train, volets, freins

| Ancien composant | Fonction | Nouveau | Nœud | État |
|---|---|---|---|---|
| `TRAIN` | Levier de train | même nom | `GAU_029` | repris, zone de clic sur un petit pavé à part (`_PRISE`) ; glissement et surlignage restent sur la pièce visible, effet inchangé |
| `FREIN_PARC` | PARK BRAKE | même nom | `GAU_033` | repris à l'identique |
| `CHECK_DOWN` | CHECK DOWN | même nom | `GAU_031` | repris à l'identique |
| `LIGHT_TEST` | LIGHT TEST | même nom | `GAU_032` | repris à l'identique |
| `TRAIN_SURVEILLANCE` | Temps de sortie du train, mouvement | même nom | — | repris, n'écrit plus l'heure du compteur de carburant (voir `AUTO_CARBURANT`) ; surveillance du train identique |
| `VERTE_N` | Verte avant | même nom | `GAU_025_LUM` | repris, alimentée par son propre circuit, LDG SIG |
| `VERTE_L` | Verte gauche | même nom | `GAU_026_LUM` | repris, alimentée par son propre circuit, LDG SIG |
| `VERTE_R` | Verte droite | même nom | `GAU_027_LUM` | repris, alimentée par son propre circuit, LDG SIG |
| `GEAR_UNSAFE` | Rouge GEAR UNSAFE après 15 s | même nom | `GAU_028_LUM` | repris, alimentée par son propre circuit, LDG SIG |
| `LEVIER_TRAIN` | Lumière du levier pendant la manœuvre | même nom | `GAU_030_LUM` | repris, alimentée par son propre circuit, LDG SIG |
| `VOLETS` | Levier de volets, trois crans | même nom | `CON_005` | repris, zone de clic sur un petit pavé à part (`_PRISE`) ; glissement et surlignage restent sur la pièce visible, effet inchangé |

### Éclairage

| Ancien composant | Fonction | Nouveau | Nœud | État |
|---|---|---|---|---|
| `FEUX_EXT` | Phares : OFF, TAXI, LDG | même nom | `SUP_002` | repris à l'identique |
| `FEUX_NAV` | Feux de navigation | même nom | `SUP_004` | repris à l'identique |
| `FEUX_ECLATS` | Feux à éclats | même nom | `SUP_005` | repris à l'identique |
| `FEUX_PULSE` | PULSE | même nom | `SUP_003` | repris à l'identique |
| `LUM_CABINE` | CABIN | même nom | `SUP_007` | repris à l'identique |
| `LUM_ACCES` | ACCESS | même nom | `SUP_008` | repris à l'identique |
| `LUM_PANNEAU` | PANEL : éclairage de la planche | même nom | `SUP_006` | repris à l'identique |
| `TEST` | TEST des voyants | même nom | `SUP_001` | repris à l'identique |
| `AUTO_FEUX` | Feux et phares suivis par le simulateur | même nom | — | repris, ne contrarie plus PULSE |
| `AUTO_LENT` | Luminosité des écrans et des voyants selon le jour, allumage AUTO | même nom | — | repris à l'identique |

### Alarmes

| Ancien composant | Fonction | Nouveau | Nœud | État |
|---|---|---|---|---|
| `MASTER_WARNING` | Bouton MASTER WARNING : acquitter | même nom | `GAU_005` | repris, acquitte aussi les nouvelles alarmes et celles du G3000 |
| `MASTER_CAUTION` | Bouton MASTER CAUTION : acquitter | même nom | `GAU_006` | repris, acquitte aussi les nouvelles alarmes et celles du G3000 |
| `LUEUR_WARNING` | Rouge clignotant tant que non acquitté | même nom | `GAU_005_LUM` | repris, suit la liste d'alarmes du G3000 quand il répond, sinon notre calcul ; face lumineuse cachée quand elle est éteinte |
| `LUEUR_CAUTION` | Ambre fixe tant que non acquitté | même nom | `GAU_006_LUM` | repris, suit la liste d'alarmes du G3000 quand il répond, sinon notre calcul ; face lumineuse cachée quand elle est éteinte |
| `ALARMES` | Calcul des alarmes et du klaxon de train (détail plus bas) | même nom | — | repris à l'identique |

### Écrans et divers

| Ancien composant | Fonction | Nouveau | Nœud | État |
|---|---|---|---|---|
| `ECRAN_G` | Allumage de l'écran pilote | même nom | `GAU_009_VERRE` | repris, s'allume avec son propre circuit ; luminosité réglable dans le G3000, sinon automatique comme avant |
| `ECRAN_C` | Allumage de l'écran central | même nom | `CEN_029_VERRE` | repris, s'allume avec son propre circuit ; luminosité réglable dans le G3000, sinon automatique comme avant |
| `ECRAN_D` | Allumage de l'écran de droite | même nom | `DRO_001_VERRE` | repris, s'allume avec son propre circuit ; luminosité réglable dans le G3000, sinon automatique comme avant |
| `PARE_SOLEIL_G` | Pare-soleil pilote | même nom | `SUP_032_01` | repris à l'identique |
| `PARE_SOLEIL_D` | Pare-soleil de droite | même nom | `SUP_032_02` | repris à l'identique |
| `POSTE_VIBRATION` | Vibration de la planche | `POSTE_VIBRATION_X, POSTE_VIBRATION_Y` | `COCKPIT_VIB_X`, `COCKPIT_VIB_Y` | repris sous d'autres noms |
| `CONFIG` | Réglages communs du fichier | même nom | — | repris à l'identique |

## 2. Les alarmes

**Le calcul a changé : à relire.** Chaque alarme est un nombre ajouté à `TBM960_ROUGES` ou à `TBM960_AMBRES`.

### Rouges, `TBM960_ROUGES`

| Valeur | Condition |
|---|---|
| 1 | décrochage en vol |
| 2 | vitesse supérieure à 268 kt |
| 4 | train non sorti sous 800 ft |
| 8 | frein de parc serré au sol, couple supérieur à 30 % |
| 16 | freins appuyés de plus de 15 % au sol, couple supérieur à 50 % et vitesse supérieure à 25 kt |
| 32 | moteur éteint en vol |
| 64 | couple supérieur à 118 %, ou plus de 20 s au-dessus de 103 % |
| 128, 256, 512 | ITT ; tours d'hélice ; pression d'huile |
| 1024 | train en mouvement depuis plus de 15 s |
| 2048 | porte ou issue ouverte |
| 4096 | sélecteur de carburant fermé |
| 8192 | frein de parc serré |
| 16384, 32768 | Ng ; température d'huile |
| 65536 | pression de carburant inférieure à 10 psi |
| 131072 | filtre à carburant |

### Ambres, `TBM960_AMBRES`

| Valeur | Condition |
|---|---|
| 1 | train non sorti à 800 ft ou plus |
| 2 | volets sortis trop vite (124 kt en LDG, 180 kt en TO) |
| 4 | volets mal réglés au décollage |
| 8 | un réservoir à 9 gallons ou moins |
| 16, 32 | génératrice ; batterie coupée |
| 64 | coffre avant ouvert |
| 128, 256 | pompe électrique en marche ; allumage en marche |
| 512, 1024, 2048, 4096 | protection du moteur ; limaille ; drapeau en désaccord ; dépassement |
| 8192, 16384, 32768, 65536, 131072 | ITT ; Ng ; hélice ; pression d'huile ; température d'huile |
| 262144 | barre principale sous 26 V |
| 524288 | plus de 15 gallons d'écart entre les réservoirs |
| 1048576 | couple supérieur à 103 % |
| 2097152 | train sorti au-dessus de 180 kt |
| 4194304 | FADEC dégradé, manette hors du ralenti |
| 8388608 | trappe de la prise de parc ouverte |
| 16777216 | compensateurs hors de la plage de décollage |
| 33554432 | filtre à carburant |
| 67108864 | démarreur ou batterie usés |

### Klaxon de train et boutons

- `TBM960_ALARME_TRAIN` : inchangé. Train non sorti, et soit sous 800 ft, soit l'ambre 1 pas encore acquitté. `sound.xml` le joue comme avant.
- Les deux boutons acquittent comme avant. Le rouge clignote, l'ambre est fixe.
- **Changement à connaître** : quand le G3000 répond, les deux voyants suivent **sa** liste d'alarmes. S'il ne répond plus depuis environ une seconde, ils reviennent au calcul ci-dessus.
- En plus de la 0.7.0 : 5 rouges et 14 ambres (`ALARMES_B`) pour la pressurisation, l'oxygène, le givrage, HOMESAFE et la pompe à vide.

## 3. Ce que l'ancien écran simple savait faire

| Fonction | Où elle est maintenant |
|---|---|
| Calage de l'altimètre : un cran, STD et retour | molettes `BARO_1` et `BARO_2` et G3000 |
| Liste de contrôle, avec clic pour le séparateur inertiel et le réchauffage pitot | liste de contrôle du G3000 (`TBM960_Checklist.xml`) ; les deux commandes sont de vrais boutons du poste (`AUTO_GIVRE`) |
| Moteur, carburant, alarmes | pages moteur et liste d'alarmes du G3000 |

## 4. Ce qui est ailleurs et ne change pas

| Fonction | Fichier | État dans la copie |
|---|---|---|
| Vues 29 à 35, dont la tablette | `common/config/cameras.cfg` | œil du pilote inchangé ; vues recadrées sur le nouveau volume ; 36 à 38 ajoutées après la tablette |
| Efforts dans les commandes, freins, tenue au sol | `TBM960_HELICE.xml` | identique |
| Usure, FADEC, réglages de la tablette | `TBM960_HELICE.xml`, tablette | identique ; variables vérifiées ci-dessous |
| Klaxon et sons du moteur | `sound.xml` | identique ; les sons du G3000 sont ajoutés entre repères |

Variables que l'ancien poste écrivait et que d'autres fichiers lisent :

| Variable | Lue par | Toujours écrite |
|---|---|---|
| `TBM960_ABANDON_DEMANDE` | TBM960_HELICE.xml | oui |
| `TBM960_ALARME_TRAIN` | sound.xml | oui |
| `TBM960_ARRET_POSTE` | TBM960_HELICE.xml | oui |
| `TBM960_GND_FEATHER_DEMANDE` | TBM960_HELICE.xml | oui |
| `TBM960_PHARE_ATTERRISSAGE` | TBM960_TRAIN.xml | oui |
| `TBM960_SELECTEUR` | TBM960_Ecran.js | oui |
| `TBM960_VENTIL_MANUELLE` | TBM960_HELICE.xml | oui |
| `TBM960_VOLANT_G_MASQUE` | cameras.cfg | oui |

Variables que l'ancien poste écrivait et que le nouveau n'écrit plus : aucune.

## 5. Ce qui manque

- Rien.
