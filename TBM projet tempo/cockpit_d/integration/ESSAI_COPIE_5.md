# Essai en jeu de la copie 5 : seulement ce qui change, et ce qui restait à faire

Même méthode que `ESSAI_COPIE_4.md` (caméra, clics, bandes d'essai). Les numéros d'origine sont gardés pour les gestes repris ; les nouveaux portent C1, C2…
**À savoir pour les essais de vol** : le palonnier du joueur repose à -29,4 %. Le neutraliser pendant toute mesure (roulis, cap, pilote automatique).

## A. Avant
| N° | Geste | Attendu |
|---|---|---|
| 1 ■ | Jeu fermé : `compiler.ps1 -Tout`, puis `PY controle.py compile` | aucune erreur ; « paquet conforme » |
| 2 ■ | Installer, puis lancer le jeu | fiche de l'avion : « notre G3000 », plus « G3000 du simulateur » |

## B. Lampes, en premier (de nuit, moteur arrêté, SOURCE sur BATT)
La cause du défaut n'est pas prouvée. Trois choses changent ensemble : effets à six sections, rangés dans `common/effects`, et copiés dans `effects/` à la racine du paquet.

| N° | Geste | Où | Attendu |
|---|---|---|---|
| C1 ■ | Plafonnier pilote (CABIN) | `vue PILOTE_VFR` | volant et genoux éclairés. **Si rien ne s'éclaire**, passer à C2 et C3 puis noter lesquels marchent |
| C2 | Phares : LANDING, TAXI, ICE LIGHT | du dehors, puis `vue PILOTE_VFR` | sol éclairé devant l'avion ; bord d'attaque gauche éclairé |
| C3 | CB LIGHT, éclairage de secours (`SUP_027`), ACCESS, coffre | `vue INSTRUMENT_DISJONCTEURS`, `vue PILOTE_VFR` | chacun éclaire sa zone, et elle seule |
| C4 | PANEL de zéro à fond | `vue PILOTE_VFR` | les tubes de casquette éclairent la planche, sans tache blanche en haut au milieu : le tube central n'est qu'à 8 cm de la plaque |
| C5 | Plaque d'immatriculation, PANEL seul | `pose 0.09 0.56 -4.32 0.002 0.518 -3.997 18` | elle doit maintenant recevoir la lumière du tube central. Sombre ou trop claire : le noter, l'angle du tube se règle |
| 53 | Toutes les lampes à zéro | `vue REGARD_HAUT`, puis `vue PILOTE_VFR` | aucun faisceau blanc |

## B bis. Feux extérieurs (de nuit, moteur arrêté, devant un mur ou un hangar)
Avant l'installation : `recherche_lumieres/variante_feux.py <paquet compilé>` (aile gauche en position écrite, aile droite sur ses nœuds).
| N | Geste | À voir |
|---|---|---|
| F1 | Phares d'atterrissage, vue extérieure puis vue pilote | deux taches au sol devant l'avion. Une seule : noter le côté ; c'est la méthode à garder pour tous les feux |
| F2 | Roulage, puis direction à fond des deux côtés | la tache du train avant suit la roue et touche le sol, pas le ciel (sens de l'inclinaison) |
| F3 | Même chose en regardant le plafond, puis la cabine | les phares ne s'éteignent pas quand ils sortent de la vue |
| F4 | Feux de position et éclats, à 5 m, 50 m et 300 m | rouge à gauche, vert à droite, blanc derrière ; éclats environ 0,9 par seconde ; visibles à 300 m |
| F5 | Phare de givre | le bord d'attaque gauche est éclairé, visible du siège |
| F6 | Reconnaissance rouge | encore l'effet standard d'Asobo : juger s'il faut le nôtre |
Corriger se fait dans `systems.cfg` et `.fx`, sans recompiler (relancer le jeu).

## C. Corrections
| N° | Geste | Où | Attendu |
|---|---|---|---|
| C6 ■ | Moteur tournant, cache rouge **baissé** : clic, roulette, puis glissement sur ENGINE MODE (`SUP_014`) | `vue INSTRUMENT_PLAFOND_MOTEUR` | rien ne bouge, aucun bruit, le moteur continue. À refaire dans les deux réglages de souris du jeu (classique et verrouillé) |
| C7 | Même essai, cache baissé, sur DUMP (`CEN_040`), ANCILL (`GAU_038`), MICRO (`GAU_016`), ESS BUS TIE (`DIS_001`), GND FEATHER (`CON_008`), OXYGEN passagers (`SUP_033`) | leurs vues | refusé cache baissé, accepté cache levé |
| C8 ■ | Départ automatique et Ctrl+E, tous les caches baissés | `vue INSTRUMENT_PLAFOND_MOTEUR` | le moteur part ; la liste de vérification fait encore ses gestes |
| C9 | Arrêt du moteur, noter l'ITT à 2, 10 et 30 min, sans ventilation | `vue INSTRUMENT_ECRAN_CENTRAL` | air à 15 °C : environ 74, 58 et 34 °C. Départ à froid inchangé |
| C10 | Trappe du plancher : verrou, tirette, encore le verrou | `pose 0.15 0.40 -4.70 0.00 -0.42 -4.07 45` | elle se lève de 12°, **puis** recule, **puis** se pose. Elle ne se referme que tirette à 0 et pompe relâchée. Son tapis ressemble au plancher |
| C11 | Pare-soleil baissé, devant le ciel | `vue PILOTE_VFR` | feuille grise fumée, visible, on voit au travers. Les autres vitres n'ont pas changé |
| C12 | Coque et sièges neufs : coin avant gauche, garnitures, dossiers arrondis | `vue PILOTE_VFR`, puis `pose 0.00 0.55 -4.15 0.00 0.20 -4.80 75` | ni trou, ni pièce qui se croise ; plus de casque posé au milieu |
| 20 | Masque du pilote retiré | `pose -0.10 0.55 -4.50 -0.481 0.69 -4.932 45` | **défaut connu, non corrigé** : la paroi et le hublot de l'ancienne cabine entrent dans la coupelle |
## D. Écrans : listes de contrôle (L) et mise sous tension (S)
Écrit par `g3000`, jamais vu en jeu. `panel.xml` change : le jeu doit être relancé.

| N° | Geste | Où | Attendu |
|---|---|---|---|
| L1 | Écran tactile droit : MFD Home, Checklist, Normal, Before Start. **Un** appui sur la molette du bas | CEN_039 | « Crash lever » passe au vert et le cadre descend sur « Source ». Un second appui coche « Source » |
| L2 | **Un** appui sur CHECK, volant gauche, puis volant droit | VOL_007, VOL_018 | Même effet : une ligne cochée et le cadre descend, à chaque appui. Sur une ligne déjà verte, CHECK passe sans la décocher |
| L3 | Aller au bas de la liste, puis un appui de plus | Molette, ou CHECK | « Go to Next Checklist? » s'encadre, puis la liste suivante s'ouvre |
| L4 | Une ligne dans Abnormal, une dans Emergency | Molette, puis CHECK | Même effet |
| L5 | Deux lignes cochées, tirer le disjoncteur MFD (DIS_059), le renfoncer, attendre la page de l'avion, douzième touche, rouvrir la liste | Panneau des disjoncteurs | Les deux coches sont toujours là, et l'appui suivant marche |
| L6 | Si L1 échoue encore : écran tactile, **Display Status**, juste après l'appui | Écran tactile droit | Noter la ligne « Last key » et les erreurs du MFD. « TSC Horizontal 2 BottomKnob Push » absent : l'ordre n'arrive pas. « listes : gestionnaire des coches endormi » : la panne supposée a eu lieu et a été réparée ; une ligne « bus avionics_global_power » en donne alors la cause |
| S1 | Avion froid et éteint, SOURCE sur BATT, ne rien toucher | Les cinq écrans | 2 s : INITIALIZING SYSTEM. 4 s : CHECKING FOR DATABASE UPDATES, puis des points. 11 s : GARMIN sur les tactiles, prêts à 14 s sur PFD Home. 13,5 s : GARMIN sur l'écran central ; 16 s : TBM 960 tracé par des traits de lumière ; 17 s : écrans pilotes ; 19 s : page de l'avion |
| S2 | Douzième touche du MFD (CEN_030_12) | Écran central | Bande moteur, carte à gauche, trafic à droite, avec « NO TRK/HDG » en jaune tant que le cap n'est pas aligné |
| S3 | Écouter pendant S1 |  | Aucun carillon, aucune voix pendant 19 s. Les messages normaux d'un avion froid sont là, déjà vus |
| S4 | ESS BUS TIE sur EMER, puis NORM | Plafond | EMER : seuls l'écran pilote gauche et le tactile gauche restent. NORM : les trois autres refont leur séquence, les deux premiers ne bougent pas |
| S5 | Tirer puis renfoncer le disjoncteur d'un seul écran | Panneau des disjoncteurs | Lui seul refait sa séquence |
| S6 | DISPLAY BACKUP (GAU_001) pendant la séquence, puis encore | Panneau gauche | L'écran pilote s'allume directement en secours, puis redevient normal |
| S7 | Commencer un vol sur la piste, puis un vol en l'air |  | Écrans prêts dès la première image, aucune séquence |

## E. Pilote automatique (réglage calculé par `pilote_auto`, jamais volé)
Vol libre, 8 000 ft, 160 kt, manche et palonnier au neutre, avion non figé depuis 2 minutes. Protocole complet : `pilote_auto/COMPTE_RENDU.md`.

| N° | Geste | Attendu |
|---|---|---|
| P1 | AP, HDG, cap +90° puis -90° | 2,5 à 3°/s, dépassement de 2° au plus |
| P2 | Mode PIT, +5° puis -5° | 3 à 5 s, sans va-et-vient du compensateur |
| P3 | VS +1 500 ft/min, cible à +1 000 ft | ±50 ft à la capture, ±20 ft ensuite |
| P4 | À la main 15° d'inclinaison et 5° à cabrer, puis AP | aucun à-coup |
| P5 | AP coupé, YD allumé, petit coup de palonnier | 2 balancements au plus. Si la queue oscille : `yaw_damper_rudder_gain = 0` |
| P6 | Refaire P1 à P3 à 120 kt, puis à 28 000 ft | les mêmes tolérances |

**Avant chaque mesure, ne pas figer l'avion pendant les 2 minutes qui précèdent.** Si la queue oscille, remettre le lacet à 0.
Valeurs d'avant, pour revenir en arrière : `common/config/ai.cfg`, `pitchPID = 1.0, 0.01, 2.0, 0.6, 5.0` et `rollPID = 1.0, 0.001, 1.0, 0.5, 8.0` ; `common/config/systems.cfg`, `yaw_damper_rudder_gain` absent (0 par défaut).

## F. Gestes de la copie 4 non faits
| N° | Geste | Où | Attendu |
|---|---|---|---|
| 19 | Porte pilote : l'ouvrir d'un clic, la fermer | `vue REGARD_GAUCHE` | elle s'ouvre avec son cadre ; la bouche d'air suit ; aucun jour une fois fermée |
| 24 | Accoudoirs relevés : un disjoncteur juste derrière (`DIS_038`, `DIS_047` ou `DIS_056`) | `pose 0.32 0.566 -4.72 -0.40 -0.10 -4.50 55` | le disjoncteur sort ; l'accoudoir ne bouge pas. Remettre le disjoncteur |
| 26 | TEST tenu | `vue INSTRUMENT_PLAFOND_FEUX` | tous les voyants s'allument, le volant tremble |
| 28 | Batterie seule : SOURCE sur OFF, puis BATT | `vue INSTRUMENT_PLAFOND_MOTEUR` | un cran par clic ; les écrans s'éteignent, puis reviennent |
| 29 | Batterie seule : cache levé, ESS BUS TIE (`DIS_001`) sur EMER, puis NORM | `vue INSTRUMENT_DISJONCTEURS` | il ne reste que les équipements essentiels ; tout revient |
| 43 | BARO, trois crans vers le haut, puis un appui (**seul l’appui STD reste à voir**) | `pose 0.30 0.50 -4.62 0.50 0.33 -3.98 45` | calage +0,03 pouce, puis STD. Sinon : écran tactile, Display Status, ligne « Last key » |
| 46 | HOMESAFE (`CEN_001`) tenu une seconde, puis débranché | `vue PILOTE_VFR` | un seul déclenchement |
| 50 | Molette de l'instrument de secours (`GAU_008`) | `vue PILOTE_VFR` | un cran = 1 hPa ou 0,01 pouce |
| 51 | Tablette sur la vitre, puis dans son logement ; sa vue rapprochée | `vue INSTRUMENT_TABLETTE` | elle ne traverse rien ; son bouton ouvre toujours sa vue |
| 52 | Display Status | `vue INSTRUMENT_ECRANS_TACTILES` | six lignes vertes, zéro défaut |
| 60 | **Gardé d'un vol à l'autre** : PANEL à mi-course, TEMP tourné vers CHAUD, finir le vol normalement, en recharger un autre | `vue PILOTE_VFR` | PANEL et TEMP sont où on les a laissés. Vaut aussi pour l'oxygène dépensé et la pile de l'instrument de secours (`L:1:TBM960_OXY_CONSO`, `L:1:TBM960_MD302_PILE`). Un plantage du jeu ne garde rien |
| 62 | Disjoncteur LDG GEAR (`DIS_007`) tiré, levier sur DN, tirette, pomper | `vue INSTRUMENT_DISJONCTEURS`, `vue INSTRUMENT_TRAIN`, puis la pose du n° 21 | trois vertes. Sinon, noter : le jeu n'accepte peut-être pas cette commande |
| 64 | Nuage, moins de 0 °C, DE ICE sur AUTO | `vue PILOTE_VFR` | ICE DETECTED, puis tout se met en marche en bleu |
| 65 | Vol commencé en croisière, pilote automatique engagé | `vue PILOTE_VFR` | il reste engagé |
| 66 | Images par seconde, copie 5 et 0.7.0 | même parking, même heure, même météo, `vue PILOTE_VFR`, 30 s chacune | |
| 67 | Mémoire et appels de dessin | analyseur du SimObject, mode développeur. Calcul : environ 970 Mo si toutes les images étaient affichées en entier ; le jeu en charge moins au réglage du joueur | |
