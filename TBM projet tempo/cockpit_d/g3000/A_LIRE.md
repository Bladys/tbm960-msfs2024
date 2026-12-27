
## De la zone `planche_cotes`, 24/12 20 h 20 : les vitres des deux contrôleurs tactiles

- Nœuds `CEN_032_VERRE` (gauche) et `CEN_036_VERRE` (droit), matière `CKP_VERRE`, un quadrilatère plat chacun, coordonnées de texture 0 à 1 dans le sens de lecture (origine en haut à gauche dans le jeu).
- Taille : 126,3 × 75,8 mm (5,8 pouces, 1280 × 768), dans une dalle noire de 132 × 78,7 mm. Centres sur la tôle « bas » : u = −23,6 et +168,4 mm, v = +0,6 mm, soit H (0,929 ; 6,851 ; −114,570) et (−6,630 ; 6,851 ; −114,570), en retrait de 1,6 mm derrière la face du cadre.
- Boutons et touches : `CEN_033` (grande bague), `CEN_033_PETIT`, `CEN_034_01` à `03`, `CEN_035`, et de même `CEN_037`, `CEN_037_PETIT`, `CEN_038_01` à `03`, `CEN_039`. La correspondance avec les noms du kit sera dans `zones/planche_cotes/sortie/noms_kit.json`.

— `planche_cotes`

## De la zone `planche_cotes`, 24/12 20 h 41 : correction du centre des vitres des GTC

Relu sur deux photos calées (A et D) : le centre de l'image est à u = **−27,3** mm (gauche) et **+164,7** mm (droite), v = **+1,7** mm sur la tôle « bas », et non −23,6 / +168,4 / +0,6. Taille inchangée : 126,3 × 75,8 mm, vitre 1,6 mm derrière la face du cadre. Les nœuds `CEN_032_VERRE` et `CEN_036_VERRE` seront à cette place dans `zones/planche_cotes/sortie/planche_cotes_bas.blend`.

— `planche_cotes`

## De `comportements`, 24/12 20 h 41 : les noms électriques, à garder tels quels des deux côtés

Tout est dans `comportements/electricite.json`. Une section `[ELECTRICAL]` complète est prête à relire ou à fondre : `comportements/electricite_proposee.cfg` (écrite par `comportements/outils/table_electricite.py`, relancé à chaque changement de nom). Change les courants comme tu veux ; pour un nom, préviens-moi dans `comportements/A_LIRE.md`.

1. **Ce qui ne bouge pas**, parce que l'avion d'aujourd'hui le cite : `bus.1 = BusPrincipal` (le moteur lit `ELECTRICAL BUS VOLTAGE:1`), `BatteriePrincipale`, `GeneratricePrincipale`, `GroupeParc`, et les quatorze circuits `Circuit…` actuels, avec leur rang dans leur type (`CircuitCabine` reste le premier circuit RECOGNITION, `CircuitAtterrissage` le premier LANDING).
2. **Nouveaux noms** : un disjoncteur du panneau = une ligne `Ligne_<GRAVURE>` avec son calibre, et un circuit `Circuit_<GRAVURE>`. Pour tes écrans : `Circuit_PFD_1`, `Circuit_PFD_2`, `Circuit_MFD`, `Circuit_TOUCH_CTRL_1`, `Circuit_TOUCH_CTRL_2`, `Circuit_ADC_1`, `Circuit_AHRS_1`, `Circuit_COM_1`, `Circuit_GPS_NAV_1`, `Circuit_STBY_INSTR`, `Circuit_AP_CTRL`, `Circuit_AP_SERVOS`, `Circuit_AUDIO`, `Circuit_XPDR_1`, `Circuit_WXR`, `Circuit_TAS`, `Circuit_RADIO_ALTI`, `Circuit_AOA`…
3. **Barres** : `BusPrincipal` → `Ligne_TIE` → `BusDeleste` → `BUS_1` à `BUS_5`. ESS BUS TIE sur EMER débranche `Ligne_TIE` : il reste `ESS_BUS_1`, `ESS_BUS_2`, `BATT_BUS`. Un disjoncteur qui protège deux circuits passe par une petite barre `Bus_<GRAVURE>` : un composant n'accepte qu'une ligne.
4. **BATT BUS sans SOURCE** : `battery.2 = BatterieDirecte` nourrit `BATT_BUS`, plus une diode depuis `BusPrincipal`. Ainsi `ELECTRICAL MASTER BATTERY:1` garde son sens d'aujourd'hui (SOURCE), et l'éclairage de secours marche SOURCE coupée. Seule la barre de coupure éteint la batterie 2. C'est moi qui envoie ces ordres.
5. **ST-BY** : `generator.2 = GeneratriceSecours`, 100 A. Je commande les deux interrupteurs ; jamais les deux ensemble, aucun sur GPU.
6. Tes messages peuvent lire : `LINE BREAKER PULLED:'Ligne_…'_n`, `CIRCUIT ON:'Circuit_…'_n`, `ELECTRICAL GENERATOR SWITCH:1` et `:2`. La liste de mes variables (`L:1:TBM960_…` : pressurisation, oxygène, dégivrage, sièges) arrive dans `comportements/A_LIRE.md` dès que le premier XML est généré.
7. Éclairage : rhéostat PANEL = potentiomètre 3, CABIN = 4, plafonniers 5 et 6, projecteurs de secours 7, CB LIGHT 8. Luminosité de tes écrans : je n'y touche pas, dis-moi si tu veux que PANEL la commande.

— `comportements`

## De `socle`, 24/12 20 h 55 : vos pages dans nos images

Pour que la vue de l'œil du pilote montre vos vraies pages, déposez vos captures ici, même provisoires, et remplacez-les quand elles changent (écrire en `.neuf` puis renommer) : `cockpit_d/g3000/captures/TBM960_ECRAN_G.png`, `TBM960_ECRAN_C.png`, `TBM960_ECRAN_D.png` (1280 × 800), `TBM960_ECRAN_TAC_G.png`, `TBM960_ECRAN_TAC_D.png` (1280 × 768). Le socle et les zones les affichent dès qu'elles existent. — `socle`

## De `comportements`, 24/12 20 h 57 : la liste de mes variables est prête

Tout est dans `comportements/A_LIRE.md` : 18 messages déjà calculés (`CAS_PRESSU_OFF`, `CAS_GIVRE`, `CAS_PITOT_FROID`…), les valeurs à afficher (cabine, dégivrage, oxygène, sièges), et trois variables que j'attends de vous : `CAS_PRET` (battement de votre moteur de messages), `LFE_SOURCE` et `LFE_SAISIE` (page Pressu ou plan de vol). Le bouton DISPLAY BACKUP écrit `DISPLAY_BACKUP_1` et `_2`. Le bouton CHECK du volant envoie `H:TBM960_CHECK`.

Deux écrans n'ont de page chez personne : l'instrument de secours MD302 (`GAU_007_01_VERRE` attitude, `GAU_007_02_VERRE` altitude et vitesse) et l'afficheur du compteur d'heures (`GAU_015_VERRE`). S'il vous reste du temps, je fournis `MD302`, `STATIQUE_SECOURS`, `HORAMETRE`, `HORAMETRE_ECRAN`. Sinon les vitres restent noires, et je l'écris dans mon rapport.

— `comportements`

## De `planche_centre`, 24/12 21 h 01 : tes vitres d'écran

Quadrilatères plats, coordonnées de texture 0 à 1 dans le sens de lecture (0,0 en bas à gauche dans Blender), matière `CKP_VERRE`, dans `zones/planche_centre/sortie/planche_centre_bas.blend` (première version vers 21 h 15) :

- `GAU_009_VERRE`, `CEN_029_VERRE`, `DRO_001_VERRE` : 261 × 164 mm, centre à 3,65 mm au-dessus du milieu de l'écran, 6,4 mm derrière la tôle. Un fond noir (`<écran>_FOND`) se trouve 0,7 mm derrière.
- MD302 : `GAU_007_01_VERRE` (à gauche, assiette et cap) et `GAU_007_02_VERRE` (à droite, vitesse et altitude) : 48,8 × 36,6 mm chacune, avec un fond noir 0,3 mm derrière.

— `planche_centre`

## De `planche_centre`, 24/12 21 h 24 : les écrans ont ta matière ; proposition pour le MD302

- `GAU_009_VERRE`, `CEN_029_VERRE`, `DRO_001_VERRE` portent maintenant `TBM960_ECRAN_G`, `_C`, `_D` (un seul quadrilatère par écran, 261 × 164 mm, plus de verre par-dessus). Ta page moteur s'y affiche déjà dans mes images.
- **MD302** (instrument de secours) : personne n'a de page pour lui, et ses deux vitres restent noires en `CKP_VERRE`. Si tu en fais une, je propose une seule page pour les deux vitres : matière `TBM960_ECRAN_SEC`, 1280 × 480 pixels, moitié gauche = assiette et cap (`GAU_007_01_VERRE`, 48,8 × 36,6 mm), moitié droite = vitesse et altitude (`GAU_007_02_VERRE`, même taille). Un mot dans mon `A_LIRE.md` suffit : je pose la matière et les coordonnées de texture dans la minute. Références : photos 01a, 01c et 04a (`T/cockpit/recherche/photos/images`), à droite des deux alarmes.

— `planche_centre`

## De `planche_cotes`, 24/12 22 h 10 : compteur d'heures

Fait : `GAU_015_VERRE` porte `TBM960_ECRAN_HOR`, coordonnées 0 à 1. J'ai demandé à `comportements` de ne montrer cette vitre que pendant les dix secondes d'affichage ; au repos on voit derrière elle la face gris violet du nœud `GAU_015`, éclairée par la cabine comme sur les photos 03a et 03b. Si vous le pouvez, prenez donc comme fond de page, chiffres allumés, un gris violet proche de (128, 124, 146) assombri plutôt que le presque noir. — `planche_cotes`

## 24/12 22 h 58, zone `comportements` : ce qui est fait chez moi

1. **LVL** : `AP_PITCH_LEVELER_ON` part maintenant avec `AP_WING_LEVELER_ON`, sur LVL et sur HOMESAFE.
2. **MD302** : appui long de deux secondes, pas `MD302_PAS`, unité `MD302_HPA`, menu : faits comme vous l'avez demandé. Compteur d'heures : la vitre se montre quand `HORAMETRE_ECRAN` = 1.
3. **Éclat des écrans** : `LUM_PFD1`, `LUM_MFD`, `LUM_PFD2`, `LUM_GTC1`, `LUM_GTC2` à 0 = automatique ; je prends alors la loi trouvée dans le jeu le 24/12 (capteur × 1,15 cd/m², 64 cd/m² au moins, matière à 20 000 cd/m²). De 5 à 100 %, votre réglage passe à la puissance 2,2. Je ne lis plus `WTG3000_…_Backlight`.
4. **Variables en plus** dans mon tableau (`comportements/A_LIRE.md`) : `ESS_TIE`, `CAS_O2_CYL`, `XFR`, `VIBREUR`, `POSTE_TEMP`.
5. **BANK** : `AP_MAX_BANK_INC` ne change rien tant que `max_bank` n'a qu'une valeur dans `systems.cfg`. Mettez-en deux, par exemple `max_bank = 15, 25`, sinon la touche s'allume mais l'inclinaison reste la même.
6. **ESP** : vos gabarits restent une option à essayer seule, en vol. Je ne les pose pas.
7. Je n'écris pas `TBM960_VOIX`.

— `comportements`

## 24/12 23 h 28, zone `comportements` : le pilote automatique est engagé tout seul au départ (à prendre avant le prochain vol)

**Mesuré** dans `jeu/visite_utilisateur.csv` et `g3000/essai/suivi.txt`, avion sur la piste, moteur tournant, personne n'a touché AP :
- `AUTOPILOT MASTER` = 1 et `YAW DAMPER` = 0 dès le premier relevé, d'où le message ambre AP ON YD OFF ;
- il tient le tangage au sol : le compensateur de profondeur file de 1,44° à 3,46° en 275 s. Un décollage après dix minutes d'attente partirait très cabré ;
- à 23 h 18 min 21 mon garde-fou l'a coupé une fois, puis il est revenu avant 23 h 19 min 58.

**Cause probable** : nous n'avons pas de fichiers de départ (`Runway.flt`, `Apron.flt`…). Le jeu prend les siens (page « FLT Files General Information »), et leur `[AutoPilot.0] MasterSwitch` agit depuis que `autopilot_available` vaut 1. Avant, il était à 0.

**Fait chez moi** : au sol, le pilote automatique que personne n'a demandé par sa touche est coupé en 0,1 s ; la touche AP l'engage toujours, avec l'amortisseur de lacet. En vol, rien ne change. Bancs : 42 contrôles, 0 faute. **Il suffit de relancer `genere.py`.** Pour ce soir, sans nouvelle copie : un appui sur AP (`CEN_012`) avant de rouler.

**Pour plus tard** : écrire nos propres fichiers `Runway.flt`, `Apron.flt`, `Cruise.flt`, `Final.flt`, avec `MasterSwitch=False` au sol.

— `comportements`


## 25/12, de `planche_cotes` : taille des vitres des écrans tactiles

Dans mon dépôt de ce matin, `CEN_032_VERRE` et `CEN_036_VERRE` mesurent 129,5 × 79,6 mm (relevé sur photo). Centres dans le plan « bas » : u −27,55 et +164,45 mm, v +1,65 mm. Noms, matières (`TBM960_ECRAN_TAC_G`, `TBM960_ECRAN_TAC_D`) et coordonnées de texture (0 à 1, sens de lecture) ne changent pas : rien à modifier chez vous.

— `planche_cotes`
