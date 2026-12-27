# TBM 960 pour MSFS 2024 : avion complet, prêt pour le vol libre

Hélice avec son mécanisme et son cône séparé, moteur PT6E-66XT et son entourage, capot, train avant, fuselage complet avec ses portes, ses deux escaliers, son coffre, ses trappes, ses antennes et son empennage, ailes avec leurs volets et tout leur mécanisme, ailerons, déporteurs, winglets et feux, train principal avec ses roues, ses freins et ses portes. Un groupe de parc Raystudio vient se brancher à la demande, et des cales se posent aux trois roues. Tout est assemblé et animé, et l'hélice suit le moteur : drapeau à l'arrêt, départ, régime, inversion et arrêt sont réglés sur des films de l'avion. Il vole à la main : comportement réglé dans le jeu sur les chiffres du vrai TBM 960, commandes de base animées dans le poste et trois écrans simples, lisibles en plein soleil comme de nuit. Nouveau dans la version 0.7.0 : le moteur et son FADEC ont leur propre simulation, l'avion vibre, s'use et s'entretient, et une tablette Raystudio en anglais montre et commande tout cela.

**Le paquet est compilé** : version 0.7.0, compilée sans erreur le 24 décembre 2026 (710 fichiers, 1,78 Go), dans `paquet\Packages\rays-aircraft-tbm960-nez`. Nouveau par rapport à la 0.6.0 : l'air est calculé autour de tout l'avion (CFD complète), l'hélice est une vraie cinq-pales, et le contact au sol avancé est réglé dans le jeu. Le moteur a son propre FADEC, avec ses protections, son inversion et ses démarrages que l'on peut abandonner. L'usure se garde d'un vol à l'autre et se répare. Le poste tremble avec le moteur, l'air et le sol. La tablette Raystudio, en anglais, est sur la vitre du pilote : elle importe un plan SimBrief, charge l'avion, calcule le décollage et l'atterrissage.

Le vol, le roulage, le freinage, le moteur, les sons, les commandes du poste à la souris, les portes, le groupe de parc, les cales et les collisions ont été essayés dans le jeu les 23 et 24 décembre 2026 ; les mesures sont plus bas. Pour ton essai, suivre la courte liste de [A_VERIFIER_DANS_MSFS.md](A_VERIFIER_DANS_MSFS.md) ; les réglages de secours sont plus bas.

## Essayer le paquet

1. La version 0.7.0 est déjà installée dans le jeu depuis le 24 décembre 2026, dans son dossier `Community2024`. Après une nouvelle compilation, simulateur fermé : clic droit sur `paquet\installer.ps1`, « Exécuter avec PowerShell ». Le script remplace l'ancienne copie et contrôle chaque fichier. Pour retirer l'avion du jeu, effacer le dossier `rays-aircraft-tbm960-nez` de `Community2024`.
2. Choisir l'avion : constructeur Daher, TBM 960, version « Avion complet » ou « Avion complet, sons du 930 ». C'est le même avion ; seuls les sons du moteur et de l'hélice changent. Dans « Vol libre », la version se choisit par « Configurer votre avion », onglet « Variante ». Changer de version remet la livrée blanche : choisir la livrée après, dans l'onglet « Livrée ». Il y en a quatre en plus : « Raystudio N530VX », « Noir intégral », « Cône noir » et « Blanc neutre ».
3. Partir de préférence d'une **piste** : le moteur tourne déjà. S'il s'arrête, Ctrl+E le relance.
4. Depuis un parking, le vol commence à pied : Maj+C (touche par défaut) pour prendre les commandes, puis Ctrl+E.
5. Pour piloter depuis le poste : voir « Voler à la main », juste après ce tableau.
6. **Cliquer sur l'extérieur de l'avion** (portes, coffre, trappes, capot, cales, groupe de parc) : seulement **à pied**. Moteur arrêté et frein de parc serré, Maj+C pour sortir, marcher jusqu'à la pièce, puis **clic droit** : le regard se fige et la souris devient une main. Un autre clic droit rend le regard. Dans la vue extérieure, le jeu ne laisse cliquer sur rien, quel que soit l'avion.

| À essayer | Comment |
|---|---|
| Porte de cabine et son escalier | au sol, clic sur la porte, ou Maj+E (touche par défaut) : poignée, porte, escalier, puis main courante, en 7 s |
| Porte pilote et son marchepied | au sol, clic sur la porte : poignée, porte, puis marchepied, en 7 s |
| Coffre avant | au sol, clic sur sa porte, à gauche devant la porte pilote ; sa lampe s'allume |
| Trappe de la prise de parc (GPU) | au sol, clic, en bas à gauche du capot. Elle s'ouvre aussi toute seule quand le groupe de parc habituel du simulateur se branche |
| Groupe de parc Raystudio | au sol, avion arrêté : ouvrir la trappe de la prise de parc, puis clic sur la prise. Le chariot arrive de l'avant et le câble se branche, en une douzaine de secondes. Nouveau clic, sur la prise ou sur la fiche branchée : il se débranche et repart. Sur une place de parking, il alimente l'avion en 28 V ; sur une piste, le jeu ne donne jamais de courant de parc : le chariot vient, mais c'est la batterie qui travaille. Le câble pend maintenant de la prise au chariot, sans toucher le sol. Si une roue du chariot s'enfonce ou flotte parce que le parking n'est pas plat : souris sur cette roue, puis molette. Sur le chariot, on peut aussi cliquer sur la porte du flanc, la fiche, les boutons marche, arrêt et arrêt d'urgence, le sélecteur et le sectionneur |
| Cales des trois roues | au sol, avion arrêté : clic au pied d'une roue pour les poser, clic sur une cale pour les enlever. Le simulateur n'a qu'un état pour tout l'avion : les trois paires viennent et partent ensemble |
| Volets | 0, 10° (décollage) et 34° (atterrissage). Les galets roulent dans les rails, les vis des vérins tournent, les carénages s'ouvrent. À regarder de dessous : caméra 26 |
| Ailerons et déporteurs | manche à gauche ou à droite : l'aileron qui monte lève aussi son petit déporteur, devant lui |
| Compensateur d'aileron | compensation en roulis ; il n'existe qu'à gauche, comme sur l'avion |
| Issue de secours | au sol, clic sur le panneau, à droite : il bascule, puis se pose sur les sièges avant. Un clic dans l'ouverture le remet en place |
| Porte de remplissage d'oxygène | au sol, clic, dans le carénage d'aile droit |
| Gouvernes de profondeur et de direction, compensateurs | commandes de vol habituelles |
| Phare de givre de la porte pilote | commande des feux d'aile |
| Immatriculation | celle choisie dans le simulateur s'écrit sur les deux flancs ; avec « Noir intégral », au pied de la dérive |
| Tablette Raystudio | sur la vitre, à gauche du pilote. Bouton « Stow » ou griffe rouge : elle se range dans son logement de la planche. Clic sur le logement : elle revient |
| Portes du capot | au sol, moteur arrêté (Ctrl+Maj+E) et hélice immobile : clic sur une porte |
| Bouchon d'huile | clic, porte gauche ouverte à fond |
| Rentrée du train | **en vol**, touche G ou levier du poste : au sol, la rentrée est bloquée comme sur l'avion. Les portes de la roue avant s'ouvrent les premières, puis les trois jambes bougent presque ensemble |
| Direction de la roue | au sol, palonnier : jusqu'à 27° au pas, puis de moins en moins avec la vitesse. À fond, le demi-tour prend 25 m entre les bouts d'aile, contre 24 dans le manuel |
| Phares | commande des feux de roulage ou des phares d'atterrissage. Ils sont dans la jambe avant et dans les deux bouts d'aile ; sur l'avion, un seul inverseur commande tout |
| Feux de bout d'aile | position (rouge à gauche, vert à droite) et éclats avec leurs commandes ; les feux de reconnaissance rouges s'allument tout seuls au sol |
| Démarrage du moteur | Ctrl+E. Le démarreur tourne seul pendant 7 s, pales en drapeau, puis viennent le carburant et la flamme. À chaque démarrage, l'hélice tourne d'abord en drapeau, puis les pales pivotent : elles quittent le drapeau vers 24 s et sont au petit pas vers 38 s. Ralenti vers 1 100 tr/min. Un deuxième clic sur STARTER pendant le départ l'interrompt |
| Manette des gaz | l'hélice prend 1 925 tr/min, puis le pas s'ouvre avec la puissance ; à fond, 100 % de couple. Il n'y a pas de levier d'hélice, comme sur l'avion : ces commandes du simulateur sont coupées |
| Inversion | au sol, manette sous le ralenti : les pales s'inversent et soulèvent poussière, neige ou eau selon le sol. Elle attend que les roues touchent. À fond, l'hélice se tient vers 1 850 tr/min à l'arrêt, et sous 2 000 en roulant |
| Arrêt du moteur | Ctrl+Maj+E : pales en drapeau en 3 à 4 s, hélice arrêtée en 40 s environ |
| Drapeau au sol (GND FEATHER) | au sol, moteur au ralenti depuis 5 s : bouton GND FEATHER du pylône (lever d'abord son cache), ou la touche de mise en drapeau du jeu (`TOGGLE_FEATHER_SWITCHES`), qui fait comme le bouton. En vol, elle est sans effet |
| Air chaud | moteur en marche, l'air tremble à la sortie des deux échappements. Pas de fumée, comme sur l'avion |
| Collisions | à pied, on ne traverse plus l'avion : 40 volumes invisibles suivent la tôle et les portes. Essayé sur 14 trajets : le personnage s'arrête à environ 45 cm de la tôle, ou glisse le long. Il ne monte pas l'escalier ; pour entrer, Maj+C |
| Vues du poste | sept vues rapprochées : écran du pilote, écran central, pylône, train et frein de parc, plafond moteur, plafond éclairage, tablette |
| Vues fixes | caméras extérieures 20 à 28 : avion entier, portes et escaliers, coffre et prise de parc, train avant, cabine, queue, volets, train principal, bout d'aile |

Ne jamais enregistrer `model.cfg` ni `flight_model.cfg` depuis les éditeurs du simulateur, et revenir au menu principal avant de recompiler.

## Voler à la main

L'avion se pilote maintenant depuis le poste, sans pilote automatique. 46 commandes répondent à la souris et bougent vraiment, 12 voyants et 3 écrans simples donnent le nécessaire. Le poste détaillé les remplacera.

### Les commandes

Un clic, n'importe où dessus, change une commande à deux positions. À trois positions, cliquer sur la moitié haute (ou droite) pour monter d'un cran, sur la moitié basse (ou gauche) pour descendre. La roulette de la souris marche partout. Le clavier, Ctrl+E et tes accessoires marchent aussi : les commandes du poste les suivent.

| Commande | Geste | Effet |
|---|---|---|
| **Frein de parc** (PARK BRAKE), sous le volant | clic | serré ou desserré. Le volant du pilote le cache : cliquer d'abord sur le collier noir du volant, ou prendre la vue « train et frein de parc » |
| **Volets**, sur le pylône | glisser, ou roulette | UP, TO (10°), LDG (34°) |
| **Palonnier et freins aux pieds** | tes commandes habituelles | les pédales avancent avec le palonnier et basculent au freinage. Clic maintenu sur une pédale : freine les deux roues |
| **Roue avant** | palonnier | tourne avec le palonnier au sol : à fond au pas, de moins en moins quand la vitesse augmente |
| **Train**, levier à gauche | clic | trois vertes : verrouillé. Environ 6 s : la roue avant et une jambe principale, puis l'autre une seconde après |
| **Manette des gaz** | glisser, ou roulette | s'arrête au ralenti. Relâcher, puis reprendre vers l'arrière : inversion |
| **Volants** | ton manche | tangage et roulis, les deux places ensemble. Manipulateur gris, clic tenu et souris tirée : compensateurs électriques, vers l'avant pour piquer, vers l'arrière pour cabrer, de côté pour la direction. AP/TRIMS doit être sur ON |
| **Compensateurs**, molette et basculeur du pylône | roulette, ou clic maintenu : moitié haute de la molette pour piquer, moitié basse pour cabrer | profondeur (2° par seconde) et ailerons |
| **Sélecteur de carburant** | clic ou roulette | gauche, droite, fermé |
| **SOURCE, GENERATOR, ENGINE MODE, STARTER, AUX BP**, au plafond | clic | batterie, génératrice, démarrage. STARTER pendant un départ : interruption. ENGINE MODE sur OFF, puis STARTER : le moteur est ventilé 30 s sans carburant |
| **Feux**, au plafond | clic | roulage, atterrissage, navigation, éclats, cabine |
| **WARNING, CAUTION** | clic | éteint l'alarme |
| **Pare-soleil** | clic | relevés au départ |

### Un vol, étape par étape

1. **Le plus simple : partir d'une piste, moteur déjà en marche.** Passer à l'étape 5.
2. Moteur froid : SOURCE sur BATT, GENERATOR sur MAIN, NAV et STROBE sur ON.
3. Lever le cache rouge, ENGINE MODE sur RUN, AUX BP sur AUTO, un réservoir choisi, manette au ralenti.
4. STARTER : un clic. Le ralenti est établi en une minute environ. Plus court : Ctrl+E.
5. Volets TO, frein de parc desserré. L'avion ne part pas tout seul au ralenti : il faut un peu de manette, comme sur le vrai.
6. Décollage : tenir les freins, mettre la puissance, lâcher. À 6 650 lb, la masse de l'avion tel que livré, les freins tiennent la pleine puissance ; plus léger aussi, jusqu'à 5 400 lb, pédales à fond ou frein de parc serré. Sous 5 900 lb environ, les pneus du jeu glisseraient avant ceux du vrai avion : une petite aide garde alors les roues en place, sur piste dure et sèche seulement. Sur piste mouillée ou dans l'herbe, l'avion peut glisser. Il tire doucement à gauche, un peu de pied droit suffit. Rotation à 77 kt léger, 85 kt à mi-charge, 90 kt à pleine charge.
7. Train rentré avant 150 kt, volets UP au-dessus de 115 kt, montée à 124 kt.
8. Approche : train et volets TO sous 178 kt (plus vite, le train attend et ne sort qu'une fois la vitesse retombée), volets LDG sous 122 kt, 85 kt en finale avec environ 30 % de couple. Vue « atterrissage ».
9. Arrondi, réduire au ralenti, poser les roues principales d'abord, puis inversion et freins.

### Séparateur d'air, réchauffage du pitot et alarme de train

- Le séparateur d'air (INERT SEP) et le réchauffage du pitot n'ont pas encore leur bouton dans le poste. Ils se commandent sur l'écran central, page des listes : un clic sur leur ligne les met en marche ou les arrête.
- Le dégivrage de l'hélice est automatique.
- Train rentré avec la manette réduite, ou avec les volets sur LDG : trois notes sonnent dans la cabine. À plus de 800 ft du sol, CAUTION s'allume et un clic dessus coupe le son. Plus bas, c'est WARNING, et seul le train sorti l'arrête.

### La tablette Raystudio

Elle est posée sur la vitre, à ta gauche : tu la vois sans qu'elle cache la piste ni les écrans. Tout se fait en cliquant sur son écran. Elle est en anglais.

| Pour | Faire |
|---|---|
| La voir en grand | bouton « Zoom », en haut. « Back » rend la vue d'avant |
| La ranger | bouton « Stow », ou la griffe rouge du bas. Elle va dans le logement vide de la planche, au-dessus de l'écran du copilote |
| La ressortir | clic sur ce logement |
| Éteindre l'écran | bouton sur son bord ; un clic sur l'écran noir le rallume |

Elle garde sa place, sa luminosité, ses unités et ton identifiant SimBrief d'un vol à l'autre.

| Page | Contenu |
|---|---|
| Home | état de l'avion, alarmes, portes, carburant |
| Flight | plan de vol SimBrief : route, points, carburant, masses, météo |
| Engine | état du FADEC, voie active, démarrage, limites et protections |
| Weight | passagers, bagages et carburant ; masse et centrage, avec les limites du manuel. Les réglages chargent vraiment l'avion |
| Ground | portes, coffre, capot, cales, groupe de parc |
| Service | usure de chaque pièce, entretien, vitesse d'usure |
| Vibration | vibrations et efforts aux commandes |
| Performance | décollage et atterrissage, d'après les tableaux du manuel |
| Settings | unités, luminosité, et « 3rd Party Programs » pour SimBrief |

**Un plan SimBrief, pas à pas**

1. « Settings », onglet « 3rd Party Programs » : taper ton Pilot ID (un nombre, affiché dans les réglages de ton compte SimBrief), puis « Save ». « Check » dit s'il est reconnu et montre ton dernier plan. L'identifiant est gardé d'un vol à l'autre, masqué, et ne part qu'à SimBrief.
2. Sur SimBrief, préparer le vol. Le TBM 930 (« TBM9 ») convient.
3. « Flight », puis « Import from SimBrief » : résumé, journal de navigation (« Nav log ») et météo (« Weather »).
4. « Load all » (ou « Load payload », « Load fuel ») propose un chargement : passagers et bagages placés pour rester dans les limites de centrage du manuel, carburant partagé entre les deux réservoirs. Chaque valeur se change avec − et +, ou en la touchant. « Confirm » charge l'avion, au sol et à l'arrêt, puis relit ce que le jeu a pris.
5. « Takeoff performance » et « Landing performance » remplissent la page des performances avec le plan. Chaque bloc (piste, météo, avion) a trois sources : « Manual », « Simulator » et « SimBrief ». Le résultat donne les vitesses, les distances et la marge sur la piste.

Un plan peut dépasser les limites du TBM 960 : la tablette le dit en ambre ou en rouge, et te laisse décider. Un plan pour six personnes compte le pilote, car l'avion n'a que six places.

Le TBM 930 de SimBrief n'a pas tout à fait les masses du 960. Pour des plans plus justes, on peut enregistrer dans SimBrief un avion à soi, copié du TBM9, avec ces chiffres :

| Donnée SimBrief | TBM 960 de ce paquet |
|---|---|
| Masse à vide avec le pilote (OEW) | 4 954 lb : 4 784 et un pilote de 170 |
| Maximum sans carburant (MZFW) | 6 252 lb |
| Maximum au décollage (MTOW) | 7 615 lb |
| Maximum à l'atterrissage (MLW) | 7 110 lb |
| Carburant utilisable | 1 956 lb (292 gal) |
| Passagers | 5 au plus, sans compter le pilote |

Le bouton « Simulator » donne, au départ, le vent et la température autour de l'avion ; à l'arrivée, le bulletin météo réel du terrain, qui peut différer de la météo choisie dans le jeu. Les distances viennent des tableaux du manuel, sans inversion et sans correction de pente.

### Le moteur et son FADEC

Le PT6E-66XT a maintenant sa propre simulation, par-dessus celle du jeu. Elle est réglée sur le manuel et sur des films de l'avion.

- **Manette** : elle commande un couple, tenu à 1 % près. Du ralenti au plein couple d'un coup : 95 % en 7 s, sans dépasser 102 %.
- **Deux ralentis**, comme sur l'avion : 58,6 % de Ng au sol, 70 % en vol.
- **Puissance selon l'air** : par temps chaud, en altitude ou séparateur d'air ouvert, le FADEC limite le couple à ce que le moteur peut donner.
- **Démarrage surveillé** : deux voies de calcul, qui changent à chaque départ. Le départ s'interrompt seul si la flamme ne vient pas en 13 s, si le régime cale ou si la turbine passe 945 °C. Le moteur est alors ventilé 30 s.
- **Démarreur à ménager** : 1 min d'attente après le premier essai, 5 après le deuxième, 30 après le troisième. La tablette compte le temps qui reste. On peut passer outre : le démarreur s'use alors bien plus vite.
- **Coupure de courant** : si le courant manque pendant un départ, le démarreur s'arrête et le carburant se coupe ; il faut recommencer le départ.
- **Protections** : couple, Ng et régime d'hélice. Au-delà de ce que le manuel tolère, une alarme s'allume et le dépassement reste noté dans la tablette.

Pour retrouver le moteur du jeu, sans rien recompiler : mettre la variable `L:1:TBM960_SYS_HORS` à 1 avec les outils du mode développeur.

### Usure et entretien

L'avion garde son état d'un vol à l'autre : heures, démarrages, atterrissages, huile, pneus, freins, batterie, démarreur, bougies, filtre à carburant, circuit hydraulique, compresseur, partie chaude du moteur et pales. Chaque pièce s'use selon ce que tu fais, et l'usure change le comportement :

- atterrissage dur : les pneus, qui secouent alors davantage au roulage ;
- turbine chaude longtemps : la partie chaude, donc plus de degrés pour le même couple ;
- inversion ou forte puissance à l'arrêt : les bords des pales et le compresseur ;
- démarrages trop rapprochés : le démarreur. Usé à fond, il refuse de tourner ;
- batterie usée : la tension baisse et la turbine chauffe davantage au départ, jusqu'à 650 °C avec une batterie neuve, 700 à 40 % d'usure, 780 à 70 % et 870 à 90 % ;
- filtre à carburant bouché : une alarme s'allume et le carburant passe par la dérivation, comme sur l'avion ; huile trop basse : la pression tombe ;
- freins et circuit hydraulique : c'est un suivi d'entretien, sans effet sur le freinage.

L'entretien se fait sur la tablette, page « Service » : avion au sol, arrêté, moteur coupé. Il remet chaque pièce à neuf. Les durées de vie viennent du manuel quand il les donne ; les autres sont des estimations. Sur la même page, l'usure se coupe, ou s'accélère 5, 20 ou 100 fois pour l'essayer. La tablette prévient en haut de l'écran dès 85 % d'usure.

### Vibrations et efforts aux commandes

- La planche de bord tremble un peu, et trois sons l'accompagnent : au démarrage quand l'hélice passe vers 640 tr/min, avant le décrochage, et avec une hélice abîmée ou givrée. La fréquence de 640 tr/min est une estimation : Pratt & Whitney et Daher ne la publient pas.
- Le roulage secoue plus vite, plus fort sur l'herbe et avec des pneus usés.
- La page « Vibration » de la tablette donne l'effort au volant et au palonnier en livres, d'après la pression de l'air. Avec un manche à retour de force, le jeu reçoit aussi des réglages propres à l'avion ; ils n'ont pas pu être essayés, faute d'un tel manche ici.

### Ce que le jeu calcule avec ses outils de 2024

- **Écoulement de l'air** : le calcul CFD du jeu est actif pour les ailes, le fuselage, l'empennage, l'hélice et son souffle.
- **Hélice** : cinq pales, dont la poussée est réglée du point fixe à 228 kt sur les chiffres du manuel.
- **Contact au sol** : le modèle avancé, pneu par pneu, avec leur souplesse et leur adhérence.

### Régler tes commandes avant le premier vol

Dans tes vols du 24 décembre, l'enregistreur a relevé trois axes mal centrés. Ils se règlent dans le jeu, page « Commandes », ou dans le logiciel de tes accessoires :

- **Palonnier** : il est resté à un tiers de sa course, donc l'avion volait 4 à 5° de travers. Le recalibrer, ou ajouter une zone morte au centre.
- **Freins aux pieds** : ils sont restés un peu enfoncés. Au repos, ils doivent lire 0.
- **Manette des gaz** : au repos, elle lisait −1 à −4 %. L'avion la remet maintenant au ralenti si l'écart reste sous 6 % ; une petite zone morte en bas reste conseillée.

Un levier d'hélice ou de mélange branché n'a pas d'effet : l'avion n'a que la manette des gaz.

### Le chargement livré

L'avion apparaît avec deux pilotes, deux passagers à l'arrière et 110 lb en soute : 6 650 lb avec la moitié du carburant. C'est la masse de la plupart des mesures ci-dessous. Tout se change dans la page « masse et centrage » de la tablette du jeu, ou dans `common\config\flight_model.cfg`, lignes `station_load`.

### Dans le jeu et sur le vrai avion

Mesuré dans le jeu le 24 décembre 2026, avion sans pilote automatique, et comparé au manuel officiel du TBM 960.

| Mesure | Jeu | Vrai TBM 960 | Écart |
|---|---|---|---|
| Vitesse maximale, 5 000 ft, 7 100 lb | 236 kt | 231 kt | +2,2 % |
| Vitesse maximale, 10 000 ft | 231 kt | 226 kt | +2,2 % |
| Vitesse maximale, 20 000 ft | 220 kt | 215 kt | +2,3 % |
| Vitesse maximale, 28 000 ft | 209 kt | 207 kt | +1,0 % |
| Couple en croisière économique, 170 kt, 10 000 ft | 45,5 % | 41,0 % | +11,0 % |
| Couple en croisière économique, 155 kt, 28 000 ft | 50,1 % | 46,0 % | +8,9 % |
| Montée à 124 kt, train et volets rentrés, 5 000 ft, 6 650 lb | 2 366 ft/min | 2 303 ft/min | +2,7 % |
| Décrochage, volets rentrés, 6 700 lb | 74 kt | 76 kt | −2,5 % |
| Décrochage, volets TO | 69 kt | 72 kt | −3,8 % |
| Décrochage, volets LDG | 62 kt | 61 kt | +1,0 % |
| Roulage au décollage, 7 440 lb | 537 m | 530 m | +1,3 % |
| Passage de 15 m au décollage, 7 440 lb | 690 m | 750 m | −7,9 % |
| Roulage au décollage, 6 640 lb | 417 m | 394 m | +5,8 % |
| Passage de 15 m au décollage, 6 640 lb | 559 m | 568 m | −1,6 % |
| Vitesse au toucher, 6 190 lb | 67 kt | 65 kt | +2,8 % |
| Demi-tour au sol, entre bouts d'aile | 25,1 m | 24,0 m | +4,6 % |
| Régime de l'hélice, du décollage à la croisière | 1 926 tr/min | 1 925 tr/min | +0,1 % |
| Consommation au décollage, niveau de la mer | 581 lb/h | 593 lb/h | −2,0 % |
| Consommation à vitesse maximale, 5 000 ft | 536 lb/h | 545 lb/h | −1,7 % |
| Consommation à vitesse maximale, 28 000 ft | 424 lb/h | 435 lb/h | −2,5 % |
| Consommation en croisière économique, 10 000 ft | 346 lb/h | 314 lb/h | +10,2 % |

Conditions : temps calme, atmosphère standard, essais automatiques répétables. Toutes ces lignes ont été mesurées avec la version 0.7.0. Sur les dix premières, celles du vol, l'écart moyen est de 3,8 %. Le manuel ne chiffre pas la vivacité des commandes, la tenue au sol ni le freinage. La tenue au sol et le freinage sont placés entre le PC-12 et le TBM 930 du simulateur, mesurés de la même façon ; le poids ressenti est réglé sur le PC-12 NGX.

### Le poids ressenti

Le premier réglage rendait un avion trop vif : à manche égal, son nez partait deux fois plus fort que celui du PC-12 NGX. L'inertie, la profondeur et l'amortissement ont été repris jusqu'à trouver la même réponse, mesurée en vol avec les mêmes impulsions de commande.

| Mêmes impulsions de commande, à 95 / 128 / 170 kt | PC-12 NGX | TBM, premier réglage | TBM, maintenant |
|---|---|---|---|
| Vitesse du nez, °/s | 4,8 / 5,3 / 5,8 | 11,5 / 10,6 / 14,2 | 4,2 / 5,0 / 5,4 |
| Temps pour l'atteindre, s | 0,59 / 0,52 / 0,40 | 0,38 / 0,39 / 0,31 | 0,69 / 0,68 / 0,55 |
| Assiette gagnée, ° | 4,8 / 4,8 / 4,8 | 8,5 / 8,1 / 10,6 | 4,5 / 5,3 / 5,2 |
| Temps pour lancer le roulis, s | 0,20 / 0,19 / 0,16 | 0,15 / 0,14 / 0,11 | 0,21 / 0,20 / 0,16 |
| Temps pour l'arrêter, s | 0,31 / 0,32 / 0,26 | 0,27 / 0,27 / 0,23 | 0,31 / 0,33 / 0,28 |
| Va-et-vient en lacet, période en s | 5,5 / 4,1 / 3,3 | 3,2 / 2,7 / 2,3 | 5,5 / 4,1 / 2,6 |
| Inertie en tangage / roulis / lacet, slug·ft² | 32 985 / 21 836 / 38 137 | 8 310 / 6 638 / 14 043 | 15 704 / 10 173 / 19 269 |

Le TBM garde une inertie plus faible que le PC-12 : il est plus léger et plus court. La douceur de la profondeur fait le reste. Dans 30 kt de vent avec rafales, il bouge de 0,3 à 1 °/s seulement.

Pour le changer : `common\config\flight_model.cfg`. `empty_weight_pitch_MOI`, `empty_weight_roll_MOI` et `empty_weight_yaw_MOI` règlent la lenteur à partir et à s'arrêter ; `elevator_scaling_table` règle la douceur du manche près du neutre, et `elevator_elasticity_table` la force de la profondeur selon la vitesse. Recompiler ensuite : le jeu ne lit ces fichiers qu'à son lancement.

Ce qui reste moins juste :

- Vitesses maximales : 1 à 2 % de trop.
- Croisière économique : 9 à 19 % de couple de plus que dans le manuel, et jusqu'à 26 % de carburant en plus en altitude.
- Décollage à 7 440 lb : l'avion passe 15 m sur une distance 8 % plus courte que dans le manuel. À 6 640 lb, il roule 6 % plus loin.
- Il s'arrête plus court que dans le manuel : pédales à fond, il ralentit de 0,25 à 0,26 g. Pour retrouver la distance du manuel, enfoncer les pédales à moitié suffit.
- Au ralenti au sol, il consomme 80 lb/h au lieu d'environ 147.
- Quand la puissance change d'un coup, l'hélice monte jusqu'à 2 040 tr/min pendant une seconde, puis revient à 1 925.
- Température de turbine : la simulation du moteur calcule la sienne, calée sur des films du vrai avion. La fenêtre de mise au point du jeu et l'enregistreur montrent une autre valeur, moins juste.

### Enregistrer un vol

Double-cliquer sur `ENREGISTRER_LE_VOL.cmd` pendant que le jeu tourne : il note 76 valeurs dix fois par seconde dans `mesures_vol\vols`, sans rien changer au jeu. Fermer la fenêtre pour arrêter. Ces fichiers montrent ce que l'avion a vraiment fait : si quelque chose te gêne en vol, envoie le fichier avec l'heure approximative.

### À regarder au premier essai

- L'avion est dans la liste, et le vol se charge.
- Les trois roues touchent le sol, sans flotter ni s'enfoncer.
- L'aile droite et le train principal ont les mêmes couleurs que l'aile gauche. Leurs images sont rangées une seule fois, dans `attachments\Rays\TBM960_Aile_Gauche\texture` ; les autres dossiers y renvoient par leur fichier `texture.cfg`. Si une pièce est grise ou rose : copier ces images dans son propre dossier `texture`, puis recompiler.
- Les volets : de dessous, les galets restent dans leurs rails et les trois carénages s'ouvrent ensemble. Volets rentrés, il ne reste qu'un trait noir sous l'aile.
- Le manche à droite : l'aileron droit monte et son déporteur se lève, l'aileron gauche descend.
- Le train principal : la jambe droite sort la première, la gauche finit ; les portes suivent leur jambe.
- Les bouts d'aile : phares blancs vers l'avant, rouge à gauche, vert à droite, reconnaissance rouge allumée au sol et éteinte en vol.
- Les portes : le clic les ouvre, l'escalier et le marchepied se déplient après la porte, et rien ne reste en l'air à la fermeture.
- L'immatriculation se lit dans le bon sens des deux côtés : blanche sur la livrée 960, noire sur la livrée « Blanc neutre ». Si elle ne se voit pas, remplacer `[TBM960_IMMAT_COULEUR]` par `white` dans `attachments\Rays\TBM960_Fuselage\panel\panel.cfg`.
- Livrée « Noir intégral » : l'immatriculation doit être blanche au pied de la dérive, suivre la gouverne quand elle tourne, et ne plus se voir sur les flancs. Sur les autres livrées, rien ne doit être écrit au pied de la dérive. Si ce n'est pas le cas, régler les trois paramètres `TBM960_IMMAT_...` : valeurs générales dans `panel.cfg`, valeurs de la livrée dans `liveries\Rays\Noir_Integral\livery.cfg`.
- Les vitres de cabine : bleu sombre sur les livrées normales, claires sur « Noir intégral » (image `TBM960_HUBLOTS_ALBD.png`, dont la transparence règle la teinte).
- Le groupe de parc : il s'arrête à gauche de l'avion, roues au sol, le câble entre dans la prise, l'écran passe à 28 V. Sur une place de parking, l'avion est alimenté. Il disparaît dès que l'avion roule. Si le clic sur la prise ne fait rien, mettre la variable `L:1:TBM960_GPU_DEMANDE` à 1 avec les outils du mode développeur.
- Les cales : elles touchent le pneu, et l'avion ne bouge pas frein de parc desserré. Elles se servent de l'état « cales » du simulateur, qui d'après sa documentation retient vraiment l'avion. Si le clic ne prend pas : mode développeur, `Debug`, `Aircraft`, `Covers And Chocks`, avion immobile et moteur arrêté. Elles s'enlèvent aussi avec la prévol rapide.
- Les feux du fuselage se voient de jour : dans la version 0.2.0, ils étaient beaucoup trop faibles.
- Le cône d'hélice est tourné d'environ 3° vers la droite et 1° vers le bas, comme sur l'avion. S'il était mal placé : dans `presets\Rays\TBM960_Nez\config\attached_objects.cfg`, section `[SIM_ATTACHMENT.0]`, supprimer la ligne `attach_to_node` et remettre `attach_offset=0,0,-1.10`. L'hélice est alors droite.
- Le sens du calage : en passant au drapeau, les pales doivent s'effacer dans le vent.
- Le clic sur les portes et les trappes, à pied, après un clic droit.
- La jambe du train : les trappes s'ouvrent, la jambe descend et se verrouille, l'amortisseur s'enfonce au toucher.
- Le phare : les huit optiques s'allument, et le faisceau suit la jambe. Le feu de queue blanc et ses éclats s'allument avec les feux de navigation et les feux à éclats.
- Si aucune lampe ne s'allume, regarder d'abord l'état des interrupteurs au chargement du vol (feux de navigation, éclats, roulage), au plafond du poste.
- Les écrans du poste : noirs sans courant, allumés dès que SOURCE est sur BATT. S'ils restent noirs, remplacer `alim=bus` par `alim=non` dans `attachments\Rays\TBM960_Poste\panel\panel.cfg`, puis recompiler.
- La lumière des écrans suit le capteur du jeu (`AMBIENT LIGHT SENSOR`). Pour la changer : composant `AUTO_LENT` de `TBM960_POSTE.xml`, `0.000075` règle le plein jour et `0.0032` la nuit ; plus grand, plus lumineux.
- La molette de compensation de profondeur : vers l'avant, l'avion pique (vérifié dans le jeu). Trop lente ou trop rapide : `INTERACTION_REPEAT_TIME` du composant `COMPENSATEUR_PROFONDEUR` de `TBM960_POSTE.xml`.
- Les sons : ils ont été enregistrés et mesurés dans le jeu, mais jugés sur des chiffres, pas à l'oreille. Pour les régler, voir « Les sons ».
- Les collisions : le personnage apparaît devant l'avion, à gauche du nez, hors des volumes (vérifié). S'il se retrouvait coincé, un fichier de places de départ est prêt dans `integration` (`navigation_graph_pilot.cfg`), à essayer dans `common\navigation_graph`.
- La console du mode développeur écrit au chargement une ligne rouge « Invalid format CFG file … flight_model.cfg » et une autre sur l'actionneur « Brakes ». Cause de la première inconnue ; aucune des deux n'a d'effet sur le vol ni sur les freins, mesurés avec ces messages.
- La fenêtre des moteurs du mode développeur : `InletCover` doit rester à 0.
- Les vues extérieures 12 et 19 doivent être identiques. Sinon :
  - seule la 19 est bien placée : dans `cameras.cfg`, mettre `Origin = "Center"` aux caméras 12 à 18 et 20 à 28, et recopier dans `InitialXyz` la position « Avion » écrite dans leur commentaire ;
  - seule la 12 est bien placée : supprimer la caméra 19.
- L'hélice en marche : les temps et les valeurs attendus sont dans la liste de vérification. Le ralenti et le couple dépendent aussi du calcul d'hélice du simulateur ; un écart d'une centaine de tours se règle dans `common\config\engines.cfg` (`minimum_on_ground_beta` pour le ralenti, `n1_to_shaft_torque_table` pour le couple).
- Si l'hélice reste en drapeau moteur en marche, ou si le moteur ne prend pas : essayer d'abord `L:1:TBM960_SYS_HORS` à 1 (moteur du jeu, voir plus haut). Si rien ne change, retirer le composant `HELICE_REGIME` de `TBM960_HELICE.xml`, puis recompiler.
- `propeller_blades = 5` : la documentation du jeu s'arrête à 4 pales, mais il en accepte 5, et la poussée mesurée le confirme.

### Durée de manœuvre du train

Le manuel du TBM 960 ne la donne pas. Le paquet utilise 5,6 s pour la roue avant et pour une jambe principale, et 6,6 s pour l'autre : à la sortie, la jambe gauche finit la dernière ; à la rentrée, c'est la droite. L'ordre et le rythme viennent de films de TBM en vol et sur vérins. Le manuel du TBM 980 annonce environ 35 s pour la séquence complète. Pour changer : `common\config\flight_model.cfg`, lignes `point.0` à `point.2`, douzième et treizième valeurs. Les durées des portes sont dans le même fichier, section `[INTERACTIVE POINTS]` : la première valeur est 1 divisé par la durée en secondes.

### Les sons

L'avion existe en deux versions sonores, à choisir à l'oreille :

- **« Avion complet »** : 39 sons fabriqués par calcul d'après le vrai moteur. Aucun enregistrement n'est repris, car l'audio des films appartient à leurs auteurs. J'y ai mesuré la hauteur des notes, la durée des phases et la force de chaque bande de fréquences, puis fabriqué des sons qui ont les mêmes.
- **« Avion complet, sons du 930 »** : les boucles de moteur et d'hélice viennent de tes captures du TBM 930 (`TBM960_Sons_moteur_MSFS2024.zip`). Elles ont été allongées à 12 s pour que la répétition ne s'entende pas, rapprochées de la couleur du 960, et leur volume suit maintenant le couple : dans l'archive il ne suivait que les tours, qui restent à 1 925 de l'approche au décollage. Le démarrage est ta bande, prise sur un vrai TBM 960 : le démarreur, puis l'allumage et la montée jusqu'au ralenti, en cabine (une voie par oreille) et dehors. Le moteur du jeu est calé dessus. Inversion dehors, vent, sol et alarmes sont ceux de l'autre version. Ces enregistrements viennent du simulateur et d'un film : à garder pour toi, ne pas les diffuser.

**À garder pour toi :** les prises du 930 viennent de l'avion d'Asobo. Avant de diffuser le paquet, effacer `presets\Rays\TBM960_Sons930` dans les sources, puis recompiler.

| Moment | Ce qu'on entend | Mesuré sur les films |
|---|---|---|
| Démarreur | un sifflement qui monte, et une étincelle toutes les 0,28 s | note à 9,64 fois Ng |
| Allumage | le moteur prend d'un coup, puis gronde | 7 s après le démarreur, +7,5 dB en 0,2 s |
| Montée en régime | le sifflement du compresseur monte, l'hélice quitte le drapeau | notes à 16 et 20 fois Ng |
| Ralenti | battement lent des cinq pales | 1 070 tr/min au roulage |
| Pleine puissance | note grave et pleine de l'hélice | 160 Hz, soit cinq pales à 1 925 tr/min |
| Inversion | grand souffle rauque | entre 700 et 2 800 Hz, 10 dB au-dessus du ralenti |

Écart moyen de couleur avec les films, de 62 à 6 300 Hz, calculé sur le mélange complet :

| | Sons calculés | Sons du 930 |
|---|---|---|
| Ralenti, dehors | 1,4 dB | 2,2 dB |
| Pleine puissance, dehors | 1,3 dB | 1,2 dB |
| Inversion, dehors | 1,7 dB | 1,5 dB |
| Ralenti, dedans | 1,9 dB | 1,4 dB |
| Pleine puissance, dedans | 1,6 dB | 1,6 dB |
| Finale, dedans | 3,1 dB | 2,6 dB |

Niveaux dans le jeu, en LUFS, les mêmes pour les deux versions :

| | Dehors | Dedans |
|---|---|---|
| Ralenti | −25 | −31 |
| Pleine puissance | −18,5 | −19,5 |
| Inversion | −17 | −20 |

Ils ont été enregistrés dans le jeu sur l'avant-dernier réglage de la version calculée, et tombaient à 1 dB du calcul.

- Les niveaux suivent la page officielle « Audio mixing standards » et le TBM 930 du simulateur, mesuré de la même façon.
- S'y ajoutent la ventilation de l'avionique, le roulement, le toucher des roues, la pompe, les volets, le train, les portes et les alarmes de décrochage et de survitesse.
- Les clics des boutons du poste ne sont pas de nous : ce sont ceux qu'appellent les modèles officiels d'Asobo.
- Version avec casque : le jeu a déjà une simulation de casque, dans Paramètres, Général, Son.
- Pour remplacer un son par un des tiens : garder le nom du fichier et le format (wav mono, 16 bits, 44 100 Hz) dans `common\sound` ou `presets\Rays\TBM960_Sons930\sound`, puis recompiler. Une banque Wwise se déclare tout en haut de `sound.xml`, à la ligne `MainPackage`. Sans cette ligne, le jeu ne joue rien.
- Le jeu ne relit pas les sons quand on recharge l'avion en vol : il faut recompiler, réinstaller et relancer.
- La fabrication est dans `TBM projet tempo\sons`, avec sa notice.

## Recompiler

```powershell
powershell -ExecutionPolicy Bypass -File "H:\TBM 980\TBM 960\paquet\compiler.ps1"
```

Le script copie le projet dans un dossier au chemin sans espace (le compilateur échoue sinon ; c'est `tbm960_compilation`, dans le dossier temporaire de Windows, qu'on peut effacer ensuite), lance le compilateur du SDK, attend la fermeture du simulateur, contrôle le résultat et le recopie dans `paquet\Packages`. Le simulateur doit être fermé avant de commencer.

Pour mettre ensuite la nouvelle version dans le jeu :

```powershell
powershell -ExecutionPolicy Bypass -File "H:\TBM 980\TBM 960\paquet\installer.ps1"
```

Le script trouve tout seul le dossier `Community2024` du jeu, n'y touche qu'au dossier de cet avion et vérifie que chaque fichier est arrivé entier.

Une petite fenêtre Xbox « Microsoft Flight Simulator 2024 » peut s'ouvrir au début. Si elle reste sur « Connexion en cours... », rien ne se compile et le script s'arrête tout seul au bout de deux minutes et demie. Il faut alors se connecter dans cette fenêtre, ou la fermer, puis relancer.

- Les fichiers de `paquet\PackageSources` sont remplis par `source\paquet.py`, qui décale aussi leurs dates : le compilateur tire l'identifiant des animations de la date du fichier XML, à la seconde près.
- Le jeu décide de dessiner une pièce déformable (câble, flexible) d'après sa boîte au repos. `source\champ_peaux.py`, lancé à chaque assemblage, agrandit cette boîte quand la pièce s'en éloigne ; sans lui, elle s'efface de près.
- La silhouette de l'avion dans les menus (`thumbnail_shape.png`) manque encore. Elle se fait dans le simulateur, mode développeur, outil Aircraft Capture Tool, type TopLeft, 1920 × 1080 ; l'image va dans `common\thumbnail`, puis il faut recompiler.

## Contenu

| Élément | Rôle |
|---|---|
| `VISIONNEUR_TBM960.html` | visionneur 3D : un seul fichier, à ouvrir dans un navigateur, sans connexion. On peut y démarrer le moteur, pousser la manette et couper |
| `PLAN_COCKPIT.html` | plan du cockpit : dessin à l'échelle, chaque commande et ce qu'elle fera, étapes et durées |
| `PLAN_STUDY_LEVEL.html` | plan de l'avion « study level » : systèmes à simuler, étapes, durées, essais en vol |
| `paquet\` | projet du SDK, script de compilation et paquet compilé |
| `TBM960_ENSEMBLE.blend` | avion assemblé : hélice, moteur, entourage, capot, train avant, fuselage, ailes et train principal, avec le groupe de parc et les cales |
| `TBM960_HELICE.blend`, `TBM960_MOTEUR.blend`, `TBM960_TRAIN.blend`, `TBM960_FUSELAGE.blend`, `TBM960_AILES.blend`, `TBM960_GROUPE_PARC.blend`, `TBM960_CALES.blend` | modèles de travail |
| les mêmes noms avec `_EXPORT` | niveaux de détail, prêts pour l'exporteur du SDK |
| `model\` | glTF et XML pour MSFS 2024 |
| `texture\`, `texture.BLANC_NEUTRE\`, `texture.CONE_NOIR\`, `texture.NOIR_INTEGRAL\`, `texture.RAYSTUDIO_N530VX\` | textures et quatre variantes |
| `ENREGISTRER_LE_VOL.cmd`, `mesures_vol\` | enregistreur de vol, et les vols enregistrés |
| `integration\` | extraits de configuration et script de copie, pour monter ces modèles sur un autre avion |
| `rendus\` | images : hélice, moteur et capot (01 à 21), train avant (22 à 38), avion complet dans `rendus\avion\` (livrée toute noire : a23 à a25 ; groupe de parc et cales : a26 à a30 ; ailes et train principal : a31 à a40) |
| `source\` | scripts qui ont tout construit, et contrôles ; ceux du fuselage sont dans `source\fuselage\`, ceux des ailes, du groupe de parc et des cales dans `source\atelier\`, ceux du poste, des écrans, de la livrée Raystudio et des réglages de vol dans `source\poste`, `ecran`, `livree_raystudio` et `vol` ; l'enregistreur et les essais automatiques dans `source\enregistreur` |

Dans `TBM960_ENSEMBLE.blend`, l'objet `COMMANDES` ouvre et ferme tout :

| Propriétés | Valeurs |
|---|---|
| `PORTE_CABINE`, `PORTE_PILOTE`, `COFFRE_AVANT`, `PRISE_DE_PARC`, `ISSUE_SECOURS`, `PORTE_OXYGENE` | 0 (fermé) à 100 (ouvert) ; les escaliers suivent leur porte |
| `PORTE_GAUCHE`, `PORTE_DROITE`, `BOUCHON_HUILE` | 0 à 100, portes du capot et bouchon |
| `DIRECTION`, `PROFONDEUR`, `COMPENSATEUR_DIRECTION`, `COMPENSATEUR_PROFONDEUR` | degrés |
| `TRAIN`, `AMORTISSEUR`, `BRAQUAGE`, `ROTATION_ROUE`, `ROTATION_HELICE` | train sorti à 100 ; amortisseur posé à 68 ; degrés pour les autres. `TRAIN`, `AMORTISSEUR` et `ROTATION_ROUE` mènent les trois jambes |
| `VOLETS`, `AILERONS`, `COMPENSATEUR_AILERON` | 0 à 34 degrés ; -100 à 100, positif pour un virage à droite ; degrés |
| `GROUPE_DE_PARC`, `CALES_DE_ROUE` | 0 (caché) ou 100 (affiché) |
| `PARC_DISTANCE`, `PARC_CABLE`, `PARC_PORTE`, `PARC_SELECTEUR`, `PARC_BOUTON_MARCHE`, `PARC_ARRET_URGENCE`, `PARC_SECTIONNEUR`, `PARC_VENTILATEUR` | 0 à 100. Mettre `PRISE_DE_PARC` à 100 avant de brancher avec `PARC_CABLE` ; `PARC_SELECTEUR` à 100 allume l'écran |

Le calage des pales suit la ligne de temps : image = 90 moins l'angle, donc 70 pour le petit pas, 4 pour le drapeau, 99 pour l'inversion maximale.

## Ce qui manque ou s'écarte de l'avion

| Élément | État |
|---|---|
| Compas des jambes principales | la jambe droite est l'image de la gauche dans un miroir ; sur l'avion, les compas ne sont pas symétriques |
| Déporteurs | leur loi suit le point officiel (58° pour 15° d'aileron) ; au milieu de la course, une photo donne un peu moins : 30° pour 13° d'aileron au lieu de 10° |
| Pannes du moteur | les alarmes FADEC FAULT, FADEC COM et NP 2000 MAX du manuel ne s'allument jamais : elles signalent des pannes, et l'avion n'en a pas encore |
| Départ moteur froid | le film d'un moteur froid quitte le drapeau 6 s plus tard ; le modèle suit toujours le moteur tiède |
| Boudins de dégivrage | dessinés, mais ils ne se gonflent pas à l'écran |
| Poste de pilotage | simple, pour le vol libre : 46 commandes, 12 voyants et 3 écrans marchent ; les autres boutons sont dessinés sans effet. Pas de pilote automatique, pas de G3000, pas de pilote dans le siège. Les écrans du poste sont en français, la tablette en anglais. Génératrice de secours, RESET ST-BY et PULSE bougent sans effet |
| Sons | deux versions, réglées sur des mesures et non à l'oreille. Au roulage et pendant la montée en régime, leur couleur s'écarte de 3 à 4 dB des films. Le chariot de parc est muet |
| Usure et vibrations | les durées de vie que le manuel ne donne pas et la fréquence propre du moteur sont estimées |
| Collisions | portes du capot ouvertes, sièges, antennes, cales et câbles n'en ont pas ; le personnage ne monte pas l'escalier ; les véhicules du simulateur traversent toujours l'avion |
| Longueur totale | 10,82 m au lieu de 10,736 m : la pointe du cône est environ 5 cm trop en avant, le cône de queue 4 cm trop en arrière |
| Dessous de la queue | trois avions photographiés diffèrent de 1 à 2 cm ; le modèle suit la moyenne |
| Toit, au droit de la porte de cabine | écart possible de 8 mm |
| Glace latérale droite | place connue à 1 ou 2 cm près |
| Porte du coffre grande ouverte | 1 à 2 cm d'écart sur son bord avant |
| Vitres de cabine | bleu foncé, teinte fixe ; sur l'avion, elle se règle |
| Plafond, au-dessus de la soute arrière | un peu trop bas |
| Gouverne de direction, à fond à droite (35°) | son pied effleure le carénage de la queue, sur 2 mm |
| Placards | trois placards d'options du manuel ne sont pas posés : n° 4 (grand filet à bagages), n° 31 (porte-manteau) et n° 33 (guide de boucle de ceinture) |
| Moteur, partie arrière | environ 5 cm plus en avant que sur les vues officielles de Pratt & Whitney : c'est là que la vidéo la montre |
| Moteur, inclinaison | l'hélice et le cône sont inclinés comme sur l'avion, le moteur est resté droit |
| Compartiment moteur | quelques gaines rouges trop lisses, plaque du compresseur un peu courte, bas de l'alternateur 8 mm trop haut |
| Portes ouvertes vues de loin | à partir du troisième niveau de détail : escalier incomplet, fines fentes claires autour des portes ; rien de cela de près |

## Cotes

Unité de travail : le pouce. Origine de tous les modèles : le centre du plan de calage des pales, sur l'axe de l'hélice.

### Valeurs officielles et modèle

| Élément | Avion | Modèle | Source |
|---|---|---|---|
| Longueur | 10,736 m | 10,82 m | manuel d'information pilote (PIM) du TBM 960 |
| Hauteur | 4,355 m, avion à plat et amortisseurs détendus ; 3,89 à 4,0 m pour les avions garés sur les photos | 3,96 m, avion posé | PIM ; photos |
| Envergure du plan horizontal | 4,988 m | 4,986 m | PIM |
| Hauteur de l'entrée de cabine | 1,19 m | 1,19 m | PIM |
| Empattement | 2,914 m | 2,914 m | PIM |
| Hélice | Hartzell 5D31-NK366B1 / 86DB01B, 5 pales, 2,311 m | 2,311 m | PIM |
| Calages à la station 30 in | petit pas 19,5°, drapeau 86,1°, inversion maximale -9,3° | identiques | PIM |
| Bride d'hélice | 3,66 in derrière le plan des pales, 8 boulons sur un cercle de 4,25 in | identique | certificat EASA de l'hélice |
| Moteur | 1 726,8 mm de long, 481,8 mm de diamètre | 1 728 mm, 480 mm | certificat EASA IM.E.008 |
| Axe de la roue avant | 2,275 m derrière la référence de l'avion | identique | manuels des TBM 900, 910 et 930 ; celui du 960 ne la donne pas |
| Pneu avant | 5.00-5, gonflé à 6,5 bar | 5.00-5 | PIM |
| Tige visible de l'amortisseur avant | au moins 57 mm réservoirs pleins, 63 mm à moitié | 65 mm, avion posé | PIM |
| Braquage | 20° au palonnier ; 28° au plus avec le freinage différentiel ou au remorquage | identique | PIM |
| Débattement de la profondeur | 30° à cabrer, 10° à piquer | identique | certificat de type EASA |
| Débattement de la direction | 35° à droite, 26° à gauche | identique | certificat de type EASA |
| Envergure, avec les winglets | 12,833 m | 12,828 m | PIM |
| Corde de l'aile, à l'emplanture et au bout | 1,765 m et 1,120 m | identiques | manuel du TBM 700 |
| Dièdre et calage de l'aile | 6,5° et 2° | identiques | manuel du TBM 700 |
| Volets | 0, 10° au décollage, 34° à l'atterrissage | identiques | PIM |
| Ailerons | 15° vers le haut, 20° vers le bas | identiques | certificat de type EASA |
| Déporteurs, petits volets devant les ailerons | 58° quand l'aileron est tout en haut | identiques | certificat de type EASA |
| Compensateur d'aileron | 14° de chaque côté | identique | certificat de type EASA |
| Voie du train principal | 3,874 m | 3,874 m | PIM |
| Pneus principaux | 18 × 5.5, 10 plis | 18 × 5.5 | PIM |
| Tige visible des amortisseurs principaux | au moins 40 mm réservoirs pleins, 55 mm à moitié | environ 65 mm, avion posé | PIM |

### Fuselage

Les formes viennent de sept photos dont la position de caméra a été calculée : cinq TBM 960 (F-HAHF sur deux photos, N330KT, N961PG, N960DH, OE-EMH) et une cellule nue en usine. Un point visible sur deux photos est placé à 1 cm près environ. Les vues du modèle ont ensuite été superposées aux photos, porte par porte.

| Repère | Modèle | D'où vient la mesure |
|---|---|---|
| Porte de cabine | ouverte à 102,5°, vers le haut | photos |
| Escalier de cabine | plate-forme au niveau du seuil, 2 marches et une main courante ; marche basse à 42 cm du sol | photos de F-HAHF et N960DH |
| Porte pilote | ouverte à 119°, vers l'avant | photos |
| Porte du coffre avant | ouverte à 112°, vers le haut | photos et vidéo (108 à 124°) |
| Trappe de la prise de parc | ouverte à 136°, vers le bas | photo et vidéo |
| Porte d'oxygène | ouverte à 100° | estimé |
| Issue de secours | bascule de 11°, puis se couche sur les sièges avant | manuel ; trajet calculé pour ne rien toucher |

### Train avant

| Repère | Modèle | D'où vient la mesure |
|---|---|---|
| Angle de rentrée | 106,25°, vers l'arrière | photos en vol et encombrement du puits, estimé |
| Course de l'amortisseur | 5,0 in à détendre, 2,3 in à enfoncer depuis la position posée | tige visible du manuel, reste estimé |
| Trappes | 87° à gauche, 82° à droite, menées par la jambe | photos |
| Phare | 8 optiques, à 0,67 m du sol, 46 mm à gauche de l'axe | photos du modèle 2024 et vidéo |
| Intensité du phare | 136 295 cd au plus | Daher, annonce du modèle 2024 |

La cinématique est calculée, pas dessinée à la main : la jambe tourne, le vérin suit sa longueur, le galet mène l'arbre des trappes, les compas suivent l'amortisseur et la direction se débraye quand la jambe rentre.

Espaces mesurés, pneu rentré : 2 mm jusqu'à la trappe droite, 21 mm jusqu'au vérin. À fond de braquage, deux biellettes de direction s'effleurent (moins de 1 mm).

Sur l'avion, les trappes sont plus courtes que le logement : leur bout arrière est plié vers le bas et laisse derrière lui une sortie d'air noire de 10 à 12 cm. Dans le jeu, ce trou se voyait et la trappe paraissait trop courte. Elle va maintenant jusqu'au bout du logement, à fleur du ventre, avec un joint de 3 mm (`allonger_trappes.py`).

### Ailes

Les profils de l'avion s'appellent RA 16-43 à l'emplanture et RA 13.3-43 au bout, mais leurs coordonnées ne sont pas publiées : le modèle prend les profils NACA 43016 et 43013, de la même famille.

Le modèle entier a été posé sur la photo aérienne officielle du TBM 960 F-HAHF, caméra recalculée sur 22 points : l'écart moyen est d'environ 3 cm sur tout l'avion. En vol, les vraies ailes fléchissent d'environ 10 cm au bout ; le modèle les montre droites, comme au sol.

| Repère | Modèle | D'où vient la mesure |
|---|---|---|
| Mouvement des volets | chaque volet tourne autour d'un axe qui n'existe pas en vrai, 24 à 37 cm sous l'aile. Trois rails par volet : deux plaques fixées au longeron, où roule un chariot à deux galets, et un rail courbe au milieu, caché dans son carénage | manuel, pièces déposées et photo d'un TBM 940 volets à 34° |
| Bord de fuite des volets à 34° | recule de 15 cm et descend de 28 cm à l'emplanture, 10 et 20 cm au bout | trois avions ; à 3 mm près sur la photo du TBM 940 |
| Vérins des volets | deux vis par volet, menées par des bielles depuis un seul moteur, sous le plancher de la cabine (invisible, donc absent du paquet) | manuel et photos de pièces |
| Carénages des rails | bord bas à 1,4 mm de la photo en moyenne, 5,8 mm au pire | photo de F-HAHF |
| Winglet et bout d'aile | silhouette de face à 2 mm près en moyenne, 6,5 mm au pire | photos de F-HAHF et F-HEGM |
| Nacelle du radar | à 4 mm près environ | photo de F-HEGM |
| Cloison de décrochage | trois photos se contredisent, de 5 cm d'un côté à 5 cm de l'autre : place du milieu gardée | F-HAHF, TBM 940, N2PD |

### Train principal

| Repère | Modèle | D'où vient la mesure |
|---|---|---|
| Jambe et compas | à 3 mm près environ sur la photo officielle de la jambe renforcée du TBM 960 | photos de Daher |
| Vérin | un seul par jambe ; il fait aussi office de contrefiche, avec un verrou à l'intérieur. Longueur entre axes : 72 cm sorti, 49 cm rentré | manuel et photos |
| Portes | deux par jambe : la haute est menée par la jambe, la basse est fixée à la fourche. Train rentré, un croissant sombre reste ouvert côté fuselage, comme sur l'avion | photos en vol et de Daher |
| Roue et frein | jante, disque et étrier à 1 mm près en moyenne | dessins Parker de la roue 40-489 et du frein 30-311 |
| Manœuvre | une jambe après l'autre, car elles partagent la même pompe | films d'un TBM 850 sur vérins |

### Compartiment moteur

Les grosses pièces ont été placées d'après des images de la vidéo dont la position de caméra a été calculée. L'écart restant est d'environ 1 cm. Caisson de batterie : batterie Concorde RG-380E/44, environ 12 × 10,25 × 10,25 in, sous une feuille isolante gaufrée.

### Prise d'air

| Repère | Valeur |
|---|---|
| Ouverture | 18,7 × 6,0 in (476 × 152 mm) |
| Bord supérieur | creusé de 1,25 in au milieu |

Écart quadratique moyen entre les courbes retenues et les images : 0,10 in sur le bord de l'ouverture. Vue de face officielle : 18,4 × 6,0 in.

### Groupe de parc

Le dessin suit les planches 4K du dossier « GPU TBM SERIES ». Elles se contredisent sur quelques cotes ; voici ce qui est retenu.

| Repère | Modèle | D'où vient la valeur |
|---|---|---|
| Longueur, largeur, hauteur | 2 060 × 1 180 × 1 380 mm ; anneaux et arceau dépassent, jusqu'à 1 560 mm | planches : 2 060 × 1 050 × 1 380 ou 2 050 × 1 180 × 1 250 mm |
| Façade | un peu plus trapue que sur le dessin | le dessin est plus haut que sa cote écrite : tout ce qui dépasse 60 cm est réduit de 19 % |
| Câble | 6 m, deux brins sous gaine tressée noire à repères rouges | planche A et photo du groupe |
| Fiche côté avion | trois broches, type MS25488 | la prise de l'avion est du type MS3506 : le connecteur rond de 7 ou 10 broches du dessin n'y entrerait pas |
| Trappe de l'avion | s'ouvre vers le bas | photos du TBM 960 ; le dessin la montre vers le haut |
| Puissance écrite | 28 V, 400 A | dessin. Le manuel du TBM 960 demande 800 à 1 000 A pour démarrer le moteur : ce chariot est donc plutôt un groupe d'entretien |

L'intérieur (transformateur, redresseur, contacteur, filtre, carte), le dessous et le dos de la porte sont inventés, d'après des groupes du commerce. L'essieu avant ne braque pas.

### Cales

Paire en caoutchouc du commerce : deux blocs striés de 300 × 155 × 130 mm, bande réfléchissante jaune, corde torsadée jaune et noire. C'est le produit le plus proche des paires photographiées sous les TBM 960 N960SA et D-FOXX. La forme suit la photo du fabricant à 2 mm près. La corde reste du côté extérieur de chaque roue, comme sur ces photos. Les trois paires sont identiques.

### Capot, cône et échappements

`s` est la distance derrière le plan a = -3,85 in, `y` la hauteur par rapport à l'axe de l'hélice, en pouces.

| Repère | Photo officielle | Trois vues Daher | Retenu |
|---|---|---|---|
| Centre de la découpe d'échappement | s 14,43, y 0,12 | s 13,65 | s 14,2, y 0,12 |
| Rayon de la découpe | 4,26 | 4,43 | 4,33 |
| Bord arrière de l'écope | s 22,3 à 22,7, y -3,34 à -11,24 | s 22,4, y -3,5 à -11,4 | s 22,35, y -3,4 à -11,4 |
| Pointe de l'écope | s 7 environ | s 6,4 | s 6,95 |

- Capot : 1 749 mm de l'anneau avant au joint du fuselage, 1 303 mm de large à ce joint.
- Portes du capot : ouvertes à 86°, mesuré sur six images de la vidéo, à 1 ou 2° près. La porte droite est plus courte d'environ 5,5 cm à l'avant.
- Cône : 26,95 in de long, 9,92 in de rayon, fente d'environ 12 mm avec le capot.
- Axe de l'hélice et du cône : 3° vers la droite, 1° vers le bas, mesuré sur cinq avions (à 0,4° près).
- Échappement gauche : ajusté sur quatre photos et six images de la vidéo. Sortie de 194 × 156 mm à l'intérieur.
- Échappement droit : ajusté sur une seule photo, celle de N961PG.
- Livrée : dessin « Sirocco » du démonstrateur F-HAHF, relevé sur les photos.
- Livrée « Noir intégral » : d'après la photo d'un TBM tout noir. Lettres de la dérive d'environ 30 cm de haut, relevées sur cette photo, à 3 cm près ; limites du blanc sur les ailes, à 3 à 5 cm près.

## Ce qui est estimé

- **Hélice** : épaisseur et cambrure des profils, vrillage sous la station 11, contrepoids, cloisons, ressort, détails de la fourche, faisceaux de dégivrage.
- **Moteur** : la place des équipements qu'aucune image ne montre en entier (démarreur, radiateur d'huile, boîtier d'allumage), et presque tout le côté droit du compartiment. L'intérieur n'est pas modélisé, sauf ce qui se voit par les échappements.
- **Moteur et hélice en marche** : temps, régimes, couples et températures viennent de films de l'avion. Estimés : le moment d'inertie de l'hélice, l'angle des pales au ralenti (11°), la puissance en inversion et sa vitesse d'entrée.
- **Placard d'huile du capot** : les noms d'huiles sont reconstitués. Ne pas s'en servir comme référence d'entretien.
- **Bouchon d'huile et tubes de réchauffage de la lèvre** : principe officiel, dessin estimé. Retiré, le bouchon se pose sur le caisson de batterie : un endroit choisi, pas relevé.
- **Cône et col** : largeur de la tôle polie entre le cône et la prise d'air, lue sur la vidéo et une seule photo. Les cinq voiles noirs à l'intérieur du cône sont un choix, pour qu'on ne voie pas à travers par les découpes des pales.
- **Train** : loi des trappes, angle exact jambe rentrée, course du vérin (d'après le rapport du fabricant), durites, vagues du nez des trappes. Le fond du puits vient de vidéos de TBM 900 et quelques pièces de photos de TBM 700.
- **Porte de cabine et escalier** : tôle de seuil inclinée de 36°, position repliée de l'escalier, mécanisme et course des pênes, séparation sous la pointe du carénage d'aile.
- **Porte pilote** : forme des pênes, joue sombre des montants, logements du marchepied.
- **Coffre avant** : intérieur de la serrure, attaches du vérin, parois et plafond, colliers de la barre de remorquage. Le calculateur du moteur est là où le manuel le dit, mais sa forme est inventée. Même chose pour le fond du logement de la prise de parc et sa fiche.
- **Vitrage** : bas des encadrements intérieurs, coins arrière du panneau de la glace droite, trajet de l'issue de secours.
- **Équipements** : grille d'entrée d'air dynamique, profil de quelques antennes ; la trappe de la balise de détresse ne s'ouvre pas.
- **Carénages d'aile** : tuyaux et logement d'oxygène ; passage de l'arbre des volets. La paroi qu'on voit à côté du volet sorti suit la photo du TBM 940.
- **Volets** : épaisseur des tôles, bosses des boulons, avant du carénage intérieur (caché sur les photos), équerre du vérin extérieur ; les filets des vis sont environ trois fois plus larges que les vrais.
- **Ailerons et déporteurs** : formes des chapes et des poulies de la commande, d'après une figure du manuel ; point fixe du compensateur. Le fond sombre de leurs joints est une pièce ajoutée pour retrouver le trait des photos.
- **Intérieur de l'aile** : raidisseurs et trous du longeron arrière, logement du déporteur, avant du puits de roue, trajet des tuyaux et des faisceaux.
- **Équipements de l'aile** : texte exact des petits placards, embases du pitot et de la sonde, oreilles de la nacelle du radar.
- **Bout d'aile** : fond du boîtier des feux et vis du dessous.
- **Train principal** : roulements, parties cachées du frein, petites inscriptions du pneu, trajet des flexibles du vérin. Hauteur de la porte basse à 8 mm près : les photos ne sont pas d'accord entre elles.
- **Durée des volets** : 10 s de 0 à 34°, le manuel dit seulement qu'ils sont lents.
- **Cabine** : meubles bas, masques de l'équipage, cloison, filets, placards.
- **Empennage** : largeur du raccord entre le ventre et les quilles, chape haute de la direction, cuvette sous l'emplanture du plan horizontal.
- **Numéro de série** : place et taille mesurées, chiffres « 0000 » d'essai. Aucune immatriculation réelle dans les textures.
- **Durées et vitesses** des ouvrants : estimées d'après des vidéos. Intensités des feux de cabine, du coffre et du phare de givre : estimées.

## Modèles et comportements

| Objet attaché | Modèle | Textures |
|---|---|---|
| `TBM960_Helice` | `TBM960_HELICE` | `TBM960_HELICE_*`, `TBM960_CONE_*` |
| `TBM960_Capot` | `TBM960_CAPOT` | `TBM960_CAPOT_*` (dont `CAPOT_INT`) |
| `TBM960_Moteur` | `TBM960_MOTEUR` | `TBM960_MOTEUR_*`, `TBM960_ALENTOUR_*`, `TBM960_TAMIS_*`, `TBM960_GAUFRE_*` |
| `TBM960_Train` | `TBM960_TRAIN` | `TBM960_TRAIN_*`, `TBM960_SOUTE_*`, `TBM960_ROUE_*` |
| `TBM960_Fuselage` | `TBM960_FUSELAGE` | `TBM960_FUSELAGE_AV_*`, `TBM960_FUSELAGE_AR_*`, `TBM960_EMPENNAGE_*`, `TBM960_OUVRANTS_*`, `TBM960_CABINE_*`, `TBM960_ETIQUETTES_*` |
| `TBM960_Groupe_Parc` | `TBM960_GROUPE_PARC` | `TBM960_GPU_CAISSE_*`, `TBM960_GPU_CHASSIS_*`, `TBM960_GPU_PUPITRE_*`, `TBM960_GPU_ETIQUETTES_*` |
| `TBM960_Aile_Gauche` | `TBM960_AILE_GAUCHE` | `TBM960_AILE_*`, `TBM960_VOILURE_*`, `TBM960_MECANISME_AILE_*`, `TBM960_TRAIN_PRINCIPAL_*` |
| `TBM960_Aile_Droite` | `TBM960_AILE_DROITE` | celles de l'aile gauche, par son fichier `texture.cfg` |
| `TBM960_Train_Gauche`, `TBM960_Train_Droit` | `TBM960_TRAIN_GAUCHE`, `TBM960_TRAIN_DROIT` | celles de l'aile gauche, de la même façon |
| `TBM960_Poste` | `TBM960_POSTE` | celles du fuselage, par son fichier `texture.cfg`, et trois écrans |
| `TBM960_Cales`, attaché aux trois jambes | `TBM960_CALES_AVANT`, `TBM960_CALES_GAUCHE`, `TBM960_CALES_DROITE` | `TBM960_CALES_*` |

`TBM960_HELICE_INTERNE` contient le piston, le ressort et la fourche, cachés par le cône. Il ne sert que pour une vue d'entretien cône déposé ; il n'est pas dans le paquet.

| Action | Fonctionnement |
|---|---|
| Porte de cabine, porte pilote, coffre, issue de secours | chacun suit un point interactif du simulateur (`PorteCabine`, `PortePilote`, `CoffreAvant`, `IssueSecours`) : le clic et la touche des portes donnent le même mouvement. Au sol seulement |
| Prise de parc | la trappe suit la variable `L:1:TBM960_TRAPPE_GPU_OUVERTE` ou le branchement du groupe habituel du simulateur ; elle ne se referme pas tant qu'un câble est branché |
| Groupe de parc Raystudio | le clic sur la prise change `L:1:TBM960_GPU_DEMANDE`. Une suite automatique fait le reste : arrivée en 5 s, câble en 4,3 s, sélecteur, bouton marche, puis alimentation extérieure `GroupeParc` de l'avion. Il se retire si l'avion bouge ou quitte le sol, et s'efface quand le groupe habituel se branche |
| Cales | affichées quand `COVER ON:0` vaut 1, état officiel et commun aux trois roues. Le clic change cet état ; en vol, il repasse à 0 |
| Porte d'oxygène | variable `L:1:TBM960_TRAPPE_OXYGENE_OUVERTE` |
| Lampes de cabine et du coffre | allumées à l'ouverture des portes, éteintes à la fermeture. Le simulateur n'a pas de type prévu pour elles à l'extérieur : le coffre emprunte celui du feu de logo, que le TBM 960 n'a pas, et la cabine un premier circuit de reconnaissance |
| Volets | une animation par aile suit `TRAILING EDGE FLAPS LEFT ANGLE` ou `RIGHT ANGLE` : volet, chariots, galets, vis, bielles et carénages bougent ensemble |
| Ailerons | une animation par aile suit `AILERON LEFT` ou `RIGHT DEFLECTION PCT` ; le déporteur et toute sa commande en font partie. Le compensateur, à gauche, suit `AILERON TRIM PCT` |
| Amortisseurs | leur animation suit l'enfoncement calculé par le simulateur, avec les ressorts de `flight_model.cfg` ; après un changement des points de contact, relancer `source\ressorts.py` |
| Train principal | chaque jambe suit `GEAR ANIMATION POSITION`, décalée pour que la droite passe avant la gauche ; amortisseur et roue ont leur propre animation |
| Feux de bout d'aile | circuits `CircuitAtterrissage`, `CircuitPhareTrain` (roulage), `CircuitNavigation` et `CircuitEclats` ; `CircuitReconnaissance` s'allume de lui-même au sol, comme sur l'avion |
| Gouvernes et compensateurs | suivent les braquages calculés par le simulateur, limités aux courses officielles |
| Commandes du poste | composants de `TBM960_POSTE.xml` : chaque commande envoie son évènement au simulateur et suit sa vraie position. Elle s'impose une seconde quand on la bouge à la souris, puis suit de nouveau le clavier et les accessoires |
| Écrans | page `html_ui\Pages\VCockpit\Instruments\Rays\TBM960\Ecran` : vol à gauche et à droite, moteur et liste de vérification au milieu. Leur lumière et celle des voyants suivent le capteur de lumière du jeu |
| Collisions | maillages invisibles ajoutés aux neuf modèles extérieurs par `source\modeles_jeu.py` ; le visionneur et les fichiers Blender n'en ont pas |
| Hélice | sous 20 tr/min, version détaillée au cône séparé ; au-dessus, version d'un seul maillage et d'un seul matériau, comme le SDK le demande |
| Calage | les pales suivent `PROP BETA` : petit pas, puissance, inversion. En drapeau et pendant la sortie du drapeau, elles suivent `L:1:TBM960_BETA` |
| Départ, régime et arrêt de l'hélice | composant `HELICE_REGIME` de `TBM960_HELICE.xml`. Il retient le carburant pendant les 6,8 premières secondes du démarreur (vanne n° 1), puis impose l'angle des pales tant qu'il dépasse 11° ; ensuite, le régulateur du simulateur prend la main. `L:1:TBM960_GND_FEATHER_DEMANDE` à 1 demande le drapeau au sol. Il neutralise aussi les commandes que l'avion n'a pas : levier d'hélice et levier de mélange remis à 100 %, pas de vol tenu à 20,5° au moins gaz coupés, inversion demandée en vol gardée pour le toucher des roues, manette un peu sous zéro au sol ramenée au ralenti |
| Couple, température, huile | tables de `common\config\engines.cfg`, tirées des mêmes films |
| Air chaud, projections au sol | composants `ECHAPPEMENT_CHALEUR` du capot et `INVERSION_SOL` de `common\model\exterior.xml` |
| Portes du capot | clic sur la porte, au sol, moteur arrêté et hélice sous 10 tr/min ; ouverture, puis pose de la béquille, en 2,4 s au total |
| Bouchon d'huile | clic, porte gauche ouverte à fond ; la porte ne se referme que bouchon remis |
| Moteur | affiché seulement si une porte est entrouverte, ou en partie quand le train est sorti. `L:1:TBM960_MOTEUR_TOUJOURS_VISIBLE` à 1 le montre sans le capot, mais il lui manque alors ce que le capot cache toujours, retiré pour alléger |
| Train | une seule animation : la première moitié sort la jambe et les trappes, la seconde enfonce l'amortisseur |
| Roue | tourne avec la vitesse au sol ; version floue au-dessus de 400 tr/min |
| Phare | optiques, glace et faisceau suivent le circuit `CircuitPhareTrain` ; la commande des phares d'atterrissage est recopiée dessus |

Les comportements sont dans la balise `CompileBehaviors` des fichiers `model\*.xml`, écrits par `source\comportements.py`, `source\fuselage\comportements_fus.py` et les fichiers `comportements_...py` de `source\atelier\`. Le compilateur du SDK les accepte tels quels. S'ils ne réagissaient pas dans le simulateur, remplacer `CompileBehaviors` par `Behaviors` : ils seront alors lus au chargement.

### Monter ces modèles sur un autre avion

1. Copier les modèles avec leurs textures dans le projet (adapter le chemin et le nom de société) :

   ```powershell
   & "H:\TBM 980\TBM 960\integration\creer_les_attachments.cmd" "D:\MonProjet\PackageSources\SimObjects\Airplanes\MonTBM960" MaSociete
   ```

2. Recopier `integration\attached_objects_avion.cfg` dans le `config\attached_objects.cfg` de l'avion et y remplacer `MonTBM960` et `MaSociete`.
3. Recopier les lignes de `integration\engines_helice.cfg` dans la section `[PROPELLER]` de `engines.cfg`. Chaque valeur y est marquée officielle, calculée ou à régler. L'hélice pilote aussi la vanne de carburant n° 1 : sur l'autre avion, ce doit être la coupure du moteur, sinon retirer de `HELICE_REGIME` les deux lignes `FUELSYSTEM_VALVE`.
4. Pour le train : `integration\train_flight_model.cfg` (point de contact de la roue avant), `integration\train_systems.cfg` et `integration\TBM960_PHARE_TRAIN.fx` (phare et ses deux circuits).
5. Pour le fuselage, prendre dans le paquet, dossier `SimObjects\Airplanes\Rays_TBM960_Nez` : la section `[INTERACTIVE POINTS]` de `common\config\flight_model.cfg`, les circuits et la prise de parc de `common\config\systems.cfg`, et le dossier `attachments\Rays\TBM960_Fuselage` (feux, effets et immatriculation).
6. Pour les ailes et le train principal, prendre dans le même dossier : `attachments\Rays\TBM960_Aile_Gauche`, `TBM960_Aile_Droite`, `TBM960_Train_Gauche` et `TBM960_Train_Droit` ensemble (les trois derniers se servent des images du premier), puis les points de contact `RoueGauche` et `RoueDroite`, les volets et les ailerons de `common\config\flight_model.cfg`.
7. Placer les objets avec Live Edition. Départ calculé : 1,10 m derrière la référence de centrage officielle, à 5 cm près. Tous les objets gardent les mêmes valeurs.
8. Pour la visite prévol, `integration\navigation_graph_preflight_extrait.cfg` donne les noms à relier aux portes et au bouchon.

## Textures et livrées

Trois images par jeu : `ALBD` (couleur), `COMP` (occlusion, rugosité, métal), `NORM` (relief, convention DirectX). « 4096 / 2048 » veut dire : couleur en 4096, les deux autres en 2048. Les étiquettes n'ont qu'une image de couleur, avec transparence.

| Jeu | Taille | Contenu |
|---|---|---|
| `TBM960_FUSELAGE_AV` | 4096 / 2048 | peau de l'avant et du milieu |
| `TBM960_FUSELAGE_AR` | 4096 / 2048 | peau de l'arrière et carénages d'aile |
| `TBM960_EMPENNAGE` | 4096 / 2048 | dérive, plan horizontal, gouvernes, quilles, antennes |
| `TBM960_OUVRANTS` | 4096 / 2048 | portes, escaliers, coffre, trappes |
| `TBM960_CABINE` | 4096 / 2048 | sièges, garnitures, planche de bord |
| `TBM960_ETIQUETTES` | 4096 | placards et marquages |
| `TBM960_HUBLOTS` | 64 | teinte unie des vitres de cabine |
| `TBM960_AILE` | 4096 / 2048 | peau des deux ailes et winglets |
| `TBM960_VOILURE` | 4096 / 2048 | volets, ailerons, déporteurs, carénages |
| `TBM960_MECANISME_AILE` | 4096 / 2048 | rails, vérins, commandes, feux, équipements |
| `TBM960_TRAIN_PRINCIPAL` | 4096 / 2048 | jambes, roues, freins, puits, portes |
| `TBM960_AILE_ETIQUETTES` | 2048 | placards de l'aile et du train, logos des winglets |
| `TBM960_GPU_CAISSE`, `TBM960_GPU_CHASSIS`, `TBM960_GPU_PUPITRE` | 4096 / 2048 | groupe de parc : caisse, châssis et roues, pupitre et intérieur |
| `TBM960_GPU_ETIQUETTES` | 4096 | marquages du groupe, et image lumineuse de l'écran |
| `TBM960_CALES`, `TBM960_CALES_ETIQUETTES` | 2048 | cales et leur corde ; marquages |
| `TBM960_CAPOT` | 4096 | extérieur du capot, lèvre, échappements |
| `TBM960_CAPOT_INT` | 2048 | intérieur du capot |
| `TBM960_MOTEUR` | 4096 | moteur |
| `TBM960_ALENTOUR` | 4096 | équipements, gaines, structure |
| `TBM960_TAMIS` | 512 | tamis d'entrée d'air, avec transparence |
| `TBM960_GAUFRE` | 512 | feuille isolante gaufrée du caisson de batterie |
| `TBM960_HELICE` | 4096 | pales et mécanisme |
| `TBM960_CONE` | 2048 | cône |
| `TBM960_TRAIN` | 4096 | jambe, compas, vérin, direction, phare |
| `TBM960_SOUTE` | 4096 | puits, structure tubulaire, trappes du train |
| `TBM960_ROUE` | 2048 | pneu, jante, roue floue |

Pour peindre une livrée, partir des images de `texture.BLANC_NEUTRE\` : capot, dessous du train, fuselage, empennage et ouvrants y sont blancs, sans bandes, avec les joints et les vis. `texture.CONE_NOIR\` donne un cône noir satiné à la place du cône poli. `texture.NOIR_INTEGRAL\` peint tout l'avion en noir satiné, avec le cône et les échappements noirs et des vitres claires ; le dessus des ailes est blanc, comme sur l'avion de la photo, et la lèvre d'entrée d'air et les vis restent en métal. `texture.RAYSTUDIO_N530VX\` est ta livrée « Black Edition » : noir satiné, deux bandes rouges du nez à la dérive, RAY STUDIO sur le capot, R et N530VX sur la dérive ; l'immatriculation du simulateur y est masquée, puisqu'elle est peinte.

Les deux ailes partagent les mêmes images : ce qu'on peint sur l'une se retrouve en miroir sur l'autre. Les textes et les logos sont des étiquettes à part, lisibles dans le bon sens des deux côtés.

L'immatriculation n'est dans aucune texture : le simulateur l'écrit sur des films transparents, deux sur les flancs et deux au pied de la dérive (coupés en deux par la fente de la gouverne), réglés par `attachments\Rays\TBM960_Fuselage\panel\panel.cfg`. Sa couleur se choisit livrée par livrée, dans `livery.cfg` : section `[Panel_DynamicParameters]`, `param.0 = "TBM960_IMMAT_COULEUR,black"`. Celle de la dérive a deux réglages de plus, sa couleur (`TBM960_IMMAT_DERIVE_COULEUR`) et son échelle (`TBM960_IMMAT_DERIVE_ECHELLE` : 1 pour l'afficher, 0.001 pour la cacher). Les images `TBM960_IMMATRICULATION_..._APERCU_ALBD.png` ne servent qu'à Blender et au visionneur.

## Niveaux de détail

Triangles par niveau, avec le seuil d'affichage en % de la hauteur d'écran :

| Modèle | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Hélice (les deux versions) | 81 053 (60) | 31 267 (25) | 9 069 (8) | 2 992 (2) | 180 (0) |  |
| Capot | 119 935 (47,6) | 40 018 (18) | 10 905 (7) | 1 349 (2) | 530 (0) |  |
| Moteur | 325 361 (160) | 116 718 (70,2) | 46 461 (36) | 16 142 (13) | 4 415 (3,5) | 82 (0) |
| Train avant | 185 140 (93) | 56 124 (28) | 13 274 (8) | 4 029 (2,6) | 1 591 (0) |  |
| Fuselage | 586 036 (155,1) | 88 329 (45,9) | 25 933 (16,2) | 11 573 (7) | 6 224 (0) |  |
| Aile gauche | 147 968 (140) | 58 523 (45) | 21 106 (15) | 7 895 (4,5) | 2 160 (0) |  |
| Aile droite | 134 827 (140) | 54 672 (45) | 19 446 (15) | 7 238 (4,5) | 1 994 (0) |  |
| Train principal gauche | 66 779 (45) | 24 798 (17) | 8 116 (6,5) | 2 380 (2,2) | 841 (0) |  |
| Train principal droit | 66 783 (45) | 24 799 (17) | 8 114 (6,5) | 2 388 (2,2) | 844 (0) |  |
| Poste de pilotage simple | 13 752 (22,4) | 1 636 (6,6) | 171 (2,3) | 10 (0) |  |  |
| Groupe de parc, sur demande | 73 566 (60) | 32 808 (26) | 11 619 (10) | 3 700 (3,2) | 778 (0) |  |
| Cales d'une roue, sur demande | 16 218 (34) | 3 808 (12) | 684 (4) | 116 (1,2) | 30 (0) |  |

Le groupe de parc et les cales ne sont affichés que sur demande ; ils s'ajoutent alors au total ci-dessous.

Le simulateur relève lui-même ces seuils selon le nombre de sommets de chaque niveau. Budget conseillé par le SDK pour l'avion entier, de près : 1 500 000 triangles ; d'après un calcul sur 16 000 places de caméra autour de l'avion, le modèle en affiche moins de 840 000 pour la moitié d'entre elles, et moins de 1 168 000 pour 95 %. Le conseil n'est dépassé que tout près de l'avion, surtout sous le nez : 1 498 000 au plus capot fermé, 1 672 000 capot ouvert, 1 770 000 avec le groupe de parc et les cales.

Mémoire des textures d'une livrée chargée : environ 590 Mo, et 690 Mo avec le groupe de parc et les cales. Le SDK conseille de 150 Mo pour un petit avion à 600 Mo pour un très grand, poste compris. Il faudra donc alléger l'extérieur avant d'ajouter le poste.

De très loin, l'avion garde environ 22 900 sommets, alors que le SDK en conseille 1 500 au plus : il reste reconnaissable, mais coûte un peu plus cher à afficher qu'un avion allégé à ce point.

## Nœuds utiles

- `TBM960_FUSELAGE` : `PORTE_CABINE`, `ESCALIER`, `RAMPE` (porte de cabine), `PORTE_PILOTE`, `MP_HAUT`, `MP_BAS` (porte pilote et marchepied), `PORTE_SOUTE` (coffre), `GPU_TRAPPE`, `GPU_CABLE` (prise de parc), `ISSUE` (issue de secours), `KARMAN_PORTE_OXY` (oxygène), `QUEUE_DIRECTION`, `QUEUE_PROFONDEUR_G`, `QUEUE_PROFONDEUR_D` (gouvernes), `QUEUE_TAB_DIR`, `QUEUE_TAB_PROF_G`, `QUEUE_TAB_PROF_D` (compensateurs), `IMMAT_G`, `IMMAT_D` (immatriculation) ; animations `COMPENSATEUR_DIRECTION`, `COMPENSATEUR_PROFONDEUR`, `GOUVERNE_DIRECTION`, `GOUVERNE_PROFONDEUR`, `ISSUE_SECOURS`, `PORTE_CABINE`, `PORTE_COFFRE`, `PORTE_PILOTE`, `TRAPPE_GPU`, `TRAPPE_OXYGENE`.
- `TBM960_HELICE` : `PROP_DETAIL` (avec `CONE_HELICE`, le cône séparé) et `PROP_ROTATION` ; animation `PROPELLER_PITCH`.
- `TBM960_CAPOT` : `CAPOT_FIXE` et `CAPOT_FIXE_2`, `PORTE_G`, `PORTE_D`, `TIRANT_G`, `TIRANT_D`, `TIGE_G`, `TIGE_D`, `FX_ECH_G` et `FX_ECH_D` (sortie des échappements, pour l'air chaud) ; animations `CAPOT_PORTE_G`, `CAPOT_PORTE_D`.
- `TBM960_MOTEUR` : `ARBRE_HELICE`, `COMPARTIMENT_MOTEUR` (masqué capot fermé), `MOTEUR_PUITS` (ce qui se voit par le puits du train), `MOTEUR_OUVERTURES` (ce qui se voit par la prise d'air et les échappements), `BOUCHON_HUILE`, `ATTACH_POINT_Oil_Dipstick` ; animation `MOTEUR_BOUCHON_HUILE`.
- `TBM960_TRAIN` : `TRAIN_MECANISME`, un nœud `TRAIN_...` par pièce mobile, `ROUE_DETAIL`, `ROUE_FLOUE`, `PHARE_TRAIN_DIODES`, `PHARE_TRAIN_LUMIERE` ; animations `TRAIN_AVANT`, `TRAIN_AVANT_DIRECTION`, `TRAIN_AVANT_ROUE`.
- `TBM960_AILE_GAUCHE` : `VOLET_G` (avec ses galets `GALET_...`), `VIS_I_G`, `VIS_E_G`, `ECROU_I_G`, `ECROU_E_G`, `BIELLE_0_G` à `BIELLE_4_G`, `AILERON_G`, `TAB_G`, `SPOILER_G`, les `COMMANDE_...` et les repères de feux `LUM_AILE_...` ; animations `VOLET_G`, `AILERON_G`, `COMPENSATEUR_AILERON_G`. L'aile droite a les mêmes noms avec `_D`, sans le compensateur.
- `TBM960_TRAIN_GAUCHE` : `JAMBE_G`, `COULISSE_G`, `ROUE_G`, `COMPAS_H_G`, `COMPAS_B_G`, `VERIN_CORPS_G`, `VERIN_TIGE_G`, `PORTE_JAMBE_G`, `BIELLE_PORTE_G` ; animations `TRAIN_PRINCIPAL_G`, `AMORTISSEUR_PRINCIPAL_G`, `ROUE_PRINCIPALE_G`. `TBM960_TRAIN_DROIT` : pareil avec `_D`.
- `TBM960_GROUPE_PARC` : `GROUPE_PARC_PLACE`, `CHARIOT`, `PORTE`, `CABLE`, `FICHE`, `ECRAN_ATTENTE`, `ECRAN_BRANCHE`, `ECRAN_SERVICE` ; animations `GPU_APPROCHE`, `GPU_CABLE`, `GPU_PORTE`, `GPU_SELECTEUR`, `GPU_BOUTON_MARCHE`, `GPU_ARRET_URGENCE`, `GPU_SECTIONNEUR`, `GPU_VENTILATEUR`.
- `TBM960_CALES_AVANT`, `TBM960_CALES_GAUCHE`, `TBM960_CALES_DROITE` : `CALES_DE_ROUE_MESH`, et deux zones de clic invisibles, `CALES_POSER` et `CALES_RETIRER`.

Les nœuds terminés par `_2` ou `_3` sont la suite du même maillage : le capot et le moteur sont découpés en morceaux de moins de 65 535 sommets, un choix de l'export et non une limite du format.

## Modifier ou reconstruire

Les scripts demandent Blender 5.2, l'exporteur du SDK MSFS 2024 et, pour les textures et les contrôles, Python avec `numpy`, `pillow` et `scipy`. La commande exacte est en tête de chaque fichier de `source\`.

| Étape | Hélice | Moteur et capot | Train avant | Fuselage (`source\fuselage\`) |
|---|---|---|---|---|
| Cotes | `cotes.py` | `cotes_moteur.py` | `cotes_train.py` | `cotes_fuselage.py`, `surface_fuselage.py` |
| Géométrie | `construire.py` | `construire_moteur.py` | `construire_train.py`, `pieces_train_*.py` | `construire_fus.py`, `pieces_fus_*.py` |
| Mouvements | `articulations.py` | `articulations.py` | `mouvement_train.py` | `mouvement_fus.py`, `mouv_fus_*.py` |
| Étiquettes | dans `peindre.py` | `decors.py`, avant la construction | `dessiner_train.py`, avant la cuisson | `dessiner_fus.py`, avant la construction |
| Cuisson des textures | `cuire.py` | `cuire_moteur.py` | `cuire_train.py` | `cuire_fus.py` |
| Peinture | `peindre.py` | `peindre_moteur.py` | `peindre_train.py`, `patine.py` | `peindre_fus.py`, `decoration.py`, `etiquettes_fus.py` |
| Modèle de travail | `finaliser.py` | `finaliser_moteur.py` | `finaliser_train.py` | `finaliser_fus.py` |
| Export MSFS | `exporter.py` | `exporter_moteur.py` | `exporter_train.py` | `exporter_fus.py` |

Les ailes avec le train principal, le groupe de parc et les cales partagent un atelier, `source\atelier\commun\`, avec un dossier par famille de pièces (`aile`, `gpu`, `cales`). La variable d'environnement `FAMILLE` choisit la famille. Ordre des programmes : `dessiner.py`, `construire_tout.py`, `cuire.py`, `peindre.py`, `etiquettes.py`, `finaliser.py`, `exporter.py`, `verifier_famille.py`, puis `source\assembler_famille.py` pour les ajouter à l'ensemble, les ailes d'abord. `croise.py` et `perce.py` cherchent les pièces qui se traversent et celles qui se verraient de dos ; `source\budget_triangles.py` calcule ce que le simulateur affiche au plus.

Après un export du capot : `noeuds_effets.py`, qui replace les deux repères des échappements. Le moteur en marche du visionneur vient de `marche_visionneur.py`, avec les relevés de `releves_films.json` et les tables de `engines.cfg`.

Ensuite : `assembler.py`, `visionneur_donnees.py` puis `visionneur.py`, et `rendre.py`, `rendre_train.py` ou `fuselage\rendre_fus.py` pour les images. L'export du train et du moteur tient compte du fuselage si `TBM960_FUSELAGE.blend` est là : la peau du fuselage remplace alors leurs raccords provisoires.

Contrôles : `essai_regime.py` (l'hélice et les tables du moteur contre les films, hors simulateur), `essai_marche.mjs` (la même chose pour le visionneur, avec Node), `verifier_accord_textures.py` (les textures vont-elles avec les modèles ?), `verifier_export.py`, `verifier_export_moteur.py`, `verifier_export_train.py`, `fuselage\verifier_export_fus.py`, `verifier_integration.py`, `verifier_paquet.py`, `verifier_trous.py`, `verifier_mouvements.py`, `verifier_assemblage.py`, `controle_train.py`, `collisions_train.py`, `fuselage\controle_fus.py`, `fuselage\collisions_fus.py`.

- L'exporteur du SDK (8.4.1) s'arrête si Perforce n'est pas installé. `source\msfs.py` contourne ce défaut pendant l'export, sans modifier le SDK.
- Un export lancé à la main depuis Blender garde les comportements mais efface les commentaires des XML. `comportements.py` les remet.

## Sources

- Ailes : [manuel des TBM 700 A et B](https://www.caijets.com/wp-content/uploads/2022/01/TBM700A-BHandbook.pdf) (cotes et profils), [photo du TBM 940 de la DGA](https://www.tbm.aero/media/cache/scale1/medias_front/pages/1159462021_tbm-dga-delivery-6.webp) et [N883CA](https://upload.wikimedia.org/wikipedia/commons/e/e2/N883CA_Socata_TBM_700_C-N_567_%285689537106%29.jpg) (volets à 34°), pièces déposées : [rail extérieur](https://baspartsales.com/products/t700a5755054001-socata-tbm-700-outboard-flap-track-assembly-rh), [chariot intérieur](https://baspartsales.com/products/t700a5755097001-socata-tbm-700-inboard-flap-carriage-rh), [chariot central](https://baspartsales.com/products/t700a5755061101-socata-tbm-700-center-flap-carriage-rh)
- Feux de bout d'aile : [Whelen 71170](https://cdn.shopify.com/s/files/1/0080/5598/0128/files/14327.pdf)
- Train principal : photos officielles de Daher, dessins Parker 40-489 et 30-311, [catalogue des pneus Goodyear](https://www.goodyearaviation.com/resources/pdf/Aviation-Databook-2022.pdf), films d'un TBM 850 sur vérins ([1](https://www.youtube.com/watch?v=W8sqaZ-EyUo), [2](https://www.youtube.com/watch?v=cT6woMvPWWU)), [photo de face de l'AOPA](https://www.aopa.org/-/media/Images/AOPA-Main/News-and-Media/Publications/Pilot-Magazine/2024/2411/Turbine/24_TBM_960_02.jpg)
- [Vidéo de référence, visite avant vol du TBM 960](https://www.youtube.com/watch?v=V0XP2xJzegQ&t=1108s) et images fournies
- [Daher, page TBM 960 : trois vues et photos](https://www.tbm.aero/page/tbm960) et [tubes d'échappement du catalogue](https://www.tbm.aero/upgrade-catalog/upgrade/fiche/31)
- [Daher, manuel d'information pilote du TBM 960](https://www.tbm.aero/medias_front/documents/153549PIM-TBM-960.pdf) ; manuels des [TBM 940](https://www.flythetbm.com/pims/pim_940.pdf), [TBM 980](https://www.tbm.aero/medias_front/documents/110923PIM-980.pdf), 900, 910 et 930
- [Daher, guide du TBM](https://huginnaviation.com/wp-content/uploads/2025/05/DAHER-TBM-Essential-Guide.pdf) et [guide des intérieurs](https://ras.de/wp-content/uploads/2025/01/tbm960-interior-guide.pdf)
- [EASA, certificat de type du TBM](https://www.easa.europa.eu/en/downloads/16508/en) (débattements des gouvernes), [certificat moteur IM.E.008](https://www.easa.europa.eu/en/downloads/7787/en) et [certificat de l'hélice](https://www.easa.europa.eu/en/downloads/22165/en)
- Photos de TBM 960 sur Wikimedia Commons : [OE-EMH](https://upload.wikimedia.org/wikipedia/commons/5/53/OE-EMH_-_Socata_TBM960_-_Aerodrome_d%27Aubenas_dec_2024.jpg), [F-HAHF](https://upload.wikimedia.org/wikipedia/commons/0/0b/Daher_TBM_960_%28F-HAHF%2C_cn_1409%29_%2810-20-2022%29.jpg) et [au salon EBACE 2023](https://upload.wikimedia.org/wikipedia/commons/1/17/EBACE_2023%2C_Le_Grand-Saconnex_%28EB237651%29.jpg), [N330KT](https://upload.wikimedia.org/wikipedia/commons/9/91/Daher_TBM_960_%28N330KT%2C_cn_1524%29_%284-9-2024%29.jpg), [N961PG](https://upload.wikimedia.org/wikipedia/commons/8/8c/Daher_TBM_960_%28N961PG%2C_cn_1523%29_%284-13-2024%29.jpg), [N960DH](https://upload.wikimedia.org/wikipedia/commons/e/e1/Daher_TBM_960_%28N960DH%2C_cn_1468%29_%287-29-2023%29.jpg), [N4MD](https://upload.wikimedia.org/wikipedia/commons/4/40/Daher_TBM_960_%28N4MD%2C_cn_1469%29_%2811-9-2024%29.jpg)
- [Reportage dans l'usine de Tarbes](https://thegoodlife.fr/the-good-factory-daher-entre-histoire-et-innovation/) (cellule nue)
- Moteur et hélice en marche : films du TBM 960, [démarrage](https://www.youtube.com/watch?v=WNnnKuvnjEw), [vol complet](https://www.youtube.com/watch?v=Gt0LAkOTWjw), [hélice vue de l'extérieur](https://www.youtube.com/watch?v=uPAzKxq-JRY), [départ à chaud et arrêt](https://www.youtube.com/watch?v=R0ANsPfTNiI) ; [formules du moteur dans MSFS](https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/engines/engines.cfg-additional-information/)
- Vidéos : [portes et escaliers](https://www.youtube.com/watch?v=-LVYY-tjs-k), TBM 850 sur vérins (vitesse du train), TBM 900 (fond du puits) ; photos de pièces déposées de TBM 700
- [AOPA, photo du TBM 960 modèle 2024 vu de face](https://www.aopa.org/-/media/Images/AOPA-Main/News-and-Media/Publications/Pilot-Magazine/2024/2411/Turbine/24_TBM_960_05.jpg)
- [Pratt & Whitney Canada, dossier de presse PT6E-66XT](https://www.rtx.com/fr/prattwhitney/lp/pt6e-66xt-engine-press-kit)
- [Daher, annonce du TBM 960 modèle 2024 et de son phare](https://daher.com/en/dahers-latest-tbm-960-version-makes-its-u-s-air-show-debut-at-the-2024-sun-n-fun-aerospace-expo/)
- Hartzell, [manuel 486](https://hartzellprop.com/MANUALS/486-0000-A.pdf) et manuel 480
- [Batterie Concorde RG-380E/44, dimensions](https://ww2.txtav.com/Parts/PartSearch/PartsDetail/RG-380E-44)
- Groupe de parc : planches du dossier « GPU-Raystudio-4K » ; normes de la prise [MS3506](https://everyspec.com/MS-Specs/MS3/MS3000-MS3999/download.php?spec=MS3506C.014682.PDF) et de la fiche [MS25488](https://everyspec.com/MS-Specs/MS2/MS25000-MS25999/download.php?spec=MS25488F.014684.PDF) ; [ITW GSE](https://itwgse.com) pour l'intérieur
- Cales : [fiche du produit](https://tarmac-equipements.fr/produit/paire-de-cales-avion-en-caoutchouc-noir-30-cm-77-kg/), photos des TBM 960 [N960SA](https://www.flickr.com/photos/jersey-airport/52694295819/) et [D-FOXX](https://www.flickr.com/photos/markp51/55371983211/), et [documentation officielle des cales](https://docs.flightsimulator.com/msfs2024/retail/models-and-textures/modeling/aircraft/airframe/covers-chocks-and-pins/)
- Vol : [modèle de vol](https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/flight_model.cfg/), [moteur](https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/engines.cfg/) et [loi de la manette](https://devsupport.flightsimulator.com/t/turbine-engine-speed-law-tuning-improvements-in-su6/18165) dans la documentation et le forum d'Asobo ; [étude du BEA sur les monoturbopropulseurs](https://bea.aero/fileadmin/uploads/tx_scalaetudessecurite/pertes.de.controle.sur.monoturbopropulseur.rapide_02.pdf) ; [essai du TBM 850](https://flightglobal.com/flight-test-eads-tbm850-propelled-to-success/68323.article). Le PC-12 et le TBM 930 du simulateur ont été mesurés en vol pour comparer, sans rien en recopier
- [Documentation du SDK MSFS 2024](https://docs.flightsimulator.com/msfs2024/retail/)
