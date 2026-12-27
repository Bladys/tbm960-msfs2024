## 2. Les systèmes, un par un

Chaque fiche suit le même ordre : schéma en mots, états, automatismes, seuils, voyants, messages, pannes, origine. La dernière ligne dit ce que MSFS sait faire.

Lecture de la colonne « moyen MSFS » des pannes [E] : **N** = moyen natif, **C** = réglage ou code de comportement (XML), **M** = module de calcul.

### 2.1 Électricité

**Schéma en mots** [D 792-806]
- Courant continu, 28 V. Quatre sources : génératrice-démarreur (MAIN), génératrice de secours (ST-BY), batterie au plomb, groupe de parc (prise à gauche du fuselage).
- Un coffret, l'EPS, en haut de la soute avant : barre principale, relais de chaque source, régulation, protections.
- Barre principale → BUS 1, 2, 3 et 4 directement, par fusibles. BUS 5 existe mais ne sert pas.
- Barre principale → interrupteur ESS BUS TIE → ESS BUS 1 et ESS BUS 2.
- Batterie → BATT BUS, sans passer par la barre principale. Seul le levier de coupure l'isole.
- Le retour d'état vient de l'avionique : volts et ampères sur le MFD.

**États** [D 794 pour les six premières lignes, 798 et 808 pour les autres]

| Levier de coupure | SOURCE | GENERATOR | ESS BUS TIE | BATT BUS | ESS BUS 1 et 2 | BUS 1 à 4 |
|---|---|---|---|---|---|---|
| levé | BATT | OFF | NORM | batterie | batterie | batterie |
| levé | BATT | MAIN | NORM | MAIN, batterie en tampon | MAIN, batterie en tampon | MAIN, batterie en tampon |
| levé | BATT | ST-BY | NORM | ST-BY, batterie en tampon | ST-BY, batterie en tampon | ST-BY, batterie en tampon |
| levé | OFF | MAIN | NORM | MAIN | MAIN | MAIN |
| levé | OFF | ST-BY | NORM | ST-BY | ST-BY | ST-BY |
| levé | BATT | OFF | **EMER** | batterie | batterie | **rien** |
| levé | GPU | sans effet : aucune génératrice ne débite | NORM | parc et batterie ensemble | parc et batterie | parc et batterie |
| baissé | ramené sur OFF | ramené sur OFF | — | **rien** | rien | rien |

**Automatismes**
- Levier levé et SOURCE sur OFF : le coffret fait son essai interne. En cas de défaut, « EPS – Service required » s'affiche sur l'écran tactile, pas dans les messages CAS [D 792].
- MAIN ne débite qu'une fois le démarrage fini. Le message MAIN GEN s'éteint juste après STARTER [D 339, 797]. Après un démarrage au groupe, il peut rester : monter Ng au-dessus de 70 % [D 339].
- ST-BY demande de tirer le sélecteur pour le déverrouiller [D 797].
- Protections contre la surtension et le court-circuit [D 807]. Réarmement : poussoirs RESET MAIN et RESET ST-BY ; SOURCE sur OFF puis BATT ; SOURCE sur OFF puis GPU [D 808].
- Les deux génératrices perdues : la batterie peut encore tout nourrir. ESS BUS TIE sur EMER ne garde que l'essentiel. On peut revenir un moment sur NORM [D 807].

**Seuils**

| Grandeur | Valeur | Page |
|---|---|---|
| Groupe de parc | 27,5 à 28,5 V régulés ; 800 A au moins, 1 000 A au plus | 315, 798 |
| Lecture attendue au groupe | 28 V ± 0,5 | 330 |
| Batterie avant démarrage | plus de 24,5 V, sinon groupe de parc. Groupe conseillé après 3 h sous -10 °C | 314, 330 |
| Charge de MAIN au sol | moins de 200 A | 341, 797 |
| Essai de ST-BY | charge de MAIN sous 80 A avant de passer sur ST-BY ; si moins de 27 V après 10 s, RESET ST-BY | 341, 342 |
| Charge de ST-BY en vol | moins de 100 A | 230 |
| Batterie en charge au sol | plus de 50 A : ne pas décoller | 228, 349 |
| Tension à surveiller | moins de 26 V | 231 |

{{TEMPS:électricité}}

**Messages**

{{CAS:électricité}}

**Pannes et gestes**

{{PANNES:électricité}}

Délestage à la main, deux génératrices perdues et givre ou nuages [D 233, 234]. Tirer PFD 2, ADC 2, TAS, DATA LINK, XPDR 2. Puis : DE ICE sur MAN, ICE LIGHT, AIRFRAME, PROP et WINDSHIELD OFF, INERT SEP au besoin, TAXI/LDG, PULSE et STROBE OFF, BLEED OFF/RST, FAN OFF, AUX BP OFF, FUEL SEL MAN, AP/TRIMS OFF, CABIN et ACCESS OFF. En givre : PITOT et WINDSHIELD ON. S'il reste du temps : tirer AIR COND.

À garder sur ST-BY [D 230, 231] : pilote automatique, dégivrage, STROBE et NAV, éclairage de secours, VHF 1, NAV/GPS 1, BLEED, phares d'atterrissage en courte finale.

**Origine.** Architecture proche de celle des 900 et 930 [E]. Propre au 960 [D] : les deux disjoncteurs FADEC, sur deux barres différentes (voie A sur ESS BUS 1, voie B sur BUS 2).

**Inconnu.** Capacité de la batterie, courant nominal des génératrices, calibre des disjoncteurs, ampères par équipement : absents du manuel. Il faudra les estimer.

{{CLASSE:elec}}

### 2.2 Carburant

**Schéma en mots** [D 776-785]
- Deux réservoirs d'aile. Dans chacun : trois jauges, un détecteur de bas niveau sur la jauge côté emplanture, deux purges, une mise à l'air, une crépine.
- Réservoirs → bloc carburant : robinet d'arrêt, sélecteur, filtre avec dérivation et témoin de colmatage, purge.
- Bloc → pompe électrique (AUX BP) → pompe mécanique → régulateur (FCU) : pompe basse pression, réchauffeur par l'huile, filtre moteur, pompe haute pression, dosage → répartiteur → injecteurs.
- Le sélecteur du pupitre est lié au bloc par une commande mécanique. Il tourne donc aussi quand l'automatisme change de réservoir.

**États**

| Organe | Positions | Effet | Page |
|---|---|---|---|
| FUEL TANK SELECTOR | L → R → OFF, dans le sens des aiguilles d'une montre | R vers OFF : tirer puis tourner | 781 |
| FUEL SEL | AUTO (bleu), MAN (vert) | AUTO : le séquenceur choisit | 783 |
| SHIFT | appui | change de réservoir et relance la séquence | 784 |
| AUX BP | OFF, AUTO, ON | AUTO : marche si la pression baisse après la pompe mécanique | 784 |

**Automatismes** [D 783, 784]
- Au sol : changement toutes les 1 min 15 s. En vol : toutes les 5 min.
- Premier FUEL LOW : passage immédiat sur l'autre réservoir, jusqu'au second.
- FUEL LOW L-R : changement toutes les 1 min 15 s.
- Ordre pas exécuté en 12 s : AUTO SEL. Même message si FUEL SEL est sur MAN ou le sélecteur sur OFF.
- Filtre moteur colmaté : il est contourné, le débit continue sans filtrage [D 787].

**Seuils** : 2 × 150,5 USG ; 292 USG utilisables ; bas niveau à 9 USG utilisables ; écart maximal 15 USG [D 41, 785, 786]. Pression basse : 10 psi ± 2 [D 785].

{{TEMPS:carburant}}

**Messages**

{{CAS:carburant}}

**Pannes et gestes**

{{PANNES:carburant}}

**Origine.** Séquenceur et pompe : hérités des TBM plus anciens [E]. Le FCU électronique est propre au moteur du 960 [D 761].

{{CLASSE:carburant}}

