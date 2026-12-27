# Faits : l'hélice et le moteur du TBM 960, du démarrage à l'arrêt

Écrit le 23 décembre 2026 pour préparer l'animation dans MSFS 2024. Les tableaux sont aussi dans `faits_helice_moteur.json`.

## 0. L'essentiel

| Question | Réponse | Marque |
|---|---|---|
| Hélice au repos | en drapeau, 86,1° | [D] p. 14, 763 ; [M] V3, V4 |
| Premier mouvement | 2,9 ±0,3 s après l'appui sur STARTER, à Ng ≈ 6 % | [M] V4 |
| Allumage | 9,5 à 10,5 s, à Ng 14,8 à 17 % | [M] V1, V4 |
| Coupure du démarreur | 30 à 32,5 s, à Ng 46,5 à 47 % ; Np ≈ 260 tr/min | [M] V1, V4 |
| Sortie du drapeau | elle commence à cet instant et dure 16 à 17 s | [M] V3 |
| Ralenti sol | Ng 57,8 à 58,0 % ; Np 1 100 à 1 120 tr/min (1 117 ±3 sur V3) ; couple 3 % ; atteint 53 à 72 s après l'appui | [M] V1, V3 |
| Ralenti vol | Ng 70,0 % ; bascule vers le ralenti sol 1,5 à 2 s après le toucher | [M] V1 |
| Régime de travail | 1 925 tr/min, atteint dès 20 à 40 % de couple | [D] p. 14 ; [M] V1 |
| Arrêt | l'hélice part au drapeau 0,5 à 0,8 s après la coupure, y arrive en 2,5 à 3 s, s'arrête à 40–41 s | [M] V4, V3 |
| Notre avion aujourd'hui | bon sens, bon régime, bon calage dessiné ; mais pas de drapeau automatique, un seul ralenti, une table Ng → couple fausse, aucun effet, aucun son | [M] sur les fichiers |
| Essai dans le simulateur | **aucun à ce jour** : toutes les valeurs proposées sont des points de départ | — |

**Marques.** [D] document officiel. [M] mesuré. [E] estimé ou calculé. « p. 330 » : page du fichier PDF du manuel TBM 960 (P/N DMMPIPYEE0EN, édition 0).

**Vidéos mesurées.** Toutes montrent un TBM 960. Aucun chiffre ne vient d'un 850, 900, 910, 930 ou 940.

| Nom | Contenu | Précision | Adresse |
|---|---|---|---|
| V1 | vol complet, moteur froid (ITT 7 °C), près du niveau de la mer, afficheur lisible | temps ±0,1 s ; Ng ±0,3 | https://www.youtube.com/watch?v=Gt0LAkOTWjw |
| V2 | démarrage de LX-TBM vu du poste | Np ±2 % | https://www.youtube.com/watch?v=r_LIsSvm-tE |
| V3 | démarrage et arrêt de N265KC vus de dehors | Np ±1 tr/min ; angle ±5° | https://www.youtube.com/watch?v=uPAzKxq-JRY |
| V4 | démarrage moteur chaud à ≈ 1 600 m, et arrêt complet, N1253C | temps ±0,12 s | https://www.youtube.com/watch?v=R0ANsPfTNiI |
| V5 | gros plans du pupitre | — | https://www.youtube.com/watch?v=V0XP2xJzegQ |

Contrôle fait en fin de travail : dix planches d'images relues (démarrage, mise en puissance, réduction, arrêt, calage, pupitre). Les chiffres des tableaux y correspondent, à la lecture près.

## 1. Le vrai comportement

### 1.1 Chiffres officiels

| Donnée | Valeur | Source |
|---|---|---|
| Moteur | PT6E-66XT, régulation EPECS, FADEC à deux voies | [D] p. 741–743 ; EASA IM.E.008 |
| Puissance | 895 ch à 1 925 tr/min ; 100 % de couple = 2 442 lb·ft (3 311 N·m) | [D] p. 14 |
| Couple | 103 % en continu ; 118 % pendant 20 s | [D] p. 40 |
| Ng | 104 % ; 104,3 % pendant 20 s ; 100 % = 37 468 tr/min | [D] p. 40, EASA |
| Np | 1 925, −20/+30 tr/min | [D] p. 40 |
| ITT | 850 °C ; 850 à 900 pendant 20 s ; démarrage 900 à 1 000 pendant 5 s | [D] p. 40 |
| Huile | 100 à 135 psi, 60 au moins, 104 °C au plus | [D] p. 41 |
| Démarreur | 80 s en tout ; ventilation 30 s ; attentes 1, 5, 30 min | [D] p. 44 |
| Hélice | Hartzell 5D31-NK366B1/86DB01B, 5 pales, 91 in, sens horaire vu du poste | [D] p. 14, EASA ; sens [M] V2, V3, V4 |
| Calage à la station 30 in | petit pas 19,5° ; drapeau 86,1° ; inversion −9,3° | [D] p. 14 |
| Réducteur | 14,92 (29 843 tr/min de turbine pour 2 000 d'hélice) | [D] EASA |

### 1.2 Commande et régulation

| Fait | Source |
|---|---|
| Une seule manette : MAX, IDLE, REV. Une gâchette libère l'inversion. | [D] p. 745–746 ; gravures [M] V5 |
| En vol, la réponse est linéaire. Au sol, elle est plus fine près du ralenti. | [D] p. 745–746 |
| Deux ralentis distincts, sol et vol. Le FADEC choisit. | [D] p. 745 |
| L'huile sous pression pousse vers le petit pas. Les masselottes poussent vers le drapeau. | [D] p. 762 |
| Inversion : le FADEC inverse le pas et augmente la puissance. Np limité à 1 900 tr/min. | [D] p. 745, 763 |
| GND FEATHER : au sol ≥ 5 s, moteur tournant, manette sur IDLE ≥ 5 s. Quitter IDLE l'annule. | [D] p. 763 |
| Après un démarrage au groupe : GND FEATHER sur ON, débrancher quand Np < 400. | [D] p. 292, 339 |
| Secours NP 2000 MAX : 2 000 tr/min, couple limité à 96 %. | [D] p. 198, 745 |
| Protections : hélice mise en drapeau par un solénoïde indépendant. | [D] p. 765 |
| Mode dégradé : au moins 10 s de IDLE à pleine puissance. | [D] p. 115 |
| Pas d'inversion sous 40 KIAS. | [D] p. 369 |

Le manuel ne chiffre pas : Np aux ralentis, durée du démarrage, seuils de Ng du drapeau, angle au ralenti, temps d'arrêt.

### 1.3 Démarrage, moteur froid (V1)

Gestes [D] p. 334–336 : manette IDLE, IGNITION AUTO, ENGINE MODE RUN, AUX BP AUTO, STARTER sur ON pendant 2 s.

Lecture du tableau. Ng, couple, ITT, huile : [M] V1, à la seconde de vidéo indiquée. Np sans signe : [M] afficheur de V1. Np ² : reporté de V2, dont les 260 tr/min arrivent au même moment ; l'afficheur reste à 0 sous ≈ 250. Angle ᵈ : drapeau, [D] et image V3. Angle ³ : [E] mesure de V3 reportée par le régime Np. Angle ᵐ : [M] V3, ±5°. Ralenti sol V1 relevé ensuite à 512 °C, 1 105 tr/min.

{{T_DEM}}

Vu de dehors (V3), le même démarrage est plus rapide : 116 tr/min à 10 s du premier mouvement, 259 à 25 s, 1 117 à 50 s. [M] La courbe entière est dans le JSON.

### 1.4 Démarrage, moteur chaud (V4, ≈ 1 600 m)

Mêmes signes. Une coupe de montage est possible à 62 s.

{{T_CHA}}

**Sortie du drapeau, mesurée sur V3** (temps repris à la coupure du démarreur, soit 25 s après le premier mouvement) :

{{T_CAL}}

La sortie n'est pas régulière : 2 à 4°/s au début, 6 à 8°/s de 4 à 6 s, 3°/s de 9 à 14 s, puis 10°/s à la fin. Moyenne : 4,6°/s.

### 1.5 Mise en puissance (V1)

t = 0 : début du mouvement de la manette. Les 13 s d'avance sont celles du pilote : le temps de réponse propre du moteur n'est donc pas mesuré. Ng corrigé : air supposé à 7 °C. Angle : [E], calcul par éléments de pale, recalé sur la butée de 19,5° ; au ralenti, V3 mesure plutôt 11 ±5°.

{{T_PUI}}

À retenir :

- Np atteint 1 925 tr/min alors que le couple n'est qu'à 20–40 %. Ensuite Np ne bouge plus : c'est l'angle qui travaille.
- Couple ≈ position de la manette : 45 % → 45 %, 61 % → 66 à 68 %, 100 % → 100 %. [M]
- Entre 87 et 96 % de Ng, un point de Ng vaut 7 à 8 points de couple.
- Vitesse la plus forte : Ng +8 %/s, Np +260 tr/min par seconde (563,5 à 564,5 s).

**Roulage et vol** [M] V1, altitude et température non relevées, donc indicatif :

| V1 (s) | Phase | Couple | Ng | ITT | Np |
|---|---|---|---|---|---|
| 435 | roulage | 6 | 71,8 | 530 | 1 545 |
| 510 | roulage | 3 | 62,8 | 520 | 1 245 |
| 530 | roulage | 2 | 60,5 | 510 | 1 235 |
| 935 | croisière | 29 | 84,8 | 535 | 1 925 |
| 1 185 | croisière | 37 | 86,7 | 588 | 1 925 |
| 1 385 | descente | 8 | 79,5 | 533 | 1 925 |
| 1 435 | descente, ralenti vol | 0 | 71,6 | 515 | 1 925 |
| 1 560 | palier | 53 | 90,6 | 643 | 1 925 |
| 1 685–1 700 | approche | 16 | 83,8 | 586 | 1 920 |
| 1 710 | approche | 24 | 85,3 | 598 | 1 925 |

### 1.6 Réduction et atterrissage (V1)

{{T_RED}}

En courte finale, l'hélice est en butée de petit pas (19,5°) : elle ne tient plus 1 925 tr/min et Np tombe à 1 430–1 480. Sur le toucher, le ralenti sol arrive tout seul. L'inversion n'apparaît sur aucun afficheur filmé.

### 1.7 Arrêt (V4 puis V3)

Avant : 2 min au ralenti, Ng ≤ 70 %. [D] p. 374. Np ᵖ : mesuré sur les pales, l'afficheur retarde de 0,3 s et s'éteint sous ≈ 250. V3 est raccordée à V4 par le régime : 97 tr/min à 7,35 s ; les deux courbes se superposent à 1 tr/min près.

{{T_ARR}}

La pointe de couple vers 1,8 s est la signature de la mise en drapeau : les pales freinent l'hélice. Par forte chaleur, le manuel ajoute 15 s de ventilation. [D] p. 376

### 1.8 Angle de pale selon la phase

| Phase | Angle à 30 in | Marque |
|---|---|---|
| Repos, démarrage jusqu'à Ng 46,5 % | 86,1° | [D] et [M] V3 |
| Ralenti sol | 11 ±5° à l'image ; 1 à 6° par le calcul | [M] V3 ; [E] |
| Mise en puissance sur freins, 45 % | 19 ±4° | [E] |
| Pleine puissance, avion arrêté | 28 ±4° | [E] |
| Montée 124 KIAS, niveau de la mer | 31 à 33° | [E] |
| Croisière 5 000 ft, 180 KIAS, 41 % | 34 à 36° | [E] |
| Croisière FL280, 98 % | 51 à 53° | [E] |
| Approche, arrondi | 19,5°, en butée | [D] pour la butée, [E] pour le moment |
| Inversion maximale | −9,3° ; couple 26 à 28 %, poussée −4,4 à −7,2 kN à 1 900 tr/min | [D] ; efforts [E] |

Le calcul donne 17,5 à 17,9° là où la butée réelle est à 19,5° : il lit ≈ 2° trop bas. Le tableau 1.5 est corrigé de 1,8°.

### 1.9 Ce qu'on voit

- Les pales se comptent une à une pendant 25 s. Vers 400 tr/min elles s'étalent. Au ralenti, c'est un voile avec cinq bouts blancs. [M] V3
- Voile de chaleur derrière l'échappement : 5,8 ±0,15 s après le premier mouvement, soit chrono ≈ 8,7 s. Il reste ensuite. [M] V3
- **Aucune fumée** au démarrage. [M] V3
- À l'arrêt, l'hélice en drapeau tourne lentement plus de 30 s ; on suit chaque pale des yeux. [M] V3

### 1.10 Ce qu'on entend (V3, dehors)

Niveaux en dB, valeurs relatives entre elles. [M]

| t après premier mouvement | 20–60 Hz | 60–120 | 120–250 | 250–500 | 500–1 k | 1–2 k | 2–4 k | 4–8 k | 8–16 k |
|---|---|---|---|---|---|---|---|---|---|
| 1 s, démarreur | −32 | −23 | −29 | −34 | −36 | −41 | −43 | −48 | −57 |
| 5 s, juste avant l'allumage | −34 | −24 | −34 | −33 | −32 | −33 | −33 | −41 | −50 |
| 29 s, moteur seul, hélice encore à 75° | −43 | −32 | −32 | −32 | −29 | −34 | −26 | −27 | −34 |
| 41 s, l'hélice mord l'air | −44 | −33 | −31 | −29 | −28 | −32 | −26 | −27 | −34 |
| 49 s, ralenti sol | −46 | −33 | −28 | −24 | −24 | −29 | −29 | −29 | −34 |

- Sifflement du compresseur : raie à 5 860–5 900 Hz au ralenti sol, soit 16 fois Ng.
- Passage des pales : 93 Hz à 1 117 tr/min, 160 Hz à 1 925.
- De 29 à 49 s, l'hélice ajoute 5 à 8 dB entre 250 et 1 000 Hz.

### 1.11 Sources qui se contredisent

| Point | Source 1 | Source 2 | Choix |
|---|---|---|---|
| Afficheur au chrono 30 s | figure 7.6.7 [D] p. 752 : Np 20, ITT 390, huile 90 | V1 [M] : Np ≈ 260, ITT 600–617, huile 112 ; couple et Ng d'accord | les vidéos : la figure est une illustration |
| Coupure du démarreur | [D] p. 335 : Ng > 45 % ; AOPA : 50 % | [M] V1, V4 : 46,5 à 47 % | 46,5 % |
| Appui sur STARTER | [D] p. 334 : 2 s | AOPA : 3 s | 2 s |
| Ce qui libère le drapeau | [D] p. 763 : la pression d'huile | [M] V1 : 101 psi dès 21 s, sortie seulement à 32 s, à la coupure du démarreur | Ng ≥ 46,5 % |
| Angle au ralenti sol | [M] V3 : 11 ±5° | [E] calcul : 1 à 6° | départ à 8°, réglé sur Np 1 117 |
| Régime 100 % | EASA : 2 000 tr/min | manuel : 1 925 en exploitation | 1 925 |

## 2. Notre avion aujourd'hui (paquet 0.3.0, lu le 23 décembre 2026)

### 2.1 Ce qui tourne

| Point | État | Verdict |
|---|---|---|
| Nœuds tournants | `prop_node.0` : PROP_DETAIL_MESH, CONE_HELICE, PROP_ROTATION_MESH de TBM960_HELICE | conforme [D SDK] |
| Arbre derrière le cône | `ARBRE_HELICE`, dans TBM960_Moteur, immobile | sans gravité : caché par le cône |
| Deux versions des pales | `ASOBO_ET_ENGINE_Propeller_Model_Swap_RPM_Template`, seuil 20 tr/min, comparé à `PROP RPM` | bon choix : la bascule se fait 2 s après le premier mouvement, et 25 s après la coupure |
| Flou | matériau `Propeller` sur la version tournante, fait par le simulateur | à voir en jeu |
| Calage dessiné | `ASOBO_GT_Anim_Template`, `90 (A:PROP BETA:1, degrees) - dnor`, 361 images | exact à 0,02° près ; borné à 86,1° et −9,3° |
| Ombre | cône de 1 140 triangles | conforme |
| Roues de turbine, compresseur | absents | invisibles dehors |

Le dessin suit donc `PROP BETA`. **Le défaut n'est pas dans le modèle : c'est le simulateur qui ne reçoit pas les bons ordres.**

### 2.2 Ce qui est faux ou manque

| N° | Point | Chez nous (`engines.cfg`) | Réel | Étape |
|---|---|---|---|---|
| 1 | Drapeau au repos et au démarrage | rien ne le demande ; [[prop_auto_feathering_available]] | 86,1° jusqu'à Ng 46,5 % | 3 |
| 2 | Sortie et entrée du drapeau | une seule vitesse, [[feathering_prop_pitch_rate]] | 4,6°/s à la sortie, ≈ 27°/s à l'entrée | 3 |
| 3 | Couple selon Ng | [[n1_to_shaft_torque_table]] | voir 2.3 : jusqu'à 42 points d'écart | 2 |
| 4 | Couple selon Np | [[RPM_on_TP_torque_table]], neutre | 24 % à 370 tr/min, 3 % à 1 100, même Ng | 2 |
| 5 | Ralentis | un seul : [[low_idle_n1]] + [[tp_idle_range]] | 58 au sol, 70 en vol | 2 |
| 6 | Loi de manette | Ng linéaire : 45 % de manette → 36 % de couple | couple linéaire : 45 → 45 | 2 |
| 7 | Démarreur seul | [[starter_N1_max_pct]] | 15 à 17 % | 1 |
| 8 | Allumage | la vanne Coupure s'ouvre dès l'ordre de démarrage | 9,5 à 10,5 s plus tard | 1 |
| 9 | Commentaire faux | [[min_n1_for_combustion]], « allumage puis carburant au-dessus de 8 % » | la clé dit le Ng qui entretient la flamme sans démarreur [D SDK] | 1 |
| 10 | Inertie | [[propeller_moi]] | 11 à 15 slug·ft² [E], turbine comprise | 3 |
| 11 | Huile | [[N1_to_oil_pressure_table]] : 108 psi à Ng 21 % | 70 psi à Ng 21 % | 1 |
| 12 | ITT | [[itt_tc]], [[itt_maxcorrection]], en Rankine par seconde | jusqu'à 326 Rankine/s à l'allumage | 1 |
| 13 | Inversion | limiteur 1 900 en commentaire, donc inactif | Np ≤ 1 900 | 4 |
| 14 | Nombre de pales | [[propeller_blades]] : le SDK n'accepte que 2, 3 ou 4 | 5 | 4 |
| 15 | GND FEATHER, NP 2000 MAX | absents | présents | 5, 9 |
| 16 | Capots moteur | s'ouvrent dès que la combustion cesse | l'hélice tourne encore 40 s | 5 |
| 17 | Chaleur, poussière | aucun effet, aucun nœud aux échappements | voile de chaleur permanent | 6 |
| 18 | Sons | pas de dossier `sound` | voir 1.10 | 7 |
| 19 | Couple absorbé par l'hélice | [[prop_mod_use_absorbed_torque]] : le calcul moderne n'est pas renvoyé au moteur [D SDK] | — | 3, 4 |

Justes, à garder : sens de rotation, 1 925 tr/min, [[min_gov_rpm]], réducteur, diamètre, butées 19,5 / 86,1 / −9,3, coupure du démarreur à un point près, vitesse de régulation [[governor_prop_pitch_rate]].

### 2.3 La table de couple

Le simulateur lit le Ng **corrigé** : Ng ÷ √(T/288,15). [D SDK] À 7 °C, 95,5 lu fait 96,9 corrigé. Cette correction explique le ralenti : 57,8 à 58,0 lus à 7 °C donnent 58,6 à 58,8, et le manuel annonce 58,5 en air standard. [D] p. 336

{{T_COU}}

« ~ » : air et altitude inconnus à ce moment du vol, correction faite comme à 7 °C. [E]

Les deux tables proposées en 4.3 redonnent les {{N_PTS}} points relevés avec un écart moyen de {{ECART}} point de couple, {{PIRE}} au pire. [E] pour l'air à 7 °C. Elles servent la formule du SDK : couple = maximum × table(Ng corrigé) × table(densité) × table(Np).

### 2.4 Ce que le moteur simulé devrait faire au démarrage [E]

Rien n'a été essayé. Voici ce que les fichiers laissent attendre, à vérifier à l'étape 0.

1. Au repos, les pales seront sans doute au petit pas, pas en drapeau.
2. La vanne s'ouvre en 0,5 s. L'allumage viendra bien avant les 10 s réelles.
3. Hélice au petit pas : elle prendra ses tours vite et sans palier, au lieu de rester 25 s sous 260 tr/min.
4. Ng ira à 58,5 corrigé : bon au sol, 12 points trop bas en vol.
5. Manette à 45 % : couple 36 % au lieu de 45, et surtout Ng 76 lu au lieu de 89.
6. À la coupure, l'hélice restera au petit pas et finira de tourner sans la pointe de couple.

## 3. Ce que MSFS 2024 permet

Noms vérifiés dans `C:/MSFS 2024 SDK/ModelBehaviorDefs` (kit 1.8.1) et dans la documentation enregistrée. `Engine.xml` et `VFX.xml` : `Asobo_EX1/Common/Exterior/Templates/`.

| Besoin | Outil exact | Limite ou piège |
|---|---|---|
| Disque flou | matériau `Propeller`, page « Propellers, turbines and blades » | le flou est fait par le matériau. Pas de paliers à dessiner. Un seul nœud conseillé ; notre version lente en a deux, pales et cône |
| Effet stroboscopique | rien trouvé dans les pages lues : ni clé, ni paramètre | le flou dessine l'objet plusieurs fois par image [D SDK], ce qui doit masquer l'effet [E]. Laisser « Disable Motion Blur » décoché |
| Souffle sur les ailes et l'empennage | calculé par le modèle de vol moderne ; dosage dans `flight_model.cfg`, section `[FLIGHT_TUNING]` : `wing_engine_wash` (1 par défaut), `engine_wash_on_roll` (0), `rudder_engine_wash_on_roll` (1), `torque_on_roll` (1), `p_factor_on_yaw` (1) | absents chez nous, donc valeurs par défaut. Nos clés `…_propwash` (l. 306, 307, 318, 321) sont anciennes : sans effet avec le modèle moderne [D SDK] |
| Souffle visible au sol | `ASOBO_ET_FX_LANDING_DUST_BLAST` l. 616, `ASOBO_ET_FX_LANDING_SNOW_BLAST` l. 719 ; même famille : `ASOBO_ET_FX_LANDING_TARMAC_WET_BLAST` l. 487 | condition d'origine des deux premiers : sous 25 ft et moteur qui tourne ; à remplacer par `FX_CODE` si l'effet est trop présent au ralenti |
| Bascule des deux versions | `ASOBO_ET_ENGINE_Propeller_Model_Swap_RPM_Template`, `Engine.xml` l. 59 ; `ENG_ID`, `RPM_THRESHOLD` (20), `NODE_VISIBLE_AT_HIGH_RPM`, `NODE_VISIBLE_AT_LOW_RPM` | compare `PROP RPM` : correct pour nous |
| Trois versions, lente, moyenne, floue | `ASOBO_ET_ENGINE_Animation_Template` ; `MIN_RPM_FOR_SLOW` 188, `MIN_RPM_FOR_BLUR` 375 | **piège** : lit `GENERAL ENG RPM`, le régime du moteur, pas celui de l'hélice. À ne pas utiliser |
| Calage | `ASOBO_GT_Anim_Template` (le nôtre), ou `ASOBO_ET_ENGINE_Beta_Animation_Template`, `Engine.xml` l. 11 (`MIN_BETA`, `MAX_BETA`, `ANIM_LENGTH` 100) | garder le nôtre |
| Imposer l'angle | variables `PROP BETA FORCED ACTIVE`, `PROP BETA FORCED POSITION` ; événements `PROP_FORCE_BETA_ON`, `_OFF`, `_SET`, `_VALUE_SET` ; clé `beta_forced_prop_pitch_rate` (0 = immédiat, sans contrôle de butée) | la page les donne modifiables ; à confirmer en jeu |
| Drapeau commandé | `TOGGLE_FEATHER_SWITCH_1` ; lecture `PROP FEATHER SWITCH`, `PROP FEATHERED` | une seule vitesse, `feathering_prop_pitch_rate` |
| Drapeau automatique | `prop_auto_feathering_available`, `min_n1_for_autofeather_armed`, `max_pct_torque_for_autofeather_actuated` (c'est l'alias qui marche, dit la page), circuit `CIRCUIT_AUTO_FEATHER`, `TOGGLE_AUTOFEATHER_ARM` | s'arme quand Ng dépasse un seuil : rien ne garantit le drapeau au repos |
| Deux ralentis | `TURB ENG CONDITION LEVER POSITION` (0, 1, 2), `CONDITION_LEVER_1_SET` ; `DisableMixtureControls=1` | `CONDITION_LEVER_1_LOW_IDLE`, `_HIGH_IDLE`, `_CUT_OFF` existent mais ne font rien |
| Loi de manette | `corrected_commanded_Ne_table` (altitude, Mach, manette ; négatifs admis) ; `delta_commanded_Ne_table` (levier de condition, manette) | hors des bornes, pas d'extrapolation |
| Pilotage de Ng par programme | `TURB ENG COMMANDED N1 OVERRIDE ACTIVE` puis `TURB ENG COMMANDED N1` (Ng non corrigé) | court-circuite les tables |
| Allumage retardé | `Trigger` du carburant : `#Condition:Autostart_Enabled #DelayTrue:<secondes>` | pas de condition sur Ng |
| Limiteur en inversion | `prop_rpm_limiter_ff_governor_max_rpm`, `_pid`, `_active_below_throttle_pos` | outil « Propeller RPM Limiter Analysis » |
| Chaleur | `ASOBO_ET_FX_EXHAUST_HEAT`, `VFX.xml` l. 1326, marqué « MSFS 2024 VERSION » ; variantes `ASOBO_ET_FX_HEAT_EXHAUST` l. 1336, `ASOBO_ET_FX_HEAT_ENGINE` l. 1345 | la première a sa condition figée (combustion) ; les deux autres acceptent `FX_CODE` |
| Fumée | `ASOBO_ET_FX_EXHAUST_MD` l. 1106 | condition figée ; à ne pas mettre : le vrai ne fume pas |
| Poussière, neige | `ASOBO_ET_FX_LANDING_REVERSEENGINE_DUST` l. 941, `_SNOW` l. 954 ; `ASOBO_ET_FX_LOW_ALTITUDE_DUST` l. 1196 | la condition d'origine lit la tuyère d'un réacteur : remplacer `FX_CODE` |
| Effet au choix | `ASOBO_Component_VFX_Template` l. 179 ; `FX_GUID`, `FX_NODE`, `FX_CODE`, `FX_OFFSET_X/Y/Z`, `FX_ROTATION_OFFSET_P/B/H` | — |
| Code répété | `ASOBO_Update_Template`, `Asobo_EX1/Base/Component/Update.xml` l. 28 ; `UPDATE_FREQUENCY`, `UPDATE_CODE` | déjà utilisé dans notre `exterior.xml` |
| Sons | `sound.xml`, `<EngineSoundPresets>` : `Starter`, `CombustionStart`, `Combustion`, `JetWhine`, `Propeller`, `NonCombustion`, `Shutdown` ; `EngineIndex`, `RPMMin` | noms Wwise `eng1_starter`, `eng1_prop`… ; variables `SIMVAR_PROP_RPM`, `SIMVAR_PROP_BETA`, `SIMVAR_TURB_ENG_N1` |
| Programme | WASM : `[WASM_SYSTEM.N]` dans `systems.cfg` ; `fsVarsAVarSet` (`MSFS_Vars.h` l. 93), `fsEventsTriggerKeyEvent` (`MSFS_Events.h` l. 31) | étape 9 |

**Deux pages du SDK se contredisent** sur `idle_high_fuel_flow` avec le levier de condition : 0 selon la page des variables, égal à `idle_fuel_flow` selon la page `engines.cfg`. Les tables de l'étape 2 évitent la question.

## 4. Changements à faire, dans l'ordre

« Valeur de départ » : à écrire en premier. « Cible » : à relever dans le simulateur. Un changement à la fois, sauf l'étape 2 qui va d'un bloc.

### 4.1 Étape 0 : essai de référence, sans rien changer

Moteur coupé, puis démarrage automatique, 90 s de ralenti, manette à 45, 61 et 100 %, retour, arrêt, 60 s. Noter toutes les 0,5 s : `PROP RPM`, `PROP BETA`, `TURB ENG N1`, `TURB ENG MAX TORQUE PERCENT`, `TURB ENG ITT`, `ENG OIL PRESSURE`, `GENERAL ENG COMBUSTION`, `GENERAL ENG STARTER ACTIVE`. Comparer aux tableaux 1.3 à 1.7. Vérifier d'abord : les nœuds tournent ; le sens est bon ; l'angle suit `PROP BETA`.

### 4.2 Étape 1 : démarreur, allumage, huile, ITT

{{R1}}

`#DelayTrue` compte le temps pendant lequel la condition reste vraie. Si le démarrage automatique se termine avant 9,5 s, la vanne ne s'ouvrira pas : baisser le délai, ou ouvrir la vanne par le comportement quand Ng dépasse 14,5 % : `1 (>K:FUELSYSTEM_VALVE_OPEN)`, la vanne Coupure étant `Valve.1` [E pour le paramètre]. Troisième voie : la variante du levier de condition, en 4.3. `ignition_auto_type` reste absente : allumage toujours permis. `auto_ignition` ne concerne que les moteurs à pistons.

### 4.3 Étape 2 : couple, manette et deux ralentis, d'un seul bloc

La nouvelle table de couple sans la nouvelle loi de manette rendrait l'avion mou : 16 % de couple à 61 % de manette.

{{R2}}

- `n1_to_shaft_torque_table` est pleine : 10 points au plus. Même limite pour la table de Np.
- Unité du levier de condition dans `delta_commanded_Ne_table` : non écrite. Essayer 0, 1, 2 ; sinon 0, 0.5, 1.
- Ces tables remplacent `low_idle_n1`, `high_idle_n1`, `tp_idle_range`, `tp_high_idle_throttle_pos` et `min_throttle_limit` pour le calcul du Ng demandé. Laisser les clés en place : d'autres calculs les lisent. [D SDK]
- Ng demandé en inversion pleine : 87 corrigé, soit ≈ 27 % de couple. [E]
- `DisableMixtureControls=1` ne touche pas DemarrageAuto ni ArretAuto : ils commandent la vanne et les pompes, pas la richesse. [E]
- La loi « Ng × Np » n'est vérifiée que le long des relevés. Sous ≈ 1 500 tr/min, le facteur de Np dépasse 2,4 : si la manette avance d'un coup, Ng est déjà haut quand Np est encore bas, et le couple peut toucher le plafond de 100 %. À essayer : du ralenti à fond en 2 s. [E]

**Règle du levier de condition** (0 = carburant coupé, 1 = ralenti bas, 2 = ralenti haut [D SDK]) :

1. Au sol : 1, y compris moteur coupé. En vol : 2.
2. Au toucher : passer de 2 à 1, réglé pour que Ng arrive à 58,8 corrigé en 1,5 à 2 s.
3. Jamais 0 au seul motif que le moteur est coupé : il ne s'allumerait plus.
4. 0 seulement sur un ordre d'arrêt, puis retour à 1 quand l'hélice est arrêtée ou à l'appui sur STARTER. Facultatif : ArretAuto ferme déjà la vanne.

Variante pour l'allumage [E], à la place de `Trigger.3` : à l'appui sur STARTER, mettre 0 ; quand Ng atteint 14,5 %, mettre 1. L'allumage suit alors Ng, comme sur le vrai, et non un chronomètre. Dans ce cas, remettre `OpenValve.Coupure` dans `Trigger.1`.

**Solution de repli** si les tables se comportent mal : garder l'ancienne table de couple et écrire `low_idle_n1=58.6`, `high_idle_n1=71`, `tp_idle_range=0`, `idle_high_fuel_flow` égal à `idle_fuel_flow`, `DisableMixtureControls=1`.

**Version avec l'altitude, à faire ensuite** [E]. Aujourd'hui, la densité est neutre jusqu'à 27 000 ft : Ng sera trop bas en altitude. La version physique met la densité à sa vraie place et laisse `torque_automatic_limit` plafonner à 100 %.

- `n1_to_shaft_torque_table={{F2}}`
- `density_on_torque_table=0.000225:0.0947, 0.002377:1, 0.0026:1.0938`
- `corrected_commanded_Ne_table={{T3B}}`

Les lignes −2 000 et 45 000 ft répètent leurs voisines : la table n'extrapole pas. Deux colonnes de Mach identiques : l'effet de la vitesse n'est pas mesuré.

{{T_ALT}}

Le dernier point, 115,7:2,43, joint un fait et une supposition. Le manuel donne 98 % de couple à 28 000 ft. [D] Que Ng y soit à sa limite de 104 % est supposé [E] : l'ITT pourrait limiter avant. Contrôle indépendant : la pente mesurée au sol sur V1 (8 points de couple par point de Ng), prolongée en ligne droite, arrive au même endroit à 3–8 % près. À pleine puissance en montée, V1 montre 94,3 lu : 1 à 1,5 point sous cette loi.

### 4.4 Étape 3 : le drapeau et l'inertie de l'hélice

{{R3}}

Pourquoi imposer l'angle plutôt que le drapeau automatique : il faut deux vitesses (4,6 et 27°/s) et le SDK n'en a qu'une. Trame à placer dans `TBM960_HELICE.xml`, **non essayée** :

```xml
<Component ID="HELICE_DRAPEAU">
  <UseTemplate Name="ASOBO_Update_Template">
    <UPDATE_FREQUENCY>20</UPDATE_FREQUENCY>
    <UPDATE_CODE>
      (L:TBM960_BETA, number) 1 &lt; if{ (A:GENERAL ENG COMBUSTION:1, Bool) if{ 11 } els{ 86.1 } (&gt;L:TBM960_BETA, number) (A:GENERAL ENG COMBUSTION:1, Bool) (&gt;L:TBM960_HORS_DRAPEAU, Bool) }
      (A:GENERAL ENG COMBUSTION:1, Bool) (A:TURB ENG N1:1, percent) 46.5 &gt; and if{ 1 (&gt;L:TBM960_HORS_DRAPEAU, Bool) }
      (A:GENERAL ENG COMBUSTION:1, Bool) ! (A:TURB ENG N1:1, percent) 52 &lt; and if{ 0 (&gt;L:TBM960_HORS_DRAPEAU, Bool) }
      (L:TBM960_HORS_DRAPEAU, Bool) (L:TBM960_GND_FEATHER, Bool) ! and
      if{ (L:TBM960_BETA, number) 4.6 20 / - 11 max (&gt;L:TBM960_BETA, number) }
      els{ (L:TBM960_BETA, number) (A:PROP BETA:1, degrees) max 27 20 / + 86.1 min (&gt;L:TBM960_BETA, number) }
      (L:TBM960_BETA, number) 11 &gt; (&gt;A:PROP BETA FORCED ACTIVE:1, Bool)
      (L:TBM960_BETA, number) (&gt;A:PROP BETA FORCED POSITION:1, degrees)
    </UPDATE_CODE>
  </UseTemplate>
</Component>
```

- La valeur 11 doit rester un degré au moins au-dessus de `minimum_on_ground_beta`, pour rendre la main sans à-coup.
- `ANIM_LAG` 100 du calage dessiné : suffisant pour 27°/s si la clé est une vitesse en images par seconde. [E] À vérifier à l'œil.
- L'inertie se règle ici et pas avant : ses cibles supposent l'hélice en drapeau. Régler `propeller_moi` et [[power_absorbed_cf]] ensemble, d'abord sur le lancer au démarreur, puis sur l'arrêt : hélice immobile 40 à 41 s après la coupure. Ensuite seulement, essayer `prop_mod_use_absorbed_torque=1` : à 0, le couple absorbé du modèle moderne n'est pas renvoyé au moteur. [D SDK]

**Solution de repli** : drapeau automatique. `prop_auto_feathering_available=1`, `min_n1_for_autofeather_armed=50`, `max_pct_torque_for_autofeather_actuated=46.5`, `feathering_prop_pitch_rate=27` ; dans `systems.cfg`, `circuit.14 = Name:CircuitDrapeauAuto #Type:CIRCUIT_AUTO_FEATHER #ConsumerCfg:ConsoLegere` et `line.17 = Name:LigneDrapeauAuto #Connection:BusPrincipal,CircuitDrapeauAuto` ; armer par `TOGGLE_AUTOFEATHER_ARM`. La sortie serait alors trop rapide.

### 4.5 Étape 4 : petit pas au sol et inversion

{{R4}}

`min_flight_beta_throttle_pos` reste à 0 : au-dessus, le ralenti en vol passerait sous 19,5°. L'allongement 3,6 vaut 4,5 × 4 ÷ 5 : même surface de pales qu'avec cinq.

### 4.6 Étape 5 : GND FEATHER et sécurité des capots

{{R5}}

Np attendu : à Ng 58, l'hélice en drapeau absorbe 24 % de couple à 370 tr/min. [E] Le manuel demande d'attendre moins de 400 : les deux concordent.

### 4.7 Étape 6 : effets

{{R6}}

Centres des bouches d'échappement, calculés sur le tracé de nos tubes, ±5 cm, repère du modèle (origine sur l'axe de l'hélice, x positif du côté gauche, z vers l'avant) :

| Nœud à créer | x (m) | y (m) | z (m) | Direction des gaz |
|---|---|---|---|---|
| FX_ECH_G | +0,66 | 0,00 | −0,74 | vers l'arrière, 26° vers l'extérieur |
| FX_ECH_D | −0,64 | −0,01 | −0,81 | vers l'arrière, 20° vers l'extérieur |

### 4.8 Étape 7 : sons

{{R7}}

Ordre utile : `Starter` (0 à 32 s), `CombustionStart` (à 10 s), `JetWhine` suivi de `TURB ENG N1`, `Propeller` suivi de `PROP RPM` et `PROP BETA` (hélice en drapeau : 5 à 8 dB de moins entre 250 et 1 000 Hz), `Shutdown`. Il faut un projet Wwise et des enregistrements dont les droits sont acquis.

### 4.9 Étapes 8 et 9

- **8. Contrôle visuel.** Garder le seuil de 20 tr/min. Regarder le passage d'une version à l'autre à l'arrêt (≈ 25 s après la coupure), l'ombre, l'option « Disable Motion Blur » du matériau.
- **9. Programme EPECS (WASM), niveau « study level ».** Boucle de couple qui écrit `TURB ENG COMMANDED N1` : plus besoin des tables. Abandon automatique (pas de flamme 13 s après l'injection, Ng figé, ITT > 945 °C) puis 30 s de ventilation [D] p. 757. Secours NP 2000 MAX. Protections. Drapeau et GND FEATHER repris du 4.4.

## 5. Ce qui reste inconnu

1. L'effet réel de chaque réglage : rien n'a tourné dans le simulateur.
2. Ce qui déclenche l'allumage dans le simulateur : la documentation ne donne pas de seuil de Ng.
3. L'angle de `PROP BETA` moteur coupé, au chargement.
4. L'unité du levier de condition et de la manette dans les tables 2D et 3D.
5. L'angle vrai au ralenti sol, mieux qu'à ±5°.
6. L'inversion : régime, couple et vitesse de passage, jamais filmés sur un afficheur.
7. GND FEATHER : vitesse de mise en drapeau et régime stable, non filmés.
8. Les ralentis selon l'altitude et la température (le manuel dit seulement 55 à 63 % au sol).
9. Ng en croisière haute : la version « altitude » repose sur un prolongement.
10. La température de l'air sur V1 (7 °C supposés d'après l'ITT) et sur V4.
11. Le temps de réponse à une avance brutale de la manette : le pilote de V1 avance en 13 s. La loi de couple n'est pas vérifiée dans ce cas.
12. L'effet stroboscopique : aucune des pages du SDK lues n'en parle.
13. Ce qui limite vraiment le moteur à 28 000 ft : Ng ou ITT.

## 6. Fichiers et sources

| Fichier | Contenu |
|---|---|
| `faits_helice_moteur.json` | toutes les séries mesurées (roulage, vol, angles et sons compris), les tables proposées, la liste des réglages |
| `../recherche/helice_moteur/images/` | 43 planches ; le nom dit la vidéo et la seconde |
| `../recherche/helice_moteur/resume_collegue_17h52.txt` | relevés bruts |
| `../recherche/helice_moteur/sdk/` | pages du SDK enregistrées ; `variables_ecriture.txt` : variables moteur modifiables ou non |
| `../recherche/helice_moteur/scripts/` | `calculs.py json` puis `rediger.py` refont ces deux fichiers à partir des relevés et de `modele.md` ; `bemt.py` calcule les angles |

- Manuel d'information pilote TBM 960, DMMPIPYEE0EN, édition 0.
- EASA moteur IM.E.008 : https://www.easa.europa.eu/en/downloads/7787/en ; hélice : https://www.easa.europa.eu/en/downloads/22165/en
- AOPA, juin 2022 : https://www.aopa.org/news-and-media/all-news/2022/june/pilot/tbm-960-takes-off ; constructeur : https://tbm.aero/page/tbm960
- SDK, `engines.cfg` : https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/engines.cfg/
- SDK, compléments : https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/engines/engines.cfg-additional-information/
- SDK, variables moteur : https://docs.flightsimulator.com/msfs2024/retail/programming-apis/simvars/aircraft-simvars/aircraft-engine-variables/
- SDK, hélices : https://docs.flightsimulator.com/msfs2024/retail/models-and-textures/modeling/aircraft/airframe/propellers-turbines-and-blades/
