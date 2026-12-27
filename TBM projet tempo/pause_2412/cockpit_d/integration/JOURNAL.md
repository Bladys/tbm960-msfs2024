# Journal de l'intégration

## REPRISE (pause du 24/12 à 23 h 41, demandée par l'utilisateur)

Ne rien relancer avant le message « reprise » du coordinateur. Toutes mes tâches sont finies ou arrêtées.

### État de la copie 3

- `essai/paquet/PackageSources` : **797 fichiers, 660 Mo**, posés à 23 h 32, contrôlés à 23 h 33, tout est conforme. Aucun fichier n'a changé depuis. **Pas compilée.** Liste avec tailles et dates : `travail/etat_copie3.json`.
- `essai/paquet/Packages` contient encore la **version 2**, compilée à 23 h 09. Relue : 0 problème.
- Zones prises, avec leurs cartes définitives : console (23 h 11), planche_centre (23 h 10), planche_cotes (22 h 34), sieges (21 h 54). En couleurs provisoires : coque (23 h 09), volants (22 h 16), plafond (22 h 45).
- Comportements de 23 h 26 : 605 composants, dont la règle qui coupe au sol le pilote automatique que personne n'a demandé. Greffons G3000 `24.12 23:29 2cbe`. `max_bank = 25, 15`.
- `essai/GELE` est posé : `integre.py` ne touche pas à la copie 3 tant qu'il existe. Il n'empêche pas de compiler.

### Ce qui manque pour la copie 3 bis

1. **Prises de clic** (bloquant : la garde levée de ENGINE MODE empêche de couper le moteur).
   - `comportements/prises.json` n'était pas livré à 23 h 41. Forme convenue avec `comportements` : `{"prises": [{"nom", "parent", "centre_m", "taille_m"}]}`, en mètres, depuis l'origine du parent.
   - `outils/prises.py` est écrit. Essayé sur deux pavés d'exemple : bonne place, faces vers dehors, tous les tableaux d'origine identiques.
   - Le branchement dans la chaîne est prêt mais **pas appliqué** : `travail/branche_prises.py`. J'ai seulement vérifié que ses remplacements trouvent leur place.
   - À faire ensuite à la main : appeler `prises.verifie` dans `controle.py`, et écarter la matière `CKP_PRISE` dans `outils/tablette.py` et `outils/restes.py`.
2. **Faisceau blanc la nuit, du plafond côté pilote.** Suspect d'après le code, pas mesuré : `POSTE_LISEUSE_G`, dont le rhéostat 5 reste à 100 % plafonnier éteint. `comportements` met les rhéostats 4, 5, 6 et 8 à 0 dans son prochain `genere.py`. Pour trancher dans le jeu, lire `LIGHT CABIN:3`, `LIGHT POTENTIOMETER:5`, `LIGHT GLARESHIELD:1` et `LIGHT POTENTIOMETER:7`.
3. **Cartes 4K** de coque, volants et plafond.
4. **À vérifier, vu sur mes images de dehors** (`images/dehors_face.jpg`, `dehors_gauche.jpg`) : au pied du pare-brise, la casquette ne va pas jusqu'au cadre. On voit des pièces dessous à gauche et l'apprêt vert à droite. Pas mesuré, pas encore dit à `coque`.

### Les commandes à la reprise

Dans `cockpit_d/integration/`, `PY` = `"H:/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe" -X utf8 -B` :

1. `rm essai/GELE`, une fois la copie 3 compilée ou abandonnée ; `cockpit_d/outils/PAUSE` doit être levé par le coordinateur ;
2. `PY travail/branche_prises.py`, une seule fois, quand `prises.json` est là ;
3. `bash outils/reprend.sh` si des zones ont livré (export, copie, tablette, parité, vieilles pièces, contrôles). Sinon, `PY integre.py` puis `PY controle.py` ;
4. dernière ligne attendue : « RESULTAT : tout est conforme ».

Compiler la copie 3 telle quelle, jeu fermé :
`powershell -ExecutionPolicy Bypass -File "H:\TBM 980\TBM 960\TBM projet tempo\cockpit_d\integration\essai\paquet\compiler.ps1" -Tout`
Si le compilateur refuse les wav de `TBM960_Cockpit/sound` : `SONS_DES_COMMANDES = False` dans `integre.py`, puis le relancer.

### À ne pas toucher

- `essai/paquet/PackageSources` : c'est la copie 3.
- `travail/jeu` : l'export de 23 h 24 dont elle est tirée.
- `T/avion` : 0.7.0, en lecture seule. Beaucoup de `.bin`, `.png` et `.wav` de `projet` et `essai` sont des liens physiques vers elle : ne jamais les ouvrir en écriture.

---

Heures lues sur l'horloge de la machine.

- 24/12 21 h 24 : départ. Consigne commune, mode d'emploi du socle, `jeu.py`, `assemble.py`, conception du G3000 et notes des comportements lus.
- 24/12 21 h 31 : fin des lectures de l'ancien poste (1 407 lignes). Formes basses présentes dans planche_centre, planche_cotes, console, plafond, sieges, volants ; coque pas encore ; greffons du G3000 et XML des comportements pas encore.
- 24/12 21 h 36 : premier export vers le jeu dans travail/jeu (42 s) avec outils/exporte.py, sans rien écrire chez le socle ; palettes provisoires pour les zones sans cartes 4K.
- 24/12 21 h 44 : integre.py écrit et lancé une première fois (18 s) : copie de 0.7.0 dans projet/, nouveau poste en attache, G3000, électricité, caméras. Comportements pas encore livrés : version de secours sans clic, tirée de l'ancien poste.
- 24/12 21 h 48 : controle.py écrit ; premier passage : tout est conforme sauf un contrôle trop strict de ma part (noms de lignes électriques refaites). Défauts trouvés et réglés en route : coordonnées de texture géantes sur deux vitres, 120 triangles nuls (outils/propre.py) ; la tablette et l'écran tactile gauche portaient le même numéro de section (VCockpit04). Mémoire des textures : 762 Mo, dont 690 Mo de l'avion 0.7.0.
- 24/12 21 h 50 : comportements livrés à 21 h 48 et intégrés : 257 zones de clic, 284 animations sur 284 commandées, contrôle conforme (0 échec).
- 21 h 56 — Message du coordinateur : paquet d'essai à son propre nom (`ESSAI = True`), un préréglage, une livrée, repartir de la 0.7.0 de 21 h 55, commande de compilation dans LISEZMOI, compilation visée à 22 h 40.
- 22 h 02 — `outils/cabine.py` : pièces du poste simple retirées du fuselage aux cinq niveaux (586 036 → 517 559 triangles au niveau 0), coupe nette à a = −152,4 et, au plafond, à −168,4, avec un retour vers la peau. Peau, vitres, cabine arrière, animations et volumes de collision identiques au bit près (vérifié par le script lui-même).
- 22 h 04 — Le volume arrière provisoire de la coque est retiré à l'export (il aurait bouché les premiers hublots). Garniture de la porte pilote (`POR_013`) mise sur la courbe exacte de la porte du fuselage, avec son composant (`outils/porte.py`).
- 22 h 05 — `outils/essai.py` : paquet `rays-aircraft-tbm960-cockpit`, 596 fichiers, 610 Mo de sources. Comportements écrits par `comportements/genere.py` pour mon export ; les composants dont l'animation manque encore (volants) sont laissés de côté.
- 22 h 10 — Contrôles : tout est conforme, copie et essai. Écrans vus de l'œil du pilote : cachés à 0 %, sauf 3 % et 6 % par les volants. Coordinateur prévenu.
- 22 h 13 — Message du coordinateur : reprise des zones à 22 h 30, image de l'œil du pilote, `mouvements.json` des volants. Demande écrite chez `volants` ; livrée à 22 h 13, formes à 22 h 16.
- 22 h 19 — Nouvel export avec les volants. `genere.py` signalait 16 fautes de noms (pédales « reculée / avancée », chapeaux « Y L / Y R ») : `integre.py` accorde les noms en mémoire, 0 faute ensuite. Mot laissé à `comportements`.
- 22 h 22 — `outils/tablette.py` : les ventouses passaient sous la nouvelle baguette de la vitre. Tablette remontée de 17 mm dans la copie, vue 35 comprise. 28 mesures sur toute la course : aucun croisement, plus petit jeu en mouvement 2,1 mm (logement).
- 22 h 25 — `outils/croquis.py` : image légère sur un seul fil, faces de dos absentes comme dans le jeu. Quatre vues regardées : pas de trou. Vu : ancien encadrement de la porte devant la garniture (1 à 14 mm, bord arrière de la vitre) et une vieille étiquette flottante.
- 22 h 28 — Contrôle des textures : `CKP_PLANCHE_B` déclarée fausse par l'outil de la 0.7.0. La planche est presque unie (4 % de faces à cheval même avec une texture décalée au hasard) : la mesure ne dit rien. Seuil « trop uni » porté de 2 à 5 % pour le poste seulement.
- 22 h 30 — Copie refaite avec G3000 de 22 h 21 et comportements de 22 h 25 : 596 composants, 597 fichiers d'essai. 22 h 33 : tout est conforme. « Prêt » envoyé. `essai/paquet` gelé jusqu'à la fin de la compilation.
- 22 h 35 — Trouvé par une mesure des inscriptions : celles de l'ancienne planche, de la console, du plafond et de la porte étaient restées dans `FUSELAGE_MESH` et `PORTE_PILOTE_MESH`, 2 à 12 mm devant le neuf. Le coordinateur compilait déjà (22 h 35 min 30) : la version 1 les garde, la version 2 ne les aura plus.
- 22 h 39 — `outils/restes.py` : depuis trois places, chaque pixel où une vieille pièce passe devant une neuve. Trouvé en plus : encadrement de la vitre pilote (doublé par `POR_013`) et deux platines de charnières. `cabine.py` retire les faces doublées, recule les autres, déplace les petites pièces d'un bloc (jamais déformées), et ne touche à aucun sommet tourné vers dehors. De 1 809 points à 247 sur 460 800. Ce qui reste est le coin haut de la vitre, plus rond dehors que dans la garniture : dit à `coque`.
- 22 h 45 — Rails : ceux des sièges neufs vont jusqu'à −160 ; les anciens commencent maintenant là (avant, ils se recouvraient sur 19 cm). Plancher toujours fermé à la jonction (1 080 cases, aucune vide).
- 22 h 42 — Lampes du poste (`comportements`, 22 h 39) : `outils/lampes.py` pose 16 nœuds vides aux cinq niveaux, `systems.cfg` et 8 effets dans la pièce du poste, retire du fuselage les deux feux du poste, met ceux de l'accès sur ACCESS, donne au phare d'aile droit son propre circuit. Contrôle : 35 lampes, nœud à tous les niveaux, effet et circuit présents.
- 22 h 38 — Sons du G3000 posés par le script de leur zone : 47 wav.
- 22 h 44 — `parite.md` écrit : 77 composants, 53 à l'identique, 24 repris avec un changement relu, 0 manque, aucune variable perdue.
- 22 h 52 — Version 1 compilée par le coordinateur, relue avec `controle.py compile` : modèles et nœuds, 0 problème. Les deux écarts du troisième outil viennent des lampes ajoutées depuis dans les sources.
- 22 h 55 — Export repris (15 min d'attente dans la file, 5 min de travail) : planche des côtés de 22 h 34 avec le compteur d'heures, plafond de 22 h 45.
- 22 h 56 — Copie 2 : `panel.xml` de 22 h 53 (la zone g3000 a trouvé que le jeu fond en un seul les frères de mêmes attributs), 597 composants, 16 lampes, 47 sons. Nouveau contrôle : aucun XML de `common` et `presets` ne perd de balise à la fusion.
- 22 h 58 — Trois échecs, tous dans mes contrôles ou attendus : l'outil de la 0.7.0 ne connaissait pas les lampes de type 4 et 10 à 13 (adapté) ; le compteur d'heures est derrière le volant, comme sur l'avion (permis) ; mesure des restes périmée (refaite).
- 23 h 02 — Tout est conforme, 700 fichiers. Image `oeil_2.jpg` regardée : plus d'inscription en double. « Prêt 2 » envoyé.
- 23 h 06 — Message du coordinateur : version 2 en compilation ; sons : le `sound.xml` du préréglage remplace celui de `common` ; liste de ce qui se voit dans le jeu avec la version 1 ; demande d'une copie 3.
- 23 h 07 — Bruits des commandes (`comportements`) : 64 événements, 32 wav, dans la pièce du poste et dans chaque préréglage. Les 47 sons du G3000 étaient déjà dans le préréglage de l'essai. `integre.py` reconnaît maintenant une compilation en cours.
- 23 h 12 — Version 2 compilée, relue avec `controle.py compile` : 0 problème aux trois outils.
- 23 h 16 — Point 1 de la liste : ce sont les gâches et les vis de l'ancien encadrement (laiton, métal, lamelle noire) qui perçaient la garniture. `cabine.py` retire maintenant toute petite pièce qui la perce encore. Regardé dans `images/gauche_haut3.jpg` : plus rien.
- 23 h 17 — Point 4 : aucune inscription ancienne ne se voit plus à la porte. Il reste celles de la cabine arrière (issue de secours, hublots).
- 23 h 20 — Point 2 : le coin haut du cadre de la platine basse gauche (`COCKPIT_PLANCHE_COTES`) traverse la garniture de la coque vers (21,9 ; 7,5 ; −114,2). Coque de 23 h 09 et cartes de `planche_centre` et `console` de 23 h 11 : nouvel export lancé à 23 h 20.
- 23 h 24 — Export : console et `planche_centre` avec leurs cartes, coque de 23 h 09. 605 composants, plus rien laissé de côté. Images `oeil_3`, `vitre_g3`, `colonne_g3` regardées : point 2 réglé par la nouvelle coque. Vieilles pièces devant le neuf : 241 points sur 720 000.
- 23 h 28 — Contrôle des sons ajouté ; l'outil de la 0.7.0 admet maintenant un dossier `sound` dans la pièce du poste.
- 23 h 32 — Copie refaite avec la règle du pilote automatique au sol (`comportements`, 23 h 28) et les greffons G3000 de 23 h 29.
- 23 h 34 — Tout est conforme, 797 fichiers. « Prêt 3 » envoyé.
- 23 h 36 — Message du coordinateur : la souris prend la boîte du maillage, pas ses faces ; prises de clic à ajouter (copie 3 bis) ; faisceau blanc la nuit. `outils/prises.py` écrit et essayé sur deux pavés. Forme de `prises.json` convenue avec `comportements`.
- 23 h 36 — Poste regardé de dehors : sièges, tablette et garniture crédibles ; jours au pied du pare-brise à mesurer.
- 23 h 40 — Sauvegarde et pause demandées. Copie 3 intacte, rien en marche. Voir REPRISE en tête.
