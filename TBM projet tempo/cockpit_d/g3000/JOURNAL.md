# Journal de la zone g3000 (écrans du TBM 960)

## REPRISE (25/12, 11 h 50)

**Fini, essayé hors du jeu seulement** : greffons `25.12 11:32 3643` dans `greffons/pret/`, avec `config/panel.xml` et `config/panel_numeros.xml` changés (tactiles sur PFD Home). Version d'avant gardée dans `essai/pret_6c22/`.
- Mise sous tension des cinq écrans : `greffons/src/45_demarrage.js`, essais `essai/essais_demarrage.html`, planche `bash essai/image_demarrage.sh`.
- Listes de contrôle : `greffons/src/46_liste.js`, essais `essai/essais_liste.html`. CHECK du volant : cause certaine, corrigée. Molette : cause supposée (gestionnaire des coches endormi), parade posée ; si L1 échoue, lire L6 dans `A_ESSAYER.md`.

**Attend un essai dans le jeu** : `A_ESSAYER.md`, L1 à L6, S1 à S7, puis A, B et C.

## Reprise d'avant (25/12, 6 h 55)

**Fini aujourd'hui, essayé hors du jeu seulement** : greffons `25.12 06:50 6c22` dans `greffons/pret/` (212 essais, 0 faux ; réglages sans problème).
- « Last key » dans Display Status, et `greffon.commandes` : dernier ordre reçu du poste.
- Source de navigation remise sur FMS au départ au sol, courant déjà mis.
- Règle de lumière de la tablette : `config/tablette_lueur.xml`, posée par `outils/lueur_tablette.py`. À prendre par `integration`.

**Attend un essai dans le jeu** : `A_ESSAYER.md`, d'abord les gestes A, B et C. Le jeu était fermé à 6 h 48.
- BARO : chaîne vérifiée sur le papier, cause non prouvée. Le plus probable : la souris était sur la casquette, qui cachait la moitié de la molette dans la copie 2.
- MFD après DIS_059 : 4,5 à 5,5 s de logo puis page d'accueil jusqu'à la touche 12, d'après le code public ; pas chronométré dans le jeu.

**Commandes** : `node essai/apparition.mjs 100` avant le chargement, puis `node essai/temoin.mjs 30` (gestes A et C ; une seule liaison par page), `node essai/controle_jeu.mjs`. Toutes ne font que lire. Essais hors du jeu : `bash outils/serveur.sh` en tâche de fond, puis `bash outils/essais.sh essais.html`.

## Étapes

Heures lues sur l'horloge de la machine.

| Heure | Étape |
|---|---|
| 24/12 20:08 | Départ. Lecture de la consigne commune, des faits d'avionique, des faits techniques (ch. 3 et 4), des photos (ch. 3.16), du contrat des variables et des écrans actuels. |
| 24/12 20:11 | Dossiers créés. Trouvé : un greffon s'écrit directement en JavaScript simple. Les bibliothèques sont des objets globaux déjà chargés par les pages du jeu (`msfssdk`, `garminsdk`, `wtg3000common`, `wtg3000mfd`, `wtg3000pfd`, `wtg3000gtc`, lus dans la configuration publiée du G3000 v2). Aucun téléchargement n'est donc nécessaire. Lu dans le code publié, pas essayé dans le jeu. |
| 24/12 20:30 | Capture du vrai écran mesurée au demi-pixel : filets, couleurs, échelles, textes, graisse de la police (30 % entre maigre et gras). Deux polices fabriquées. `CONCEPTION.md` écrit. |
| 24/12 20:41 | Bande moteur dessinée (`greffons/src/10_bande.js`) : écart moyen de 0,37 pixel avec la capture du vrai écran, sur 87 textes. Dix situations essayées dans Edge. Première image montrée. |
| 24/12 20:58 | Réglage complet écrit dans `config/` : `panel.cfg` (cinq écrans), `panel.xml` (250 balises, toutes contrôlées par script), `systems_extrait.cfg` (réseau électrique de la zone comportements, contrôlé : 274 éléments sans erreur ; radios ; pilote automatique), `ai_extrait.cfg`, `sound_extrait.xml` et la liste des voix à enregistrer. Rien n’est essayé dans le jeu. |
| 24/12 21:09 | Quatre pages de systèmes dessinées (`30_synoptiques.js`, `31_synoptiques_avion.js`) : moteur et carburant (superposée à la capture du vrai écran, écarts de l’ordre du pixel), électricité (schéma du manuel, p793), avion (contour tiré de notre modèle), air et dégivrage (à nous). Essayées dans quatre situations. |
| 24/12 21:16 | Pages tactiles : accueil (16 boutons d'après la photo du vrai GTC), « Aircraft Systems », « Pressu » (p830), « Engine Crank » (p337-338), encart de la carte, « Lighting Config », « Maintenance » ; captures des deux écrans tactiles déposées pour le `socle` ; couleurs du vrai GTC posées sur les pages du jeu (`41_habillage.js`, à essayer) |
| 24/12 21:25 | Lecture du jeu et de nos variables (`05_lecture.js`), 60 messages d'alarme reliés (`20_cas.js`, 21 essais sans faute hors du jeu), distances de décollage et d'atterrissage du manuel (`49_tables_perf.js`, `50_perf.js` : 880 cases relues, écart 0) |
| 24/12 21:42 | Affichage de secours ecrit et compare a la photo 16d ; enveloppes MFD, PFD, GTC et `assemble.py` ecrits ; fichiers assembles essayes dans une page avec de fausses bibliotheques, 0 erreur ; captures des deux ecrans pilote deposees pour le socle |
| 24/12 21:59 | Instrument de secours MD302 dessiné au trait d'après la photo 01c (chiffres de la norme des instruments de bord), compteur d'heures, enveloppe `TBM960_Secours`, `VCockpit06` et `07` ; 34 essais, 0 faux ; images montrées ; notes à `planche_centre`, `planche_cotes`, `socle`, `comportements` |
| 24/12 22:03 | MD302 : ruban d'altitude masqué derrière la fenêtre et le mot FEET, tambours corrigés sous zéro, 40 altitudes et 36 vitesses regardées sur planche ; adresse html réglable (`assemble.py --adresse … --sortie …`) ; consignes d'essai données à `integration` ; 34 et 55 essais, 0 faux |
| 24/12 22:06 | Greffons protégés : toute erreur à nous s'écrit dans la console et la page du jeu continue ; essai avec un G3000 plus ancien (fonctions récentes retirées) : 8 essais, 0 faux ; contrat des greffons relu dans le code publié (chargement, noms, signatures) : conforme |
| 24/12 22:13 | Croix rouges sur la bande et tirets sur le synoptique quand un disjoncteur de mesure est tiré (ENGINE AIRFRAME 1 et 2, FUEL GAGE 1 et 2, p799 et p800), avec garde contre un mauvais numéro de circuit ; compteur d'heures refait en cristaux liquides sur face gris violet, à la demande de `planche_cotes` ; 60, 42 et 8 essais, 0 faux |
| 24/12 22:21 | Listes de contrôle : 29 listes abrégées à nous (`outils/ecrit_listes.py`, balise `<Checklist>` dans `panel.xml`, format relu dans le lecteur publié) ; la liste des alarmes défile depuis les GTC ; numéros de circuits comparés à la copie d'essai : aucun écart |
| 24/12 22:33 | Sons du G3000 : l'ancien extrait n'aurait rien joué (avec des wav, le jeu n'accepte que des noms de places imposés, page Wave Data du SDK). Refait : 47 sons (4 carillons de synthèse, 43 voix de Windows provisoires), module `80_sons.js`, `outils/pose_sons.py` ; carillon rouge répété jusqu'à l'appui (p620, p622) ; 13 essais, 0 faux. Pas entendu dans le jeu |
| 24/12 22:37 | Protections de vol : grande vitesse et incidence ajoutées (p252 les cite toutes les quatre ; seuils [E]) ; une classe absente d'un G3000 plus ancien ne peut plus arrêter l'écran central. Essais : 71, 42, 9 et 13, 0 faux |
| 24/12 22:40 | AURAL WRN FAIL (p165) relié à la boîte audio : sans courant, message rouge et plus aucun son. 66 messages, 68 lignes du manuel sur 86. Essais : 71, 42, 9, 15, 23 et 10, 0 faux |
| 24/12 22:48 | Page tactile Display Status : chaque écran y dit sa version, son nombre d'images par seconde et ses erreurs, pour essayer dans le jeu sans console. Repère de version posé par `assemble.py`. Essais : 79, 42, 9 et 15, 0 faux |
| 24/12 22:54 | Premier essai dans le jeu : PFD, MFD, GTC 2 et MD302 allumés. Trois défauts corrigés : `<Instrument>` fondus en un seul par le jeu (un `id` par écran), donc GTC 1 noir et greffons PFD et MFD absents ; police du MD302. `outils/fusion.py` simule la fusion et le prouve |
| 24/12 22:59 | Essai dans les vraies pages du jeu, hors écran et en lecture seule : bande moteur, quatre synoptiques, affichage de secours et cinq protections sans une erreur (0,3 ms par image). Copies à taille exacte dans `chaud/` (`outils/a_chaud.cjs`), à poser sans recompiler. 181 essais hors du jeu, 0 faux |
| 24/12 23:03 | Touche BANK : `systems_extrait.cfg` donne deux inclinaisons, 25 puis 15 degrés, dans l’ordre lu par le G3000. Sens de ESS BUS TIE vérifié avec `comportements` : 0 = NORM. Listes de contrôle lues en entier dans le jeu (3 groupes, 29 listes, 257 lignes) |
| 24/12 23:13 | `A_ESSAYER.md` : neuf gestes à la souris pour prouver bande moteur, alarmes, synoptiques, contrôleur gauche, listes de contrôle et compteur. `essai/suivi_jeu.mjs` enregistre en lecture seule ce qui change sur nos écrans pendant les essais. Copie n° 2 contrôlée : `panel.xml` corrigé, sept écrans, 47 sons dans le préréglage, aucun fichier absent |
| 24/12 23:32 | Copie n° 2 vue vivante, le coordinateur ouvre nos pages : aucune erreur. Corrigé : LOW VOLTAGE et tension « B » (tension aux bornes, pas celle de la batterie seule), alarmes retenues 25 s quand l’avion apparaît moteur tournant, alerte « AP » de l’apparition cachée. Serveur d’essai sans mise en mémoire (Edge rejouait d’anciens fichiers). Essais : 83 + 45 + 9 + 15 + 44 + 10 = 206, 0 faux. Version 24.12 23:29 2cbe |
| 24/12 23:40 | Pause demandée. Tâches de fond arrêtées, fichiers contrôlés, partie REPRISE écrite en tête. |
| 25/12 06:24 | Reprise. Règles de la nuit lues (`REPRISE_2512.md`). Relevé d’apparition lancé ; ordre : molette BARO, tablette la nuit, retour du MFD. |
| 25/12 06:43 | Relevé d’apparition lu (avion froid) : autopilote 0, source sur NAV 1 dès le chargement. Rien devant BARO ni devant la touche 8 à la pose proposée (`essai/devant.py`). Tablette la nuit : cause trouvée, sa vitre (`TBM960_ECRAN_T`, 20 000 cd/m²) n’a aucune règle de lumière dans `TBM960_TABLETTE.xml`, ni ici ni dans la 0.7.0. |
| 25/12 06:46 | Tablette : règle de lumière écrite (`config/tablette_lueur.xml`), pose automatique essayée sur une copie (`outils/lueur_tablette.py`), note à `integration/A_LIRE.md`. Seul écran du paquet sans règle (`essai/lumieres_sans_regle.py`). |
| 25/12 06:52 | Jeu fermé (port muet), témoin arrêté : ni BARO ni le disjoncteur n’ont été essayés. Greffons `25.12 06:50 6c22` : « Last key », source FMS au départ. 212 essais, 0 faux. Images `images/etat_avant.png` et `etat_apres.png`. |
| 25/12 11:15 | Mission « séquence de démarrage » reprise : guide Garmin p. 32-33 lu, code public de la base lu, planches de référence mesurées ; écriture de `45_demarrage.js`. |
| 25/12 11:32 | Listes de contrôle : `TBM960_CHECK` n'était écouté par aucun greffon, corrigé. Molette : la chaîne de la base est juste sur le papier ; un gestionnaire endormi donne exactement le défaut vu, veille ajoutée, erreurs avalées par le bus du jeu notées dans Display Status. 36 essais, 0 faux. |
| 25/12 11:38 | Mise sous tension : 44 essais, 0 faux, heures du film tenues à 0,1 s près. Anciens essais : 89, 45, 9, 15, 44 et 10, 0 faux ; réglages sans problème. Planche `images/demarrage_etapes.png`. |
| 25/12 après 11:50 | Échec rare de `essais_robuste.html` expliqué : mon serveur local perdait parfois un fichier (file de cinq connexions, portée à 128 dans `outils/serveur.py`), le greffon n'y est pour rien. Depuis : 16 passages lus sur 16 à 0 faux ; 26 autres, limités à 30 s, n'ont rien rendu (cause non établie). Serveur arrêté. |
| 27/12 10:40 | Automanette écrite (`54`, `55`), radar météo : ouverture en un geste (`65`) et notre moteur WASM (`radar/`, `66`, `67`). Contrôle indépendant n° 1 : états du radar en texte et non 0/1, débrayage normal affiché en rouge, AT pendant PROT, contraintes FMS, saut de manette ; tout corrigé. Bancs : automanette 125, radar 25, module 36, pages 96/46/45/45/36/15/9, 0 faux. Contrôle n° 2 (moteur + corrections) en cours. |
| 27/12 11:00 | Contrôle n° 2 : régression due à mes corrections (réengager AT après une coupure la recoupait : état de l'engagement précédent gardé), protection qui reprenait la manette au pilote, alarme rouge d'AP/TRIMS qui s'effaçait seule, abonnés du radar qui s'accumulaient ; tout corrigé. Ajouts : saut de manette confirmé 0,15 s, touche à coup unique redonnée si un de nos ordres l'efface, `L:TBM960_WXR_DESSIN_n` (le module dessine vraiment), cinq essais de carte espacés, bouton « Weather radar image » sur Display Status. Nouveau banc `essai/hasard_automanette.js` (47 000 vérifications, 0 faute). Bancs : 138, 25, 39, pages 96/50/45/45/36/15/9. Reste connu : axe qui tremble sans arrêt + manette tirée par une voie non écoutée → pas de coupure. |
| 27/12 11:08 | Contrôle n° 3 (corrections seules) : la redonne d'une touche à coup unique écrasait le geste suivant ; AT DISC ignoré juste après un AUTOPILOT_OFF sans effet ; AT DISC à basse vitesse demandait deux appuis. Corrigé : la règle suit le dernier ordre envoyé (`parti`, `tParti`). Bancs 141, 25, 39, pages 96/50/45/45/36/15/9 ; hasard : règle des deux gestes rapprochés ajoutée, 65 000 vérifications, 0 faute. |
