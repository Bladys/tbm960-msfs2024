### 2.7 Train, freins, direction

**Schéma en mots** [D 722-736]
- Trois jambes rentrantes, une roue chacune, vérins hydrauliques avec verrou en haut et en bas.
- Un groupe électrohydraulique avec réservoir. Le levier commande un sélecteur électrique, qui commande le groupe.
- Une pompe à main avec réservoir auxiliaire et un sélecteur « bypass », sous une trappe du plancher, derrière le pupitre.
- Trappes entraînées par le train lui-même.
- Roue avant dirigée par les palonniers, à travers une bielle à ressort. Débranchée train rentré.
- Freins à disque sur les roues principales. Un maître-cylindre par pédale. Un autre, avec servomoteur, pour HomeSafe.

**États**

| Situation | Trois vertes | GEAR UNSAFE (voyant et message) | Ambre du levier | Page |
|---|---|---|---|---|
| Verrouillé bas | allumées | éteint | éteint | 723 |
| En mouvement normal | éteintes, ou clignotement irrégulier | éteint : allumé, il signale une anomalie | clignote quand la pompe tourne | 353, 367, 723 |
| Verrouillé haut | éteintes | éteint | éteint | 209, 353 |
| Bloqué | 0 à 3 | reste allumé | peut clignoter sans fin | 209, 210 |
| CHECK DOWN tenu | clignotent à 16 Hz si verrouillé | — | — | 723 |
| LIGHT TEST tenu | toutes les lampes à 1 Hz | 1 Hz | 1 Hz | 723 |

**Automatismes**
- Un contacteur sur chaque jambe principale empêche de rentrer le train au sol [D 727].
- Voix « Landing gear » au-dessus de 800 ft, « Check gear » en dessous, si la manette est près d'IDLE ou les volets près de LDG, train pas verrouillé [D 621, 727].
- Le message PARK BRAKE suit le bouton, pas la pression : il ne prouve pas que l'avion est freiné [D 332, 733].

**Seuils**

| Grandeur | Valeur | Page |
|---|---|---|
| Vitesse maximale : sortie, rentrée, secours, train sorti | 178, 150, 150, 178 KIAS | 38 |
| Pompe à main | jusqu'à 110 coups, puis elle durcit | 211, 728 |
| Braquage de la roue avant | ± 20° au palonnier (la figure dit 19°) ; 28° avec frein différentiel | 730-732 |
| Diamètre de virage | 24,0 m, ou 20,5 m avec freins | 731, 732 |
| Pneus | avant 98 psi, principaux 135 psi (page 910) ; plaquettes : 94 et 130 psi | 86, 910 |
| Amortisseurs | avant 87 psi, principaux 160 psi | 910 |

**Frein de parc** : appuyer sur les pédales, puis tourner le bouton. Même geste pour serrer et desserrer. Sans pédales, pas de freinage au serrage, et risque d'abîmer la vanne au desserrage [D 733].

**Messages**

{{CAS:train}}

**Pannes et gestes**

{{PANNES:train}}

Train sorti en secours : montée réduite de 50 %, ne pas entrer en givre, rester sous 178 KIAS [D 211, 212].

**Origine.** Hérité des TBM précédents [E]. Propre à HomeSafe : le servomoteur de frein [D 733].

**Inconnu.** Temps de sortie et de rentrée, pression hydraulique normale.

{{CLASSE:train}}

{{CLASSE:freins}}

### 2.8 Volets

**Schéma en mots** [D 612-616] : volets à fente, de grande envergure, un seul axe. Un moteur électrique sous le plancher entraîne quatre vérins à vis par des arbres. Trois positions : UP 0°, TO 10°, LDG 34°. Une surveillance coupe le moteur si les deux côtés diffèrent.

**États** : en position ; en mouvement ; bloqué par dissymétrie (FLAPS ASYM) ; bloqué sans message.

**Seuils** : 178 KIAS en TO, 122 KIAS en LDG [D 38] ; interdits au-dessus de 15 000 ft [D 59].

**Messages**

{{CAS:volets}}

**Pannes et gestes**

{{PANNES:volets}}

**Origine.** Mêmes trois positions sur les TBM précédents [E]. **Inconnu** : temps de sortie. Le manuel dit seulement que la course est lente [D 405].

{{CLASSE:volets}}

### 2.9 Commandes de vol, trims, décrochage

**Schéma en mots** [D 692-716]
- Roulis : volants → bielles → câbles → ailerons et spoilers liés. Le spoiler monte avec l'aileron levé.
- Tangage : bielles vers les deux gouvernes de profondeur. Un ressort pousse à piquer. Un anti-tab automatique (rapport 0,3) sert aussi de trim.
- Lacet : câbles et bielle. Palonniers réglables sur six positions.
- Un ressort lie lacet et roulis : pousser une pédale fait tourner le volant, et l'inverse.

**Trims**

| Axe | Commande | Moteur | Disjoncteur | Repère de décollage | Page |
|---|---|---|---|---|---|
| Profondeur | molette du pupitre ; bascule du volant | servomoteur sous le pupitre | AP SERVOS | plage verte, 12 à 37 % | 345, 701 |
| Roulis | bascule du pupitre | dans l'aileron gauche | AIL TRIM | neutre | 345, 692 |
| Lacet | bascule du volant (Y L / Y R) | dans la gouverne | RUD TRIM | plage verte | 345, 711 |

**Interrupteur AP/TRIMS, trois positions** [D 162, 163, 234, 341]

| Position | Pilote automatique | Trim de profondeur électrique | Trims de roulis et de lacet |
|---|---|---|---|
| ON | oui | oui | oui |
| AP OFF | non | non, molette seulement | oui |
| OFF | non | non, molette seulement | non |

AP/TRIM DISC tenu : les trois trims sont coupés, le pilote automatique, l'amortisseur de lacet et l'automanette se débrayent [D 163].

**Décrochage** [D 701, 868] : palette chauffée sur l'aile droite. Voix « Stall / Stall » et vibreur au moins 5 kt avant le décrochage. Vitesses : points S1 à S4 du chapitre 9.

**Seuils** : VA 158 KIAS, VMO 266 KIAS [D 38]. Facteurs de charge : lisse -1,5 à +3,8 (sous 6 579 lb) ou +3,5 ; volets sortis 0 à +2 [D 50]. Glissade 30 s au plus [D 42]. Vent de travers démontré : 20 kt [D 405].

**Pannes et gestes**

{{PANNES:commandes de vol}}

**Origine.** Hérité [E]. L'interrupteur à trois positions et l'automanette liée viennent des versions G3000 [E].

**Inconnu.** Vitesse des moteurs de trim, efforts, courbe de retour.

{{CLASSE:commandes}}

### 2.10 Oxygène

**Schéma en mots** [D 840-850]
- Une bouteille composite de 1 425 l dans le carénage de l'aile droite, hors pression. Robinet à main, manomètre, détendeur, disque de sûreté, contact de robinet fermé.
- Interrupteur OXYGEN : alimente les deux masques d'équipage. PASSENGER OXYGEN sous garde : alimente les quatre masques passagers, si OXYGEN est sur ON.
- Une valve altimétrique ouvre seule les boîtiers passagers.
- Masques d'équipage derrière les sièges, croisés : celui du pilote est à droite, celui du passager avant à gauche.
- Pression affichée sur le MFD.

**États**

| Commande | Position | Effet |
|---|---|---|
| Robinet de bouteille | fermé | O2 CYL CLOSED, vol interdit [D 157] |
| OXYGEN | OFF / ON | masques d'équipage coupés / alimentés |
| PASSENGER OXYGEN | STBY | sortie seule entre 13 000 et 14 000 ft de cabine, si OXYGEN est sur ON |
| PASSENGER OXYGEN | DEPLOY | sortie tout de suite, si OXYGEN est sur ON |
| Masque d'équipage | N, 100 %, EMERGENCY | mélange ; pur ; pur sous pression |
| MICRO/MASK | MICRO, MASK | micro du casque ou du masque |

**Seuils** [D 840, 841] : 1 850 psi au plus à 21 °C, 217 psi au moins. Détendu à 64-85 psi. Soupape à 116 psi. Disque à 2 500-2 775 psi.

**Autonomie, bouteille pleine, en minutes** [D 333]

| Occupants | 1 pilote | + 1 | + 2 | + 3 | + 4 |
|---|---|---|---|---|---|
| Un pilote | 226 | 162 | 127 | 104 | 88 |
| Deux aux places avant | 113 | 94 | 81 | 71 | 65 |

Débits déduits [E] : 5,6 l/min par masque avant en N, 2,2 l/min par passager, pour 1 258 l utilisables.

Pression minimale au départ à 21 °C [D 847-850] : 597 psi pour un pilote, 1 056 avec quatre passagers, 965 pour deux aux places avant, 1 418 avec quatre passagers.

**Messages**

{{CAS:oxygène}}

**Pannes et gestes**

{{PANNES:oxygène}}

**Origine.** Hérité [E].

{{CLASSE:oxygene}}

### 2.11 Données air et instrument de secours

**Schéma en mots** [D 852-860]

| Source | Alimente |
|---|---|
| Pitot gauche | ADC 1 et instrument de secours |
| Pitot droit | ADC 2 |
| Statique 1 (deux prises, arrière du fuselage) | ADC 1 et instrument de secours |
| Statique 2 (deux prises) | ADC 2 |
| ALTERNATE STATIC SOURCE tirée (prise dans le fuselage arrière) | l'instrument de secours seul, pas les ADC |

- MD302 : assiette, vitesse, altitude, cap. Alimenté par ESS BUS 2, avec sa batterie d'une heure [D 151]. Sans courant, il s'éteint seul en 60 s, ou par appui de 2 s [D 376].
- Deux centrales d'attitude : AHRS 1 sur ESS BUS 2, AHRS 2 sur BUS 1 [D 799-802].

**Pannes et gestes**

{{PANNES:données air}}

**Origine.** MD302 : présent sur le manuel du 960 [D]. Date d'arrivée dans la gamme : non établie.

{{CLASSE:air_data}}

### 2.12 Éclairage

**Extérieur** [D 808-812]

| Feu | Place | Commande |
|---|---|---|
| Atterrissage (2) | bord d'attaque des winglets | LDG |
| Roulage (2) | bord d'attaque des winglets | TAXI |
| Clignotement alterné (Pulselite) | phares d'atterrissage | PULSE, en option |
| Position et éclats (3) | deux winglets et cône de queue | NAV, STROBE |
| Reconnaissance (2) | winglets | automatique au sol |
| Bord d'attaque gauche | flanc gauche du fuselage | ICE LIGHT |

**Intérieur** [D 813-820]

| Éclairage | Commande | Barre |
|---|---|---|
| Panneaux et pupitre | rhéostat PANEL | BUS 2 |
| Liseuses : 2 avant, 6 arrière | toucher la lampe ; CABIN coupe tout ; écran de cabine | BUS 2 |
| Accès : 2 cabine, 2 soute | ACCESS ou écran de cabine | BATT BUS |
| Secours : 2 spots au plafond | rhéostat du plafond | BATT BUS |
| Disjoncteurs | CB LIGHT | non dit |

**Automatisme** : ACCESS se coupe après 3 min si le levier de coupure est baissé [D 813].

Feux dans les nuages ou le brouillard : ne pas utiliser les éclats [D 808].

**Origine.** Winglets depuis le TBM 900 [W, résumé de recherche].

{{CLASSE:eclairage}}

