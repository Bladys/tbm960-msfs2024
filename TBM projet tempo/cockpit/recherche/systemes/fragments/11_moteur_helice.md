### 2.3 Moteur et régulation (EPECS, FADEC)

**Schéma en mots** [D 738-762]
- PT6E-66XT, turbine libre. Quatre étages axiaux et un centrifuge, chambre, turbine du générateur, deux étages de turbine de puissance qui tournent en sens inverse, réducteur. 895 SHP (667 kW) à 1 925 tr/min.
- Un FADEC à deux voies, A et B, dans la soute avant. Une seule commande à la fois ; l'autre reprend en cas de défaut.
- Entrées : position de la manette, Np, Ng, ITT, couple, pas de l'hélice, vitesse et altitude données par l'avionique.
- Sorties : débit de carburant (FCU), pas de l'hélice (PCU), bougies, démarreur (à travers le coffret électrique).
- Moteur en marche, le FADEC vit sur son propre alternateur. La fréquence de cet alternateur donne Ng. Sinon : ESS BUS 1 pour la voie A, BUS 2 pour la voie B.
- Boucles de calcul : couple à régime d'hélice de référence en puissance ; Ng au ralenti, pendant les accélérations, en reverse et en mode dégradé.

**Manette** [D 745, 746, 369]

| Zone | Comportement |
|---|---|
| IDLE au sol | ralenti sol : Ng réduit. Réponse non linéaire, fine près du ralenti |
| IDLE en vol | ralenti vol : Ng et pas propres au vol. Passage au ralenti sol au toucher |
| IDLE → MAX en vol | réponse linéaire en puissance |
| IDLE → REV | gâchette levée. Le pas s'inverse et Np monte, 1 900 tr/min au plus [D 763] |

**Séquence de démarrage** [D 334-336, 339, 341]

| Moment | Ce que fait le FADEC | Ce que voit le pilote |
|---|---|---|
| STARTER sur ON 2 s, relâché | alimente le démarreur ; hélice en drapeau tant que l'huile manque de pression | STARTER (blanc), MAIN GEN (ambre), chrono et « STARTING » sur le cadran |
| Ng > 8 % | bougies, puis carburant | IGNITION (ambre) |
| 13 s au plus après le carburant | attend la flamme | ITT monte ; sinon ABORTING START |
| Ng > 45 % | coupe le démarreur | STARTER, puis aussitôt MAIN GEN, et AUX BP ON s'éteignent. Au groupe de parc, MAIN GEN attend SOURCE sur BATT [E] |
| Ng > 55 % | coupe les bougies | IGNITION s'éteint |
| Ralenti | stabilise | Ng ≈ 58,5 % en ISA au niveau de la mer, 55 à 63 % selon les conditions |

La manette doit être sur IDLE, sinon SET PWR TO IDLE. Ralenti tenu 2 min après le démarrage.

**Arrêts de démarrage** [D 335-338, 757, 758]

| Cause | Qui | Suite |
|---|---|---|
| pas de flamme 13 s après le carburant, Ng figé, ITT > 945 °C | FADEC, au sol seulement | ventilation automatique de 30 s |
| STARTER sur ABORT 2 s (ITT > 850 °C) | pilote, à tout moment | ventilation automatique de 30 s |
| ENGINE MODE sur OFF | pilote | pas de ventilation : la faire à la main |
| coupure par temps chaud | FADEC | ventilation de 15 s, impossible à interrompre |

Ventilation à la main : ENGINE MODE OFF, sélecteur OFF, menu « Engine Crank » de l'écran tactile, STARTER tenu 30 s au plus.

**Protections du FADEC** [D 742, 743, 765] : Ng trop haut ou trop bas (débit) ; couple (débit, puis Np à 2 000) ; Np (débit, puis drapeau) ; reverse non voulue en vol (drapeau) ; ITT au démarrage au sol ; pompage (débit). Elles sont indépendantes de celles de l'automanette. Message : ENG PROT ACTIVE.

**Modes dégradés** [D 743-745]

| Message | Le moteur | Au sol, après |
|---|---|---|
| FADEC FAULT | marche normalement | LMTD DISPATCH ou NO DISPATCH selon la panne |
| FADEC COM 1 CHL | marche normalement, une voie muette | idem |
| ENG OP DEGRADED | marche, conduite changée. Manette sur IDLE 2 s pour réveiller le mode couple dégradé ; IDLE → plein gaz en 10 s au moins | NO DISPATCH possible |
| NP 2000 MAX | Np à 2 000, couple limité à 96 % | ne pas décoller |
| THROTTLE FAIL | garde la dernière position valable de la manette | NO DISPATCH |
| FADEC FAIL | débit figé, ou arrêt du moteur | NO DISPATCH |
| FEATHER | hélice en drapeau, moteur au ralenti | — |

**Cadran unique (SEI)** [D 750-752] : un seul arc à la fois. Moteur coupé, démarrage, arrêt : ITT. Moteur en marche : TRQ. Ventilation à la main : NG. NG ou ITT prennent la place s'ils passent en ambre ou en rouge. Np toujours en chiffres. Huile en bas.

**Rallumage en vol** [D 126-128]
- Domaine [M, tracé de la page 126, ± 100 ft et ± 1 kt] : jusqu'à 15 000 ft de 61 à 200 KIAS, puis jusqu'à 20 000 ft de 150 à 200 KIAS.
- Le démarreur ne part pas si GENERATOR est sur ST-BY. BLEED sur OFF/RST. **Aucune protection d'ITT en vol.**

**Limites**

{{LIMITES:moteur}}

Certificat du moteur (EASA IM.E.008, édition 06) [D] : ITT 840 °C en continu, 850 au décollage, 1 000 au démarrage ; Ng 39 000 tr/min, 39 079 pendant 20 s ; Np 2 000 = 100 %, 2 200 en transitoire. Donc 100 % Ng = 37 500 tr/min [E, 39 000 / 1,04].

{{TEMPS:moteur}}

**Messages**

{{CAS:moteur}}

**Pannes et gestes**

{{PANNES:moteur}}

**Repères pour le réglage** [E, calcul] : 100 % de couple = 2 442 lb·ft à 1 925 tr/min. Consommation selon l'altitude : chapitre 9.3.

**Origine.** Propre au 960 : PT6E-66XT, régulation numérique à deux voies, démarrage automatique, manette sans grille [D EASA ; W AOPA 2022]. Le 940 a un PT6A-66D [W Daher 2019] et un levier unique à grille en H, qui fait aussi la coupure. Son démarrage est à la main : attendre Ng 13 %, puis avancer le levier [W AOPA octobre 2019]. Le 900 garde aussi un levier de puissance de secours, à la main [W, chapitre 13.3] ; le manuel du 960 n'en cite aucun. **Ne rien reprendre d'une procédure de démarrage de 850, 900, 910, 930 ou 940.**

**Inconnu.** Ng du ralenti sol et du ralenti vol selon l'altitude et la température, seuil de Ng qui met en drapeau à l'arrêt, courbe manette → couple.

{{CLASSE:moteur}}

### 2.4 Hélice

**Schéma en mots** [D 42, 762-765]
- Hartzell 5D31-NK366B1/86DB01B : cinq pales composites, diamètre 91 in (2,311 m), vitesse constante, drapeau complet, reverse.
- Le PCU envoie l'huile du moteur sous pression : elle pousse vers le petit pas et la reverse. Les masselottes poussent vers le grand pas et le drapeau. Sans huile, l'hélice va donc en drapeau.
- Un solénoïde indépendant peut aussi commander le drapeau.
- Deux capteurs lisent une couronne derrière l'hélice : ils donnent Np et le pas.

**États**

| État | Pas (station 30 in) | Np | Page |
|---|---|---|---|
| Arrêt au parking | drapeau, 86,1° | 0 | 42, 764 |
| Début du démarrage | drapeau jusqu'à la pression d'huile | monte lentement | 763 |
| Ralenti au sol | fixé par la manette, petit pas 19,5° | sous 1 925 | 42, 762 |
| En puissance | réglé par le PCU | tenu à 1 925 | 762 |
| Descente, faible puissance | fixé par la manette | peut tomber sous 1 925 | 762 |
| Reverse | jusqu'à -9,3° | 1 900 au plus | 42, 763 |
| Secours | réglé | 2 000, couple ≤ 96 % | 745 |
| GND FEATHER | drapeau, moteur au ralenti | tombe ; sous 400, on débranche le groupe | 339, 763 |

**Automatismes**
- GND FEATHER n'agit que si l'avion est au sol depuis 5 s, le moteur en marche, la manette sur IDLE depuis 5 s. Sortir la manette d'IDLE annule le drapeau [D 763]. Le servomoteur d'automanette s'embraye pour la tenir : FEATHER SECURED [D 764].
- Arrêt du moteur au sol : drapeau par le PCU et le solénoïde sous un seuil de Ng. En vol : par le PCU, puis par le solénoïde quelques secondes après [D 764, 765].
- Protections : pas trop faible avec manette en avant → drapeau ; survitesse → drapeau [D 765].

**Affichage de Np** : blanc hors de 1 905-1 955, vert dedans, jaune de 2 030 à 2 100 pendant moins de 20 s, rouge au-delà [D 71, 77].

**Messages**

{{CAS:hélice}}

**Pannes et gestes**

{{PANNES:hélice}}

**Origine.** Cinq pales depuis le TBM 900 [W, résumé de recherche]. Modèle composite à 1 925 tr/min annoncé avec le 960 [W AOPA 2022]. Le levier d'hélice séparé avait déjà disparu sur le 940 [W AOPA octobre 2019]. Propre au 960 : le FADEC tient le régime et le drapeau, sans position de levier pour cela [D 762-765].

{{CLASSE:helice}}

