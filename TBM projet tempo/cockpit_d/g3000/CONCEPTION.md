# Les écrans du TBM 960 : conception

Version 2, soirée du 24/12/2026. Tout part du G3000 v2 que le simulateur fournit : nous l'appelons par son adresse, nous ne le recopions pas. Par-dessus viennent notre réglage et nos pages. Chaque page a été essayée hors du jeu avec des variables simulées. **Dans le jeu le 24/12 à 23 h 18 (copie n° 2)** : les cinq écrans et l'instrument de secours marchent, nos pages sont à leur place, aucune erreur. Le coordinateur a ouvert les synoptiques, la page Display Status et les listes de contrôle.

Marques : **p68** = page du PDF du manuel ; **photo** = capture ou photo du vrai avion ; **code** = lu dans le code public du G3000 v2 ; **[E]** = notre choix, rien ne le tranche.

## 1. Avion copié

TBM 960 récent, après les modifications MOD70-0753-00C et MOD70-0800-00. Conséquence visible : les seuils et les traits de la jauge d'huile et de l'ITT de démarrage sont ceux des pages 73 à 80, pas ceux des pages 69 à 72. La capture qui sert de modèle de dessin vient d'un avion plus ancien ; nos traits rouges diffèrent donc d'elle à cet endroit, et c'est voulu.

## 2. Comment nos pages entrent dans le jeu

| Question | Réponse | Preuve |
|---|---|---|
| Faut-il télécharger des outils ? | Non. Les bibliothèques du G3000 v2 sont déjà en mémoire dans ses pages. Nos greffons sont écrits en JavaScript simple. | code |
| Combien de fichiers ? | Un par type d'écran : `TBM960_MFD.js`, `TBM960_PFD.js`, `TBM960_GTC.js`, plus trois fichiers de caractères et le dossier `Secours` | |
| Où se branchent-ils ? | Une ligne `<Plugin>` sous chaque écran dans `panel.xml` | code, documentation |
| Pourquoi un `id` à chaque écran de `panel.xml` ? | Au chargement, le jeu fond en un seul deux éléments voisins de même nom et de mêmes attributs. Sans `id`, les cinq écrans n'en faisaient plus qu'un. `outils/fusion.py` simule cette fusion et vérifie que notre fichier en ressort intact | relevé dans le jeu |
| Et si une de nos pages échoue ? | La page du jeu continue sans elle ; l'erreur s'écrit une fois dans la console, précédée de « TBM960 » | essayé hors du jeu |
| Comment le voir sans la console ? | Écran tactile, Home, Aircraft Systems, **Display Status** : pour chaque écran, version de nos pages, version du G3000, images par seconde, texte des erreurs, et la liste des appareils sans courant. Un écran où nos pages ne sont pas chargées s'y affiche « NO DATA » | essayé hors du jeu |
| Et si le paquet change de nom ? | `outils/assemble.py --adresse … --sortie …` refait tout avec la nouvelle adresse | essayé |
| D'où viennent les valeurs ? | Des variables du jeu et de nos variables `TBM960_…`. L'écran n'invente rien : une donnée absente s'affiche en croix rouge ou en tirets. | |
| Police | Celle du vrai écran, retrouvée par la mesure : famille DejaVu Sans Condensed, 30 % du chemin entre maigre et gras. Licence libre ; nos deux copies modifiées sont renommées et livrées avec leur licence. L'instrument de secours a ses propres chiffres, au dessin des cadrans d'avion (norme MS 33558), tracés au trait. | photo, mesurée |

## 3. Écran par écran

### 3.1 Les deux écrans pilotes (PFD)

| La base fait déjà | Nous réglons | Nous avons écrit |
|---|---|---|
| Horizon, bandes de vitesse et d'altitude, vario, compas, directeur, bandeau de modes | Bandes de couleur 65 / 81 / 122 / 266 kt (p68), vitesses V, VFE, VLO, VLE (p38), plafond 31 000 ft (p63) | |
| Vision synthétique, incidence, radioaltimètre, minimums | Calage d'incidence, alimentation de chaque capteur | |
| Écran partagé, touches sous l'écran | Côté des instruments, comme sur la photo | Touches Traffic Map, WX Radar Controls (ouvre et allume le radar, aussi en écran partagé), CAS Up et CAS Dn |
| | | **Affichage de secours** (poussoir DISPLAY BACKUP) : bande moteur tassée et messages au bord gauche, volet fermé puis rétabli |
| | | Partage de l'écran droit quand l'écran central n'a plus de courant (p267). Il reste partagé au retour : le manuel n'en dit rien [E] |
| Source de navigation remise sur FMS à une vraie mise sous tension | | La même remise, une seule fois, quand le vol commence au sol avec le courant déjà mis : le fichier de départ du jeu laisse NAV 1 [E] |
| | | « Last key », dans Display Status : dernier ordre reçu du poste, pour savoir si une touche muette vient de la souris ou de l'écran |

### 3.2 L'écran central (MFD)

| La base fait déjà | Nous réglons | Nous avons écrit |
|---|---|---|
| Cartes, trafic, météo, radar, terrain, pages GPS, plan de vol | Portées, couleurs du radar, trafic avec ADS-B, TAWS-B | |
| Affichage des listes de contrôle, cochées au doigt sur le GTC | | **29 listes** (normales, anormales, urgences) : rédaction abrégée à nous d'après les faits du manuel, pas la liste officielle |
| Masse et centrage | Bras et limites du manuel | |
| Moteur de messages, MASTER WARNING et CAUTION | Classement et retards | **66 messages** reliés à nos variables : 68 des 86 lignes du manuel. Liste trop longue : elle défile depuis les GTC, six alarmes rouges restent en place |
| Demandes de sons : carillons, trafic, terrain, minimums, altitude | Priorités ; le carillon rouge se répète jusqu'à l'appui (p620, p622), la base s'arrêtait à deux coups | **Le lecteur de sons** : 46 sons joués dans l'ordre demandé, plus la note de débrayage du pilote automatique |
| Une place vide de 280 × 800 à gauche | | **La bande moteur entière** : radios, cadran unique TRQ / ITT / Ng, huile, cabine, carburant, oxygène, messages, électricité, compensateurs, volets. Croix rouge sur une mesure dont le disjoncteur est tiré (p799, p800) [E : signe] |
| Les volets d'affichage (moitié ou plein) | | **Quatre synoptiques** : carburant et moteur, électricité, avion, air et givrage |
| Page TOLD (décollage, atterrissage) avec un moteur de calcul vide | | **Les distances du chapitre 5 du manuel** (880 cases) |
| Protections de vol (ESP) | | Les quatre du manuel (p252) : roulis, tangage, grande vitesse, incidence. Seuils [E] : ceux du 930 pour les deux premières, VMO pour la troisième, 90 % du décrochage pour la dernière |

**Listes de contrôle, coches.** La page du jeu coche par un gestionnaire qu'elle réveille à la toute fin de la mise sous tension. S'il dort, la liste s'affiche et rien ne se coche, sans un mot : c'est la cause supposée du défaut vu le 25/12 à 11 h 24 avec la molette, pas prouvée. `greffons/src/46_liste.js` le réveille s'il dort plus d'une demi-seconde sous tension, et le note dans Display Status. Le bouton CHECK des volants (`H:TBM960_CHECK`) n'était écouté par personne : oubli de notre part, cause certaine. Il valide la ligne encadrée et passe à la suivante ; il ne décoche jamais (p639 et p647 du manuel : validation des lignes seulement). En bas de liste, il ouvre la suivante [E].

### 3.2 bis Mise sous tension des cinq écrans

`greffons/src/45_demarrage.js`. Modèle : la mise sous tension filmée d'un vrai TBM 960 (`ref_demarrage/LISEZMOI.md`), SOURCE vers 4 s dans le film. Tout est redessiné par nous ; la silhouette vient de notre avion.

| Point | Source |
|---|---|
| Deux lignes de texte sur les cinq écrans, points un à un, effacement à 9 s (tactiles) et 12,5 s | Film |
| Tactiles : GARMIN à 11 s, accueil à 14 s | Film |
| Écran central : GARMIN à 13,4 s, logo TBM 960 par traits de lumière à 16 s, page de l'avion à 19,2 s, attente de la touche de droite | Film ; guide Garmin du TBM 930, p. 32 et 33 |
| Tactiles sur PFD Home ; carte et trafic après la touche ; « NO TRK/HDG » en jaune | Film ; guide, figure 1-18 |
| Logo GARMIN des écrans pilotes et leur allumage à 17 s | **[E]** : pas filmé. Le film les montre avec leurs textes à 12,5 s, puis l'écran droit allumé à 22 s |
| Décalages d'un écran à l'autre (0,15 à 0,45 s) | **[E]** : le film montre un décalage, pas sa valeur |
| Vitesse et altitude barrées à l'allumage : centrale air prête 21 s après le courant, au sol | Croix rouges : guide, figure 1-16. Durée **[E]** |
| Micro-coupure : tout repart du début | **[E]** : c'est ce que fait la page du jeu |
| Dates des bases de navigation et d'aéroports | Données par le jeu, en jaune si périmées. Les bases que le jeu n'a pas sont « Not Installed » |

Un écran déjà sous tension au chargement ne passe pas par la séquence. Au retour du courant général, au sol, les messages entrent déjà vus et rien ne sonne pendant 19,2 s ; jamais en vol. Si la page du jeu change et que nos repères manquent, elle garde son propre logo.

### 3.3 Les deux contrôleurs tactiles (GTC)

| La base fait déjà | Nous réglons | Nous avons écrit |
|---|---|---|
| Accueils PFD et NAV/COM, radios, transpondeur, plan de vol, procédures, VNAV, réglages | Sens horizontal, côté piloté par chaque GTC | **La page d'accueil MFD**, d'après la photo |
| Un bouton « Aircraft Systems » qui ne mène nulle part | | **La page Aircraft Systems** et ses sous-pages : synoptiques, plan de vol, pressurisation (p830), ventilation du moteur (p337, p758), éclairage des écrans, entretien, état des écrans [E : page à nous, pour les essais] |

### 3.4 L'instrument de secours et le compteur d'heures

Pages à part, hors du G3000 (`greffons/pret/Secours`), alimentées par leurs propres circuits.

- **MD302** : deux dalles, assiette et cap à gauche, vitesse et altitude à droite. Positions, couleurs et échelles relevées sur la photo d'un vrai TBM 960 en vol. Accueil de 5 s, essai, pile d'une heure (p151), extinction à la main sur la pile (p376). Prise statique de secours : écarts tirés des tables p416 et p417.
- **Compteur d'heures** : allumé dix secondes par le poussoir DISPLAY. Chiffres sombres à sept segments sur la face gris violet : supposé [E], d'après l'afficheur à cristaux liquides d'un avion plus ancien (photo 03d).

## 4. Ce que nos pages attendent des autres

| Sujet | Demande | Zone |
|---|---|---|
| Luminosité des écrans | multiplier l'émissif des vitres par `WTG3000_…_Backlight_…`, que notre écran central écrit | comportements |
| Protections de vol | poser les deux gabarits `WT_G3000_ESP_…_Control_Axis_Template` ; sans eux, l'écran les montre mais le manche ne bouge pas | comportements |
| Robinet d'oxygène | écrire `TBM960_CAS_O2_CYL` | comportements |
| Molette du MD302 | un cran = `TBM960_MD302_PAS` ; arrêt à la main seulement sans courant de bord | comportements |
| Vitres | `TBM960_ECRAN_G`, `_C`, `_D`, `_TAC_G`, `_TAC_D`, `_SEC`, `_HOR` | socle, planches |

## 5. Ce qui restera différent du vrai avion

| Sujet | Différence | Pourquoi |
|---|---|---|
| Logiciel | Le G3000 du jeu imite Garmin ; ses pages ne sont pas toutes identiques à celles du TBM | Logiciel Garmin fermé |
| Synoptiques électrique, air et avion, pages éclairage et entretien | Dessinés par nous dans le style du seul synoptique photographié [E] | Aucune image publique de celles du 960 |
| Écran pilote gauche en panne (p263) | L'écran central ne peut pas le remplacer | La base ne sait pas y dessiner un écran pilote |
| Affichage de secours | Pas de pastille MSG | La base n'a pas de messagerie : la pastille n'aurait rien à montrer |
| Boîte audio sans courant | Les annonces des écrans se taisent ; les alarmes de décrochage, de survitesse et de train sonnent encore | Ces trois-là sont jouées par l'avion, pas par les écrans |
| Deux transpondeurs, capteurs comparés, transfert XFR | Un seul transpondeur, pas de comparateur, transfert simplifié | Limites de la base |
| Radar GWX 8000, cartes Jeppesen, météo Connext, téléphone, CPDLC | Notre moteur de radar (`radar/`, inclinaison, cap, secteur, gain ; pluie du jeu seulement, 135 NM au plus) avec repli sur celui de la base ; cartes du jeu ; boutons sans effet | Matériel, données et abonnements réels |
| Messages : 18 lignes sur 86 | Absentes : 15 pannes, et 3 automatismes (EDM, USP ACTIVE, ACFT CONF MISM) | Pas encore de système de pannes, ni HomeSafe |
| Protections de vol | Pas de remise à plat automatique après dix secondes d'action | À décider une fois les efforts sentis dans le manche |
| Automanette | Notre régulateur, `greffons/src/55_automanette.js`, manuel p. 766-775 (copie 8) | À prouver en vol |
| HomeSafe, descente d'urgence | Pas dans cette livraison | Chantiers suivants |
| Voix des annonces | Voix de Windows, **provisoires** : bonnes pour essayer, à remplacer avant toute publication (`config/voix_a_enregistrer.csv`) | Pas de vraies voix pour l'instant |
| Carillons | Fabriqués par calcul ; hauteur et timbre supposés [E] | Le manuel dit seulement « chime » (p621, p622) |
| Définition | 1 280 × 800 comme la base ; la capture du vrai écran est en 1 920 × 1 200. Nos pages sont dessinées dans ses coordonnées et supportent les deux | code |

## 6. Contrôles

### 6.1 Hors du jeu

| Contrôle | Résultat |
|---|---|
| Comportement des trois greffons livrés (`essai/essais.html`) | 89 essais, 0 faux |
| Listes de contrôle : molette, CHECK, trois groupes de bout en bout, coupures (`essai/essais_liste.html`) | 36 essais, 0 faux ; gestionnaire et volet imités par nous |
| Mise sous tension des cinq écrans (`essai/essais_demarrage.html`) | 44 essais, 0 faux, dont 60 coupures au hasard ; heures à 0,1 s près |
| Instrument de secours et compteur (`essai/essais_secours.html`) | 45 essais, 0 faux |
| G3000 plus ancien, fonctions récentes retirées (`essai/essais_robuste.html`) | 9 essais, 0 faux |
| Lecteur de sons (`essai/essais_sons.html`) | 15 essais, 0 faux |
| Pose des sons dans une copie des deux `sound.xml` de l'avion | 83 et 85 places, aucune en double ; retrait sans trace |
| Messages d'alarme (`essai/test_cas.js`) | 44 essais, 0 faux, dont 18 sur l'apparition de l'avion |
| Distances de piste (`essai/test_perf.js`) | 10 essais, 0 faux ; 880 cases, écart 0 ft |
| Réglages (`outils/verifie_config.py`) | 256 balises, 16 circuits, aucun problème ; aucune fusion par le jeu |
| Numéros de barres, circuits et lignes comparés au `systems.cfg` de la copie d'essai | 236 numéros, aucun écart |
| Bande moteur comparée à la capture du vrai écran | écart moyen 0,37 pixel |
| Affichage de secours comparé à la photo | écart moyen 0,48 pixel sur 21 points |

### 6.2 Dans le jeu (24/12, G3000 version WT2.4.5)

| Contrôle | Résultat |
|---|---|
| Copie n° 1, 22 h 48 | Écrans pilotes, écran central, contrôleur droit et instrument de secours allumés. Contrôleur gauche noir, pages de l'écran central et des écrans pilotes absentes : corrigé à 22 h 54 |
| `panel.xml` corrigé, lu par les vraies classes du G3000 | Les cinq écrans trouvent leurs réglages, leur greffon et leur circuit ; aucun message |
| Listes de contrôle telles que l'écran central les a lues | 3 groupes, 29 listes, 257 lignes : rien ne manque |
| Bande moteur, quatre synoptiques et affichage de secours, construits hors écran dans les vraies pages | Aucune erreur ; valeurs de l'avion lues ; 0,3 ms par image |
| Protections de vol | Les cinq modules existent dans cette version |

| Copie n° 2, 23 h 18 à 23 h 30 | Cinq greffons chargés, même version, zéro défaut ; écran tactile gauche allumé ; bande moteur, quatre synoptiques, Display Status, listes de contrôle ouvertes ; PARK BRAKE, AUX BP ON, AUTO SEL et MAIN GEN suivent les commandes ; carillon rouge arrêté par WARNING |

Trois défauts trouvés dans la copie n° 2, corrigés à 23 h 29 et pas encore revus dans le jeu :

| Défaut | Cause | Correction |
|---|---|---|
| LOW VOLTAGE allumé et tension « B » à 24,9 V, génératrice en marche | `ELECTRICAL BATTERY VOLTAGE` est la tension de la batterie seule | Batterie reliée : on lit la barre (28 V), comme aux bornes sur l'avion (p231, p315) |
| PRESSU OFF, MAIN GEN, VACUUM LOW et AUX BP ON pendant 23 s quand l'avion apparaît moteur tournant | La cabine, le vide et les pompes s'établissent après le chargement | Les alarmes attendent 25 s, et 3 s après la prise en main ; celles qui restent entrent déjà vues, sans carillon [E] |
| « AP » affiché dès l'apparition | Le jeu engage lui-même l'autopilote : sans fichiers `.flt` à nous, il prend ses fichiers génériques (déduction ; leur contenu n'est pas lisible) | La zone `comportements` le coupe au sol tant que personne ne l'a demandé ; mes écrans pilotes cachent alors l'alerte de cinq secondes |

Reste à voir dans le jeu : la liste est dans `A_ESSAYER.md`, puis les protections de vol, seules et en altitude.

## 7. Dossiers

| Dossier | Contenu |
|---|---|
| `config/` | extraits commentés à fondre dans le paquet |
| `greffons/src/` | nos modules, un sujet par fichier |
| `greffons/pret/` | les fichiers assemblés à poser dans le paquet, polices comprises |
| `captures/` | une image de chaque écran, pour les vues d'ensemble du poste |
| `essai/` | pages d'essai et variables simulées |
| `sons/` | les 47 fichiers wav ; `outils/pose_sons.py` les pose dans l'avion |
| `outils/` | mesure, polices, assemblage, captures, contrôles |
