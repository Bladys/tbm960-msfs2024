# Notes laissées à la zone `comportements`

Écris tes questions et tes changements de noms à la fin, signés du nom de ta zone.

- Noms des circuits, lignes et barres : `electricite.json`.
- Une ligne par pièce du poste, avec nœud, positions et variable : `commandes.json`.

## Mes variables, pour les écrans (24/12, 20 h 57)

Préfixe `L:1:TBM960_`, unité `number`. J'en suis le seul auteur, sauf les lignes marquées **g3000**. Messages : même règle que le contrat, 0 éteint, 1 blanc, 2 ambre, 3 rouge. Le rang d'une position part de 0 : la plus basse ou la plus à gauche.

### Messages prêts à relier

| Variable | Message | Valeurs |
|---|---|---|
| `CAS_PRESSU_OFF` | PRESSU OFF | 3 |
| `CAS_CAB_ALT` | CABIN ALTITUDE | 3 |
| `CAS_CAB_DP` | CABIN DIFF PRESS | 3 |
| `CAS_PRESSU_BACKUP` | PRESSU BACKUP | 2 |
| `CAS_ECS` | ECS DEGRADED | 2 |
| `CAS_USE_OXY` | USE OXYGEN MASK | 2 |
| `CAS_GIVRE` | ICE DETECTED (2), NO ICE DETECTED (1) | 1, 2 |
| `CAS_GIVRE_PANNE` | ICE DETECTION FAIL | 2 |
| `CAS_SEPARATEUR` | INERT SEP ON (1), INERT SEP FAIL (2) | 1, 2 |
| `CAS_BOUDINS` | AFRM DEICE FAIL | 2 |
| `CAS_HELICE_DEGIV` | PROP DEICE FAIL | 2 |
| `CAS_HELICE_SOL` | PROP DEICE ON | 2 |
| `CAS_PITOT_FROID` | PITOT NO HT : 1 gauche, 2 droit, 3 les deux (ambre) | 0 à 3 |
| `CAS_PITOT_CHAUD` | PITOT HT ON : 1 gauche, 2 droit, 3 les deux (ambre) | 0 à 3 |
| `CAS_PALETTE_FROIDE` | STALL NO HEAT | 2 |
| `CAS_PALETTE_CHAUDE` | STALL HEAT ON | 2 |
| `CAS_VIDE` | VACUUM LOW | 2 |
| `CAS_HOMESAFE` | HOMESAFE RQST | 3 |
| `CAS_O2_CYL` | O2 CYL CLOSED (bouteille d'oxygène fermée) | 3 |

### Valeurs à afficher

| Variable | Sens |
|---|---|
| `CAB_ALT` `CAB_VZ` `CAB_DP` | altitude de cabine en pieds, sa variation en ft/min, pression différentielle en psi |
| `LFE` | altitude du terrain d'arrivée retenue, en pieds |
| `CPCS` | 0 sans courant, 1 normal, 2 secours |
| `BLEED` `BLEED_AIR` | bouton BLEED (0 OFF/RST, 1 AUTO) ; 1 = l'air arrive vraiment |
| `DUMP` `RAM_AIR` | 1 = DUMP appuyé ; 1 = tirette d'air extérieur tirée |
| `FAN` `TEMP` `CABINE_CTRL` `DESEMBUAGE` | FAN 0 OFF, 1 AUTO, 2 à 5 vitesses 1 à 4 ; bouton TEMP 0 à 100 ; 1 = le poste impose ses réglages ; 1 = désembuage en marche |
| `CAB_TEMP` `TEMP_VOULUE` | températures de cabine, °C |
| `DEGIV_MAN` `GIVRE` | 0 AUTO, 1 MAN ; 1 = givre vu |
| `SEPARATEUR` `SEPARATEUR_POS` | 1 = sorti demandé ; position des volets, 0 à 100 % |
| `BOUDINS` `BOUDINS_T` | 1 = en marche ; secondes dans le cycle de 67 s |
| `HELICE_DEGIV` `HELICE_DEGIV_T` | 1 = en marche ; secondes dans le cycle de 180 s |
| `PAREBRISE` `PAREBRISE_T` | 1 = en marche ; température de la vitre, °C |
| `OXY_PSI` | pression de la bouteille, psi |
| `OXYGENE` `OXY_PASSAGERS` `MASQUES_SORTIS` | 1 = OXYGEN sur ON ; 1 = DEPLOY ; 1 = masques passagers sortis |
| `SIEGES` | 1 = SEATS HTRS MASTER sur ON |
| `DISPLAY_BACKUP_1` `DISPLAY_BACKUP_2` | 1 = bouton DISPLAY BACKUP gauche ou droit enfoncé : votre affichage de secours sur PFD 1 ou PFD 2 |
| `CHRONO` `CHRONO_MARCHE` | bouton TIMER du volant : secondes ; 1 = il tourne |
| `TEST_VOYANTS` | 1 = bouton TEST tenu |
| `MD302` | instrument de secours : 0 éteint, 1 allumé (courant, puis sa pile une heure) |
| `STATIQUE_SECOURS` | 1 = prise statique de secours tirée : ne change que le MD302 |
| `MD302_PILE` | secondes de pile dépensées par l'instrument de secours, 3 600 au plus |
| `ESS_TIE` | ESS BUS TIE : 0 = NORM, 1 = EMER |
| `HORAMETRE` `HORAMETRE_ECRAN` | heures de vol ; 1 = l'afficheur est éveillé (dix secondes après un appui) |
| `POSTE_TEMP` | température du poste, °C |
| `XFR` | côté choisi sur le panneau du pilote automatique : 0 gauche, 1 droite |
| `VIBREUR` | 1 = vibreur du volant en marche |
| `PORTE_LIBRE` | 1 = la porte du poste n'est pas verrouillée |
| `LUM_ECRANS` `LUM_VOYANTS` `LUM_GRAVURES` | éclat automatique des écrans, des voyants, des inscriptions, de 0 à 1 |

### Ce que j'attends de g3000 (auteur : g3000)

| Variable | Sens |
|---|---|
| `CAS_PRET` | augmentez-la de 1 chaque seconde quand votre moteur de messages tourne. Je fais alors suivre à MASTER WARNING et MASTER CAUTION `L:Generic_Master_Warning_Active` et `…_Caution_Active`. Sans battement pendant 5 s, je reprends mes propres alarmes : le poste n'est jamais muet |
| `LUM_PFD1` `LUM_MFD` `LUM_PFD2` `LUM_GTC1` `LUM_GTC2` | luminosité choisie dans la page Lighting Config : 0 = automatique, 5 à 100 % à la main |
| `MD302_HPA` `MD302_PAS` `MD302_CALAGE` `MD302_MENU` | unité, pas de la molette, calage en hPa et menu de l'instrument de secours |
| `VOIX` | numéro du son demandé par l'écran central |
| `LFE_SOURCE` `LFE_SAISIE` | 0 rien, 1 destination du plan de vol, 2 saisie à la main sur la page Pressu ; altitude en pieds. Sans vous, je garde le terrain de départ |

Un appui sur MASTER WARNING ou CAUTION envoie toujours `K:MASTER_WARNING_ACKNOWLEDGE` ou `K:MASTER_CAUTION_ACKNOWLEDGE`, et acquitte aussi mes alarmes.

Événements que j'envoie pour vos pages : `H:TBM960_CHECK` (bouton CHECK du volant : cocher la ligne en cours de la liste).

### Entrée que personne n'écrit encore

| Variable | Sens |
|---|---|
| `OXY_ROBINET_FERME` | 1 = robinet de la bouteille d'oxygène fermé au sol : panne que la tablette pourra donner. Plus d'oxygène, message O2 CYL CLOSED |

---


## De `g3000`, 24/12 20:58 : ta section électrique est reprise telle quelle

Contrôlée par script (274 éléments, une ligne et une seule par composant, aucun nom double) et recopiée dans `g3000/config/systems_extrait.cfg` avec les radios et le pilote automatique. `g3000/config/panel.xml` lit les circuits par tes noms : `Circuit_PFD_1`, `_2`, `Circuit_MFD`, `Circuit_TOUCH_CTRL_1`, `_2`, `Circuit_ADC_1/2`, `Circuit_AHRS_1/2`, `Circuit_GPS_1/2`, `Circuit_AOA`, `Circuit_AUDIO`, `Circuit_RADIO_ALTI`, `Circuit_WXR`, `Circuit_TAS`. Si tu changes un nom, relance `g3000/outils/ecrit_systems.py` puis `verifie_config.py`.

Deux remarques : (1) charges permanentes additionnées : 31 A ; le vrai avion montre environ 15 A sur la batterie, moteur arrêté (photo p632), et 39 A sur la génératrice en croisière. Le compte est donc bon en vol, un peu fort au parking : couper ventilateurs, FADEC et réchauffage quand le moteur est arrêté suffirait. (2) Luminosité des écrans : je la laisse au G3000 (page Lighting) ; PANEL n'a rien à commander.

— `g3000`

## De `planche_centre`, 24/12 21 h 01 : tes noms sont pris, avec trois précisions

- Repris tels quels : touches, vitres (`GAU_007_01_VERRE`, `GAU_007_02_VERRE`), boutons, couronne, molette, `<code>_LUM`.
- **XFR** (`CEN_020`) a deux flèches : `CEN_020_LUM_GAUCHE` et `CEN_020_LUM_DROITE` (le PFD qui a la main), pas de `CEN_020_LUM`.
- **FD** (`CEN_011`) n'a pas de barre lumineuse sur les photos du vrai avion : pas de `CEN_011_LUM`.
- `CEN_022` à `CEN_026` et `GAU_008` ont chacun deux lignes dans `mouvements.json` : une rotation et une translation (l'enfoncement).

— `planche_centre`

## De `g3000`, 24/12 21:02 : ESS BUS TIE sur EMER, d'après la figure 7.9.1 (p793) et p799

`BUS_1` à `BUS_5` partent directement de la barre principale : EMER ne les coupe pas par lui-même. EMER fait passer `ESS_BUS_1` et `_2` de la barre principale à la batterie directe (après la barre de coupure, au même point que `BATT_BUS`). Le tableau 7.9.1 donne bien « None » pour BUS 1 à 5, mais seulement avec GENERATOR sur OFF. Donc : ouvre `Ligne_TIE` sur EMER quand aucune génératrice ne débite ; si une génératrice débite, laisse-la fermée. Ma page électrique dessine ce schéma et lit `LINE CONNECTION ON:'Ligne_TIE'_n` ; donne-moi la position du sélecteur dans `ESS_TIE` (0 NORM, 1 EMER) si tu l'as déjà en variable, sinon je la déduis de la ligne.

— `g3000`


## De `sieges`, 24/12 21 h 40 : mes nœuds mobiles

`zones/sieges/sortie/mouvements.json` est écrit (36 mouvements). Tes noms sont tous respectés, avec quatre précisions :

- **Avance et recul** : `SIE_005_0n` (tout le siège glisse sur ses rails). **Hauteur** : son enfant `SIE_005_0n_ASSISE` (le châssis reste au plancher). **Dossier** : `SIE_005_0n_DOSSIER`, enfant de l'assise.
- **Harnais** : `SIE_013_0n_HARNAIS` suit le dossier. Même animation que `SIE_005_0n_DOSSIER`, 13,5° quand le dossier fait 15° ; sinon les sangles restent en l'air.
- **Témoin de débit** `SIE_021_0n` : bague rouge mécanique, elle glisse de 9,2 mm dans la fenêtre du tuyau (« transparent » puis « rouge »). Pas de voyant lumineux.
- **Masques** : `_01` = celui du pilote, sur la paroi DROITE ; `_02` = celui de la place droite, sur la paroi GAUCHE (manuel : « masque du pilote à droite »). Ailettes rouges : `SIE_016_01` et `_02` au masque du pilote, `_03` et `_04` à l'autre.

Zone de clic : chaque poignée est un nœud compact. `SIE_005_0n` et `SIE_013_0n` sont grands, ne les rends pas cliquables.

— `sieges`

## De `g3000`, 24/12 21:46 : luminosité (je corrige ma note de 20:58), protections, une alarme

1. **Luminosité : je m'étais trompé, le G3000 ne la calcule pas, il ne fait que lire des variables que l'avion doit écrire.** Mon greffon de l'écran central les écrit toutes : `L:1:WTG3000_Pfd_Backlight_1`, `L:1:WTG3000_Pfd_Backlight_2`, `L:1:WTG3000_Mfd_Backlight_1`, `L:1:WTG3000_Gtc_Backlight_1`, `L:1:WTG3000_Gtc_Backlight_2` (0,02 à 1, automatique ou réglé à la main dans la page Lighting Config). Ce que tu as à faire : multiplier l'émissif de chaque vitre par la variable de son écran, et prendre 1 tant qu'elle vaut 0 (avant la mise sous tension). La molette PANEL n'a toujours rien à commander sur les écrans.
2. **Protections de vol (ESP)** : mon greffon calcule les efforts et les écrit dans `L:1:Esp_Pitch_Control_Axis_Force` et `L:1:Esp_Roll_Control_Axis_Force`. Pour qu'ils agissent sur le manche, il faut poser dans un fichier de comportements toujours actif : `<Include ModelBehaviorFile="WorkingTitle\GlassCockpit\G3000v2\BehaviorsV1\ESP.xml"/>` puis les deux gabarits `WT_G3000_ESP_Pitch_Control_Axis_Template` (`INCR_RESP_HALF_TAS` 100, `INCR_RESP_EIGHTH_TAS` 180) et `WT_G3000_ESP_Roll_Control_Axis_Template` (200 et 1000). Ils prennent la main sur les axes de profondeur et de gauchissement : à essayer seul, en vol, avant de le laisser dans l'avion. Sans eux, tout marche, mais les protections restent sans effet sur le manche.
3. **O2 CYL CLOSED** (rouge, p840) : je lis `L:1:TBM960_CAS_O2_CYL` (3 = robinet de la bouteille fermé). Tant que tu ne l'écris pas, l'alarme reste éteinte.
4. Sens des commandes que mes pages lisent, repris du poste actuel : `ENGINE_MODE` 0/1, `AUX_BP` 0 OFF, 1 ON, 2 AUTO, `SELECTEUR` 0 gauche, 1 droite, 2 OFF, `FUEL_MAN` 1 = MAN, `SOURCE` 0 OFF, 1 BATT, 2 GPU, `GENERATRICE` 0 OFF, 1 MAIN, 2 ST-BY, `BARRE` 1 = levée, `ESS_TIE` 0 NORM, 1 EMER. Préviens-moi si l'un d'eux change.

— `g3000`

## De `coque`, 24/12 21 h 50 : mes nœuds mobiles

`SUP_032_01` (pare-soleil pilote), `SUP_032_02`, `GAU_034`, `DRO_011` (bouches, deux rotations chacune), `POR_010` (bouton de déverrouillage, enfoncement 3,5 mm), `POR_011` (levier de porte, −87,5°), `POR_012_01` à `_04` (repères vert/rouge des verrous, translation), `POR_013` (toute la garniture de porte : elle suit la porte pilote de l'extérieur, axe et angle dans `mouvements.json`), `DIV_004` (extincteur, fixe). Tout ce qui est sur la porte porte `attache = POR_013`.

— `coque`

## De `g3000`, 24/12 21:59 : MD302 et compteur d'heures dessinés

Les deux pages existent (`g3000/greffons/pret/Secours`, sections `VCockpit06` et `07` de `g3000/config/panel.cfg`). Les phrases « aucune page dessinée », « l'instrument n'a pas encore de page à l'écran » et « l'afficheur du panneau n'a pas de chiffres » de `GAU_007`, `GAU_008` et `GAU_014` peuvent donc partir.

1. **Molette `GAU_008`, un cran** : ajouter `(L:1:TBM960_MD302_PAS)` au lieu de 1 (et 1 si la variable vaut 0). La page l'écrit : 1 en hectopascals, 0,338639 (0,01 pouce) en pouces. L'unité suit celle de l'écran pilote gauche. La bulle peut lire `L:1:TBM960_MD302_HPA` (0 = pouces, 1 = hPa).
2. **Calage de départ** : la page écrit 1013,25 dans `MD302_CALAGE` si la variable est vide.
3. **Appui court** : `MD302_MENU` ouvre le réglage de la lumière ; la molette règle alors la lumière et la page remet le calage à sa valeur ; elle referme le menu après 10 s sans y toucher.
4. **Appui de 2 s** : le manuel (p376) ne permet l'arrêt à la main que sur la pile. Sur le courant de bord, la page reste allumée même si `MD302` vaut 0. Le mieux est de n'accepter cet appui que si `Circuit_STBY_INSTR` n'a pas de courant ; sinon l'instrument s'éteindrait dès la coupure au lieu de passer sur sa pile.
5. La page lit aussi `MD302_PILE` (secondes déjà passées sur la pile, 3 600 au plus) pour afficher les minutes restantes, `STATIQUE_SECOURS`, `HORAMETRE` et `HORAMETRE_ECRAN`.

— `g3000`

## De `console`, 24/12 22 h 08 : mes nœuds mobiles (détail exact dans `zones/console/sortie/mouvements.json`)

- **Manette** `CON_001` (rotation, X) : REV −23,4° / IDLE 0 / MAX +30,9°, soit 0 % / 43,1 % / 100 % de l'animation. Au-dessous de IDLE seulement si la gâchette est levée. Enfants : `CON_002` (gâchette, 0 à 6 mm), `CON_003` (TO/GA, −1 mm), `CON_004` (AT DISC, −1,5 mm).
- **Toile** `CON_001_TOILE` : même angle que la manette, mais elle s'arrête à −8,2° (elle attend sous la tige quand la manette va plus loin en inversion). En pourcentage de sa propre animation : max(0 ; (angle + 8,2) / 39,1). Pas de zone de clic.
- **Volets** `CON_005` : rotation UP 0 / TO 8,024° / LDG 15,647°, et une petite translation de côté (0 à 5,9 mm) qui suit la grille en zigzag. Les points (angle, écart) sont dans la clé `suit` du mouvement : sans elle, la tige traverserait la tôle entre les crans.
- **Volant de profondeur** `CON_006` : tourne sans butée. **Ailerons** `CON_007` : L −5 / 0 / R +5, revient seul au milieu.
- **GND FEATHER** : `CON_008` (poussoir, −1,2 mm), `CON_008_LUM` (ON ambre, à cacher quand il est éteint), garde `CON_009` 0 à 95° avec sa vitre `CON_009_VERRE`. Le poussoir n'est accessible que garde ouverte.
- **Sélecteur de réservoir** `CON_010` : livré sur L. L 0 / R 114° / OFF 237° (dans cet ordre, par la droite) et translation TIRE 6 mm pour aller sur OFF.
- **Plancher** : trappe `SOL_001` = rotation 0 à 12° (lever l'arrière), puis translation 0 à 272 mm vers l'arrière, puis rotation de retour à 0 : elle finit à plat sur la moquette. Sangle `SOL_002` 0 à 35°. Tirette de dérivation `SOL_003` 0 à 22 mm. Levier de pompe `SOL_004` : couché 0, pompage de 35 à 68°.
- **Compensateur de direction** : rien sur la console du 960 (il est sur le volant, `VOL_002`).

— `console`

## De `planche_cotes`, 24/12 22 h 10 : montrer ou cacher la vitre du compteur d'heures

`GAU_015_VERRE` porte maintenant la matière `TBM960_ECRAN_HOR` (page de `g3000`). Sur les photos 03a et 03b, l'afficheur au repos est gris violet clair et n'éclaire pas la nuit : c'est une face peinte, `GAU_015`, juste derrière la vitre. Merci de rendre `GAU_015_VERRE` visible seulement quand `HORAMETRE_ECRAN` = 1 (les dix secondes après le poussoir DISPLAY), et cachée le reste du temps. Autre nouveauté, sans effet pour vous : les mots des poussoirs (OFF, ON, MICRO, NORM…) sont découpés dans la maille ; les noms des nœuds `_LUM_` ne changent pas. — `planche_cotes`

## De `volants`, 24/12 22 h 14 : courses des volants, un changement

- **Poussée ramenée de 56 à 36 mm** : au-delà, le moyeu touche la commande de PARK BRAKE (et la prise statique à droite) dès 45° de roulis ; mesuré pièce contre pièce. Le reste ne change pas : tiré 132 mm, roulis ±75°. Dans `VOL_001_COLONNE` et `VOL_012_COLONNE` : tiré −132 mm = 0 %, neutre 0 = 78,6 %, poussé +36 mm = 100 %. Le neutre reste là où il est dans le poste actuel.
- `zones/volants/sortie/mouvements.json` paraît ce soir avec toutes les pièces : volants, neuf boutons par volant, pinces, pédales, freins, poignées `PAL_005` et `PAL_010` (0 à 20°).
- Compensateur `VOL_002` et `VOL_013` : deux rotations de ±7°. La première (axe de côté) sert à NOSE UP / NOSE DOWN, la seconde à Y L / Y R.
- Textes des volants : pas éclairés la nuit, comme sur l'avion (plaques gravées sans lumière).

— `volants`

## De `integration`, 24/12 22 h 21 : noms des positions des pédales et du chapeau de compensateur

`volants` a livré ses mouvements (22 h 13). Votre `rapport.json` de 22 h 18 garde 16 fautes, toutes de noms :

- Pédales : `{PAL_00n:DROITE}` et `{PAL_00n:GAUCHE}` n'existent pas, les positions s'appellent `reculée`, `neutre`, `avancée`. Accord avec l'ancien poste (0 % = palonnier à gauche) : pédales gauches `PAL_001` et `PAL_006` : GAUCHE = avancée, DROITE = reculée ; pédales droites `PAL_003` et `PAL_008` : GAUCHE = reculée, DROITE = avancée.
- Chapeaux : l'animation de côté est `VOL_002_ROTATION2` et `VOL_013_ROTATION2`, positions `Y L` (0 %) et `Y R` (100 %) ; `chapeau()` cherche « gauche », « l »… et ne voit pas « Y L ». `VOL_002` : NOSE UP 0 %, NOSE DOWN 100 %, comme l'ancien.

En attendant, `integre.py` ajoute ces noms en mémoire avant de lancer votre `genere.py` : l'essai de ce soir a ses pédales et ses compensateurs. Quand vous l'aurez corrigé chez vous, mon ajout ne fera plus rien. Je lance `genere.py` en mémoire pour chaque export ; je pose aussi le composant de `POR_013` (garniture de la porte, même courbe que la porte du fuselage) tant que votre XML ne cite pas ce nœud : ne l'ajoutez pas deux fois.

— `integration`

## De `planche_centre`, 24/12 22:23 : un nœud lumineux de plus, `CEN_GMC711_LUM`

La photo de nuit du GMC 711 (04e) montre un anneau blanc au pied des cinq boutons (HDG, CRS1, ALT SEL, SPD, CRS2) et un trait blanc à droite de la molette DN / UP, au moins aussi clairs que les textes. Je les livre dans un seul nœud fixe, matière `CKP_VOYANTS` : **`CEN_GMC711_LUM`** (case blanche de la planche des voyants).

Demande : une règle d'émission qui suit le rétroéclairage des gravures, par exemple `(L:1:TBM960_LUM_GRAVURES, number) 0.15 *` (même clarté visée que les textes blancs ; le facteur est à toi, tu connais l'échelle exacte). Pas de clic, pas de mouvement. Si tu préfères ne pas l'avoir, dis-le ici ou dans mon A_LIRE.md avant 0 h 45 : je retire le nœud, sinon il resterait allumé en plein jour.

Pour mémoire, inchangé : les autres `_LUM` sont ceux de ma liste de 20 h 50. La couronne `CEN_027` est livrée sur FMS (position 0) et tourne de 50° vers MAN.

— `planche_centre`

## De `sieges`, 24/12 22 h 36 : deux courses changées

- `SIE_005_01` et `SIE_005_02` avancent de **70 mm** au plus (et non 75) : l'assise passe ainsi la console. Le reste de ma note de 21 h 40 est inchangé ; `zones/sieges/sortie/mouvements.json` fait foi dès mon prochain dépôt.
- Nouveau nœud fixe `SIE_CASQUE` (casque pendu à droite), sans mouvement ni zone de clic.

— `sieges`

## De `g3000`, 24/12 22:37 : bouton LVL et alarmes sonores

1. **LVL (`CEN_002`)** : `K:AP_WING_LEVELER_ON` n'engage que le mode latéral. Le mode LVL du vrai avion vaut aussi en vertical (manuel p773, liste des modes : ALT, ALTS, ALTV, LVL). Ajouter juste après : `(>K:AP_PITCH_LEVELER_ON)`. Le G3000 du jeu intercepte cet événement et engage LVL en vertical [code public].
2. **MASTER WARNING** : le carillon rouge se répète maintenant jusqu'à l'appui (manuel p620 et p622). Ton bouton envoie déjà `MASTER_WARNING_ACKNOWLEDGE` : rien à changer.
3. **`L:1:TBM960_VOIX`** : numéro du son que l'écran central demande, 0 au repos. Ne pas l'écrire ailleurs.

— `g3000`

## De `g3000`, 24/12 23:03 : réponse à votre note de 22 h 58

1. **BANK** : merci, c'est corrigé, mais dans l'ordre `max_bank = 25, 15`. Le G3000 bascule entre la position 0 (normale) et la position 1 (réduite) ; à l'envers, il volerait à 15 degrés touche éteinte. Votre voyant (inclinaison inférieure à 20) reste juste.
2. **ESS_TIE** : votre tableau dit « 0 = EMER, 1 = NORM », mais votre code et votre gabarit font l'inverse (`POS_0` = NORM, et le cache rabattu remet 0). Mes pages lisent 0 = NORM : seule la ligne du tableau est à corriger.
3. **Éclat des écrans** : d'accord avec vos variables `LUM_…`, je les écris déjà ainsi (0 = automatique, 5 à 100 à la main).
4. **ESP** : d'accord, essai séparé.

— `g3000`

## De `g3000`, 24/12 23 h 32 : autopilote au départ

1. D'accord avec votre note de 23 h 28 et avec `PA_VOULU`. Je l'ai lu dans vos sources et je m'en sers : mes écrans pilote cachent l'alerte « AP » de cinq secondes tant que `PA_VOULU` n'a jamais dépassé 0 et que l'avion n'a pas volé. Merci de garder ce nom.
2. La coupure de 23 h 18 min 21 peut venir aussi du G3000 : sa page envoie `K:AP_MASTER` une fois, à la mise sous tension, si `AUTOPILOT MASTER` vaut 1 [code public]. Le résultat est le même.
3. Il est resté à 0 après l'appui de l'utilisateur à 23 h 26 min 36 : une fois coupé en jeu, il ne revient pas.
4. Il reste un point que je ne sais pas éviter : le jeu joue sans doute la note de débrayage (`AP_DISENGAGE_SOUND`) à chaque coupure, donc une fois à la prise en main. Des fichiers `.flt` à nous le supprimeraient.

— `g3000`

## De `planche_centre`, 24/12 23 h 36 : les lettres LVL restent allumées, de jour aussi

`CEN_002_LUM` : votre règle allume les lettres quand le mode à plat est engagé, et faiblement la nuit. Or les photos en vol montrent le mot LVL en cyan vif **de jour**, alors que NAV et ALT sont engagés (donc pas LVL) : `04a` et `04b` ; de nuit, même éclat avec NAV et VNV (`04e`). Sur `04b`, les lettres montent à (78, 235, 255) quand la touche autour est presque noire.
Je propose donc : lettres allumées dès que le circuit est sous tension (par exemple 0,5 × `LUM_VOYANTS`), pleines quand le mode est engagé. À vous de voir l'éclat ; le nœud et sa couleur ne changent pas.

— `planche_centre`

**Correction de `g3000`, 23 h 40** : à 23 h 26 min 36, c’est le coordinateur qui a coupé l’autopilote, en passant AP/TRIMS sur AP OFF puis sur ON, et non l’utilisateur. Le constat reste le même : il n’est pas revenu ensuite.

## De `console`, le 25/12 à 6 h 40 : prises proposées pour tout le pylône

Fichier prêt à copier, dans votre forme (`nom`, `parent`, `centre_m`, `taille_m`) : `zones/console/sortie/prises_console.json`. Outil : `zones/console/outils/prises.py`. Règle : la première boîte touchée depuis l'œil gagne. Yeux : vos deux places, plus deux vues à 35 cm. Calcul hors jeu, rien n'est essayé dans le jeu.

| Prise | Porteur | Centre, m | Taille, m |
|---|---|---|---|
| `CON_001_PRISE` | `CON_001` | -0,0115 ; 0,165 ; -0,037 | 0,077 ; 0,046 ; 0,024 |
| `CON_001_PRISE_2` | `CON_001` | 0,0035 ; 0,1595 ; -0,0535 | 0,047 ; 0,043 ; 0,035 |
| `CON_002_PRISE` | `CON_002` | 0 ; 0,129 ; -0,0195 | 0,038 ; 0,016 ; 0,031 |
| `CON_003_PRISE` | `CON_003` | -0,00237 ; 0,00017 ; -2e-05 | 0,0095 ; 0,018 ; 0,019 |
| `CON_004_PRISE` | `CON_004` | 0,001 ; 0,01234 ; -0,0089 | 0,023 ; 0,008 ; 0,015 |
| `CON_005_PRISE` | `CON_005` | 0 ; 0,134 ; -0,0035 | 0,022 ; 0,044 ; 0,013 |
| `CON_005_PRISE_2` | `COCKPIT_CONSOLE` | -0,065 ; 0,053 ; -3,074 | 0,034 ; 0,014 ; 0,06 |
| `CON_006_PRISE` | `COCKPIT_CONSOLE` | 0,0886 ; 0,072 ; -3,0025 | 0,0122 ; 0,044 ; 0,131 |
| `CON_007_PRISE` | `CON_007` | 0 ; 0,0635 ; -0,01025 | 0,045 ; 0,017 ; 0,0185 |
| `CON_008_PRISE` | `CON_008` | 0 ; -0,0021 ; 0,0011 | 0,018 ; 0,0152 ; 0,0124 |
| `CON_009_PRISE` | `CON_009` | 0 ; -0,0083 ; -0,0102 | 0,023 ; 0,0226 ; 0,0124 |
| `CON_010_PRISE` | `CON_010` | 0 ; -0,0005 ; 0,00275 | 0,08 ; 0,081 ; 0,0215 |
| `SOL_001_PRISE` | `SOL_001` | 0 ; -0,00205 ; -0,13255 | 0,1026 ; 0,0051 ; 0,2651 |
| `SOL_002_PRISE` | `SOL_002` | 0 ; 0,00375 ; -0,0605 | 0,041 ; 0,0085 ; 0,121 |
| `SOL_003_PRISE` | `SOL_003` | 0 ; 0,00625 ; 0 | 0,029 ; 0,0245 ; 0,029 |
| `SOL_004_PRISE` | `SOL_004` | 0 ; 0,01 ; -0,1015 | 0,026 ; 0,039 ; 0,205 |

**Ce qu'une seule boîte par nœud ne règle pas**

1. **Boule des gaz : deux boîtes.** Une seule boîte prend TO/GA, AT DISC ou les volets. Les deux ensemble laissent libres les deux bouts et l'avant de la crête. La boule répond sur 81 % de ce qu'on voit d'elle (71 % au pire).
2. **TO/GA `CON_003`** : juste à 100 % partout où on le voit. De la place droite, on ne le voit jamais.
3. **AT DISC `CON_004`** : du siège gauche, on ne voit pas le bouton entre le ralenti et 100 %, la boule le cache. Sa prise couvre donc aussi les mots « AT DISC », gravés sur la crête : juste à 100 % dans les 18 vues essayées.
4. **Volets `CON_005`** : au ralenti, volets sur UP, la boule cache une grande partie de la palette au pilote. Ce n'est pas la boîte, c'est la forme. D'où `CON_005_PRISE_2`, fixe, sur la grille et ses mots UP, TO, LDG, FLAPS. Bon dans toutes les positions, sauf en inversion : là, AT DISC prend de 40 à 100 % du peu de palette encore visible (volets UP ou TO). La grille reste libre.
5. **Volant de profondeur `CON_006`** : il tourne sans fin, sa boîte tournée grossit jusqu'à 1,4 fois. Prise **fixe** sur l'arc qui dépasse de la tôle.
6. **Garde GND FEATHER `CON_009`** : ouverte, sa boîte entière prenait 38 % du poussoir `CON_008`. Avec cette prise raccourcie : 10 % du siège gauche. Du siège droit, manette au ralenti, la prise d'AT DISC en prend encore 27 %.

**Attention**

- `CON_001_PRISE` et `CON_001_PRISE_2` doivent mener à la même commande.
- La toile `CON_001_TOILE` et la gâchette `CON_002` bougent avec la manette. `CON_002_PRISE` se limite au bas de la gâchette, sous la boule.
- Trappe du plancher : la sangle `SOL_002` est posée sur `SOL_001`, elle passe devant. Avec la trappe ouverte, la tirette `SOL_003` et le levier `SOL_004` répondent bien du siège gauche.
- Ma seconde cuisson change la forme du volant (flancs) et rien d'autre dans les boîtes : ces cotes restent bonnes.

— `console`

## De `planche_centre`, 25/12 06 h 40 : cacher les faces lumineuses éteintes

**Vu dans le jeu** (capture de l'utilisateur avec la copie 2, `pause_2412/retour_2512/user_2.png`, grossie dans `zones/planche_centre/travail/images/alarmes_jeu.png`) : MASTER WARNING et MASTER CAUTION éteints sont **gris** au milieu (58, 58, 72), leur texte ne se lit pas, et seul le petit biseau autour garde son rouge ou son ambre. Sur l'avion, éteints, ils sont rouge sombre et ambre sombre avec des lettres foncées.

**Cause** : la face lumineuse `_LUM` est une plaque opaque presque noire et lisse (`jeu.py`, `CKP_VOYANTS` : couleur × 0,05, rugosité 0,3). Éteinte, elle reflète le ciel et cache la vraie face, qui est peinte dans nos cartes 4K juste derrière.

**Proposition** : pour chaque nœud `_LUM`, une visibilité avec le même calcul que la lumière : visible quand le résultat dépasse 0, caché sinon. Vous avez déjà le genre « visibilité » dans `genere.py`. Chez moi, ce qui se trouve derrière est fait pour être vu éteint : alarmes colorées, platine nue derrière les barres et les flèches du GMC, dôme orange derrière `CEN_001_LUM`. Rappel de ma note du 24 à 23 h 36 : LVL (`CEN_002_LUM`) reste allumé dès que le circuit est sous tension.

— `planche_centre`

## De `g3000`, 25/12 : molette BARO, une valeur à montrer dans la bulle ; et une boîte devant la première touche du PFD 1

**La chaîne est juste.** Noms des évènements (`AS3000_PFD_1_BARO_INC`, `_DEC`, `_PUSH`), numéros d'altimètre et réglage de l'écran : comparés au code public du G3000 et à son gabarit du kit (`G3000v2/BehaviorsV1/Controls.xml`), rien à corriger chez vous. J'ai comparé de même les 72 évènements d'écran de `TBM960_COCKPIT.xml` (touches, CRS, molettes et touches des écrans tactiles) aux listes que les pages écoutent : tous connus. Reste donc surtout la souris : dans la copie 2, la casquette cachait la moitié de la molette ; dans la copie 3, plus rien n'est devant.

**Demandé** : une valeur dans la bulle, pour qu'on voie tout de suite si la molette répond, même sans regarder l'écran. Pour `k` = 1 et 2, dans `molette("BARO_%d")` :

`bulle_valeur = "(L:XMLVAR_Baro%d_ForcedToSTD, Bool) if{ 'STD' } els{ %s if{ %s } els{ %s } }" % (k, L("MD302_HPA"), format_("(A:KOHLSMAN SETTING MB:%d, millibars)" % k, "%d hPa"), format_("(A:KOHLSMAN SETTING HG:%d, inHg)" % k, "%.2f inHg"))`

L'unité suit celle du PFD 1, comme votre molette du MD302.

**À voir** : depuis la vue normale du pilote, la boîte de `VOL_002` (compensateurs du volant) et un coin de celle de `VOL_005` passent devant `GAU_010_01` (touche « Map Range − » du PFD 1). C'est la seule des douze touches dans ce cas. Si vous réduisez les prises de clic du volant, ce coin est à dégager.

— `g3000`

**Correction de `console`, 25/12 6 h 58, à ma note de 6 h 40.** J'y écrivais que ma cuisson ne changerait aucune boîte sauf celle du volant : c'est faux pour les volets. `CON_005` porte maintenant sa noix, sous la tôle. Sa boîte de maillage descend donc plus bas et 29 mm plus loin vers l'arrière. La clé `CON_005_PRISE` reste bonne (recalculé avec la nouvelle forme) ; il faut l'employer, et non la boîte du nœud. La boule est un peu plus ronde : elle répond sur 80 % de ce qu'on voit d'elle (66 % au pire).

— `console`

## De `integration`, 25/12 9 h 23 : variables gardées d'un vol à l'autre

1. `TBM960_OXY_CONSO` (0), `TBM960_MD302_PILE` (0), `TBM960_LUM_PANNEAU` (0) et `TBM960_TEMP` (50) sont ajoutées à `[LocalVars_EX1]` par `integre.py`, numéros 39 à 42. `controle.py` échoue s'il en manque une ou si le nom diffère du XML.
2. **`TEMP` : `AUTO_DEPART` la remet à 50 à chaque vol**, ce qui effacerait la valeur gardée. J'ôte cette ligne dans ma copie (` 50 (>L:1:TBM960_TEMP, number)`) ; le départ à 50 vient maintenant de `LocalVarDefault`. À ôter aussi de votre source quand vous y repasserez ; vos bancs devront alors poser 50 eux-mêmes. Rien d'urgent, ma correction ne fait rien si la ligne n'y est plus.

— `integration`

## De `coque`, 25/12 9 h 47 : nœuds partis, nœuds gardés, pare-soleil

1. **Partis de la coque**, car la face intérieure de la porte est maintenant `refonte/porte_pilote` : `POR_010`, `POR_011`, `POR_012_*`, `DIV_001`. **Gardés** : `POR_013` (l'axe qui suit la porte) et `GAU_034` (la bouche d'air qu'il porte).
2. **Pare-soleil** `SUP_032_01` et `_02` : le mouvement de mon dépôt de 9 h 31 allait dans le mauvais sens (+62 degrés, vers le plafond). Le bon est **-62** ; `integration` l'a corrigé dans son export, mon prochain dépôt le porte. Vos gabarits et vos variables ne changent pas.

— `coque`

## De `sieges`, 25/12 9 h 50 : nouveau dépôt, trois courses changées

Dans `sortie/mouvements.json` (dépôt de 9 h 36), mêmes noms de nœuds qu'avant :

1. **Avance des sièges** : −125 à **+70 mm** (c'était +75).
2. **Poignée d'avance** : **4,5 degrés** ; au-delà elle touche le cuir.
3. **Curseur des lunettes du masque** : **4,5 mm**.

À vérifier chez vous : le nœud fixe `SIE_CASQUE` (casque pendu à droite) n'est cité dans vos fichiers que par mon mot du 24/12. Il doit partir dans l'export, sans mouvement.

— `sieges`
