# Journal de la zone g3000 (écrans du TBM 960)

## REPRISE (pause demandée le 24/12 à 23 h 39)

**Fini**
- Greffons corrigés, version `24.12 23:29 2cbe`, dans `greffons/pret/` : complets, relus, et identiques à ceux que l'intégration a mis dans la copie n° 3, à l'adresse près. Essais hors du jeu : 206, 0 faux. Réglages : aucun problème.
- Copie n° 2 contrôlée dans le jeu de 23 h 18 à 23 h 39 : cinq écrans, instrument de secours, bande moteur, quatre synoptiques, Display Status, listes de contrôle et alarmes marchent, sans erreur.
- Toutes mes tâches de fond sont arrêtées ; plus rien de moi ne lit le jeu.

**État du MFD après le disjoncteur DIS_059**
- Éteint à 23 h 36 min 34 s. À 23 h 38 min 56 s, sa page lisait encore le disjoncteur **tiré** et le circuit sans courant.
- À 23 h 39 min 13 s, l'écran pilote droit lisait le disjoncteur renfoncé. À 23 h 39 min 23 s, le MFD montrait de nouveau ses deux pages d'avant : Air and Ice Protection à gauche, liste de contrôle à droite.
- Retour en 10 à 27 s, donc, si la lecture de 23 h 38 min 56 s était à jour. Si le disjoncteur a vraiment été renfoncé dès 23 h 36, la page a dormi près de trois minutes : à refaire avec un chronomètre.
- L'écran pilote droit était encore partagé en deux à 23 h 39 min 13 s : voir s'il doit revenir seul en plein écran.

**Reste à faire dans le jeu, copie n° 3** (détail dans `A_ESSAYER.md`)
- Gestes jamais faits : frein de parc par GAU_033, compteur d'heures (GAU_014), DISPLAY BACKUP deux fois (GAU_001), cocher deux lignes d'une liste, touche BANK, molette de l'instrument de secours.
- À vérifier dès l'apparition : pas d'« AP », pas de LOW VOLTAGE, aucune alarme pendant 25 s, source de navigation sur FMS. À 23 h 33 elle était sur NAV 1 : geste ou réglage du jeu, je ne sais pas.
- En vol seulement : protections, vitesses V, annonces, TAWS.

**Prochaine commande**, au message « reprise », jeu lancé mais avion pas encore chargé, en tâche de fond :
`cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000"; node essai/apparition.mjs 100`
Puis `node essai/suivi_jeu.mjs 100` en tâche de fond, et une fois l'avion sur la piste `node essai/controle_jeu.mjs`. Ces trois outils ne font que lire. Pour refaire les essais hors du jeu : `bash outils/serveur.sh` en tâche de fond, puis `bash outils/essais.sh essais.html`.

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
