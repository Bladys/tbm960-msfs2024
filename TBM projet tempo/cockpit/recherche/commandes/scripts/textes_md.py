# Textes fixes de faits_commandes.md (les tables et les comptes sont faits par ecrire_md.py)

TETE = """# Faits : commandes et témoins du poste du TBM 960

Domaine : l'inventaire complet des commandes et des témoins. Écrit le 23 décembre 2026.

Document de base : Pilot's Information Manual du TBM 960, P/N DMMPIPYEE0EN, Édition 0, Révision 04, 945 pages. Les numéros « page » sont ceux du fichier PDF.

Marques :
- [D] : document officiel, avec sa page.
- [M] : mesuré sur une figure du manuel, avec la précision.
- [E] : estimé. À vérifier sur photo.

Le même inventaire existe en données : `faits_commandes.json` (une ligne par élément, avec le numéro de page imprimé).

## 1. À retenir

- **{pieces} pièces** à prévoir sur la planche récente, en {lignes} lignes : {commandes} commandes, {temoins} témoins, {autres} autres pièces.
- **Dans le poste seul : {poste} pièces, dont {cmd_poste} commandes.** {anime_poste} de ces pièces bougent. Cabine : {cabine} pièces. Hors poste : {ext}.
- **Planche à construire : celle d'après la modification MOD70-0800-00.** C'est celle des avions à partir du numéro 1465 [D 307, 312, 328, 342, 375].
- **Disjoncteurs : 83 places**, 79 gravées. La figure en montre 67 montés. Il faut en monter {dis_monte} : 4 systèmes de série sont dessinés vides [E]. Aucun ampérage n'est écrit dans ce manuel.
- **{gardes} volets de protection** : ENGINE MODE, PASSENGER OXYGEN, MICRO/MASK, DUMP, GND FEATHER, ESS. BUS TIE.
- **Une seule manette moteur** : MAX, IDLE, REV, avec une gâchette à lever pour passer sous IDLE [D 746, 747].
- **Des pièces bougent sans la main du pilote** : la manette (automanette), le sélecteur de réservoir, le volant de trim, les volants et les palonniers (pilote automatique), le STARTER (ressort). Liste en partie 7.
- **Les deux volants sont en miroir.** Les trims sont toujours sur la corne extérieure [D 640, 648].
- **Le crash lever entraîne deux autres commandes** : baissé, il met SOURCE et GENERATOR sur OFF [D 808].
- **HomeSafe sort le train et les volets sans bouger les leviers.** Leur position peut donc être fausse [D 169, 883, 884].

## 2. Quelle planche construire

Deux planches existent selon la modification MOD70-0800-00.

| Planche | Figures | Avions d'après les checklists |
|---|---|---|
| Avant modification | 7.3.3, 7.3.4, 7.3.5, 7.3.17, 7.9.8 | jusqu'au numéro 1463 |
| **Après modification (960 récent)** | **7.3.6, 7.3.7, 7.3.8, 7.3.18, 7.9.9** | **à partir du numéro 1465** |

Le numéro 1464 n'est cité nulle part.

| Élément | Avant | Après |
|---|---|---|
| Bouton BARO du pilote | au centre, à gauche de l'AFCS | panneau latéral gauche, entre DISPLAY BACKUP et SEATS HTRS MASTER |
| Touche LVL | au-dessus de l'AFCS | touche carrée à gauche de l'AFCS, sous le micro LDR |
| Immatriculation | à droite | centrée au-dessus de l'AFCS |
| SEATS HTRS MASTER | levier ON / OFF | poussoir lumineux « OFF / ON » |
| CB LIGHT | levier ON / OFF | poussoir lumineux « OFF / ON » |
| Bouton du volant (corne intérieure) | Stormscope clear | CHECK… : coche la checklist électronique |
| Prise « Crew music » à droite | présente | absente |
| Essai TEST | sans ces deux voyants | essaie aussi les leds SEATS HTRS MASTER et CB LIGHT |

Le reste est pareil : panneau supérieur, console, disjoncteurs, train, dégivrage, pressurisation [D 618-652].

Deux autres modifications comptent :

| Modification | Effet dans le poste |
|---|---|
| MOD70-0753-00C | Message FEATHER SECURED : le servomoteur de l'automanette tient la manette sur IDLE [D 339, 764]. |
| MOD70-0793-25 | Avant elle, il faut arracher à deux mains l'habillage de l'issue pour atteindre la poignée [D 661, 663]. |
"""

LEGENDE = """Lecture des tables :
- « Rep. » : repère de la figure du manuel. « — » : pas de repère.
- Gravure entre parenthèses : rien n'est gravé, le nom est de nous.
- « ×6 » : six pièces identiques.
- [nouvelle planche] et [ancienne planche] : voir la partie 2. Sans mention : les deux.
- Contrôle fait : les 75 repères des clés de figures 7.3.2, 7.3.6, 7.3.7, 7.3.8 et 7.3.9 ont tous au moins une ligne ici.
"""

INTRO = {
    "1. Panneau supérieur et plafond": "Bandeau sous le haut du pare-brise, figure 7.3.2 (page 626). De gauche à droite : TEST, EXT LIGHTS, INT LIGHTS, ELECTRIC POWER, ENGINE / FUEL, AP/TRIMS, ELT. "
        "Derrière lui, au plafond : projecteurs, haut-parleurs, molette de secours, plafonniers, puis les deux plaques d'oxygène à droite de l'axe.",
    "2. Tableau gauche": "Figure 7.3.6 (page 640) pour la planche récente, 7.3.3 (page 628) pour l'ancienne.",
    "3. Tableau central": "Figure 7.3.7 (page 644) pour la planche récente, 7.3.4 (page 632) pour l'ancienne. "
        "Le manuel ne décrit pas le rôle de chaque touche de l'AFCS. Il renvoie au guide Garmin. Les rôles viennent donc du guide G1000 des TBM 850 et 900.",
    "4. Tableau droit": "Figure 7.3.8 (page 648) pour la planche récente, 7.3.5 (page 636) pour l'ancienne.",
    "5. Console centrale": "Figures 7.3.9 (page 652), 7.6.3 (747), 7.6.9 (764), 7.8.3 (782) et plaquette n° 6 (83).",
    "6. Panneau de disjoncteurs": "Figures 7.9.3 (page 803) et 7.3.10 (page 653). Panneau vertical sur le côté droit du poste. Ici, seulement l'interrupteur ESS. BUS TIE et sa garde. Les 83 places sont en partie 5.",
    "7. Volants": "Figures 7.3.6 (page 640) et 7.3.8 (page 648). Les deux volants sont en miroir : corne extérieure = trim, AP/TRIM DISC, CWS et PTT ; corne intérieure = CHECK…, IDENT, TIMER et COM 2.",
    "8. Palonniers": "Figures 7.3.6, 7.4.9 et 7.4.10. Freins en haut des pédales.",
    "9. Sièges, ceintures et masques": "Figures 7.3.18 à 7.3.23, 7.11.2 et 7.11.3. Aménagement compté : six places.",
    "10. Vitres à teinte réglable": "Figure 7.3.16 (page 664). Équipement en option. Le nombre de vitres n'est pas donné : 7 est notre estimation, un panneau par hublot de cabine de l'avion modélisé.",
    "11. Portes et issue (côté cabine)": "Figures 7.3.12 à 7.3.15 (pages 657 à 663) et plaquettes 18 à 26.",
    "12. Commandes de secours au plancher": "Figure 7.5.2 (page 729). Sous une trappe, derrière la console.",
    "13. Prises, extincteur et divers": "Prises : page 620. Extincteur : page 869.",
    "14. Cabine : éclairage et air": "Pages 813, 824, 833, 834 et 838.",
    "15. Hors poste": "Commandes que le pilote touche dehors, en soute ou en cabine arrière. À garder pour l'étape « study level ».",
}

DISJ = """## 5. Disjoncteurs, rangée par rangée

- Genre : à tirer (« pull-off ») [D 798]. Bouton enfoncé = en marche.
- **Ampérage : écrit nulle part dans ce manuel**, ni dans la table 7.9.2, ni sur les figures. Une recherche sur les TBM 850 à 940 n'a rien donné non plus. À lire sur photo.
- Place 1 = à gauche, côté nez [M, planche 7.3.8].
- Couleurs vues sur la planche 7.3.8 (image éclaircie, donc approchées) [M] : boutons noirs, écrous hexagonaux gris clair, fond gris foncé, garde d'ESS. BUS TIE rouge, bande verte au-dessus du bandeau. Un liseré suit le bord gauche : blanc en haut, vert au milieu, rouge en bas. Il semble marquer les barres essentielles, les barres BUS 1 à 3 et BATT BUS [E].
- x et y : en % du cadre de la figure 7.9.3, depuis son coin haut gauche [M ±1 %]. Le bandeau est au-dessus du cadre, donc y est négatif.
- Bilan des 83 places : {dis_monte} disjoncteurs à monter, {dis_vide} places vides (8 options gravées et 4 trous sans gravure).
- SHAKER, HOME SAFE, ICE DETEC et AOA sont dessinés vides. Mais le manuel décrit ces systèmes sans écrire « si installé » [D 701, 801, 802, 863, 884]. Il faut donc les monter [E].
- XPDR 2, TAS et RADIO ALTI sont dessinés montés, mais ce sont des options [D 800-802].
"""

DISJ_FIN = """Ailleurs dans l'avion : 12 disjoncteurs de la barre BUS 4, sur les cadres C13bis et C15 (cabine arrière), et deux en soute avant [D 149, 799, 805]. Ils sont dans le panneau 15. La barre BUS 5 ne sert pas [D 149].

Effet d'ESS. BUS TIE sur EMER : seules ESS BUS 1, ESS BUS 2 et BATT BUS restent alimentées [D 807].
"""

SUITE = """## 6. Position des commandes à chaque étape

Tiré des checklists [D 307, 312-316, 326-351, 375-376]. Case vide : pas de changement.

| Commande | Poste froid | Avant démarrage | Démarrage | Après démarrage | Avant roulage et alignement |
|---|---|---|---|---|---|
| PASSENGER OXYGEN | STBY |  |  |  |  |
| OXYGEN | OFF à l'arrêt, ON à la visite intérieure |  |  |  |  |
| EXT LIGHTS | tout OFF |  | STROBE ON |  | TAXI au roulage ; LDG, NAV et STROBE à l'alignement |
| INT LIGHTS | PANEL à fond à gauche, CABIN et ACCESS OFF |  |  |  |  |
| Crash lever | baissé | levé |  |  |  |
| SOURCE | OFF | BATT ou GPU |  | BATT si groupe de parc |  |
| GENERATOR | OFF après un arrêt | MAIN |  | ST-BY pour l'essai, puis MAIN |  |
| ENGINE MODE | OFF, gardé |  | RUN, gardé |  |  |
| IGNITION | AUTO (bleu) |  |  |  |  |
| AUX BP | OFF |  | AUTO |  |  |
| FUEL SEL | MAN (vert) | MAN (vert) |  | AUTO (bleu) |  |
| STARTER | OFF |  | ON 2 s, puis relâché |  |  |
| AP/TRIMS | OFF |  |  | ON |  |
| ELT | ARM/OFF |  |  |  |  |
| SEATS HTRS MASTER | OFF (blanc) |  |  | au choix |  |
| CB LIGHT | OFF (blanc) |  |  |  |  |
| DISPLAY BACKUP | mode normal |  | pressé (mode composite) | mode normal |  |
| MICRO/MASK | MICRO, gardé |  |  |  |  |
| DE ICE, touche de mode | AUTO (bleu) |  |  |  | essai sur MAN, puis AUTO |
| INERT SEP | OFF |  |  |  | ON au roulage |
| PITOT L/R & STALL HTR | OFF |  |  |  | ON à l'alignement |
| Levier de train | DN |  |  |  |  |
| PARK BRAKE | ON |  |  |  | OFF pour rouler |
| BLEED | OFF/RST |  |  | AUTO |  |
| FAN | OFF |  |  | au choix |  |
| DUMP | NORM, gardé |  |  |  |  |
| Désembuage | OFF (blanc) |  |  | au choix |  |
| THROTTLE | IDLE |  |  | IDLE 2 min |  |
| FLAPS | UP |  |  |  | TO à l'alignement |
| GND FEATHER | OFF, gardé |  |  | ON pendant le retrait du groupe de parc |  |
| FUEL TANK SELECTOR | OFF après un arrêt | L ou R, réservoir le plus plein |  | tourne pendant l'essai SHIFT |  |
| ALTERNATE STATIC SOURCE | poussé |  |  |  |  |
| EMERGENCY RAM AIR | poussé |  |  |  |  |
| ESS. BUS TIE | NORM, gardé |  |  |  |  |
| Disjoncteurs | tous enfoncés |  |  |  |  |

Arrêt [D 307, 375, 376] : frein, feux, OXYGEN OFF, FUEL SEL MAN, AP/TRIMS OFF, FAN OFF, BLEED OFF/RST, THROTTLE sur IDLE 2 min, ENGINE MODE OFF, sélecteur OFF, INERT SEP OFF, AUX BP OFF, GENERATOR OFF, 40 s d'attente, SOURCE OFF, crash lever baissé. Le MD302 s'éteint seul en 60 s.

## 7. Ce qui bouge ou change sans la main du pilote

| Pièce | Quand | Page pdf |
|---|---|---|
| THROTTLE | Tirée par un servomoteur et des engrenages quand l'automanette agit. Elle agit aussi seule pour protéger le moteur ou la vitesse, au-dessus de 400 ft. | 748, 766, 767 |
| THROTTLE | Tenue sur IDLE par le même servomoteur après GND FEATHER. | 763, 764 |
| THROTTLE | La forcer à la main débraye l'automanette. | 162, 768 |
| FUEL TANK SELECTOR | Tourne de L à R en AUTO : toutes les 1 min 15 s au sol, toutes les 5 min en vol, et à chaque appui sur SHIFT. | 783, 784, 341 |
| Volant de trim | Relié par câbles et chaîne au trim. Un servomoteur sous la console l'entraîne : il doit donc tourner avec le trim électrique et le pilote automatique [E pour le mouvement]. | 701 |
| Deux volants | Liés entre eux. Suivent le pilote automatique et HomeSafe. | 692, 701, 882 |
| Volants et palonniers | Un ressort lie roulis et lacet : pousser une pédale fait tourner le volant, et l'inverse. | 692, 711, 347 |
| Volant | Vibre près du décrochage, et pendant TEST. | 701, 868, 331 |
| SOURCE et GENERATOR | Ramenés sur OFF par le crash lever. | 808 |
| STARTER | Revient seul sur OFF. | 756 |
| Voyants DE ICE | S'allument en bleu si du givre est détecté, tous en vert en mode MAN. | 862-866, 344 |
| Désembuage | Se coupe après 10 min. | 834, 343 |
| Éclairage d'accès | Se coupe après 3 min si le crash lever est baissé. | 813 |
| Boîtiers des masques passagers | S'ouvrent si la cabine dépasse 13 000 à 14 000 ft et qu'OXYGEN est sur ON. | 841, 842 |
| Porte de cabine | Descend par moteur après CLOSE DOOR. | 655, 656 |
| Verrouillages | Les gardes de MICRO/MASK et de DUMP reviennent par ressort. | 832, 844 |
| Train et volets avec HomeSafe | Ils sortent, mais **les leviers ne bougent pas**. | 169, 883, 884 |

## 8. Lumières et couleurs

| Élément | Éteint ou OFF | Marche normale | Marche forcée | Panne ou alerte | Page pdf |
|---|---|---|---|---|---|
| IGNITION | — | AUTO : bleu | ON : vert | — | 756 |
| FUEL SEL | — | AUTO : bleu | MAN : vert | — | 783 |
| Touche de mode DE ICE | — | AUTO : bleu, en bas | MAN : vert, en haut | — | 862, 863 |
| ICE LIGHT | blanc | ON : vert | — | — | 315, 316 |
| INERT SEP | « OFF » blanc, en bas | ON en AUTO : « ON » bleu, haut droite | ON en MAN : « ON » vert, haut gauche | message CAS seul | 760, 761 |
| AIRFRAME DE ICE | blanc | ON en AUTO : bleu | ON en MAN : vert | rouge | 864 |
| PROP DE ICE | blanc | ON en AUTO : bleu | ON en MAN : vert | rouge | 864, 865 |
| WIND SHIELD | blanc | ON en AUTO : bleu | ON en MAN : vert | — | 866 |
| PITOT L/R & STALL HTR | non montré | « ON » vert | — | messages CAS | 862, 866 |
| SEATS HTRS MASTER | blanc | ON : vert | — | — | 674 |
| CB LIGHT | blanc | ON : vert [E] | — | — | 328 |
| Désembuage | blanc | couleur non donnée | — | — | 331 |
| CABIN CTRL | non montré | couleur non donnée | — | — | 838 |
| MICRO/MASK | — | « MICRO » vert | MASK : non montré | — | 844 |
| DUMP | — | « NORM » | pressé : non montré | — | 838 |
| GND FEATHER | éteint | — | « ON » ambre | — | 764 |
| MASTER WARNING | éteint | — | — | rouge clignotant | 620, 654 |
| MASTER CAUTION | éteint | — | — | ambre | 620, 654 |
| Train N, L, R | éteint | vert | vert, 16 Hz (CHECK DOWN) | — | 723, 726 |
| GEAR UNSAFE | éteint | — | — | rouge | 723, 726 |
| Lampe du levier de train | éteinte | — | — | ambre clignotant, pompe en marche | 723 |
| ELT | éteint | — | — | rouge clignotant | 873, 874 |
| DISPLAY BACKUP | rouge rétroéclairé | — | — | — | 618, 640 |
| HOMESAFE | bouton orange rétroéclairé | — | — | — | 618, 644 |

LIGHT TEST fait clignoter toutes les lampes du train à 1 Hz [D 723].

Les poussoirs ronds ont un centre blanc plein et un anneau coloré autour. Le centre reste blanc [M, tables 7.9 et 7.14].

Rétroéclairage : le rhéostat PANEL règle les panneaux et la led de la console [D 813]. Sur le TBM 930, seules les gravures sont éclairées, pas les leviers (forum, [E] pour le 960).

## 9. Plaquettes à reproduire dans le poste et la cabine

Section 2.9, pages 82 à 92 [D].

| N° | Lieu | Texte principal | Page pdf |
|---:|---|---|---:|
| 1 | sous la vitre avant gauche | conditions de vol, VA 158, VMO 266, VFE 178 et 122, VLE 178, VLO 150 et 178 KIAS, masses 3454 et 3225 kg | 82 |
| 2 | cloison de la soute pressurisée | 100 kg - 220 lbs MAXIMUM | 82 |
| 3, 4 | habillage droit | limites des filets | 82, 83 |
| 6 | console | NOSE DOWN / NOSE UP, AILERON TRIM L R, GND FEATHER, MAX IDLE REV (deux fois), FLAPS UP TO LDG | 83 |
| 7 | sélecteur de carburant | L, R, OFF, PULL TO CLOSE, 553L 146 us gal | 83 |
| 10 | trappe de secours du train | LDG GEAR EMERGENCY ACCESS PULL | 84 |
| 11 | sous le hublot du siège intermédiaire gauche | pictogramme : interdit de fumer | 85 |
| 12 | au-dessus de la table | TABLE MUST BE STOWED DURING TAKE-OFF AND LANDING | 85 |
| 13 | sous le volant droit | ALTERNATE STATIC SOURCE, PULL TO ACTIVATE ; EMERGENCY RAM AIR, PULL TO OPEN | 85 |
| 21 | cabine, devant la porte | CLOSE DOOR | 88 |
| 22 | porte de cabine, dedans | HOLD TO UNLOCK, PULL & TURN | 88 |
| 23 | porte pilote, dedans | HOLD TO UNLOCK, en arc rouge et blanc | 88 |
| 24 | poignée de l'issue | PULL COVER ; PULL TO OPEN | 88 |
| 25 | au-dessus de l'issue | EXIT | 89 |
| 26 | dernière marche | pictogramme | 89, 90 |
| 27 | boîtiers des masques | OXYGEN MASKS | 90 |
| 31 | patères | MAX WEIGHT CAPACITY 1,6kg - 3,5 lbs | 91 |
| 32 | au-dessus de l'AFCS | HOMESAFE : usage limité à l'incapacité du pilote | 91 |
| 33 | positionneurs de boucle | SEAT BUCKLE POSITIONER ONLY | 92 |

Dehors : plaquettes 5, 8, 9, 14 à 20, 28 à 30 (coffre avant, bouchons, train, prise de parc, portes, oxygène, balise).

## 10. Mesures relatives

- Les figures 7.5 à 7.11 sont des dessins vectoriels : précision ±1 % du cadre [M].
- Les planches 7.3.3 à 7.3.9 sont des images d'environ 650 × 935 px, en perspective : ±1 à 3 % [M].
- **Chaque figure a sa propre échelle.** Une taille en points ne se compare que dans la même figure. L'échelle réelle doit venir d'une photo ou d'une cote connue.

**Bandeau supérieur** (figure 7.3.2) : 8,85 fois plus large que haut [M].

| Panneau | Part de la largeur |
|---|---:|
| EXT LIGHTS | 18,5 % |
| INT LIGHTS | 15,1 % |
| ELECTRIC POWER | 24,7 % |
| ENGINE / FUEL | 25,9 % |
| AP/TRIMS | 7,0 % |
| ELT | 8,8 % |

Accord avec les figures de détail : 3 à 8 %.

**Angles des boutons**, 0° en haut, sens horaire [M] :

| Bouton | Crans | Précision |
|---|---|---|
| EXT LIGHTS | OFF 222°, TAXI 270° [E], LDG 315° [E] | ±3° |
| PANEL | arrêt à 221° | ±3° |
| FAN | OFF 180°, AUTO 249°, puis 304°, 358°, 51°, 120° | ±3° |
| TEMP | de 228° (froid) à 135° (chaud), par le haut | ±3° |
| PARK BRAKE | OFF 0°, ON 90° | ±2° |
| FUEL TANK SELECTOR | L -64°, R +64°, OFF 180° | ±2° |

**Manette** (plaquette n° 6) : course d'IDLE à MAX = 55 %, d'IDLE à REV = 45 % de la course totale [M ±3 %]. L'angle réel n'est pas donné.
"""

FIN = """## 11. Ce qui est propre au 960 et ce qui vient d'ailleurs

**D'après le manuel du 960 [D]** :
- Une manette unique, sans manette d'hélice ni levier de condition : ces mots n'existent pas dans le manuel.
- FADEC à deux canaux, avec un disjoncteur chacun (FADEC CH.A, FADEC CH.B).
- ENGINE MODE, STARTER à rappel, IGNITION en poussoir, GND FEATHER sur la console.
- HomeSafe, sa touche orange et sa plaquette n° 32.
- Sièges chauffants, commande tactile de cabine, vitres à teinte réglable en option.
- Contrôleurs tactiles Garmin et checklist électronique cochée au volant (planche récente).

**Repris d'un autre avion ou d'un guide général** :

| Fait | Origine | Marque |
|---|---|---|
| Ordre ON, AP OFF, OFF du levier AP/TRIMS, de haut en bas | TBM 930, forum Flight Simulator | [E] |
| Leviers non éclairés, gravures éclairées | TBM 930, forum Flight Simulator | [E] |
| Rôle des touches de l'AFCS | TBM 850 et 900, guide Garmin G1000 | [E] pour le 960 |
| Molette du MD302 : 16 crans par tour, appui bref = luminosité, appui de 2 s = menu | guide du MD302, tous avions | [D] du fabricant |

## 12. Contradictions du manuel

| N° | Sujet | Source A | Source B | Choix proposé |
|---:|---|---|---|---|
| 1 | ESS. BUS TIE | NORM à gauche, EMER à droite ; fenêtre de la garde à droite (803) | schéma : EMER à gauche, NORM à droite (793) ; fenêtre de la garde à gauche (653) | gravures de la figure 803 ; côté du levier à voir sur photo |
| 2 | Disjoncteur RUD TRIM | trim de tangage (799) | trim de direction (711) | direction |
| 3 | Éclairage de secours | disjoncteur PANEL EMER (622) | gravé EMER LIGHT (803) | EMER LIGHT |
| 4 | Chauffage du siège | HI à droite, LOW à gauche (674) | dessin : II à gauche, I à droite (672) | à voir sur photo |
| 5 | Disjoncteur REC | cité (876) | absent du panneau (803) | ne pas le dessiner |
| 6 | Sixième place du bandeau | trou vide (803) | disjoncteur visible (636, 648) | à voir sur photo |
| 7 | Pare-brise | WINDSHIELD (866) | gravé WIND SHIELD (862) | WIND SHIELD |
| 8 | Numéro de série 1464 | absent des checklists | — | sans effet |
| 9 | Masques de l'équipage | sur la paroi derrière les sièges avant (841) | au-dessus du siège opposé (178) | page 841, puis photo |
| 10 | HomeSafe | « pushing » (882) | gravé PRESS AND HOLD (644) | appui tenu ; durée inconnue |
| 11 | Nom de la modification | MOD70-800-00 (618) | MOD70-0800-00 (partout ailleurs) | MOD70-0800-00 |
| 12 | Crash lever à la visite | Up (313) | Down (286, 328) | baissé : c'est la dernière checklist |
| 13 | ACCESS | poussoir (815, 819) | bascule ON / OFF (816, 820) | bascule |
| 14 | HomeSafe, gravure du disjoncteur | HOME SAFE (803) | HOMESAFE (148, 884) | HOME SAFE |
| 15 | SHAKER, HOME SAFE, ICE DETEC, AOA | places vides (803) | systèmes décrits comme présents (701, 863, 884) | les monter |
| 16 | GENERATOR à l'arrêt | OFF après l'arrêt (307, 376) | MAIN à la visite (313) | OFF, puis MAIN |
| 17 | FUEL SEL à la visite | contrôler AUTO, bleu (314) | MAN, vert, à l'arrêt et avant démarrage (307, 331, 375) | MAN |

## 13. Ce qui reste inconnu

**Gravures et aspects à lire sur photo**
- Fin de la gravure « CHECK… » ; gravures de PTT, CWS et COM 2.
- Sérigraphie de la molette du MD302.
- Aspect de MICRO/MASK sur MASK, de DUMP pressé, de PITOT L/R & STALL HTR sur OFF.
- Couleur ON du désembuage et de CABIN CTRL.
- Ampérage de tous les disjoncteurs.

**Gestes et courses**
- Ordre exact des trois positions d'AP/TRIMS et sens de la bascule ELT.
- Crash lever : coulisse ou pivote. Le dessin montre deux fentes verticales.
- PANEL : la lumière croît-elle en tournant à droite ? Le manuel dit seulement « à fond à gauche » puis « tout éteint ».
- Angle de la manette, des volants, course des palonniers et des leviers.
- Durée d'appui de HOMESAFE. Suite des appuis de TIMER.
- Rôle exact de CWS : non décrit.

**Nombres non donnés**
- Vitres à teinte réglable, bouches d'air du plafond, repères verts des portes, patères, trous des prises micro-casque.

**Absents du manuel**
- Compas magnétique, trousse de secours, hache : aucune mention.
- Lampe de poche : seulement demandée pour voler la nuit (310).
- Liste d'équipement : elle est sur un site qui demande un compte (600). Non consultée.
"""

SOURCES = """## 15. Sources

**Sur le disque**
- Pilot's Information Manual du TBM 960, Édition 0, Révision 04. Sections lues : 2.9, 3 et 4 (procédures citées), 6 (équipement), 7.3 à 7.15, 8.6 et 8.9.
- `cotes_fuselage.py` du projet, pour le nombre de hublots.

**Sur Internet, pages publiques lues**
- https://forums.flightsimulator.com/t/auto-pilot-on-the-tbm-930/591528 : positions du levier AP/TRIMS du TBM 930.
- https://forums.flightsimulator.com/t/tbm-cockpit-lights/315097 : gravures éclairées du TBM 930.
- https://www.manualslib.com/manual/1396612/Garmin-G1000.html?page=515 : touches de l'AFCS des TBM 850 et 900.
- https://www.readkong.com/page/meet-pilot-s-guide-md302-standby-attitude-module-5851365 : guide du MD302.

- https://www.manualslib.com/manual/2895754/Daher-Tbm-900.html : sommaire du manuel du TBM 900. Ses pages de disjoncteurs (550 et 552) sont des images : aucun ampérage lisible.

Le site manualshive.com a refusé l'accès. Il n'a pas été insisté.

**Fichiers de travail** (dossier `cockpit/recherche/commandes/`)
- `figures_300/` : 92 pages de figures à 300 points par pouce.
- `images_natives/` : les 7 planches 7.3.3 à 7.3.9, dans leur taille d'origine.
- `zooms/` : agrandissements des panneaux.
- `disjoncteurs_positions.json` : les 83 places, avec leur position.
- `scripts/` : `table_poste.py` et `table_cabine.py` sont les tables à corriger ; `ecrire_json.py` puis `ecrire_md.py` refont les deux fichiers de faits.
"""
