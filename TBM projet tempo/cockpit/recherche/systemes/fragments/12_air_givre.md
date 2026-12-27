### 2.5 Prélèvement d'air, pressurisation, climatisation

**Schéma en mots** [D 824-838]
- Trois sous-systèmes : prélèvement moteur (EBAS), pressurisation (CPCS), température à deux zones (TCS).
- **EBAS.** Prise P2.5 du compresseur par la vanne FCSOV. Si le débit ne suffit pas, la vanne SOV ouvre la prise P3, et l'éjecteur BEV mélange les deux. Un échangeur et une vanne (TMV) règlent la température. Ventilateur de sol derrière l'échangeur.
- **CPCS.** Un calculateur d'air de cabine commande deux vannes de décharge (OFV). Une soupape (NPRV) évite la dépression. Alimentation double : ESS BUS 2 et BUS 2.
- **TCS.** Chauffage : air de prélèvement mélangé à l'air de cabine, puis réparti entre poste, cabine et désembuage. Froid : deux circuits frigorifiques séparés, poste et cabine, chacun avec son ventilateur à vitesse variable.
- Commandes : panneaux PRESSURIZATION et ECS à droite du volant gauche ; écran tactile au-dessus de la table de cabine.

**États**

| Commande | Position | Effet | Page |
|---|---|---|---|
| BLEED | AUTO | air et pressurisation automatiques, moteur en marche | 829 |
| BLEED | OFF/RST | pas d'air, PRESSU OFF ; sert aussi à réarmer. Un cran bloque le passage par erreur | 829, 831 |
| FAN | OFF | ventilateurs et froid arrêtés ; l'écran de cabine affiche « PILOT IN CONTROL » | 833 |
| FAN | AUTO ou vitesse choisie | le calculateur règle la vitesse | 833 |
| CABIN CTRL | appui | réglages du poste imposés à la cabine ; second appui : rendu aux passagers | 834 |
| DEFOG | ON (vert) | air vers les vitres ; coupure seule après 10 min | 331, 363, 834 |
| DUMP | NORM sous garde, ou appui | ouvre les vannes de décharge | 832 |
| EMERGENCY RAM AIR | poussé, ou tiré | air extérieur ; à tirer quand la pression de cabine est tombée | 135, 154 |

**Automatismes**
- Altitude de cabine calculée tout le vol à partir de l'altitude et de la vitesse verticale de l'avion [D 830].
- En descente, la cabine vise l'altitude du terrain (LFE). Elle l'atteint à 1 500 ft du sol et la garde jusqu'à l'atterrissage [D 830].
- LFE vient de la destination du plan de vol, ou d'une saisie à la main sur l'écran tactile [D 345, 830].
- Au sol : dépressurisation par les contacteurs de train [D 832].
- Perte du calcul : altitude cabine fixe de 9 800 ft, PRESSU BACKUP [D 831].
- DUMP ne peut pas faire monter la cabine au-dessus de 14 300 ft : les vannes se referment seules [D 832].
- Cadran moteur : « P2.5 HI » au-dessus de 7 lb/min, « P3 » si la vanne P3 est ouverte. Le FADEC peut alors baisser le couple [D 828].
- Ventilateur de sol : marche jusqu'au décollage si BLEED est sur AUTO et la génératrice principale reliée [D 829].

**Altitude de cabine** [M, courbe vectorielle de la page 418, ± 50 ft avion et ± 30 ft cabine]

| Avion | FL33 | FL65 | FL145 | FL270 | FL310 |
|---|---|---|---|---|---|
| Cabine, courbe basse | 0 ft | 1 200 ft | 3 800 ft | 7 930 ft | 9 800 ft |
| Pression différentielle [E, atmosphère standard] | — | 2,5 psi | 4,3 psi | 5,95 psi | 6,0 psi |

Courbe haute : 8 000 ft au FL80-95, 9 625 au FL305, 9 800 au FL310. La courbe basse est un programme, pas la limite de 6,2 psi [E]. Recoupement : un essai en vol publié lit aussi 9 800 ft au FL310 [W AOPA juin 2022].

**Seuils** : 6,2 psi au plus en utilisation [D 63] ; alarme CABIN DIFF PRESS à 6,4 psi ± 0,2 [D 156, 831] ; alarme CABIN ALTITUDE à 10 000 ft [D 831] ; masques passagers entre 13 000 et 14 000 ft [D 841] ; DUMP bloqué à 14 300 ft [D 832].

**Messages**

{{CAS:pressurisation}}

**Pannes et gestes**

{{PANNES:pressurisation}}

**Origine.** Gestion numérique liée au FADEC : manuel du 960 [D 828]. Écran de température en cabine : nouveau sur le 960 [W AOPA 2022]. Le reste : [E].

**Inconnu.** Débit d'air normal, taux de fuite, vitesse de montée de la cabine, plage du bouton TEMP.

{{CLASSE:air}}

### 2.6 Dégivrage et séparateur inertiel

**Schéma en mots** [D 760, 858, 862-866]
- Un détecteur de givre, simple aide. Un panneau DE ICE SYSTEM en bas à gauche du tableau.
- **Boudins** (AIRFRAME) : air du moteur pour gonfler, dépression pour plaquer. La dépression vient d'un éjecteur à air comprimé ; un contacteur la surveille.
- **Hélice** (PROP) : résistances au pied des pales, zones intérieures et extérieures en alternance.
- **Pare-brise** (WINDSHIELD) : résistances, deux calculateurs, deux sondes par vitre.
- **Pitots et palette de décrochage** : réchauffage électrique, interrupteur à part, utilisé même sans givre.
- **Séparateur inertiel** (INERT SEP) : deux volets dans l'entrée d'air, moteur électrique. L'air tourne brusquement, les particules sortent dessous.
- **Phare d'aile** (ICE LIGHT) pour voir le bord d'attaque gauche.

**États du mode** [D 862, 863]

| Mode | Givre vu | Résultat |
|---|---|---|
| AUTO (bleu) | non | tout est arrêté |
| AUTO | oui | tout s'allume en bleu, ICE DETECTED |
| Appui → MAN (vert) | — | tout s'allume en vert, puis chaque bouton agit seul |
| MAN, 60 s sans givre | non | NO ICE DETECTED ; un appui remet AUTO et tout s'éteint |
| Détecteur en panne | — | ICE DETECTION FAIL ; le pilote passe en MAN |
| Carte du panneau en panne | — | ICE DETECTION FAIL ; passage seul en MAN, protections forcées en marche jusqu'à la fin du vol [D 251, 864] |

**Automatismes**
- Boudins : cycle de 67 s en deux gonflages. D'abord milieu et bout d'aile ; ensuite stabilisateurs, cornes de profondeur, dérive et emplanture d'aile [D 864].
- Hélice : cycle de 180 s. Attendre 90 s pour contrôler les deux zones [D 344, 864].
- Pare-brise : coupé à 45 °C, rallumé sous 30 °C. Sonde 1 en panne : coupure définitive à 56 °C, réarmement OFF puis ON [D 865].
- Séparateur : environ 40 s de course. INERT SEP ON en butée. INERT SEP FAIL après 50 s [D 760]. En AUTO avec givre, impossible de le rentrer [D 760].
- Séparateur sorti : le couple maximal baisse, l'arc vert du cadran raccourcit, l'automanette passe en croisière MXCR [D 350, 771].

**Seuils de vol en givre** [D 381-385] : vitesses minimales sous 6 579 lb / au-dessus : volets UP 130 / 135, TO 110 / 115, LDG 90 / 95 KIAS. Décrochage augmenté de 20, 15 et 10 kt. Montée -10 %, croisière -10 %, distance d'atterrissage +20 %. INERT SEP gardé tant que la glace dépasse 15 mm.

{{TEMPS:givre}}

**Messages**

{{CAS:givre}}

INERT SEP ON et INERT SEP FAIL sont classés avec le moteur (2.3).

**Pannes et gestes**

{{PANNES:givre}}

**Origine.** Mise en marche automatique : arrivée avec le TBM 940 en 2019 [W Daher 2019], reprise sur le 960 [D 862]. **Pas présente sur 850, 900 et 930 d'origine** [E].

**Inconnu.** Place et type du détecteur, ampères des boudins, de l'hélice et du pare-brise. Sur le 940, c'est une sonde vibrante sur la dérive [W AOPA octobre 2019] ; sans doute pareil ici [E].

{{CLASSE:givre}}

