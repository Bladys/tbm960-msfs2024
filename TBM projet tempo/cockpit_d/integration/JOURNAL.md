# Journal de l'intégration

## OÙ EN EST-ON (25/12, 10 h 26)

- **Copie 4 : prête à compiler**, contrôlée à 10 h 24, tout est conforme. Zones prises : coque 9 h 31, planche_centre 10 h 00 (avec la plaque), planche_cotes 9 h 07, console 9 h 58, volants (cartes de 9 h 34), plafond (cartes de 9 h 12), sièges 9 h 36.
- **Pour la copie 5** : console relivrée à 10 h 25 (bandes étirées de la face avant corrigées) ; second dépôt de la coque (grain du cuir, pare-soleil).
- Après la compilation par le coordinateur : `PY controle.py compile`.
- **Intégration finale** répétée sur `refonte/avion/projet`, dans `final/`. Mode d'emploi dans LISEZMOI.

## Pause du 24/12 à 23 h 41 (levée le 25/12 à 6 h 23, gardée pour mémoire)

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

## 25/12, reprise

- 6 h 27 — Message de reprise. `essai/GELE` retiré, `travail/branche_prises.py` appliqué, contrôles des prises ajoutés à `controle.py` et `tablette.py`.
- 6 h 33 — Export et copie avec les cartes finales des volants. Contrôle complet à 6 h 40 : tout est conforme, 71 points.
- 6 h 30 — Documents de la refonte lus. Trois erreurs de mon retrait confirmées sur images : dégivrage du pare-brise retiré à tort, cadre et porte pilote d'origine meilleurs que la garniture `POR_013`, jours le long du cadre.
- 7 h 00 — `outils/lieux.py` : une seule table dit d'où part la copie et où elle va. `outils/cabine.py` réécrit : pièces reconnues par leur nom d'origine à tous les niveaux, matière par matière, sur un ou quatre modèles. Il vérifie lui-même que la cabine arrière, la peau, les vitres et la porte n'ont pas bougé, et que rien ne reste devant la jonction.
- 7 h 03 — Copie d'essai refaite : 4 938 triangles de plus qu'avant au niveau 0, exactement ceux du cadre et du dégivrage. Neuf nœuds de porte quittent le poste. Tablette remise à sa place d'origine : elle ne traverse rien (28 mesures).
- 7 h 06 — Répétition finale sur la refonte coupée en quatre : passe. Même retrait essayé sur `refonte/decoupe/projet_futur` (modules refaits) : passe.
- 7 h 08 — Lueur de la tablette (demande de `g3000`) et greffons `25.12 06:50 6c22` pris.
- 7 h 10 — Mot signé chez `coque` : pièces gardées, pièces retirées, trois raccords, pied du pare-brise, parois basses beiges.
- 7 h 11 — Cinq légendes relues : leur plaque lumineuse se cache éteinte, comme demandé par `planche_centre`. Parité : 77 fonctions, rien ne manque.
- 7 h 17 — Deux erreurs à moi, corrigées : images écrites au mauvais endroit, et `restes.py` arrêté par une variable du même nom que le module `lieux`. Contrôles en cours arrêtés, puis refaits.
- 7 h 18 — Message du coordinateur : garder la porte 0.7.0, remettre `GAU_034`, justifier tout nœud disparu. Mesure : `GAU_034` et `PP_BOUCHE_AIR` sont la même bouche ; `VITRE_PILOTE_AERATEUR` en est une autre, gardée.
- 7 h 23 — Bouche `GAU_034` posée dans la bague de l'avion (déplacée de 17 mm, tournée de 29 degrés), regardée sur image. La coque confirme qu'elle continue de la livrer.
- 7 h 29 — Mon export de 7 h 17 attend toujours : mémoire basse, trois cuissons 4K devant lui. Bouche reprise de l'export du 24/12 (`travail/greffe_bouche.py`, même dépôt de la coque). Copie refaite avec les 20 prises.
- 7 h 36 — Neuf composants relus : clic sur le pavé, effet inchangé. Parité : 77 fonctions, rien ne manque.
- 7 h 39 — `outils/jours.py` : 0 jour et 0 tôle nue autour de la porte, trois places, sept directions. Porte visible du siège, fermée et ouverte (119 degrés).
- 7 h 42 — Un échec au contrôle : quatre `ANIM_NAME` pour les masques, qui n'ont pas de mouvement. Sans effet (composant développé identique) ; lignes retirées à l'intégration.
- 7 h 44 — Copie refaite, contrôle complet relancé.
- 7 h 50 — Copie 3 bis : contrôle complet conforme (346 s). 7 h 55 : compilée par le coordinateur sans erreur. 7 h 57 : paquet compilé relu, 0 problème.
- 8 h 02 — Inscriptions : mon alerte des 400 cd/m² était fausse. La matière est multipliée par la molette PANEL et le capteur de lumière : environ 250 de jour, 4 à 6 la nuit, molette à fond (calculé). Rien à baisser. Corrigé auprès du coordinateur.
- 8 h 05 — Répétition finale (`TBM960_COPIE=final`, fuselage en quatre modèles) : conforme, 35 lampes en place, 92 points d'ancien poste sur 720 000.
- 8 h 12 — L'export demandé à 7 h 17 attendait toujours une place, sans rien écrire. Relancé ; l'ancien arrêté à 8 h 27 (une seule demande dans la file). Le plafond a livré ses trois cartes à 8 h 09.
- 8 h 32 — `refonte/raccords/POUR_LE_COCKPIT.md` lu. `lampes.py` reconnaît maintenant le module des plafonniers à ses lignes, sans variable, et supporte un second passage. Essayé en mémoire sur l'avion stable et sur la refonte : 8 et 4 feux, second passage identique.
- 8 h 42 — `BUDGET.md` écrit. Poste : 12 % des triangles, 589 des 1 024 appels de dessin, 290 Mo une fois fini. Mesure des faces cachées (`outils/jamais_vu.py`) lancée à 7 h 59, toujours en cours : la machine est saturée.
- 8 h 52 — Mesure des faces cachées finie (3 174 s) : 17 % du poste invisible au repos, mais environ 1 500 triangles seulement en morceaux entiers. `SOL_003` et `SOL_004` sont sous la trappe du plancher : à garder.
- 8 h 53 — Décision du coordinateur : le 4K reste, plafond 1 020 Mo, visée 850 à 900. Export arrêté à sa demande ; à relancer avec `ARRIVEE=0600` au dépôt de la coque.
- 8 h 57 — `refonte/raccords/FUSIONS_MATIERES.md` écrit, à la demande du coordinateur. Aucune fusion faite.
- 9 h 05 — `BUDGET.md` réécrit : images remesurées au réglage du joueur (`outils/images_utiles.py`, `outils/avant_apres_images.py`). Seule la couleur des volants se réduit sans perte. Refonte comprise, environ 1 100 Mo calculés : signalé.
- 9 h 06 — Mots signés à sieges, volants, plafond et console.
- 9 h 06 — `outils/copie4.sh` lancé en arrière-plan : il attend le dépôt complet de la coque (un regard toutes les 20 s), puis export (`ARRIVEE=0600`), intégration, contrôles et `jours.py`. La coque est prévenue des conditions.
- 9 h 07 — Décision du coordinateur : plafond 1 100 Mo, visée 1 065 ; 65 matières et faces cachées abandonnées. Couleur des volants en 2048 dans la copie (`TAILLE_MAX` d'`integre.py`), rien d'autre ne change.
- 9 h 10 — `ESSAI_COPIE_4.md` : 46 gestes dans l'ordre, avec caméra et résultat attendu. Vues citées toutes présentes ; cadrage calculé pour les pièces à toucher. À relire après la pose de la copie 4.
- 9 h 14 — Plafond : cartes définitives de 9 h 12 (couleur et COMP reprises, bouches d'air). Aucun export fait depuis : la copie 4 les prendra telles quelles.
- 9 h 14 à 9 h 23 — Avant la copie 4, demandes du coordinateur :
  - **Grain des cuirs** : `integre.py` donnait aux images `TBM960_DETAIL_*` le réglage des cartes ordinaires. Aucune dans les copies 1 à 3 bis, mais la coque en annonce (`CKP_COQUE__CUIR`). `fiche()` prend maintenant celle du socle (`grains.py`), mêmes textes pour les autres images. `controle.py` connaît les trois réglages de grain.
  - **Empreintes** : nouvel outil `outils/empreintes.py`, appelé par `controle.py`. Essayé sur la copie 3 bis : il trouve bien les cartes périmées du plafond, et aussi celles des deux planches et des volants, relivrées de 9 h 02 à 9 h 07.
  - **Variables gardées** : les quatre manquaient, confirmé. Ajoutées, plus la remise à 50 de TEMP ôtée (mot dans l'A_LIRE de comportements). Contrôle essayé sur l'ancienne copie : il échoue comme il faut.
  - **ESSAI_COPIE_4.md** : 62 gestes, les 15 de comportements y sont, réservoir automatique compris. Boîte de la porte : mon calcul trouve 14 commandes couvertes depuis l'œil du pilote (`travail/porte_couvre.py`), comportements 16.
- 9 h 36 — Volants : version finale (formes de 8 h 28, cartes de 9 h 34). La couleur reste ramenée à 2048 dans la copie : décision du coordinateur de 9 h 07.
- 9 h 33 à 9 h 39 — La coque a déposé, l'export est parti seul à 9 h 33 et a fini en 197 s, **mais avec une palette provisoire pour la coque** : mon test « forme définitive » (`outils/exporte.py`) n'acceptait que `CKP_COQUE`, pas ses matières à grain (`__CUIR`, `__GARNITURE`, `__CIEL`, `__MOQUETTE`). Corrigé, chaîne arrêtée, export refait.
  - Volants : cartes de 9 h 34 prises. Couleur remise en **4096** (décision revue du coordinateur). Seules les cartes COMP restent ramenées à 2048, comme avant.
  - `empreintes.py` : le socle fonce le canal rouge des COMP (ombre portée par les autres zones) ; pour elles, je compare rugosité et métal seulement.
- 9 h 42 à 9 h 44 — La coque signale un signe faux dans son dépôt : les pare-soleil montaient dans le plafond. Vérifié sur la forme (−62 descend, +62 monte), corrigé dans `outils/exporte.py` (sans effet si le dépôt suivant est bon), export refait. Second dépôt de la coque (feuille raccourcie de 8 mm, 300 faces en double) à prendre **après** la copie 4. Grain du cuir de la coque : 30 % d'écart de densité, signalé.
- 9 h 48 à 9 h 58 — Export refait (305 s) avec les pare-soleil dans le bon sens. `integre.py` s'arrêtait dans `lampes.py` : ma recherche du module des plafonniers partait du mauvais dossier (essayée hier seulement avec un chemin complet). Corrigé ; intégration et contrôles relancés sur cet export, copie de repli sans la plaque.
- 9 h 53 à 9 h 58 — **Immatriculation du joueur sur la plaque** (demande de l'utilisateur) : `CEN_006_IMMAT`, matière `TBM960_IMMAT_POSTE`, attendue de planche_centre jusqu'à 10 h 20. Prêts : matière à l'export (mélange alpha, sans image), `[VPainting03]` dans panel.cfg si la pièce est là, contrôles (texte à l'endroit, proportion 4 x 1, N530VX nulle part hors des livrées), quatre gestes d'essai.
  - Recherche de « N530VX » : seulement la gravure de `planche_centre`. G3000, instrument de secours et tablette n'en contiennent pas. La tablette affiche l'immatriculation **du plan SimBrief** sur la fiche du plan : c'est une donnée du plan, je n'y touche pas.
- 10 h 00 — Plaque déposée par planche_centre. Export avec elle lancé à 10 h 01, fini vers 10 h 12.
- 10 h 12 — Copie de repli (sans plaque) : 2 échecs, expliqués. (1) Console relivrée à 9 h 58, après l'export : le nouvel export l'a prise. (2) Outil `textures` : coque et plafond jugés faux **à tort**. Faces dessinées sur les cartes (`images/accord_*.png`) : îlots en place, vraies limites de couleur peintes dans les faces (tiges des disjoncteurs, bandes rouges et jaunes). Épreuve plus fine ajoutée, essayée sur de fausses cartes : juste 0,15 à 0,52, fausse 0,84 à 1,24, seuil 0,65.
- 10 h 15 à 10 h 24 — Copie 4 intégrée avec la plaque (172 s, 0 alerte). Six images faites et regardées (`images/c4_*.jpg`) : œil du pilote, coin de casquette, plaque, plafond, porte, sièges. Rien de neuf à corriger. Laiton au coin gauche = pêne avant et gâche de la porte 0.7.0, gardés exprès. À juger en jeu : teinte du ciel (beige) contre côtés (gris clair). Poses de la feuille d'essai recalculées sur cette copie.
- 10 h 24 — Chaîne complète finie sur la copie 4 : **« RESULTAT : tout est conforme »**. 21 cartes comparées aux livraisons, 0 défaut. Plafond : couleur `7912db03797f382a`, relief `0677af854609288a`. Volants : couleur `e9cf82798e0a2273`, relief `f91b574cdff6de29`, identiques et en 4096. Les cartes COMP sont réduites en 2048, comme dans les copies d'avant. 2 061 780 triangles, 86 matières, 996 Mo de textures dont 289 pour le poste.
- 10 h 25 — Console relivrée après l'export (quatrième cuisson, face avant). Pas prise : la copie 4 est d'un seul tenant et contrôlée ; ce sera pour la copie 5.
- 10 h 24 à 10 h 29 — `outils/jours.py` sur la copie 4 : 0 jour, 0 endroit de peau nue autour de la porte (215 s). coque et planche_centre prévenues : leur `sortie/` est libre. Compte rendu au coordinateur.
- 10 h 34 — coque : second dépôt complet (formes et trois cartes à prendre ensemble, pare-soleil BAISSE = -62). Pour la copie 5, sur ordre du coordinateur. Défaut de la copie 4 signalé par coque : rainure à 0,06 mm du rail des pare-soleil, peut scintiller.
- 10 h 29 — Copie 4 compilée par le coordinateur. 10 h 36 : paquet construit relu (`controle.py compile`, `journaux/compile_c4.txt`) : 0 problème, [VPainting03] présent.
- 10 h 36 — Consigne du coordinateur : copie 4 installée à 10 h 32, essai en jeu en cours. **Aucun calcul en attendant sa liste.** Décidé : COMP du poste en 2048, couleur et relief en 4096. Copie 5 = coque de 10 h 34, console de 10 h 25, sièges avant (dos arrondi) s'ils sont livrés, et corrections de l'essai.
- 11 h 16 — Ordre reçu : préparer la **copie 5** (sept points : export du socle, lampes, caches, ITT, texte de la variante, plaque, trappe). Caches et trappe confiés à `comportements`, à la source. Effets : la documentation officielle dit que `attachments/…/effects` est permis et ne cite que trois sections ; les six sections viennent du format hérité (documentation publique ESP). Je n'ouvre pas les avions d'autres auteurs.
- 11 h 30 — Export du socle (11 h 00) repris sans Blender (`outils/prend_socle.py`). Effets à six sections, ITT, textes, contrôles écrits. ITT au banc : départ froid inchangé (630 °C au banc, 27 s), 67 → 74 °C à 2 min, 15 → 58 °C à 10 min, 34 °C à 30 min. Ajouts reçus du coordinateur : pare-soleil, tapis de la trappe, panneau dans la coupelle, attendre `pilote_auto` et la séquence des écrans.
- 11 h 43 — `comportements` a rendu caches et trappe (596 composants, 27 bancs, 0 faute) ; repris par `genere.py` dans l'intégration, avec les 20 prises. Pare-soleil : matière à part, gris fumé, laisse passer 38 % (`outils/retouches.py`). Tapis de `SOL_001` : dessus passé dans la moquette du plancher, même échelle (la console peignait la sienne : grain cinq fois plus fin en pixels, et bruité). **Coupelle du masque pilote** : ce qui entre est l'ancienne cabine seule (`CABINE_MESH` et le hublot `VITRE_HUBLOT_R1` de la 0.7.0), aucune pièce neuve ; mesuré par rayons depuis la pose de l'essai. `integre.py` prendra tout seul `pilote_auto/autopilot_conseille.cfg` et les greffons de `g3000/greffons/pret`. J'attends ces deux livraisons.
- 11 h 47 — Livraisons `g3000` (11 h 32, `panel.xml` compris) et `pilote_auto` (deux PID de `ai.cfg`, une ligne de lacet) branchées. Reste la dernière dépose de `coque`, puis une seule préparation complète.
- 11 h 50 — Premier passage de contrôle, avant `g3000` et `pilote_auto` : tout est conforme (676 s, PC chargé). Reste : dépose de `coque`, export du socle, préparation unique.
