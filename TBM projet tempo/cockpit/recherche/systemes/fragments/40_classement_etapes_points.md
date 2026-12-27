## 7. Classement des systèmes

« Déjà simulé » vient de la documentation du SDK [D SDK]. Le reste est [E]. Efforts : **petit** = réglage et quelques comportements ; **moyen** = une fonction de module et son essai ; **gros** = plusieurs fonctions liées, longues à caler.

{{CLASSEMENT}}

Compte : {{COMPTE_EFFORT}}.

**Les cinq morceaux difficiles** [E], du plus au moins risqué :
1. Pages de l'avionique : tout le reste peut marcher sans elles, mais ne se voit pas. C'est l'autre domaine.
2. Moteur et FADEC : caler les tables sur 21 points à la fois.
3. Air : la version du SDK change, et un programme ne peut donner qu'une altitude cabine visée.
4. Automanette et protections : seuils inconnus.
5. HomeSafe : atterrissage automatique complet.

## 8. Ordre proposé, étape par étape

Règle : une étape n'est finie que quand son essai en vol passe. Ordre [E], critères tirés du manuel [D].

{{ETAPES}}

**Pourquoi cet ordre** [E]
- L'électricité d'abord : tout en dépend, et elle est presque toute native.
- Le moteur ensuite : il donne l'air chaud, la génératrice et les performances. Demande déjà les ailes pour voler.
- Les étapes 3 et 4 peuvent être menées en parallèle de la fin de l'étape 2.
- Les alarmes viennent après les systèmes : un message n'a de sens que si la grandeur existe. Mais les voyants de chaque panneau se font avec leur système.
- HomeSafe en dernier : il se sert de tout.

**Essai court à refaire après chaque étape** [E] : départ à froid avec la liste de la page 330, un tour de piste, arrêt complet. Rien ne doit avoir reculé.

## 9. Points de performance à atteindre

**Conditions du manuel** [D 505, 478, 566] : BLEED sur AUTO, lisse en croisière, piste dure, sèche, plate, sans vent. Dans le simulateur : météo « ciel clair », qui donne l'atmosphère standard [E, à vérifier au banc].

**Lecture.** Croisière : couple ; débit ; vitesse indiquée ; vitesse vraie. Décollage et atterrissage : roulage ; distance au passage des 50 ft. Les tolérances sont toutes [E].

{{POINTS}}

**Tolérances générales** [E]

| Grandeur | Tolérance | Raison |
|---|---|---|
| Vitesse vraie | ± 2 % | 5 à 6 kt : visible sur un plan de vol, pas plus |
| Débit | ± 3 % | moins de 2 USG/h |
| Couple maximal selon l'altitude | ± 1 point en ISA, ± 2 sinon | c'est le réglage du FADEC |
| Vitesse verticale, temps de montée | ± 5 % | lecture du manuel elle-même arrondie |
| Distances de piste | ± 10 % | dépend du pilotage |
| Décrochage | ± 2 kt | arrondi du tableau |
| Altitude cabine | ± 300 ft | lecture de la courbe p. 418 |
| Minuteries | ± 1 s | une image de retard ne se voit pas |

### 9.1 Vitesse de rotation selon la masse

[M, tracé vectoriel de la figure p. 351, ± 5 lb]. Le pilote la lit sur cette courbe [D 350, 351] : le manuel ne dit pas que les écrans l'affichent. À mettre dans la liste ou la tablette [E].

{{VR}}

Entre deux points, interpoler. 90 kt jusqu'à 7 615 lb. Les tableaux de décollage emploient 77, 85 et 90 kt [D 480-487].

### 9.2 Points de réserve

À prendre si un doute reste après les points principaux.

| Cas | Attendu | Page |
|---|---|---|
| RCR, ISA, FL310, 7 100 lb | 74 % ; 50,3 USG/h ; 182 ; 303 | 535 |
| LRCR, ISA, FL310, 7 100 lb | 47 % ; 35,9 ; 150 ; 252 | 551 |
| MXCR, ISA, FL280, INERT SEP et P2.5 HI | 60 % ; 47,6 ; 168 ; 267 | 526 |
| MXCR, ISA + 20, FL200 | 100 % ; 70,4 ; 212 ; 304 | 508 |
| MXCR, ISA - 20, FL310 | 96 % ; 65,1 ; 208 ; 329 | 502 |
| Décollage, 7 615 lb, ISA + 37, niveau de la mer, INERT SEP | TRQ 68 % ; 3 085 ; 4 170 ft | 487 |
| Atterrissage, 6 250 lb, 8 000 ft, ISA | 1 610 ; 2 690 ft | 568 |

Corrections de décollage [D 478] : -10 % par 10 kt de face, +30 % par 10 kt arrière ; herbe dure +7 %, courte +10 %, haute +25 % ; piste mouillée +15 %, glissante +30 %.

### 9.3 Ce que ces nombres disent du moteur [E, calcul]

Consommation spécifique déduite des tableaux MXCR, avec 895 SHP à 100 % et 6,7 lb/USG :

| Altitude | lb par SHP et par heure |
|---|---|
| Niveau de la mer | 0,66 |
| FL100 | 0,57 |
| FL200 | 0,52 |
| FL260 à FL310 | 0,50 |

- Le débit ne suit pas seulement la puissance : il baisse avec l'altitude. La table de débit doit donc dépendre de l'air ambiant.
- 100 % de couple tient jusqu'au FL270 en croisière ISA, puis 98 % au FL280 et 87 % au FL310 [D 505].
- La vitesse compte : au FL260 par -22 °C, 94 % en croisière mais 82 % en montée à 124 KIAS [D 426]. L'air entre mieux à 200 kt.
- Le séparateur coûte cher en altitude : 85 % au FL200 et 64 % au FL280 [D 519], contre 100 et 98 %. Une perte fixe de 12 %, comme par défaut dans MSFS, ne convient pas : **la perte doit croître avec l'altitude**, donc passer par le module.

### 9.4 Les tableaux sont-ils réalistes ?

Oui, au FL310. Un essai en vol publié [W AOPA juin 2022] tombe dessus à moins de 1,5 % près :

| FL310, 8 °C au-dessus de l'ISA | Vol publié | Tableaux p. 506 et 507, 7 100 lb, interpolés [E] |
|---|---|---|
| Vitesse vraie | 316 KTAS | 318 KTAS |
| Débit | 56 USG/h | 55,3 USG/h |
| Altitude cabine | 9 800 ft | 9 800 ft (courbe p. 418) |

La masse de l'avion n'est pas donnée dans l'article.
