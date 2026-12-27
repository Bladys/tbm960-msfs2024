# Écran de la tablette Raystudio (TBM 960)

Trois fichiers à copier dans le paquet, et rien d'autre : `TBM960_Tablette.html`, `TBM960_Tablette.css`, `TBM960_Tablette.js` (version k6 ; pour le cockpit d'essai, prendre ceux de `pour_cockpit_essai/`),
vers `html_ui/Pages/VCockpit/Instruments/Rays/TBM960/Tablette/`. Les polices sont celles du dossier voisin `Ecran` (SourceSansPro-SemiBold.ttf et -Bold.ttf).

panel.cfg : `size_mm = 1464,984`, `pixel_size = 1464,984`, `texture = <nom de la vitre>`,
`htmlgauge00 = Rays/TBM960/Tablette/TBM960_Tablette.html, 0, 0, 1464, 984`

Toute l'interface est en anglais. Les commentaires du code et ce fichier restent en français.

## Pages
Menu et `TAB_PAGE` : 1 Home, 2 Flight, 3 Engine, 4 Weight, 5 Ground, 6 Service, 7 Vibration, 8 Performance, 9 Settings.
**La numérotation a changé** (Flight est nouvelle) : tout ce qui écrit `TAB_PAGE` ailleurs doit suivre.

- **Settings, 3rd Party Programs** : identifiant SimBrief (Pilot ID, chiffres) au clavier dessiné. Il est masqué sauf les deux derniers chiffres. `Check` télécharge une fois et dit ce qui a été trouvé, sans importer.
- **Flight** : `Import from SimBrief`, puis Summary, Nav log et Weather. `Load payload`, `Load fuel` et `Load all` ouvrent le panneau de chargement (plan, avion, limites et centrage côte à côte) ; rien n'est écrit avant `Confirm`. Un plan sans carburant ou sans masses n'écrit rien : `Confirm` est gris et l'écran dit ce qu'il faut saisir.
- **Engine** : deux onglets dans le bandeau. `Live` (ouvert d'abord) : moteur animé, état du moteur, batterie. `Gauges` : la page d'avant, inchangée. Le choix dure jusqu'au rechargement de la tablette ; les onglets se cachent pendant un message.
- **Weight, Smart loading** : le même panneau, avec un nombre de passagers, une masse par passager, des bagages et un carburant choisis à la main.
- **Performance** : Takeoff ou Landing, et trois blocs (Runway, Wind and weather, Airplane) qui ont chacun leur source : Manual, Simulator ou SimBrief. Le résultat suit chaque saisie.

## Réassembler
`TBM960_Tablette.js` est fabriqué : modifier les morceaux de `source/`, puis, depuis ce dossier :
`"../../venv/Scripts/python.exe" -X utf8 outils/construire.py` (`--sortie=fichier.js` écrit ailleurs, pour essayer). Il refait aussi `pour_cockpit_essai/` (chemins `Rays/TBM960C`) ; à relancer aussi après une retouche du CSS ou du HTML.
Les douze morceaux sont mis bout à bout dans une seule fonction, donc un nom ne peut servir qu'une fois. Si node trouve une faute, rien n'est écrit.

| Morceau | Contenu |
|---|---|
| `1_base.js` | unités, textes, tracés, lecture et écriture des variables |
| `2_calculs.js` | masse et centrage, tableaux de performances du manuel, alarmes |
| `2b_simbrief.js` | téléchargement et lecture du plan, répartition de la charge et du carburant |
| `2c_pistes.js` | terrains et METAR du simulateur, composantes du vent, altitude-pression, verdict de piste |
| `2d_vol.js` | plan gardé d'une page à l'autre, réglages du chargement, fiches de performances et leurs sources |
| `3a_saisie.js` | clavier dessiné, champs, domaine de centrage |
| `3_pages.js` | Home, Engine, Weight, Ground, Service, Vibration |
| `3b_vol.js` | page Flight et panneau de chargement |
| `3c_perfs.js` | page Performance |
| `3d_reglages.js` | page Settings |
| `3e_moteur_vif.js` | onglet Live de la page Engine : dessin, mouvement, état du moteur, batterie |
| `4_instrument.js` | cadre, menu, appuis, messages, écriture du chargement et relecture |

Le HTML et le CSS s'écrivent à la main, sans accent ni règle CSS récente (ni grid, ni gap, ni inset, ni variables). JavaScript ES2017 au plus.
`outils/extrait_manuel.py` relit les tableaux du manuel, `outils/vue_dessus.py` refait la silhouette depuis le modèle 3D.

## Essayer hors du jeu
`"../../../venv/Scripts/python.exe" -X utf8 serveur.py 8964` depuis `essai/`, puis http://127.0.0.1:8964/?page=1&cas=parking
- `page` 1 à 9 ; `cas` parking, neuf, ouvert, demarrage, vol, roulage, attente, panne ; `unites` 0 à 7 ; `avance` secondes ; `fige=1` ; `appui=nom,nom`.
- `etat=nom` montre un des 104 états de `etats.js` (sans identifiant, réseau coupé, plan trop lourd, autre avion, en vol, moteur en marche, jeu qui refuse une valeur...).
- Dans la console, quand le titre de la page est « pret » : `await CONTROLE.complet()` passe tout. Séparément : `tout()` (pages, cas, unités : débordements, chevauchements, contrastes), `await etats()`, `await ecritures()`, `await messages()`, `comparer("parking", "tout")`.
- Tout y est fabriqué : `faux_msfs.js` (variables et terrains), `faux_reseau.js` (réponses de SimBrief), `plans/` (13 réponses), `JS/dataStorage.js` (mémoire). L'identifiant d'essai est 999999999 ; aucune demande ne sort de la machine.

Essais par node, depuis `essai/` :
- `verifie_perfs.js` : performances comparées aux tableaux du manuel ;
- `verifie_simbrief.js` : lecture des plans, pannes de réseau, répartition comparée à une recherche exhaustive ;
- `verifie_pistes.js` : terrains, METAR, vent, altitude-pression, verdict ;
- `verifie_vol.js` : plan gardé, chargement et relecture, sources et saisies de la page Performance ;
- `verifie_constats.js` : la page entière, touchée du doigt comme en jeu (`faux_page.js` : faux écran, fausse horloge). Un bloc par constat des trois relectures du 24/12/2026 : J1 à J7, C1 à C16, P2 à P27, X1 et X2. Il prend en option le fichier à essayer : tout y échoue sur la page de `livraison_2`, sauf C16, qui n'était pas un défaut.

`essai/` et `outils/` ne vont pas dans le paquet.

- `verifie_moteur.js` : onglet Live, 11 états de `cas_moteur.js`, arrêt de l'animation, lectures, et comparaison des neuf pages avec `ecran_k5`.
- Dans le navigateur : `?moteur=nom` montre un de ces états (`&pente=` fait bouger la charge), `?controle=moteur` ou `CONTROLE.moteur()` contrôle les textes et mesure les temps. `captures_moteur.sh` et `navigateur.mjs` demandent le serveur sur le port 8971.

## Variables écrites
Préfixe `L:1:TBM960_`, unité `number` : `TAB_VISIBLE` 0 · `TAB_ALLUMEE` 0/1 · `TAB_LUM` 10 à 100 · `TAB_PAGE` 1 à 9 · `TAB_UNITES` 0 à 7 · `SIMBRIEF_ID` 0 à 999999999 · `U_ACTIF` 0/1 · `U_VITESSE` 1, 5, 20, 100 ·
`ENTRETIEN_ORDRE` 1 à 13 ou 99 (0 si aucune réponse en 5 s) · `ENTRETIEN_REPONSE` 0 · `GPU_DEMANDE` et `GPU_BRANCHER` 0/1 · `CAPOT_GAUCHE_OUVERT` `CAPOT_DROIT_OUVERT` `TRAPPE_OXYGENE_OUVERTE` 0/1.
Simulateur : `INTERACTIVE POINT GOAL:0` cabine, `:1` pilote, `:2` coffre avant, `:3` issue (`percent`, 0/100) · `COVER ON:0` (`bool`) · `PAYLOAD STATION WEIGHT:1` à `:8` (`pounds`) · `FUELSYSTEM TANK QUANTITY:1` et `:2` (`gallons`).

Départ à prévoir dans `[LocalVars_EX1]` : `TAB_VISIBLE` 1, `TAB_ALLUMEE` 1, `TAB_LUM` 70. Sans cela l'écran reste noir. Un appui remet `TAB_ALLUMEE` à 1, mais rien ne s'affiche tant que `TAB_VISIBLE` et `TAB_POS` sont à 0.
Cales : le modèle 3D envoie en plus `K:2:COVER_SET`, qui d'après la documentation n'agit que pendant la visite avant vol ; la tablette n'écrit que `COVER ON:0`.

À garder d'un vol à l'autre, défaut 0 :
- `TAB_UNITES`, qui n'est pas au contrat : somme de 1 (kg), 2 (litres), 4 (mètres) ;
- `SIMBRIEF_ID` : le Pilot ID, 0 = aucun. C'est une donnée personnelle : la tablette ne l'envoie qu'à simbrief.com et ne l'écrit nulle part ailleurs, ni dans le plan gardé, ni dans un message, ni dans la console.

## Variables lues
Les 86 du contrat (sections A à G), plus `TAB_UNITES` et `SIMBRIEF_ID`, et dans le modèle : `HORS_DRAPEAU`, `GPU_DEMANDE` `GPU_APPROCHE` `GPU_CABLE` `GPU_SORTIE`, `CAPOT_GAUCHE_OUVERT` `CAPOT_DROIT_OUVERT` `CAPOT_GAUCHE_POSITION` `CAPOT_DROIT_POSITION`,
`TRAPPE_OXYGENE_OUVERTE` `TRAPPE_OXYGENE_POSITION`, `L:1:Anim_Oil_Cap_Position_Progression`.
Simulateur : `SIM ON GROUND`, `GROUND VELOCITY`, `GENERAL ENG COMBUSTION:1`, `PROP RPM:1`, `E:ZULU TIME`, `FUELSYSTEM TANK QUANTITY:1` et `:2`, `ENG FUEL FLOW GPH:1`, `TOTAL WEIGHT`, `PAYLOAD STATION WEIGHT:1` à `:8`,
`INTERACTIVE POINT OPEN EX1:0` à `:4`, `INTERACTIVE POINT GOAL:0` à `:3`, `COVER ON:0`, `EXTERNAL POWER ON:1`, `BRAKE PARKING POSITION`, `FLAPS HANDLE INDEX`, `TRAILING EDGE FLAPS LEFT ANGLE`,
`GEAR CENTER POSITION` `GEAR LEFT POSITION` `GEAR RIGHT POSITION`, `PRESSURE ALTITUDE`, `SEA LEVEL PRESSURE`, `AMBIENT TEMPERATURE`, `AMBIENT WIND VELOCITY`, `AMBIENT WIND DIRECTION`, `PLANE HEADING DEGREES TRUE`,
`PLANE LATITUDE`, `PLANE LONGITUDE`, `ENG ANTI ICE:1`.
Onglet Live seulement : `L:1:TBM960_BETA`, `PROP BETA:1`, `TURB ENG IS IGNITING:1`, `GENERAL ENG STARTER ACTIVE:1`, `ELECTRICAL GENERATOR SWITCH:1`, `ELECTRICAL GENERATOR ACTIVE:1`, `ELECTRICAL GENERATOR AMPS:1`, `ELECTRICAL BUS VOLTAGE:1`, `ELECTRICAL MASTER BATTERY:1`,
`ELECTRICAL BATTERY ESTIMATED CAPACITY PCT:1` (`percent over 100`), `ELECTRICAL BATTERY LEVEL:1` (`percent`), `ELECTRICAL BATTERY VOLTAGE:1`, `ELECTRICAL BATTERY LOAD:1`. Une lecture marquée `strict` vaut NaN, donc un tiret, quand le jeu ne répond pas.

## Échanges avec le jeu et avec SimBrief
- Terrains : écouteur `JS_LISTENER_FACILITY`, puis `LOAD_AIRPORT_FROM_STRUCT`, `SEARCH_BY_IDENT_WITH_STRUCT`, `START_NEAREST_SEARCH_SESSION_WITH_STRUCT`, `SET_NEAREST_AIRPORT_FILTER`, `SEARCH_NEAREST`.
  Le jeu donne une déclinaison nulle : les caps de piste sont affichés en vrai, jamais en magnétique.
  Le branchement (2 s) se fait 2 s après l'ouverture de la tablette, et les 8 s d'attente d'un terrain ne comptent qu'après lui. Un terrain arrivé trop tard sert à la demande suivante pendant 30 s.
- Météo : au sol sur le terrain choisi, l'air autour de l'avion. Ailleurs, `GET_METAR_BY_IDENT`, qui rend la météo **réelle** et non celle du jeu : l'écran le dit (« real weather »). Quand le terrain change, la météo du terrain précédent est retirée.
- SimBrief : `https://www.simbrief.com/api/xml.fetcher.php?userid=<Pilot ID>&json=1`, seulement quand on appuie sur Import ou sur Check. Attente de 20 s au plus, 5 s au moins entre deux demandes : la tablette attend elle-même, et le pilote peut annuler.
- Mémoire : le dernier plan, réduit, est gardé par `SetStoredData` sous `TBM960_TABLETTE_PLAN` (`Clear plan` l'efface). Ces fonctions viennent de `/JS/dataStorage.js`, que le HTML importe. Si elles manquent, le plan reste à l'écran jusqu'au rechargement de la page.

## Règles de calcul à connaître
- Appuis : après l'ouverture d'une page, d'une liste ou d'un clavier, rien n'est pris pendant 0,35 s ; pendant 0,6 s quand un panneau ou une question s'ouvre ou se ferme et quand l'écran se rallume [E]. Un double appui ne touche donc pas le bouton d'en dessous. Les chiffres, les lettres et les boutons + et - prennent tous les appuis, même rapides.
- Chargement : refusé en vol ou en mouvement, et dit avant la question ; confirmation demandée si le moteur tourne. Une seconde après l'écriture, chaque valeur est relue, et l'écran nomme celles que le jeu n'a pas prises. Un chargement hors limites est signalé, pas interdit.
- Carburant : `FUELSYSTEM TANK QUANTITY` se lit en carburant utilisable et s'écrit avec les 4,5 gal inutilisables de chaque réservoir (mesuré en jeu : 84,05 écrits, 79,55 relus). La tablette ajoute donc 4,5 gal à l'écriture et rien à la lecture. FUEL LOW : 9 gal utilisables ou moins dans un réservoir (tableau 7.8.1).
- Masse : chaque siège occupé compte, même par un enfant ; si les passagers n'ont pas tous la même masse, la moyenne est chargée, le total ne change pas, et c'est dit. De 7 394 à 7 615 lb la masse seule ne suffit pas : l'écran demande de vérifier le centrage. De 7 615 à 7 650 lb (masse au parking), le décollage est calculé à 7 615 lb et l'écran dit combien de carburant brûler.
- Performances : tableaux 5.6.1, 5.9, 5.10.1, 5.10.10 (remise des gaz, page Landing) et 5.14 du manuel ; VR suit la figure 5.9.2. Rien hors des tableaux : l'écran dit pourquoi, et la montée dit à quelle masse et à quel ISA elle est prise. Pente, rafales et vent de face au-delà de 40 kt (fin du graphique 5.7.1) ne sont pas comptés, et c'est écrit. Vent variable ou sans direction : compté en plein vent arrière.
- Décollage refusé sous -40 °C (2.6.1). En ambre, sans refus : travers au-dessus des 20 kt démontrés (ce n'est pas une limite), vent arrière au-dessus de 20 kt (fin du graphique 5.7.1).
- Page Performance avec un plan : un nouveau plan remplace les valeurs du plan précédent, jamais celles tapées à la main. L'âge de la météo du plan et un écart de plus de 50 lb [E] entre l'avion et le plan sont dits.
- Une valeur qui n'est pas saisie reste « - » et le bandeau dit ce qui manque.
- Estimations, marquées [E] dans le source : seuil d'alerte à 15 % de marge, pilote 170 lb et passager 175 lb par défaut, bouton - du copilote qui vide le siège sous 90 lb, délais de 0,35 et 0,6 s après un changement d'écran, écart de 50 lb avec le plan, herbe sans précision comptée « courte » et glace comptée « glissante » (les +10 % et +30 % viennent du manuel), plan de plus d'un jour en ambre.

## Scripts voisins, dans `tablette/`
- `corrige_jeu.py` est déjà intégré à `source/` : ne pas le relancer.
- `ajoute_messages.py ecran2` puis `ajoute_zoom.py ecran2/source` ne sont **pas** posés ici ni dans `../livraison_3/`. Essayés l'un après l'autre sur une copie, ils s'appliquent sans conflit et `verifie_constats.js` y passe en entier. Réassembler ensuite.
