# À essayer à la souris : écrans du TBM 960

Avion sur la piste, moteur tournant. Les codes entre parenthèses sont ceux des pièces dans `comportements/commandes.json`. Mon enregistreur (`essai/suivi_jeu.mjs`) note seul les pages ouvertes, les alarmes et les erreurs, avec l'heure : il suffit de faire les gestes dans l'ordre.

## Déjà vu dans la copie n° 2, le 24/12

Gestes faits par le coordinateur entre 23 h 23 et 23 h 36, sans aucune erreur sur les écrans.

| Ce qui est prouvé | Quand |
|---|---|
| Les cinq écrans, l'instrument de secours et la page du compteur d'heures sont chargés ; la bande moteur donne des valeurs justes | 23 h 18 |
| Écran tactile gauche : MFW Home, Aircraft Systems, Display Status | 23 h 24 |
| Les quatre synoptiques, dont celui du moteur, affiché dès le départ | 23 h 18 à 23 h 24 |
| Liste de contrôle ouverte depuis l'écran tactile droit | 23 h 24 |
| PARK BRAKE, AUX BP ON, AUTO SEL et MAIN GEN s'allument et s'éteignent avec les commandes ; le carillon rouge s'arrête en pressant WARNING | 23 h 22 à 23 h 30 |
| Disjoncteur MFD (DIS_059) tiré : écran central éteint, l'écran droit se partage. Renfoncé : l'écran central revient avec ses deux pages d'avant | 23 h 36 à 23 h 39 |

## Greffons du 25/12, 11 h 32 (copie n° 5) : listes de contrôle et mise sous tension

**Fermer et relancer le jeu** après la pose : `panel.xml` a changé, et le jeu ne le relit qu'au lancement. Rien de ce tableau n'a encore été vu dans le jeu.

| N° | Geste | Où | Ce qu'on doit voir |
|---|---|---|---|
| L1 | Écran tactile droit : MFW Home, Checklist, Normal, Before Start. **Un** appui sur la molette du bas | CEN_039 | « Crash lever » passe au vert et le cadre descend sur « Source ». Un second appui coche « Source » |
| L2 | **Un** appui sur CHECK, volant gauche, puis volant droit | VOL_007, VOL_018 | Même effet : une ligne cochée et le cadre descend, à chaque appui. Sur une ligne déjà verte, CHECK passe sans la décocher |
| L3 | Aller au bas de la liste, puis un appui de plus | Molette, ou CHECK | « Go to Next Checklist? » s'encadre, puis la liste suivante s'ouvre |
| L4 | Une ligne dans Abnormal, une dans Emergency | Molette, puis CHECK | Même effet |
| L5 | Deux lignes cochées, tirer le disjoncteur MFD (DIS_059), le renfoncer, attendre la page de l'avion, douzième touche, rouvrir la liste | Panneau des disjoncteurs | Les deux coches sont toujours là, et l'appui suivant marche |
| L6 | Si L1 échoue encore : écran tactile, **Display Status**, juste après l'appui | Écran tactile droit | Noter la ligne « Last key » et les erreurs du MFD. « TSC Horizontal 2 BottomKnob Push » absent : l'ordre n'arrive pas. « listes : gestionnaire des coches endormi » : la panne supposée a eu lieu et a été réparée ; une ligne « bus avionics_global_power » en donne alors la cause |
| S1 | Avion froid et éteint, SOURCE sur BATT, ne rien toucher | Les cinq écrans | 2 s : INITIALIZING SYSTEM. 4 s : CHECKING FOR DATABASE UPDATES, puis des points. 11 s : GARMIN sur les tactiles, prêts à 14 s sur PFD Home. 13,5 s : GARMIN sur l'écran central ; 16 s : TBM 960 tracé par des traits de lumière ; 17 s : écrans pilotes ; 19 s : page de l'avion |
| S2 | Douzième touche du MFD (CEN_030_12) | Écran central | Bande moteur, carte à gauche, trafic à droite, avec « NO TRK/HDG » en jaune tant que le cap n'est pas aligné |
| S3 | Écouter pendant S1 | | Aucun carillon, aucune voix pendant 19 s. Les messages normaux d'un avion froid sont là, déjà vus |
| S4 | ESS BUS TIE sur EMER, puis NORM | Plafond | EMER : seuls l'écran pilote gauche et le tactile gauche restent. NORM : les trois autres refont leur séquence, les deux premiers ne bougent pas |
| S5 | Tirer puis renfoncer le disjoncteur d'un seul écran | Panneau des disjoncteurs | Lui seul refait sa séquence |
| S6 | DISPLAY BACKUP (GAU_001) pendant la séquence, puis encore | Panneau gauche | L'écran pilote s'allume directement en secours, puis redevient normal |
| S7 | Commencer un vol sur la piste, puis un vol en l'air | | Écrans prêts dès la première image, aucune séquence |

## D'abord, les trois défauts du 24/12

Demandent la prochaine copie, avec les greffons du 25/12 et la règle de lumière de la tablette. `node essai/temoin.mjs 30` note tout seul les valeurs, les heures et les ordres reçus.

| N° | Geste | Où | Ce qu'on doit voir |
|---|---|---|---|
| A | Molette **BARO** (GAU_002), trois crans vers le haut, puis un appui | À gauche de l'écran pilote | Le calage de l'altimètre monte de 0,03 pouce, puis passe sur STD. S'il ne bouge pas : écran tactile, **Display Status**, ligne « Last key ». Si BARO y est, l'ordre arrive et la faute est à l'écran ; sinon, la souris n'a pas touché la molette |
| B | Tablette sur la glace, **de nuit**, Brightness à 70 % | Vue du pilote | Un peu moins claire que l'écran pilote. De jour, rien ne change |
| C | Tirer le disjoncteur **MFD** (DIS_059), attendre 5 s, le renfoncer, ne rien toucher pendant 20 s | Panneau des disjoncteurs | La séquence S1 pour lui seul (19 s), puis la page de l'avion « Press rightmost softkey to continue ». Elle reste jusqu'à l'appui sur la **douzième touche** du MFD (CEN_030_12) ; les deux pages d'avant reviennent alors |

L'écran pilote droit se partage quand le MFD s'éteint (manuel p267) et **reste partagé** à son retour : le manuel ne dit rien du retour [E].

## Reste à faire dans la copie n° 3

| N° | Geste | Où | Ce qu'on doit voir |
|---|---|---|---|
| 1 | Rien, regarder dès « Ready to fly » | Écrans pilote | Pas d'« AP » en haut. Une note de débrayage peut sonner une fois. L'aiguille de route suit **FMS** (magenta) : demandé une fois par notre greffon, au sol, à la prise en main |
| 2 | Attendre 30 s, moteur tournant | Bande moteur, sous CAS | Aucune alarme pendant 25 s, puis seulement celles qui sont vraies. Pas de **LOW VOLTAGE** ; tension **B** à 28,0 |
| 3 | **GENERATOR** (SUP_013) sur OFF, puis sur MAIN | Plafond | MAIN GEN, puis LOW VOLTAGE et tension B sous 26 V. Tout revient sur MAIN |
| 4 | Touche **AP** (CEN_012), deux fois | Panneau du pilote automatique | « AP » vert, puis jaune clignotant cinq secondes, avec la note de débrayage |
| 5 | Touche **BANK** (CEN_019) | Même panneau | Le voyant s'allume ; l'arc d'inclinaison réduite paraît sur l'écran pilote |
| 6 | Touche en face de **MFD**, à droite de l'écran, puis **Checklist** ; cocher deux lignes | Écran tactile **droit** | Les lignes cochées passent au vert et le curseur avance |
| 7 | Poussoir **DISPLAY** (GAU_014) | Compteur d'heures, planche gauche | Six chiffres à sept segments pendant dix secondes, puis l'afficheur redevient gris |
| 8 | Poussoir **DISPLAY BACKUP** (GAU_001), deux fois | Près de l'écran pilote gauche | La bande moteur et les messages passent au bord gauche de l'écran pilote, puis tout revient comme avant |
| 9 | **Frein de parc** par son bouton (GAU_033), serré puis desserré | Planche gauche | Message rouge PARK BRAKE et carillon répété ; WARNING (GAU_005) arrête le carillon ; desserré, le message part |
| 10 | Molette de l'instrument de secours (GAU_008) | Sous l'instrument | Un cran = 1 hPa ou 0,01 pouce |

**Pour finir** : MFD, Aircraft Systems, **Display Status**. Les six lignes doivent être vertes, avec la même version et zéro défaut.

## Si quelque chose manque

| Ce qu'on voit | Ce que ça veut dire |
|---|---|
| Pas de bande moteur, écran tactile gauche noir | Le jeu lit encore un ancien `panel.xml` : il ne le relit qu'à son lancement |
| Messages sans carillon | Les 47 sons manquent dans le `sound.xml` du préréglage |
| Croix rouge sur une mesure | Normal si le disjoncteur correspondant est tiré |

## Pas dans cette séance

Protections de vol, vitesses V, annonces d'altitude et TAWS : il faut être en l'air.
