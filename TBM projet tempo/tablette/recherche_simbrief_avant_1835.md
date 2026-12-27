# SimBrief sur la tablette : comment font les autres

Recherche du 24/12/2026, avant de construire la fonction. On s'inspire des usages ; aucun code, dessin ni texte n'est recopié.
« Lu » = sous-titres de la vidéo ; « vu » = capture regardée au moment indiqué.

## 1. Les vidéos regardées

### SimWorks PC-12, tablette de la version 1.7 (chaîne Les O'Reilly)
<https://www.youtube.com/watch?v=ARs4QHpCNrI>

| Moment | Ce que fait l'éditeur | Ce qu'on retient |
|---|---|---|
| 3:20 à 4:00 (lu) | Page SimBrief : « tout charger », ou séparément équipage, passagers, fret, carburant ; le carburant de l'étape sert à montrer le centrage à l'arrivée | Un bouton qui charge tout, et deux boutons séparés masse / carburant |
| 4:00 (lu) | Carburant : raccourcis 25, 50, 75, 100 %, répartis dans les deux ailes | Toujours moitié-moitié |
| 6:20 (lu) | Réglage : activer SimBrief, saisir son identifiant, rafraîchir ; un message dit quand rien n'est disponible | Même endroit, et un bouton « vérifier » |
| 7:20 à 8:20 (lu), 7:26 (vu) | Charge 2 pilotes, 5 passagers de l'avant vers l'arrière, le fret et le carburant de bloc, dit ce qui a été chargé, et tout reste modifiable à la main | Message de ce qui a été chargé ; la page des masses reste maîtresse |
| 8:37 (vu) | Carburant et domaine de centrage sur la même page, avec les points de masse | Points au décollage, à l'atterrissage et sans carburant |

### PMDG, calculateur de performances de la tablette (chaîne A330 Driver)
<https://www.youtube.com/watch?v=ng8uTKnUEWk>

| Moment | Ce que fait l'éditeur | Ce qu'on retient |
|---|---|---|
| 2:00 (lu) | Reprise depuis le plan, ou saisie à la main | Les deux, toujours |
| 2:20 (lu) | Le pilote choisit la piste, ses données se remplissent | Liste des pistes, un clic remplit tout |
| 2:40 (lu) | L'état de la piste reste à vérifier par le pilote | L'état de piste n'est jamais deviné |
| 4:00 (lu) | Préférer la masse réelle de l'avion à celle du plan | Masse « du simulateur » par défaut |
| 15:20 (lu) | Météo importée ou saisie | Une source par bloc |
| 16:00 (lu) | Vent variable compté comme vent arrière entier : garder le pire cas | Vent variable (VRB) compté vent arrière |
| 21:30 (vu) | Trois blocs Terrain / Avion / Météo, chacun avec son bouton de reprise ; dessin de la piste et du point d'arrêt ; « effacer » et « calculer » | Trois blocs avec leurs sources ; dessin de la piste |

### Navigraph (officiel), calculs de décollage et d'atterrissage de SimBrief
<https://www.youtube.com/watch?v=b6i0L6CGhH4>

| Moment | Ce que fait l'éditeur | Ce qu'on retient |
|---|---|---|
| 1:20 (lu) | Remplissage depuis le dernier vol | Bouton « du plan » |
| 2:40 (lu) | Vitesses, puis marge d'arrêt en pieds | La marge en chiffres, pas seulement « bon / mauvais » |
| 5:00 (lu) | Atterrissage avec 15 % de marge de sécurité | On montre la distance du manuel et la marge, sans la gonfler en cachette |
| 5:20 et 5:48 (lu, vu) | Bandeau rouge quand la piste est trop courte ; on change une donnée et on recalcule | Bandeau rouge qui nomme la limite dépassée |

### Black Square TBM 850, tablette (chaîne NaviSim101)
<https://www.youtube.com/watch?v=Y43_7bfuNK0>

| Moment | Ce que fait l'éditeur | Ce qu'on retient |
|---|---|---|
| 10:34 à 13:39 (lu), 11:42 (vu) | Page de chargement : gallons / livres / kilos d'un clic, autonomie et distance suivent le carburant, une masse par siège sur une vue de dessus, un clic vide la case, environ 170 lb par personne | Plan des sièges, calcul immédiat, conversion partout |
| 13:20 à 14:00 (lu) | Le copilote n'apparaît qu'au-dessus d'une masse crédible | Pas de passager de 5 kg : une masse trop faible va en bagages |

### iniBuilds A350, version 1.0.7 (chaîne seven3simmer)
<https://www.youtube.com/watch?v=XnJz8wFstv4>

| Moment | Ce que fait l'éditeur | Ce qu'on retient |
|---|---|---|
| 1:40 (lu) | Bouton d'import du plan | Un seul bouton, bien visible |
| 3:20 à 3:40 (lu) | La feuille de charge montre la masse sans carburant et le carburant importés, à comparer au plan | Plan et avion côte à côte |
| 4:00 (lu) | Un bouton pour la masse, un autre pour le carburant ; rien n'est écrit avant le clic | Montrer, vérifier, puis appliquer |

### Tablette de MSFS 2024, aviation générale (chaîne P Gatcomb)
<https://www.youtube.com/watch?v=cSFq37tc43Q>

| Moment | Ce que fait l'éditeur | Ce qu'on retient |
|---|---|---|
| 2:20 (lu) | Choisir une piste calcule aussitôt | Pas de bouton « calculer » : le résultat suit chaque saisie |
| 3:00 (lu) | Bascule METAR / vent saisi, recalcul en direct | Même chose |
| 3:20 à 4:00 (lu), 3:46 (vu) | Bascule décollage / atterrissage, « piste non adaptée », comparaison avec une autre piste ; piste dessinée avec le roulage et la distance totale | Bascule et barre de distances sur la piste |
| 4:40 à 5:00 (lu) | Les masses ne partent dans l'avion qu'après le bouton de chargement | Même règle |

### FlyByWire, flyPad
- <https://www.youtube.com/watch?v=cx-iY2Eb7JU>, 0:22 (lu) : le carburant de bloc de SimBrief comprend déjà le roulage, il ne faut pas l'ajouter une seconde fois. Retenu : on charge `plan_ramp` tel quel.
- <https://www.youtube.com/watch?v=l_5J7ZuEEtk> (officielle) : musique seule, aucune parole.
- Réglages : <https://docs.flybywiresim.com/aircraft/common/flypados3/settings/> ; l'identifiant SimBrief est rangé dans « 3rd Party Options », exactement ce que demande l'utilisateur.
- Performances : <https://docs.flybywiresim.com/aircraft/common/flypados3/performance/> ; reprise du plan ou du METAR, la piste remplit cap, longueur, altitude et pente ; vent du METAR (vrai) converti en magnétique ; vent variable compté au pire ; rafales non comptées dans les distances.

### Fenix A320 (chaîne SizzlingPopcorn)
<https://www.youtube.com/watch?v=-RHNbFzHnq4>

**Limite honnête** : pas de sous-titres. Seulement vu : à 8:42, des cartes départ / arrivée / dégagement à côté du texte complet du plan (cela ressemble à l'application Navigraph, pas à la tablette Fenix) ; à 1:02, un message de chargement de l'avion depuis la tablette Fenix. La description dit que plan, passagers et carburant sont synchronisés depuis la tablette. Retenu : trois cartes de terrains côte à côte.
Une autre vidéo, <https://www.youtube.com/watch?v=RD7FyDkpngY>, n'a rien donné d'exploitable.

## 2. Ce que tous font, et qu'on fait aussi

1. L'identifiant est dans les réglages, saisi une fois.
2. Le plan se télécharge sur un clic, jamais tout seul.
3. Rien n'est écrit dans l'avion sans un second clic, après avoir montré le résultat.
4. Masse et carburant peuvent être chargés séparément.
5. Pour les performances : trois blocs (piste, avion, météo), chacun rempli à la main, depuis le simulateur ou depuis le plan ; la marge est donnée en chiffres et la piste est dessinée.

## 3. SimBrief : ce qui est vérifié

- Documentation : <https://developers.navigraph.com/docs/simbrief/fetching-ofp-data>. Adresse `https://www.simbrief.com/api/xml.fetcher.php?userid=…` (« Pilot ID »), 200 si tout va bien, 400 en cas d'erreur.
- Message officiel du forum : <https://forum.navigraph.com/t/fetching-a-users-latest-ofp-data/5297>. `json=v2` est conseillé aux nouveaux programmes ; `json=1` reste servi ; il ne faut appeler que sur une action de l'utilisateur, jamais en boucle (exclusion automatique).
- **Essayé avec l'identifiant bidon 0 seulement** : code HTTP 400, `Content-Type: application/json`, `Access-Control-Allow-Origin: *`, corps `{"fetch":{"userid":"","static_id":"","status":"Error: Unknown UserID","time":"0"}}`. La page a donc le droit de lire la réponse, même en erreur.
- `OPTIONS` répond 400 : il faut une demande GET simple, **sans en-tête ajouté**, pour que le navigateur n'envoie pas de question préalable.
- **Pas vu** : une vraie réponse réussie (il aurait fallu l'identifiant de quelqu'un). La forme vient des définitions publiques ; le lecteur accepte les deux formes (nombres en texte, dates en secondes ou en ISO, durées en secondes ou en HH:MM:SS, éléments vides `{}`), et refuse le reste.

## 4. Pistes du simulateur : noms d'appels

Lus dans le code public de Microsoft, <https://github.com/microsoft/msfs-avionics-mirror> (dossier `src/sdk/navigation`, fichiers `FacilityLoader.ts`, `Facilities.ts`, `Icao.ts`, `RunwayUtils.ts`), et retrouvés dans le paquet `@microsoft/msfs-sdk` 2.3.3 :
`RegisterViewListener("JS_LISTENER_FACILITY")`, `LOAD_AIRPORT_FROM_STRUCT`, évènement `SendAirport`, `START_NEAREST_SEARCH_SESSION_WITH_STRUCT`, `SEARCH_NEAREST`, évènement `NearestSearchCompletedWithStruct`, `SEARCH_BY_IDENT_WITH_STRUCT`, `GET_METAR_BY_IDENT`.
Cap des pistes : vrai. Longueurs et altitudes : mètres. Seuils décalés compris dans la longueur.

## 5. Manuel du TBM 960

- Vent de travers démontré : **20 kt** (page 4.5.25 ; répété figure 5.7.1).
- Distances : -10 % par 10 kt de face, +30 % par 10 kt d'arrière ; +7 % herbe rase et dure, +10 % herbe courte, +15 % mouillé, +25 % herbe haute, +30 % glissant.
- Atterrissage du tableau : train sorti, volets LDG, freinage maximal sans inversion de poussée, piste dure, sèche et plate.
