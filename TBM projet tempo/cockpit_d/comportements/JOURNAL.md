# Journal de la zone comportements (commandes et voyants du cockpit)

## REPRISE (pause demandée le 24/12/2026, écrite à 23 h 41)

Ne rien relancer avant le message « reprise » du coordinateur. La file est fermée (`cockpit_d/outils/PAUSE`).

### État des fichiers

- `TBM960_COCKPIT.xml` est complet : 605 composants, 0 pièce en attente, 0 faute du générateur. C'est le même que celui de la copie 3 ; seul l'identifiant du modèle change, `integration` met le sien.
- Aucun changement à moitié fait. **Les prises ne sont pas commencées** : `prises.json` n'existe pas, `outils/boites.py` n'est pas écrit, aucun composant ne cite de nœud `_PRISE`.
- Aucun programme de cette zone ne tourne.
- **Bancs à refaire.** Seuls `pilote` (42 contrôles, 0 faute) et `variables` (2, 0) ont tourné depuis la règle du pilote automatique au sol (23 h 27). Les autres sont tous sans faute, mais sur la version d'avant.
- `LISEZMOI.md` date de 23 h 02 : la phrase « Rien n'a encore été essayé dans le jeu » est fausse.

### 1. D'abord : les zones de clic (défaut bloquant)

**Mesuré dans le jeu par le coordinateur, copie 2, 23 h 29 à 23 h 34** (`jeu/boite_clic.py`) : la souris prend la boîte englobante du maillage du nœud, dans sa position animée du moment, pas ses faces.

Conflits déjà trouvés, tous par lui :

| Commande gênante | Position | Commandes masquées | Effet |
|---|---|---|---|
| Cache d'ENGINE MODE `SUP_015` | ouvert | ENGINE MODE `SUP_014`, IGNITION `SUP_016` | **on ne peut pas couper le moteur à la souris** |
| Barre de coupure `SUP_011` | levée | SOURCE `SUP_012`, GENERATOR `SUP_013` | GENERATOR baissé, la molette tombe sur la barre |
| Manette des gaz `CON_001` (la boule) | selon la vue | volets `CON_005`, TO/GA `CON_003`, AT DISC `CON_004` | clic pris par la manette |

- Bon : le cache de DUMP `CEN_041`, qui est plat une fois ouvert.
- À contrôler en premier, pas encore mesurés : les caches `SUP_034`, `GAU_017`, `GAU_039`, `CON_009`, `DIS_002`, et la boîte des volants (`HANDLING_Yoke_1_COLLISION`).
- PASSENGER OXYGEN `SUP_033` a un autre problème : depuis l'œil du pilote, la garniture de la coque le cache à 93 % (`outils/voit_ouvert.py`).

**Ce que demande le coordinateur**

1. Un contrôle hors jeu de toutes les commandes : chaque position utile (caches ouverts et fermés, leviers en bout de course, barre levée et baissée), depuis l'œil du pilote, l'œil de droite et deux vues rapprochées par zone. Au centre visible de la commande, quelle boîte la souris rencontre-t-elle d'abord ? Liste des commandes masquées.
2. Pour chaque conflit, une prise plus petite : un nœud enfant `<NOEUD>_PRISE`, petit pavé en matière invisible, sans collision, sur la seule partie que la main prend (capot du cache, rouleau de la barre, boule des gaz). L'animation reste sur le nœud d'origine, qui ne porte plus de zone de clic.
3. `comportements/prises.json`, donné à `integration` (aa1d0c02b8461f1e8), puis la copie 3 bis.
4. Au survol, c'est la pièce visible qui doit rester surlignée.

**Déjà réglé avec `integration`**

- Forme : `{"prises": [{"nom": "SUP_015_PRISE", "parent": "SUP_015", "centre_m": [x, y, z], "taille_m": [lx, ly, lz]}]}`, en mètres, axes du modèle, depuis l'origine du parent au repos. Le parent peut être un nœud fixe. Plusieurs prises possibles : `CON_001_PRISE_2`.
- Elle pose les nœuds à tous les niveaux où le parent existe, avec une matière invisible sans l'étiquette « Collision », et les ajoute à `noeuds.json` avant d'appeler `genere.Genere`.
- Je lui écris dès que `prises.json` est là.

**Gabarits, lus dans le kit, pas encore essayés**

- `IN_BASE_NAME` reste X. Ajouter `NODE_ID` = X_PRISE (nœud de la zone de clic), `ANIM_NAME` = X, `PART_ID` = X et `MOUSERECT_HIGHLIGHT_NODE_ID` = X. La page officielle « Preflight » emploie ce dernier pour surligner une autre pièce que la zone de clic.
- Endroit : `genere.py`, méthode `commande`, juste après `x.balise("IN_BASE_NAME", n)`. L'écrire seulement si le nœud X_PRISE est dans `s.j.noeuds` : sans lui, la commande garde son ancienne zone.
- Cas à part : le gabarit Joystick reçoit déjà `NODE_ID` et `PART_ID` ; les volants ont leur propre gabarit.
- À regarder dans le jeu : le glissement des leviers. `DragNodeId` reste vide, donc c'est le nœud de la prise qui compte.

**Contrôle à écrire : `outils/boites.py`**

- Pièces : `genere.export_du_jour()` donne l'export le plus récent (`integration/travail/jeu`, 23 h 23). `outils/voit_ouvert.py` a déjà la lecture du modèle, l'animation d'un nœud (`Gltf.anime`) et le lancer de rayons (`touche`).
- Zones de clic : 293 composants. Développer le XML avec `developpe.charge`, puis prendre pour chaque `MouseRect` le nœud du composant qui le contient.
- Règle supposée, d'accord avec les mesures : la boîte dont l'entrée est la plus proche de l'œil gagne. Boîte = minimum et maximum du maillage du nœud seul, sans ses enfants, tournée avec lui.
- Yeux, repère du modèle : pilote (0,32 ; 0,566 ; −3,62), droite (−0,32 ; 0,566 ; −3,62). Les poses du coordinateur s'y ramènent en ajoutant 1,10 à z.
- Distinguer deux cas : cachée par les faces d'une autre pièce (normal) ou seulement par sa boîte (défaut).
- **Valider d'abord l'outil** : il doit retrouver les trois conflits du tableau et ne rien trouver sur la liste « vérifié bon » ci-dessous.

**Prochaine commande** : écrire `outils/boites.py`, puis

    cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/comportements"
    nice -n 15 "/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe" -X utf8 outils/boites.py

### 2. Dans la même copie : lampes à zéro (demande d'`integration`, pas commencé)

La nuit, un faisceau blanc tombe du plafond côté pilote, toutes commandes éteintes. Cause non mesurée ; `integration` soupçonne `POSTE_LISEUSE_G`. Dans `outils/systemes_poste.py`, `AUTO_ECLAIRAGE`, les rhéostats restent à 100 % quand la commande est éteinte. À changer :

- 5 et 6 (`ng`, `nd`) : 0 quand `pg` ou `pd` est faux ;
- 8 : 0 quand `LUM_DISJ` vaut 0 ; 4 : 0 quand `LUM_CABINE` vaut 0.

### 3. Ensuite

1. Relancer `ecrit_commandes.py`, `genere.py`, puis tous les bancs jusqu'à « tous les bancs sont à jour » (les longs par `outils/tour.sh`).
2. `LISEZMOI.md` : lire `essai/bancs/*.json` au lieu du texte de `resultats.txt`, dire ce qui a été vu dans le jeu, ajouter la règle du pilote automatique au sol et les prises.
3. Compte rendu final, avec le défaut de `TBM960_POSTE.xml` ligne 630 (l'autre version) et la proposition de fichiers de départ `.flt`.

### Réponse sur le dégivrage : conforme, rien à corriger

Manuel, page 863, chapitre 7.14, figure 7.14.3 : en passant sur MAN, tous les systèmes de dégivrage se mettent en marche ; chaque touche agit seule ensuite. Notre poste fait la même chose. Déjà envoyé au coordinateur.

### Vérifié bon dans le jeu par le coordinateur (copie 2)

LDG/TAXI, PULSE, NAV, STROBE, PANEL, CABIN, ACCESS, TEST, AUX BP, FUEL SEL, SHIFT, GENERATOR, AP/TRIMS, FD, TIMER, DUMP et son cache, FAN, TEMP, CABIN CTRL, DEFOG, mode du dégivrage, AIRFRAME, PROP, WINDSHIELD, gaz à la molette, compensateurs de profondeur et d'ailerons, MASTER WARNING.

Heures lues sur l'horloge de la machine.

| Heure | Étape |
|---|---|
| 24/12 20:20 | Départ. Lecture de la consigne commune, du poste simple actuel (77 composants), du code moteur (`TBM960_HELICE.xml`) et du contrat des variables. |
| 20:40 | Copies de référence prises (`reference/`, empreintes comprises). Table électrique écrite : 78 disjoncteurs, 100 circuits, 120 lignes ; section [ELECTRICAL] proposée à `g3000`, noms déposés dans son `A_LIRE.md`. |
| 20:43 | Noms de nœuds attendus par le code déposés dans l'`A_LIRE.md` des sept zones. |
| 20:46 | Copies de référence comparées aux originaux : identiques. |
| 20:51 | Mode d'emploi et export du socle lus ; note déposée chez `socle` (sens des animations des poussoirs, nœuds de vibration). |
| 20:57 | Liste des variables publiée dans `A_LIRE.md` pour les écrans : 18 messages, valeurs de cabine, dégivrage, oxygène. |
| 21:14 | Petit langage des automatismes (`outils/langage.py`) : il traduit des formules lisibles en code du jeu et refuse les noms électriques inconnus. |
| 21:17 | Livraisons de `planche_centre` et `planche_cotes` lues ; code officiel du G3000 lu pour les noms exacts des touches et des molettes. |
| 21:25 | Treize automatismes écrits (`outils/systemes_poste.py`) : départ, barres, phares, éclairage, cabine, température, givre, oxygène, pilote automatique, chronomètre, gestes, divers, alarmes. |
| 21:31 | Gabarits des disjoncteurs, poussoirs, volants et palonniers développés sans reste ; `console`, `plafond`, `sieges` lus. |
| 21:44 | `commandes.json` : 285 codes du catalogue couverts une fois chacun. |
| 21:47 | `genere.py` et premier `TBM960_COCKPIT.xml` : 535 composants, 0 faute, 52 composants en attente de leur nœud (volants, porte, sièges). |
| 21:48 | Fichier entier développé avec les gabarits du kit sans reste (13,6 s) ; notes à `integration` et `socle`. |
| 21:50 | Présence du courant lue sur la barre et le disjoncteur pour les circuits qui ont leur propre interrupteur (feux, pitots, hélice chauffante, pilote automatique). |
| 21:52 | Appuis longs : une seule action par appui (le kit la répète tant que le bouton est tenu). Bulles chiffrées avec leur unité. |
| 21:54 | `outils/simu.py` : le poste entier tourne hors du jeu (10 s simulées en 1 s), avec le réseau électrique et ses disjoncteurs. |
| 22:04 à 22:20 | Premiers bancs : noms (69 294 contrôles), positions (776), molettes (153), rhéostats (57), disjoncteurs (313), réseau (37), givre (27) : 0 faute. |
| 22:20 à 22:32 | Bancs des systèmes : démarrage d'après le manuel (82), alarmes (45), train (28), pilote automatique (39), sièges (23), portes (6), manette (11), gouvernes (29), oxygène (41), poussoirs (660) : 0 faute. |
| 22:28 | Trois défauts à nous, corrigés : pilote automatique coupé au début d'un vol lancé en croisière ; rhéostat PANEL qui gardait un reste de lumière à gauche ; tangage des volants inversé, avec un mauvais neutre. |
| 22:33 | Noms des pédales et des chapeaux de compensateur accordés avec `volants` ; vitre du compteur d'heures ; instrument de secours : appui long et pas de la molette ; trappe du plancher qui se lève puis glisse. |
| 22:33 | Écrans : règle d'éclat trouvée dans le jeu cette nuit reprise ici ; l'export a encore 3 500 cd/m² et un métal à 0. |
| 22:39 | Éclairage : `outils/ecrit_eclairage.py` écrit 16 nœuds de lampes, 16 lignes `lightdef`, 8 effets et `eclairage.md` ; chaque faisceau est vérifié sur la forme exportée. |
| 22:40 | Notes à `socle` (matière des écrans, nœuds des lampes) et à `integration` (lampes, deux pièces existantes à changer, corrections). |
| 22:41 | Mode LVL complet, ailes et montée (demande de `g3000`) ; anneaux éclairés du GMC 711 (demande de `planche_centre`). |
| 22:45 | Trouvé dans le poste déjà essayé : l'heure du compteur de carburant est écrite dans la boucle du train, donc avant sa lecture. Le changement automatique de réservoir peut ne jamais venir. Corrigé ici ; le fichier `TBM960_POSTE.xml` de l'autre version n'est pas touché. |
| 22:47 | Bancs carburant (14) et pressurisation (26) : 0 faute. |
| 22:49 | Bruits des commandes : 32 wav calculés, `sons_de_clic.xml` ; jamais écoutés. |
| 22:51 | Banc moteur : 40 contrôles, 0 faute. |
| 22:57 | Banc `monde`, ancien et nouveau poste avec les mêmes gestes : 9 contrôles, 0 faute. Première version de `LISEZMOI.md` à 23 h 02. |
| 23:09 | Simulateur deux fois plus rapide ; 7 377 comparaisons avec l'ancien, aucune différence. Résultats gardés banc par banc, avec une empreinte. |
| 23:24 | Tous les bancs sauf deux sur la même version : 71 959 contrôles, 0 faute. |
| 23:26 | Lecture des enregistrements du jeu. Trouvé : le pilote automatique est engagé tout seul au départ, au sol, et le compensateur de profondeur file de 1,44° à 3,46° en 275 s. |
| 23:28 | Règle écrite : au sol, il ne reste engagé que si une touche du poste l'a demandé. Banc pilote : 42 contrôles, 0 faute. `g3000` et `integration` prévenus ; pris dans la copie 3. |
| 23:35 | Le générateur prend l'export le plus récent : 605 composants, plus rien en attente. Les 16 lampes revérifiées sur la nouvelle forme : 0 faute. `outils/juge_jeu.py` compare les gestes du jeu à l'effet attendu : 22 commandes vues, rien à redire. |
| 23:36 | Message du coordinateur : la souris prend la boîte des pièces ; ENGINE MODE et IGNITION bloqués. Gabarits du kit lus, forme de `prises.json` fixée avec `integration`. |
| 23:41 | Pause demandée. Bancs en attente arrêtés avant d'avoir tourné ; tout est dans la partie REPRISE. |
- 25/12 06:24 : reprise.
- 25/12 06:28 à 07:15 : `outils/boites.py` écrit (toutes les zones de clic, toutes les positions, voisines comprises, deux yeux + vues d'instrument + vues à 35 cm). Sans prises, il retrouve les trois défauts mesurés en jeu (SUP_015, SUP_011, CON_001) et en montre d'autres : accoudoirs sur les disjoncteurs, masques sur leurs propres boutons, EMERGENCY RAM AIR sur son verrou.
- 25/12 07:12 : **`prises.json` prêt, 20 prises** (`outils/cherche_prises.py` cherche, `outils/ecrit_prises.py` écrit). Avec elles, plus aucun recouvrement sur ENGINE MODE, IGNITION, SOURCE, GENERATOR, TO/GA, AT DISC, volets. Restent des gênes partielles, la commande gardant au moins une place d'où elle se clique : SOL_001, SUP_010 depuis la droite, ailettes, DRO_007 depuis la droite. Le masque lui-même ne répond que sur son dessous (7 à 10 %) : ailettes et bord de la coupelle font la même chose.
- 25/12 07:13 : `genere.py` pose la zone de clic sur `X_PRISE` si l'export la contient (surlignage et glissement restent sur X). Rhéostats 4, 5, 6, 8 à 0 quand la commande est coupée. Faces lumineuses de `planche_centre` cachées éteintes, LVL toujours allumé. Export figé dans `essai/export_fige` (celui de 07:03, sans GAU_034, POR_010 à 013).
- 25/12 07:17 : `integration` et le coordinateur prévenus que `prises.json` est prêt.
- 25/12 07:17 à 07:24 : bancs refaits avec les 20 prises comprises (`genere.py` les prévoit dans la version complète) : 22 bancs sur 25, 0 faute. `repos`, `repos_disjoncteurs` et `monde` attendent une place dans `tour.sh` (sortie : `essai/sortie_2.txt`).
- 25/12 07:21 : `boites.py --porte` ajoute la porte pilote du fuselage. Le calcul la voit couvrir 16 commandes du panneau gauche, alors que GAU_001, 003, 012, 019, 021, 022 et 023 ont répondu dans le jeu le 24/12. Non expliqué ; à regarder avec la porte refaite.
- 25/12 07:23 : `LISEZMOI.md` : zones de clic, ce qui a été vu dans le jeu, fiche de la porte pilote refaite (nœuds, axes, courses). `POR_010` à `013` : retrait voulu, aucun nœud absent n'est visé (0 `POR_` dans le XML du jour).
- 25/12 07:24 : `eclairage.md` : éclat de nuit calculé, 231 cd/m² au plus hors écrans réglés à la main. Masques vérifiés dans le manuel (p. 178) : celui du pilote est bien à droite.
- 25/12 08:00 : `genere.py` n'écrit plus `ANIM_NAME` pour les quatre zones des masques, qui n'ont pas de mouvement (`integration` retirait ces lignes à la main). Export de 07:28 : `GAU_034` est revenue, 597 composants, 0 faute.
- 25/12 08:02 : même XML que la copie d'`integration` de 07:51, composant par composant (597). Ses 20 prises sont conformes à `prises.json` (écart 0,000 mm, bon parent, matière invisible).
- 25/12 08:05 : 23 bancs refaits après ce changement, 0 faute. Manquent `repos`, `repos_disjoncteurs`, `monde` : toujours en file dans `tour.sh` (mémoire basse, une seule place).
- 25/12 08:07 : `boites.py` ne compte plus les prises comme obstacles à l'œil ; option `--xml`. Refait sur la copie d'`integration` : 279 commandes vues, aucun recouvrement sur ENGINE MODE, IGNITION, SOURCE, GENERATOR, TO/GA, AT DISC, volets.
- 25/12 08:07 à 09:05 : hors file, avec l'accord du coordinateur : `repos` 31 et `repos_disjoncteurs` 161 vérifications, 0 faute. Liste ordonnée des gestes à essayer dans le jeu : `LISEZMOI.md`, chapitre 5.
- 25/12 09:02 : `coque` a retiré de sa livraison les mouvements `POR_010` à `012` ; la version complète des bancs perdait sept mouvements de porte. Ils sont gardés dans `porte_pilote.json`. Version complète identique à celle des 25 bancs (empreinte a071ae67ea83). `monde` est passé (9, 0 faute) sur la version sans ces mouvements ; refait sur la bonne dès que le fichier PAUSE disparaît.
- 25/12 09:14 : `monde` refait, 9 vérifications, 0 faute. **26 bancs sur 26 à jour, 73 115 vérifications, 0 faute.** `LISEZMOI.md` à jour. Compte rendu final envoyé.
- 25/12 11:16 : demande d'`integration` après l'essai en jeu de la copie 4 : caches franchis par la souris (ENGINE MODE coupé cache baissé) et trappe `SOL_001` qui glissait en se levant.
- 25/12 11:19 : `outils/ecrit_commandes.py` : table `CACHES`, huit commandes. Les trois codes de souris du kit (`ON_ENTER_LOCK_INTERACTION`, `ON_INCREASE`, `ON_DECREASE`) ne partent que cache levé ; les événements `B:` ne changent pas. Trappe : levée de 0 à 20 % du temps, glissée de 22 à 78 %, rabattue de 80 à 100 %, sans retard d'animation ; fermeture refusée tirette sortie.
- 25/12 11:21 : banc nouveau `caches` : 135 vérifications, 0 faute ; sur l'ancien fichier, il trouve 101 fautes, dont le moteur coupé à travers le cache.
- 25/12 11:23 : des bancs ont tourné deux minutes hors file avec le fichier PAUSE du régulateur présent ; arrêtés, puis série passée par `tour.sh`.
- 25/12 11:32 : 25 bancs refaits par `tour.sh`, 73 235 vérifications, 0 faute. `repos` et `repos_disjoncteurs` en file. XML du jour : export du socle de 11:02, 596 composants.
- 25/12 11:35 : `repos` 31 et `repos_disjoncteurs` 161 vérifications, 0 faute. **27 bancs sur 27 à jour, 73 427 vérifications, 0 faute.** `LISEZMOI.md` à jour, compte rendu envoyé.

## Memoire du poste (« state saving », 28/12/2026)
- Source : `outils/memoire_poste.py` (VERSION 1 ; a relever si ENUMS, SUITES ou leur ordre changent), branchee par `outils/ecrit_commandes.py` ; secours en JavaScript : `cockpit_d/g3000/greffons/src/57_memoire.js` (table generee `56_table_memoire.js`).
- Regle : au tout premier demarrage la barre ELECTRIC POWER est baissee ; ensuite l'avion retrouve 73 interrupteurs, 8 reglages et 78 disjoncteurs comme le joueur les a laisses. Depart moteur tournant, en piste ou en vol : rien n'est restaure, barre levee.
- Pas gardes : STARTER, ELT, frein de parc, volets, compensateurs, reglages de l'avionique.
- Essais hors jeu : `essais` (memoire 30/0), `essai_memoire.js` 15/0. Dans le jeu : a prouver (le jeu ecrit parfois state.cfg tard ; revenir au menu principal avant de quitter).
