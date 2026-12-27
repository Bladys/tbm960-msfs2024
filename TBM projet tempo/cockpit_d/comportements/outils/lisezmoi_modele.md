# Les comportements du poste

Écrit par `outils/ecrit_lisezmoi.py` : changer `outils/lisezmoi_modele.md`, puis relancer.

Le poste entier tourne hors du jeu, {ETAT}. Une partie a été vue dans le jeu le 24/12 au soir, avec la copie 2 : voir le chapitre 5. **Les prises de clic, les rhéostats à zéro et les faces cachées du 25/12 n'y ont pas encore été essayés.**

## 1. Combien de commandes agissent

Les {PIECES} pièces de la disposition C ont chacune leur ligne dans `commandes.json`.

| Mention | Pièces |
|---|---|
| agit sur l'avion | {AGIT} |
| bouge et garde sa position, sans effet simulé | {BOUGE} |
| décor | {DECOR} |

- Dans le décor, {VIVANTS} pièces s'allument ou affichent quand même : écrans, voyants du train, lampes.
- {VOYANTS} voyants ont leur condition, {DISJ} disjoncteurs coupent vraiment leur circuit, {LIES} pièces suivent une commande.
- {HORS} codes du catalogue ne sont pas traités ici : cabine arrière, extérieur, ancienne planche.
- Le fichier du jour contient {COMPOSANTS} composants. {ATTENTE} La porte pilote est attendue de la refonte (chapitre 8). Les prises sont ajoutées par `integration` : le XML de sa copie, qui les emploie, est le même que celui-ci pour tout le reste.

**Ce qui bouge sans effet simulé** : {LISTE_BOUGE}.

## 2. Les fichiers

| Fichier | Rôle |
|---|---|
| `commandes.json` | une ligne par pièce : gabarit, positions, variable, événement, circuit, bulle, son, mention |
| `genere.py` | écrit `TBM960_COCKPIT.xml` ; ne jamais corriger le XML à la main |
| `essais.py` | les bancs hors du jeu ; résultats dans `essai/resultats.txt` |
| `prises.json` | les zones de clic invisibles ; écrit par `outils/ecrit_prises.py`, contrôlé par `outils/boites.py` |
| `porte_pilote.json` | les mouvements que la porte pilote refaite devra porter |
| `eclairage.md`, `eclairage.cfg`, `lampes.json`, `effects/` | les lampes du poste |
| `sons_de_clic.xml`, `sons/` | les bruits des commandes |
| `electricite.json` | noms des barres, circuits et disjoncteurs, accordés avec `g3000` |
| `A_LIRE.md` | variables que les autres zones peuvent lire |

Les réglages se changent dans `outils/ecrit_commandes.py` (commandes et voyants) et `outils/systemes_poste.py` (automatismes). Ensuite : `ecrit_commandes.py`, `genere.py`, `essais.py`.

## 3. Ce que les bancs vérifient

Le vrai fichier est développé avec les gabarits du kit, puis exécuté contre un avion simplifié : réseau électrique, moteur, carburant, train, givre, cabine, pilote automatique.

{BANCS}

Le banc `monde` refait les mêmes gestes sur l'ancien poste et sur le nouveau, avec le moteur détaillé réglé sur les enregistrements du jeu. Départ, arrêt, abandon et nouveau départ donnent le même résultat.

## 4. À savoir avant de voler

1. **BLEED** : après un départ à la main, le mettre sur AUTO. Sinon la cabine monte avec l'avion, et CABIN ALTITUDE s'allume à 10 000 ft. Ctrl+E s'en charge seul.
2. **STARTER** : un second appui après l'allumage abandonne le départ. Le moteur est ventilé 30 s, puis on peut recommencer.
3. **Sélecteur de carburant** : OFF n'est accepté que 1,5 s après le dernier cran. Une roulette tournée trop vite s'arrête à droite au lieu de couper le moteur.
4. **Interrupteurs à trois positions** (SOURCE, GENERATOR, phares) : en glissant, marquer un petit temps entre deux crans.
5. **HOMESAFE** met l'avion à plat et affiche son message. L'atterrissage automatique n'est pas simulé.
6. **Porte du pilote** : elle s'ouvre d'un clic sur la porte elle-même, avion au sol, comme dans la 0.7.0. HOLD TO UNLOCK et la poignée reviendront avec la porte refaite (chapitre 8).
7. **Pilote automatique au sol** : le jeu l'engage tout seul au départ ; le poste le coupe aussitôt. Au sol, il ne reste engagé que si on presse AP, LVL ou HOMESAFE dans le poste. En vol, rien ne change.

8. **Caches** : baissés, ils refusent la souris (clic, roulette, glissement) sur ENGINE MODE, PASSENGER OXYGEN, ESS BUS TIE, MICRO/MASK, ANCILL., DUMP et GND FEATHER. La commande ne bouge pas et ne fait pas de bruit. Le départ automatique, Ctrl+E, les listes de vérification et les événements `B:` passent toujours.
9. **Trappe de la pompe** : elle se lève, glisse, puis se rabat, en deux secondes. Fermée, elle protège aussi la tirette. Elle ne se referme que tirette poussée et levier couché.

### Les zones de clic

Dans le jeu, la souris prend la boîte qui entoure une pièce, pas sa forme. Un cache relevé couvrait donc ses voisins. {PRISES} commandes ont pour cela une petite pièce invisible à cliquer ; la pièce visible garde le mouvement et la surbrillance.

| Prise | Portée par | Ce que la main prend |
|---|---|---|
{LISTE_PRISES}

Contrôlé le 25/12 à 8 h 07 sur la copie d'`integration` (7 h 51), avec ses vraies prises : elles sont à moins d'un micron de `prises.json`.

Restent gênées en partie, d'après `outils/boites.py` : la trappe de la pompe de secours, RESET ST-BY et EMERGENCY RAM AIR vus de droite, les ailettes des masques. Le masque ne répond que sur son dessous ; ses ailettes et le bord de la coupelle font la même chose.

## 5. À essayer dans le jeu, dans cet ordre

**Déjà vu dans le jeu le 24/12 (copie 2), sans défaut** : LDG/TAXI, PULSE, NAV, STROBE, PANEL, CABIN, ACCESS, TEST, AUX BP, FUEL SEL, SHIFT, GENERATOR, AP/TRIMS, FD, HDG, ALT SEL (cent pieds par cran), TIMER, BLEED, DUMP et son cache, FAN, TEMP, CABIN CTRL, DEFOG, les quatre touches de dégivrage, CB LIGHT, SEATS HTRS, DISPLAY BACKUP, MASTER WARNING, manette à la roulette, trims de profondeur et d'ailerons, volant masqué, changement automatique de réservoir toutes les 75 s.

**À essayer d'abord, avec la copie 3 bis**, moteur tournant au parking, frein serré :

| | Geste | Ce qu'on doit voir |
|---|---|---|
| a | Survoler le cache rouge, la manette, les volets | la pièce entière s'éclaire, pas un petit pavé ; une bulle en français |
| b | GENERATOR : MAIN, OFF, MAIN | un cran par clic ; la barre de coupure ne bouge pas |
| c | SOURCE : BATT, OFF, BATT, génératrice sur MAIN | un cran par clic ; les écrans restent allumés |
| d | Volets : roulette, puis glisser | UP, TO, LDG, un cran à la fois ; le levier suit la souris, dans le même sens |
| e | Manette : roulette, puis glisser du ralenti vers l'avant | elle suit la souris sans sauter ; elle s'arrête au cran du ralenti ; relâcher et reprendre pour l'inversion |
| f | Roue de profondeur : roulette, puis glisser | la roue tourne dans le sens du geste ; l'index du trim suit |
| g | Lever le cache rouge, ENGINE MODE sur OFF | l'interrupteur bouge, pas le cache ; le moteur s'arrête |
| g bis | Remettre RUN, baisser le cache, puis ENGINE MODE : clic, roulette, glisser. Même essai sur DUMP | rien ne bouge, aucun bruit ; Ctrl+E et le départ automatique marchent encore |
| h | Cache relevé : IGNITION sur ON, puis AUTO | l'inscription change ; le cache ne bouge pas |
| i | Moteur arrêté : TO/GA, puis AT DISC | chaque bouton s'enfonce et revient ; TO/GA doit appeler le mode décollage (jamais vu dans le jeu) |
| j | Baisser puis lever la barre de coupure | tout s'éteint ; SOURCE et GENERATOR reviennent sur OFF, et on peut les remettre |
| k | Panneau gauche : BARO, appui sur HOURMETER, cache d'ANCILL. | chacun répond ; la porte pilote ne s'ouvre pas |
| k bis | Verrou de la trappe, tirette, puis encore le verrou | la trappe se lève, glisse, se rabat sans toucher le plancher ; tirette sortie, elle ne se referme pas |
| l | Accoudoirs relevés : un disjoncteur juste derrière | le disjoncteur sort ; l'accoudoir ne bouge pas |
| m | Masque du pilote (paroi de droite) : clic, puis clic sur la coupelle vide | le masque disparaît de sa coupelle, puis revient |
| n | La nuit, PANEL, CABIN, plafonniers et CB LIGHT coupés | aucun faisceau blanc ; il ne reste que les écrans |
| o | La nuit, un plafonnier, puis CB LIGHT | seul l'endroit visé s'éclaire ; CB LIGHT n'éclaire que les disjoncteurs |

Si glisser échoue en d, e ou f mais que la roulette marche, le défaut vient des prises et non des commandes.

Pour chaque point : le geste, puis ce qu'on doit voir. S'arrêter au premier point qui échoue dans les parties A et B : le reste en dépend.

### A. Avion froid, au parking

1. Fenêtre « Behaviors » du mode développeur : `TBM960_COCKPIT` chargé, aucune erreur, aucun nœud absent.
2. Survoler STARTER, un disjoncteur, la molette ALT SEL : une bulle en français, avec la valeur.
3. Barre de coupure levée, SOURCE sur BATT : les écrans démarrent, les trois voyants du train sont verts.

### B. Gabarits jamais essayés dans le jeu

4. **Disjoncteur** : plafonniers allumés, cliquer CABIN (`DIS_060`). Il sort, la bulle change, les plafonniers s'éteignent. Un second clic le renfonce et les rallume.
5. **Molette sans fin** : un cran de roulette sur ALT SEL change l'altitude de cent pieds, dans le bon sens. Appuyer dessus. Tourner vite : cinq crans au plus par image.
6. **Poussoir** : HDG s'enfonce, revient, et son voyant s'allume. Tenir HOMESAFE une seconde : un seul déclenchement.
7. **Chapeau du volant** : clic tenu et souris glissée vers le haut, l'avion pique ; relâché, il revient au milieu.

### C. Sens des mouvements

8. Volant : tirer le manche, la colonne vient vers le pilote.
9. Palonnier : pied gauche, les pédales gauches avancent et les droites reculent.
10. Roue de profondeur, pare-soleil, poignées de siège : le mouvement suit la souris.

### D. Électricité

11. Batterie seule, ESS BUS TIE sur EMER : il ne reste que les équipements essentiels.
12. Barre de coupure baissée : tout s'éteint ; ACCESS reste trois minutes.
13. Tirer PFD 1, puis PFD 2, MFD, TOUCH CTRL 1 et TOUCH CTRL 2 : l'écran nommé devient noir, et lui seul.
14. Tirer LDG GEAR en vol, puis train : levier sur DN, sélecteur de secours tiré, pomper. Les trois vertes s'allument.

### E. Départ et vol

15. Départ d'après la liste du manuel : allumage vers 17 % de Ng, démarreur coupé vers 47 %, ralenti en une demi-minute.
16. Carburant sur AUTO : le réservoir change toutes les 75 s au sol, toutes les 5 minutes en vol.
17. Pilote automatique : HDG, NAV, ALT, VS, FLC, LVL. AP/TRIMS sur OFF le refuse, même au clavier.
18. Voyage commencé en croisière : le pilote automatique reste engagé.
19. Montée à 20 000 ft, BLEED sur AUTO : cabine vers 5 600 ft, 5,2 psi. Puis BLEED sur OFF : la cabine monte et les alarmes viennent.
20. Nuage, moins de 0 °C, DE ICE sur AUTO : ICE DETECTED, puis tout se met en marche en bleu.

### F. Lumière et sons

21. Écrans : lisibles en plein soleil, pas éblouissants la nuit, sans voile gris-olive.
22. Lampes du poste : la liste est dans `eclairage.md`, chapitre 6.
23. TEST tenu : tous les voyants s'allument et le volant tremble.
24. Bruits des commandes : s'ils manquent, essayer les wav dans `common/sound` au lieu du dossier de la pièce. Les niveaux n'ont pas été réglés à l'oreille.

## 6. Ce qui reste incertain hors du jeu

| Point | Ce qu'on fera si cela échoue |
|---|---|
| `AMBIENT IN CLOUD` et `GROUND ALTITUDE` : absentes des pages officielles que nous avons | givre : se fier à la température et à l'humidité ; cabine : prendre l'altitude du terrain au départ |
| La pompe à main du train (`GEAR_PUMP`) | faire descendre le train par la commande de secours du jeu |
| Glisser une manette par sa prise (`DragNodeId`, `DragAnimName`) | la roulette et le clic restent ; sinon remettre la zone de clic sur la pièce |
| La boîte de la porte pilote : le calcul la voit couvrir le panneau gauche, le jeu du 24/12 dit le contraire | rétrécir sa zone de clic dans le fuselage ; à revoir avec la porte refaite |
| Voix de décrochage pendant TEST | à demander à `sound.xml`, le poste ne la joue pas |
| La vue ne suit pas le siège | impossible depuis ces fichiers |

## 7. Ce que les autres zones doivent poser

1. **Écrans** : matière à 20 000 cd/m², métal 0,85, rugosité 0,25 (`socle`). `genere.py` avertit tant que ce n'est pas le cas.
2. **Lampes** : seize nœuds de `lampes.json` (`socle`), puis `eclairage.cfg` et `effects/` dans la pièce du poste (`integration`).
3. **Anciennes lampes** : retirer deux feux du fuselage et en changer deux ; phare droit au rang 2 (`eclairage.md`, chapitre 4).
4. **PULSE** : dans `TBM960_TRAIN.xml`, ajouter `(L:1:TBM960_PULSE_ACTIF, number) ! and` à la condition de `TRAIN_AVANT_PHARE`. Sinon les deux boucles se disputent le phare.
5. **Variables gardées d'un vol à l'autre** : ajouter `OXY_CONSO`, `MD302_PILE`, `LUM_PANNEAU` et `TEMP` à `[LocalVars_EX1]`.
6. **Départs du jeu** : fournir nos propres fichiers `.flt`, pour que le pilote automatique ne soit pas engagé au sol au départ.
7. **Options laissées de côté** : volants qui suivent le pilote automatique (`AP_CAN_DRIVE_ANIMATION`), protections du G3000 en roulis et en tangage.

## 8. Ce que la porte pilote refaite devra porter

La porte appartient au fuselage. Mes composants de porte restent prêts, mais ne sont pas écrits tant que ces nœuds manquent : aucun ne vise un nœud absent.

Axes du modèle (x gauche, y haut, z avant), pivots en millimètres, porte fermée. Les mêmes valeurs sont dans `porte_pilote.json`, au format des `mouvements.json` des zones (pivots en pouces). Elles viennent de l'ancienne garniture de `coque` : garder les noms et les courses, adapter les pivots et les axes à la nouvelle forme.

| Nœud | Pièce | Mouvement | Axe | Pivot | Course |
|---|---|---|---|---|---|
| `PORTE_PILOTE` | la porte entière | rotation | 0,025 ; 0,995 ; 0,100 | 642,6 ; −104,1 ; −2905,8 | fermée 0°, ouverte −119° |
| `POR_010` | bouton HOLD TO UNLOCK | translation, revient seul | 1 ; 0 ; −0,001 | 598,9 ; 148,1 ; −3165,6 | relâché 0, pressé 3,5 mm |
| `POR_011` | poignée intérieure | rotation | −1 ; 0 ; 0 | 580,1 ; 165,0 ; −3382,7 | fermée 0°, ouverte −87,5° |
| `POR_011` | la même, tirée avant de tourner | translation, animation `POR_011_TRANSLATION` | −1 ; 0 ; 0 | le même | rentrée 0, tirée 3 mm |
| `POR_012_01` | repère du verrou haut avant | translation | 0,167 ; −0,544 ; 0,822 | 540,3 ; 437,3 ; −3044,8 | verrouillé 0 (vert), ouvert 6,6 mm (rouge) |
| `POR_012_02` | repère du verrou haut | translation | 0,185 ; −0,501 ; 0,846 | 493,8 ; 603,8 ; −3301,0 | même course |
| `POR_012_03` | repère du verrou arrière | translation | −0,339 ; 0,941 ; 0,001 | 525,5 ; 588,3 ; −3669,8 | même course |
| `POR_012_04` | repère du verrou bas | translation | −0,006 ; 0 ; −1 | 600,2 ; 142,2 ; −3444,3 | même course |

- Tous sont enfants de `PORTE_PILOTE`, une animation par mouvement, du nom du nœud.
- Il n'y a pas de voyant lumineux : les repères sont des pastilles vertes et rouges qui glissent sous une fenêtre.
- Chaque pièce cliquable (`POR_010`, `POR_011`) est un nœud à part, avec une boîte serrée. La boîte de la grande porte ne doit pas les couvrir : lui donner une petite zone de clic à part, dehors.
- Les composants tout faits sont dans `essai/TOUT.xml` : `PORTE_DEVERROUILLAGE`, `PORTE_PILOTE`, `PORTE_PILOTE_POIGNEE`, `PORTE_PILOTE_TIREE` et `PORTE_PILOTE_REPERE_1` à `_4`. Si les nœuds sont dans le fichier du fuselage, ces composants vont dans **son** XML, pas dans celui du poste. Les variables `L:1:TBM960_PORTE_LIBRE`, `PORTE_LIBRE_T` et `POIGNEE_PORTE_T` se partagent ; leur compte à rebours reste ici.
- Règle simulée : au sol et cabine sans pression, HOLD TO UNLOCK libère la poignée dix secondes ; sinon la poignée ne vient que de trois millimètres.

## 9. Un défaut dans l'autre version

Dans `TBM960_POSTE.xml`, ligne 630, l'heure du compteur de carburant s'écrit dans la boucle du train. Cette boucle est placée avant celle du carburant et bat au même rythme. Si le jeu suit l'ordre du fichier, l'écart de temps vaut toujours zéro et le changement automatique de réservoir ne vient jamais. **Correction** : déplacer cette ligne à la fin d'`AUTO_CARBURANT`, hors du `if`. C'est fait ici ; l'autre fichier n'a pas été touché.
