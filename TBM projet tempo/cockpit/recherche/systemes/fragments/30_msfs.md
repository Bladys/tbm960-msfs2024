## 5. MSFS 2024 : ce qu'il simule, ce qu'il faut écrire

Source : documentation du SDK, `https://docs.flightsimulator.com/msfs2024/retail/`, lue le 23 décembre 2026. Copie de travail : `recherche/systemes/sdk/`, et le dossier temporaire `refs` de la session.

### 5.1 Versions

| Version | Apport utile | Marque |
|---|---|---|
| 1.8.1 (build 2603316) | **installée ici** | [M sur C:/MSFS 2024 SDK] |
| 1.8.2 | dernière des notes en ligne : air version 3, nouveau compresseur, débit réglable par sortie d'air | [D SDK, notes de version] |
| 1.8.0 | comportements pour plusieurs disjoncteurs ; marge de 10 % au-dessus de la vitesse limite | [D SDK] |
| 1.7.3 | puissance commandable par un programme ; **variables L: acceptées dans la configuration électrique** ; tension minimale par circuit | [D SDK] |

Passer à 1.8.2 avant l'étape 5 (air) [E].

### 5.2 Système par système

| Système | Déjà dans le simulateur [D SDK] | Limite trouvée |
|---|---|---|
| Électricité | circuits (71 types), barres, lignes, relais, diodes, transformateurs, batterie au plomb qui se décharge et s'use, génératrices, prise de parc, disjoncteurs avec courant nominal et courbe de déclenchement, connexions débranchables | la logique du coffret EPS se fait par relais et variables, ou par module |
| Carburant | réservoirs, conduites, jonction à choix, vannes, pompes avec mise en marche sous un seuil de pression, déclencheurs (niveau, écart) avec délais | pas de séquenceur tout fait ; pas de filtre qui se colmate |
| Hydraulique | réservoir, pompe électrique, accumulateur, vannes, vérins de train, freins et volets | pompe à main : à construire |
| Air | prélèvement moteur, entrée d'air, compresseur, groupe, mélangeur, zones avec volume et fuite, sorties, vannes de décharge | pression différentielle maximale de 8,6 psi par défaut : mettre 6,2. L'altitude cabine **visée** se règle par événement ; l'altitude obtenue, sa vitesse et ΔP se lisent seulement |
| Givre | formation sur l'avion et le pitot, boudins ou chauffage, taux de dégivrage, décalques de givre | pas de détecteur, pas de cycle, pas de zones. Quantité de givre en lecture seule |
| Oxygène | **rien trouvé** dans les pages lues | tout est à écrire |
| Turbine libre | tables Ng, couple, ITT, débit ; démarreur ; bougies ; limite de couple ; coupures simples sur couple, Ng et température ; perte de couple du séparateur (12 % par défaut) ; drapeau ; reverse | pas de démarrage surveillé, pas de ventilation, pas de voies, pas de modes dégradés |
| Pilote automatique | modes classiques, automanette simple, manette immobile ou non, TO/GA | modes FMS, index et protections du 960 absents |
| Usure | 19 catégories, composants usés ou en panne, réglage par avion | voir 5.4 |
| Visite avant vol | zones, caméras, caches, cales, lien avec les listes | le contenu est à écrire |

### 5.3 Ce qu'un programme peut écrire

Relevé dans la colonne « réglable » de la documentation [D SDK].

| Oui | Non, lecture seule |
|---|---|
| Ng commandé, **si** la commande extérieure est activée (TURB ENG COMMANDED N1 OVERRIDE ACTIVE) | hélice en drapeau (PROP FEATHERED) |
| pas d'hélice forcé (PROP BETA FORCED ACTIVE et POSITION) | position de l'interrupteur d'allumage |
| Ng, couple, ITT, débit, combustion, pression et température d'huile | interrupteur de réchauffage pitot |
| pressions de carburant, quantités par réservoir | quantité d'huile |
| états des circuits, barres, lignes, batterie, disjoncteurs, génératrice | alarme native de train |
| positions de train, volets, trims | niveau d'usure, état usé ou en panne |
| dépression, feu moteur, portes, caches, MASTER WARNING, braquage maximal | altitude cabine, vitesse verticale et ΔP de la cabine |

**Le pas forcé bouge à 5°/s, vitesse fixe.** De 19,5° à 86,1° il met donc 13 s ; de 19,5° à -9,3°, 6 s [E, calcul]. Il ignore le petit pas mais respecte le pas maximal [D SDK].

### 5.4 Pannes et usure natives

- Pannes à commande simple [D SDK] : électricité, moteur, hydraulique, freins gauche, droit et totaux, pitot bouché, statique bouchée, dépression.
- Chaque disjoncteur, circuit ou ligne peut aussi être mis en panne par l'usure ou par écriture d'état.
- L'usure se coupe en entier, par catégorie ou par élément dans `gameplay.cfg` [D SDK]. Dommages de turbine : seuil de couple par `max_safe_torque` ; `ITT_max_safe` à -1 coupe les dommages dus à la température.
- **Cas vécu** [W, forum Just Flight] : sur le TBM 850 de Black Square, l'usure native a détruit la turbine au-dessus de 102 % de couple, alors que la page de l'add-on montrait 100 % de santé. Le 960 a le droit d'aller à 118 % pendant 20 s : régler `max_safe_torque` à 118 au moins, ou couper la catégorie moteur [E].
- La coupure tient-elle en mode carrière ? Question posée aux développeurs, sans réponse d'Asobo [W].

### 5.5 État gardé d'un vol à l'autre

- Natif : sections de variables dans `systems.cfg`, enregistrées dans un fichier d'état [D SDK].
- Problème signalé [W, forum des développeurs] : après fermeture du simulateur, l'état ne revenait pas sur SU4 ; correction partielle annoncée en mars 2026 dans la version d'essai SU5.
- Solution sûre [E] : le module écrit son propre fichier dans `\work`, seul dossier où il peut écrire [D SDK].

### 5.6 Module WASM : règles et outils

- Déclaré dans `systems.cfg`, dans le même paquet que l'avion. Appelé à chaque image. Un seul fil d'exécution par module [D SDK].
- Il lit le paquet, il écrit seulement dans `\work`. Sur le Marketplace, il ne peut pas lire les fichiers moteur, modèle de vol, systèmes et XML : **les tables du FADEC doivent donc être dans le module** [D SDK].
- Outils vus sur cette machine [M] : compilateur et bibliothèques livrés avec le SDK (`WASM/llvm/bin`, `wasi-sysroot`, `MSFS_WasmVersions.a`) ; Visual Studio 2022 Community avec Clang, **mais l'outillage MSFS n'y est pas intégré** ; Rust 1.100.1 avec les cibles WASM. Le SDK cite VS 2019 avec Clang (page générale) et « 2019 ou 2022 » (page de l'avion d'exemple). **Aucun module n'a été compilé pour vérifier.**
- Modèles de comportement tout faits dans `Asobo_EX1` : boutons, leviers, disjoncteurs, dégivrage, électricité, moteur, carburant, train, éclairage, air, sécurité.

### 5.7 État de notre paquet

Lu dans la version 0.3.0, sans rien modifier [M].

| Fichier | Présent | Manque |
|---|---|---|
| `systems.cfg` | électricité version 2.3 : **une** barre, batterie 24 V 42 Ah, une génératrice 300 A, prise de parc, 13 circuits | 8 barres, tous les disjoncteurs, ST-BY |
| `systems.cfg` | sections hydraulique et air | elles sont vides ; dégivrage à 0 ; pas de pilote automatique |
| `engines.cfg` | premiers réglages : pas 19,5 / 86,1 / -9,3°, 1 925 tr/min, couple 2 442 lb·ft, ralenti 58,5 %, démarreur coupé à 45 % | tables à caler sur le chapitre 9 ; protections à 0 |
| Carburant | deux réservoirs de 150,5 USG, 4,5 non utilisables chacun, jonction | pompes, séquenceur |
| `gameplay.cfg` | usure coupée en entier | — |
| Modèle | poste dessiné | aucun instrument qui marche, pas de son, pas d'ailes, pas de train principal |
| Module, fichier d'état | rien | tout |

## 6. Ce que veut dire « study level »

### 6.1 Définition

- Pas de définition officielle. C'est un terme de communauté, parfois un argument de vente [W, msfsaddons ; W, forum MSFS].
- Idée commune [W] : on peut apprendre l'avion réel avec, son manuel réel sert de mode d'emploi, les systèmes agissent les uns sur les autres, les pannes suivent les vraies procédures, le vol est vérifié par des pilotes du type.

### 6.2 Ce qu'annoncent les avions reconnus

Pages publiques lues, résumées [W]. « — » = pas dit sur la page lue.

| Avion | Systèmes | Pannes | Usure et état gardé | Moteur | Manuel |
|---|---|---|---|---|---|
| Black Square TBM 850 (MSFS) | 15 barres, plus de 85 circuits | plus de 95 : au hasard, selon une durée de vie, ou programmées | usure gardée ; plus de 260 variables enregistrées | santé du moteur, démarrages trop chauds | plus de 100 pages, 55 procédures, 600 lignes de liste, tablette |
| Hot Start TBM 900 (X-Plane) | toutes les barres | disjoncteurs liés aux pannes | usure toujours active, page de maintenance, état gardé | consommation à quelques pour cent près | — |
| A2A Comanche 250 (MSFS 2024) | modèle propre à l'éditeur, disjoncteurs qui marchent, carburant avec impuretés | réglables, sans liste | avion « persistant », usure réglable, huile qui se dégrade | calcul par cylindre, analyse sur tablette | — |
| Fenix A320 (MSFS) | 288 disjoncteurs | plus de 200 | — | — | — |
| PMDG 737 (MSFS 2024) | alarmes avec délais de 1 à 60 s | presque toutes celles du manuel d'urgence ; au hasard, selon l'usage ou programmées [vu dans un résumé de recherche] | modèle de durée de vie | — | — |
| SimWorks PC-12/47 (MSFS 2024) | commande de carburant refaite | — | — | ITT, petit pas et reverse refaits | PDF ; visite avant vol native ; plus de 2 800 sons |

### 6.3 Notre grille [E]

Un avion passe la barre si ces dix points sont vrais.

| N° | Exigence | Étape |
|---|---|---|
| 1 | Le manuel réel suffit : chaque geste des sections 3, 3A et 4 marche et produit l'effet décrit | 1 à 8 |
| 2 | Chaque disjoncteur coupe ce que dit le tableau | 1 |
| 3 | Un mauvais démarrage a une suite : arrêt automatique, puis dépassement enregistré | 2 |
| 4 | Les points du chapitre 9 sont tenus | 2, 4, 5, 6 |
| 5 | Les systèmes se parlent : une génératrice perdue change le givre, l'air, le carburant | 1 à 6 |
| 6 | Les {{N_CAS}} messages sortent pour la bonne raison, au bon délai | 7 |
| 7 | Au moins 50 pannes, au choix ou au hasard, traitables avec le manuel | 9 |
| 8 | L'état revient au vol suivant : carburant, batterie, oxygène, usure, disjoncteurs, positions | 9 |
| 9 | Un guide en français, une liste de contrôle dans le simulateur | 9 |
| 10 | Les réglages gênants se coupent : usure, pannes, dépassements | 9 |

Reste à faire relire par un pilote de TBM : nous n'en avons pas [E].

