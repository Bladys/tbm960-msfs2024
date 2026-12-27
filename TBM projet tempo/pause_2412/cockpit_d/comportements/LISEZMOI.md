# Les comportements du poste

Écrit par `outils/ecrit_lisezmoi.py` : changer `outils/lisezmoi_modele.md`, puis relancer.

Le poste entier tourne hors du jeu, mais 5 faute(s) restent aux bancs et 21 bancs n'ont pas tourné. **Rien n'a encore été essayé dans le jeu.**

## 1. Combien de commandes agissent

Les 286 pièces de la disposition C ont chacune leur ligne dans `commandes.json`.

| Mention | Pièces |
|---|---|
| agit sur l'avion | 216 |
| bouge et garde sa position, sans effet simulé | 31 |
| décor | 39 |

- Dans le décor, 13 pièces s'allument ou affichent quand même : écrans, voyants du train, lampes.
- 82 voyants ont leur condition, 78 disjoncteurs coupent vraiment leur circuit, 45 pièces suivent une commande.
- 70 codes du catalogue ne sont pas traités ici : cabine arrière, extérieur, ancienne planche.
- Le fichier du jour contient 588 composants. 14 autres attendent leur pièce ou leur mouvement : `CEN_GMC711_LUM`, `PAL_005`, `PAL_010`, `POR_012_01`, `POR_012_02`, `POR_012_03`, `POR_012_04`, `VOL_005`, `VOL_006`, `VOL_011`, `VOL_016`, `VOL_017`, `VOL_022`, `matière TBM960_ECRAN_HOR`.

**Ce qui bouge sans effet simulé** : sept caches rabattables ; bouches d'air ; pare-soleil ; sièges, accoudoirs et boucles de ceinture ; deux curseurs des masques (lunettes, NOISE REDUCTION) ; MICRO/MASK ; ANCILL. ; XFR ; DEFOG ; alternats radio des volants ; pinces à papier ; réglage des pédales ; trappe de la pompe et son verrou.

## 2. Les fichiers

| Fichier | Rôle |
|---|---|
| `commandes.json` | une ligne par pièce : gabarit, positions, variable, événement, circuit, bulle, son, mention |
| `genere.py` | écrit `TBM960_COCKPIT.xml` ; ne jamais corriger le XML à la main |
| `essais.py` | les bancs hors du jeu ; résultats dans `essai/resultats.txt` |
| `eclairage.md`, `eclairage.cfg`, `lampes.json`, `effects/` | les lampes du poste |
| `sons_de_clic.xml`, `sons/` | les bruits des commandes |
| `electricite.json` | noms des barres, circuits et disjoncteurs, accordés avec `g3000` |
| `A_LIRE.md` | variables que les autres zones peuvent lire |

Les réglages se changent dans `outils/ecrit_commandes.py` (commandes et voyants) et `outils/systemes_poste.py` (automatismes). Ensuite : `ecrit_commandes.py`, `genere.py`, `essais.py`.

## 3. Ce que les bancs vérifient

Le vrai fichier est développé avec les gabarits du kit, puis exécuté contre un avion simplifié : réseau électrique, moteur, carburant, train, givre, cabine, pilote automatique.

| Banc | Contrôles | Fautes | Ce qu'il vérifie |
|---|---|---|---|
| `molettes` | 153 | 0 | molettes sans fin : un ordre par cran |
| `rheostats` | 57 | 0 | rhéostats : toute la course, sans dépasser |
| `noms` | 69 293 | 3 | nœuds, animations, circuits, ordres et variables existent |
| `positions` | 776 | 0 | chaque position atteinte au clic, à la roulette et en glissant |
| `poussoirs` | 652 | 2 | un appui = une action ; appuis longs ; retour |
| **Total** | **70 931** | **5** | |

Le banc `monde` refait les mêmes gestes sur l'ancien poste et sur le nouveau, avec le moteur détaillé réglé sur les enregistrements du jeu. Départ, arrêt, abandon et nouveau départ donnent le même résultat.

## 4. À savoir avant de voler

1. **BLEED** : après un départ à la main, le mettre sur AUTO. Sinon la cabine monte avec l'avion, et CABIN ALTITUDE s'allume à 10 000 ft. Ctrl+E s'en charge seul.
2. **STARTER** : un second appui après l'allumage abandonne le départ. Le moteur est ventilé 30 s, puis on peut recommencer.
3. **Sélecteur de carburant** : OFF n'est accepté que 1,5 s après le dernier cran. Une roulette tournée trop vite s'arrête à droite au lieu de couper le moteur.
4. **Interrupteurs à trois positions** (SOURCE, GENERATOR, phares) : en glissant, marquer un petit temps entre deux crans.
5. **HOMESAFE** met l'avion à plat et affiche son message. L'atterrissage automatique n'est pas simulé.
6. **Porte du pilote** : presser HOLD TO UNLOCK, puis tirer la poignée dans les dix secondes.

## 5. À essayer dans le jeu, dans cet ordre

Pour chaque point : le geste, puis ce qu'on doit voir. S'arrêter au premier point qui échoue dans les parties A et B : le reste en dépend.

### A. Avion froid, au parking

1. Fenêtre « Behaviors » du mode développeur : `TBM960_COCKPIT` chargé, aucune erreur, aucun nœud absent.
2. Survoler STARTER, un disjoncteur, la molette ALT SEL : une bulle en français, avec la valeur.
3. Barre de coupure levée, SOURCE sur BATT : les écrans démarrent, les trois voyants du train sont verts.

### B. Gabarits jamais essayés dans le jeu

4. **Disjoncteur** : plafonniers allumés, cliquer CABIN (`DIS_060`). Il sort, la bulle change, les plafonniers s'éteignent. Un second clic le renfonce et les rallume.
5. **Molette sans fin** : un cran de roulette sur ALT SEL change l'altitude de cent pieds, dans le bon sens. Appuyer dessus. Tourner vite : cinq crans au plus par image.
6. **Poussoir** : HDG s'enfonce, revient, et son voyant s'allume. Tenir HOMESAFE une seconde : un seul déclenchement.
7. **Chapeau du volant** : clic tenu et souris glissée vers le haut, l'avion pique ; relâché, il revient au milieu.

### C. Sens des mouvements

8. Volant : tirer le manche, la colonne vient vers le pilote.
9. Palonnier : pied gauche, les pédales gauches avancent et les droites reculent.
10. Roue de profondeur, pare-soleil, poignées de siège : le mouvement suit la souris.

### D. Électricité

11. Batterie seule, ESS BUS TIE sur EMER : il ne reste que les équipements essentiels.
12. Barre de coupure baissée : tout s'éteint ; ACCESS reste trois minutes.
13. Tirer PFD 1, puis PFD 2, MFD, TOUCH CTRL 1 et TOUCH CTRL 2 : l'écran nommé devient noir, et lui seul.
14. Tirer LDG GEAR en vol, puis train : levier sur DN, sélecteur de secours tiré, pomper. Les trois vertes s'allument.

### E. Départ et vol

15. Départ d'après la liste du manuel : allumage vers 17 % de Ng, démarreur coupé vers 47 %, ralenti en une demi-minute.
16. Carburant sur AUTO : le réservoir change toutes les 75 s au sol, toutes les 5 minutes en vol.
17. Pilote automatique : HDG, NAV, ALT, VS, FLC, LVL. AP/TRIMS sur OFF le refuse, même au clavier.
18. Voyage commencé en croisière : le pilote automatique reste engagé.
19. Montée à 20 000 ft, BLEED sur AUTO : cabine vers 5 600 ft, 5,2 psi. Puis BLEED sur OFF : la cabine monte et les alarmes viennent.
20. Nuage, moins de 0 °C, DE ICE sur AUTO : ICE DETECTED, puis tout se met en marche en bleu.

### F. Lumière et sons

21. Écrans : lisibles en plein soleil, pas éblouissants la nuit, sans voile gris-olive.
22. Lampes du poste : la liste est dans `eclairage.md`, chapitre 6.
23. TEST tenu : tous les voyants s'allument et le volant tremble.
24. Bruits des commandes : s'ils manquent, essayer les wav dans `common/sound` au lieu du dossier de la pièce. Les niveaux n'ont pas été réglés à l'oreille.

## 6. Ce qui reste incertain hors du jeu

| Point | Ce qu'on fera si cela échoue |
|---|---|
| `AMBIENT IN CLOUD` et `GROUND ALTITUDE` : absentes des pages officielles que nous avons | givre : se fier à la température et à l'humidité ; cabine : prendre l'altitude du terrain au départ |
| La pompe à main du train (`GEAR_PUMP`) | faire descendre le train par la commande de secours du jeu |
| Clic sur une pièce dont la boîte en recouvre une autre | réduire la zone de clic de la plus grande |
| Voix de décrochage pendant TEST | à demander à `sound.xml`, le poste ne la joue pas |
| La vue ne suit pas le siège | impossible depuis ces fichiers |

## 7. Ce que les autres zones doivent poser

1. **Écrans** : matière à 20 000 cd/m², métal 0,85, rugosité 0,25 (`socle`). `genere.py` avertit tant que ce n'est pas le cas.
2. **Lampes** : seize nœuds de `lampes.json` (`socle`), puis `eclairage.cfg` et `effects/` dans la pièce du poste (`integration`).
3. **Anciennes lampes** : retirer deux feux du fuselage et en changer deux ; phare droit au rang 2 (`eclairage.md`, chapitre 4).
4. **PULSE** : dans `TBM960_TRAIN.xml`, ajouter `(L:1:TBM960_PULSE_ACTIF, number) ! and` à la condition de `TRAIN_AVANT_PHARE`. Sinon les deux boucles se disputent le phare.
5. **BANK** : deux valeurs dans `max_bank` (`g3000`).
6. **Variables gardées d'un vol à l'autre** : ajouter `OXY_CONSO`, `MD302_PILE`, `LUM_PANNEAU` et `TEMP` à `[LocalVars_EX1]`.
7. **Options laissées de côté** : volants qui suivent le pilote automatique (`AP_CAN_DRIVE_ANIMATION`), protections du G3000 en roulis et en tangage.

## 8. Un défaut dans l'autre version

Dans `TBM960_POSTE.xml`, ligne 630, l'heure du compteur de carburant s'écrit dans la boucle du train. Cette boucle est placée avant celle du carburant et bat au même rythme. Si le jeu suit l'ordre du fichier, l'écart de temps vaut toujours zéro et le changement automatique de réservoir ne vient jamais. **Correction** : déplacer cette ligne à la fin d'`AUTO_CARBURANT`, hors du `if`. C'est fait ici ; l'autre fichier n'a pas été touché.
