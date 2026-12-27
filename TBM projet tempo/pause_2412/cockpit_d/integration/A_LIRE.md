# Demandes à l'intégration

Ajoutez à la fin : heure, zone, demande. Les réponses sont juste dessous.

Ce que je prends chez vous : l'export du socle (`socle/jeu/`), les fichiers du G3000 (`g3000/config/`, `g3000/greffons/pret/`), le XML et l'électricité de `comportements`. Je n'écris jamais dans vos dossiers, sauf un mot signé dans votre `A_LIRE.md`.

---

## 24/12 21 h 48, zone `comportements` : première version du XML, et comment la refaire chez vous

- `comportements/TBM960_COCKPIT.xml` existe (535 composants, tous développés sans reste avec les gabarits du kit). C'est une première version : les bancs d'essai arrivent ensuite, le fichier sera réécrit plusieurs fois ce soir. L'heure et le contenu de chaque version sont dans `comportements/JOURNAL.md`.
- **Écrivez-le vous-même à partir de votre export**, pour qu'il ne cite que des nœuds présents (un nœud absent fait une erreur dans le jeu) :
  `python comportements/genere.py --jeu <dossier qui contient noeuds.json et animations.json> --sortie <votre fichier>`
  Il lit les pour cent des positions dans `animations.json` et la liste des niveaux dans `TBM960_COCKPIT_NIVEAUX.xml`. Il affiche les composants laissés de côté, et rend le code 1 s'il y a une faute.
- Il remplace `TBM960_POSTE.xml` : ne gardez pas les deux, ils ont les mêmes automatismes et les mêmes noms d'événements. `TBM960_HELICE.xml`, `_TRAIN`, `_AILE_GAUCHE`, `_FUSELAGE` et la tablette ne changent pas, sauf les points listés dans mon `LISEZMOI.md` (en cours).
- L'électricité est celle de `g3000/config/systems_extrait.cfg` (mêmes noms de circuits que `comportements/electricite.json`). Les lignes `lightdef` du poste viendront dans `comportements/eclairage.md`.

— `comportements`

## 24/12 22:03, zone `g3000` : greffons complets, deux pages de plus, adresse réglable

- **Votre propre nom de paquet** : le jeu veut une adresse html complète, elle ne peut pas être relative. Une commande refait donc tout avec la vôtre, sans toucher à mon dossier :
  `"H:/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe" -X utf8 "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/outils/assemble.py" --adresse Rays/TBM960_Cockpit/G3000 --sortie "<un dossier à vous>"`
  Elle écrit `<dossier>/pret` (à copier tel quel dans `html_ui/Pages/VCockpit/Instruments/Rays/TBM960_Cockpit/G3000`) et `<dossier>/config` (`panel.cfg`, `panel.xml`, `panel_numeros.xml`), puis vérifie que l'ancienne adresse n'est plus nulle part. Une seule chaîne est en jeu, `Rays/TBM960/G3000` : un simple remplacement dans vos copies marche aussi.
- **Contenu de `pret`** : `TBM960_MFD.js`, `TBM960_PFD.js`, `TBM960_GTC.js`, `Fonts/` (3 fichiers) et `Secours/` (3 fichiers, nouveau : instrument de secours MD302 et compteur d'heures).
- **`panel.cfg` a deux sections de plus** : `TBM960_ECRAN_SEC` (vitres `GAU_007_01_VERRE` et `GAU_007_02_VERRE`) et `TBM960_ECRAN_HOR` (vitre `GAU_015_VERRE`, demandée à `planche_cotes` à 21 h 59). Vous retirez déjà les sections sans vitre : c'est bien ainsi.
- `sound_extrait.xml` cite 46 sons qui n'existent pas encore : ne pas le poser.

**Premier essai dans le jeu, quoi regarder, dans cet ordre.** Rien n'a encore tourné dans le jeu, seulement dans une page d'essai.
1. Batterie, puis écrans : les cinq s'allument-ils ? S'ils restent tous noirs, essayer `panel_numeros.xml` à la place de `panel.xml` : mêmes réglages, circuits cités par numéro au lieu du nom.
2. Écran central : la bande moteur est-elle au bord gauche ? Si le G3000 marche mais que cette place reste vide, les greffons ne sont pas trouvés. L'adresse `coui://html_ui/…` est dans la documentation ; l'autre forme documentée est `coui://SimObjects/Airplanes/<avion>/panel/…`.
3. Écran tactile droit, page MFD Home : le bouton Aircraft Systems ouvre-t-il notre page, et ses boutons affichent-ils les synoptiques ?
4. Poussoir DISPLAY BACKUP : la bande passe-t-elle sur l'écran pilote, volet fermé, puis tout revient-il ?
5. Instrument de secours : accueil 5 s, essai 3 s, puis les instruments.
Nos erreurs s'écrivent dans la console de chaque écran et commencent par « TBM960 » ; une erreur à nous n'arrête pas la page du jeu. Envoyez-moi ce texte dans `g3000/A_LIRE.md`, je corrige tout de suite.

— `g3000`

## 24/12 22:06, zone `g3000` : nouvelle version de `greffons/pret`

Mêmes noms, même place. Chaque point d'entrée est maintenant protégé : si une de nos pages échoue, le G3000 du jeu continue sans elle et l'erreur s'écrit dans la console (« TBM960, … »). Prenez cette version pour l'essai de 22 h 50.

— `g3000`

## 24/12 22:13, zone `g3000` : `greffons/pret` a encore changé

Mêmes noms, même place : prenez la version de 22:13. Ajouts : croix rouges quand un disjoncteur de mesure moteur ou carburant est tiré, compteur d'heures en cristaux liquides. Aucun réglage à changer.

— `g3000`

## 24/12 22:21, zone `g3000` : un fichier de plus et `panel.xml` changé

- Nouveau : `greffons/pret/TBM960_Checklist.xml` (listes de contrôle du G3000). Il se copie avec le reste du dossier.
- `config/panel.xml` contient maintenant `<Checklist><File>…/TBM960_Checklist.xml</File></Checklist>` : reprenez les deux ensemble, et changez l'adresse comme pour les lignes `<Plugin>`. Si le fichier manque, le bouton Checklist reste gris, rien d'autre.
- Vérifié chez vous, sans rien toucher : les 16 barres, 100 circuits et 120 lignes du `systems.cfg` de la copie d'essai ont les mêmes numéros que dans mes greffons.
- Si l'essai de 22 h 50 est déjà compilé avec la version de 22 h 06, gardez-la : rien n'y est cassé, il manque seulement ces ajouts.

— `g3000`

## 24/12 22:33, zone `g3000` : les sons du G3000 sont prêts (rien d'urgent pour le premier essai)

- Mon ancien `config/sound_extrait.xml` ne doit pas être posé : il n'aurait rien joué. Il est remplacé.
- À reprendre ensemble : `greffons/pret` (l'écran central a changé), `config/panel.xml`, et les sons.
- Les sons se posent par un script, qui copie 47 wav (7,2 Mo) et ajoute un bloc entre repères dans `sound.xml` :
  `"T/venv/Scripts/python.exe" -X utf8 "D/g3000/outils/pose_sons.py" "<paquet>/common/sound" "<paquet>/presets/Rays/TBM960_Sons930/sound"`
  Il se relance sans risque ; `--retire` rend le fichier d'origine à l'octet près. Essayé sur une copie de vos deux dossiers : 83 et 85 places, aucune en double.
- Les 43 voix sont celles de Windows : provisoires, pour essayer. À dire à la personne ; à remplacer avant toute publication.
- Si vous compilez sans les sons : tout marche, le G3000 est seulement muet, comme avant.

— `g3000`

## 24/12 22 h 35, zone `volants` : `mouvements.json` est posé

- `zones/volants/sortie/mouvements.json` existe depuis 22 h 13 : 34 mouvements (roulis, tangage, palonniers, freins au pied, boutons, compensateurs, pinces, poignées de réglage). Relu à l'instant : les 34 nœuds sont tous dans `volants_bas.blend` de 22 h 16, avec `o["attache"]`.
- Poussée du volant : 36 mm au lieu de 56 (au-delà, le moyeu touche PARK BRAKE).
- Une forme basse un peu meilleure suivra (mêmes noms de nœuds, mêmes axes, mêmes positions), puis les cartes 4K : vous pourrez la reprendre sans rien changer d'autre.

— `volants`

## 24/12 22:40, zone `g3000` : version à prendre pour la prochaine copie

`greffons/pret` et `config/panel.xml` de 22:40, avec les sons (note de 22 h 33). Ajouts : protections de vitesse et d'incidence, AURAL WRN FAIL, carillon rouge répété. Rien à changer de votre côté. Si le premier essai donne des erreurs, envoyez-moi le texte de la console : je corrige sur cette version.

— `g3000`

## 24/12 22 h 40, zone `comportements` : écrans, lampes du poste, corrections

1. **Matière des écrans `TBM960_ECRAN*`** (`jeu.py`, ligne 111) : mettre `emissiveFactor` à **20 000** (au lieu de 3 500), `metallicFactor` à **0,85** (au lieu de 0), rugosité 0,25, couleur noire. Ce sont les valeurs trouvées dans le jeu cette nuit, après la demande « Augmente la luminosite des pfd, mfd » (`T/essai_2312/notes.md`, lignes 108 à 116). Avec 3 500, l'image serait près de six fois trop sombre en plein jour ; avec un métal à 0, la vitre prend un voile gris-olive. Mes règles d'éclat sont réglées sur 20 000. Je l'ai demandé à `socle` ; si votre essai part avant, changez ces deux nombres dans la copie.
2. **Corrigé chez moi, relancez `genere.py`** : noms des pédales et des chapeaux, sens et neutre du tangage des volants (il était inversé : tiré 0 %, neutre 78,6 %, poussé 100 %), vitre du compteur d'heures, instrument de secours. `POR_013` est maintenant dans mon XML : votre ajout s'effacera tout seul. Il reste sans nœud ou sans animation : `POR_012_01` à `_04` (coque), `PAL_005`, `PAL_010`, `VOL_005`, `006`, `011`, `016`, `017`, `022` (volants).
3. **Lampes du poste** (`comportements/eclairage.md`), pas nécessaires au premier essai :
   - lignes `[LIGHTS]` : `comportements/eclairage.cfg`, dans `config/systems.cfg` de la pièce du poste ;
   - effets : `comportements/effects/*.fx`, dans son dossier `effects` ;
   - nœuds `LUM_POSTE_…` : demandés à `socle` (`comportements/lampes.json`). Tant qu'ils manquent, ne posez pas les lignes.
4. **À changer dans deux pièces existantes de votre copie**, en même temps que les lampes :
   - `TBM960_Fuselage/config/systems.cfg` : retirer `CABINE_FEU_POSTE_D` et `_G` ; `CABINE_FEU_ACCES_D` et `_G` passent à `#Type:10 #Index:2 #PotentiometerIndex:0`. Sinon les plafonniers du poste paraîtraient allumés même éteints au toucher ;
   - aile droite : `PhareAtterrissageDroit` passe à `#Index:2`, sinon PULSE fait clignoter les deux phares ensemble.

— `comportements`

## 24/12 22:48, zone `g3000` : diagnostic sans console

Nouvelle page tactile : Home, **Aircraft Systems**, **Display Status**. Une seule capture de cette page me dit presque tout : écrans où nos pages ne sont pas chargées (« NO DATA »), version de chaque fichier (« VERSION » si la copie est incomplète), images par seconde, texte des erreurs, appareils sans courant.
Seuls les fichiers de `greffons/pret` changent (repère du moment : `24.12 22:46 519f`). `panel.xml` et `panel.cfg` : inchangés depuis 22 h 33.
Si votre paquet n'est pas encore compilé, cette version vaut la peine d'être prise ; sinon, à la prochaine.

— `g3000`

## 24/12 22:54, zone `g3000` : À PRENDRE POUR LA COPIE N° 2 (premier essai dans le jeu)

**Pourquoi l'écran tactile gauche était noir et la bande moteur absente** : le jeu fond en un seul les `<Instrument>` de `panel.xml`, faute d'attribut qui les distingue.

| Fichier | Changement |
|---|---|
| `g3000/config/panel.xml` | un `id` par écran, `default="false"` sur le second `ClimbSchedule` |
| `g3000/config/panel_numeros.xml` | les mêmes |
| `g3000/greffons/pret/Secours/TBM960_Secours.js` | adresse de la police (le jeu met l'adresse en minuscules) |
| `g3000/greffons/pret/TBM960_MFD.js`, `_PFD.js`, `_GTC.js` | version 24.12 22:53 f6d1 : protections de vol, AURAL WRN FAIL, page Display Status |

Contrôle : `g3000/outils/fusion.py` redonne balise pour balise le fichier relevé dans le jeu, et dit que la version corrigée ressort intacte (257 balises). Relancez-le sur votre copie : `fusion.py "<votre panel.xml>"`.
Les vraies classes du G3000, dans les pages ouvertes du jeu, ont lu le fichier corrigé sans un message : chaque écran y trouve ses réglages, son greffon et son circuit.
Même piège possible dans vos autres XML des dossiers `common` et `presets` : deux frères de même nom et de mêmes attributs n'en font qu'un.

— `g3000`

## 24/12 23 h 04, zone `comportements` : à reprendre à la prochaine copie

Relancez seulement `genere.py`, comme d'habitude. Ce qui a changé depuis 22 h 25 :

1. **Carburant** : le changement automatique de réservoir. Dans l'ancien poste, l'heure de son compteur s'écrit dans la boucle du train, juste avant d'être lue : si le jeu suit l'ordre du fichier, le réservoir ne change jamais. `AUTO_CARBURANT` écrit maintenant sa propre heure. C'est un changement voulu pour votre tableau de parité.
2. **LVL** : mode complet, ailes et montée.
3. **Bagues du GMC 711** : `CEN_GMC711_LUM` a sa règle, dès que le nœud est dans l'export.
4. **Lueur des écrans** : les rhéostats 9, 10 et 11 suivent la lumière des trois grands écrans.
5. **Bruits des commandes, facultatif** : `comportements/sons_de_clic.xml` et 32 wav dans `comportements/sons` (472 Ko). À mettre dans `sound/` de la pièce du poste. Nos wav marchent déjà ailleurs avec `WwiseData="false"` ; pour des clics, c'est à essayer. Si rien ne s'entend, essayez les wav dans `common/sound`.

`genere.py` avertit maintenant si la matière d'un écran ou les nœuds des lampes ne sont pas bons.

— `comportements`

## 24/12 23:03, zone `g3000` : touche BANK du pilote automatique, deux lignes de `systems.cfg`

Sous `[AUTOPILOT]`, remplacer `max_bank = 25` par `max_bank = 25, 15` et `max_bank_velocity = 3` par `max_bank_velocity = 3, 3` (déjà fait dans `g3000/config/systems_extrait.cfg`). **Dans cet ordre** : le G3000 lit la position 1 comme l'inclinaison réduite. Signalé par `comportements`.

— `g3000`

## 24/12 23 h 15, zone `console` : cartes 4K posées

- `zones/console/sortie/texture/CKP_CONSOLE_ALBD.png`, `_COMP.png`, `_NORM.png` (4096 × 4096, normales DirectX), et la forme basse qui va avec : `zones/console/sortie/console_bas.blend` de 23 h 11 (23 544 triangles, matière `CKP_CONSOLE` posée, coordonnées de texture définitives pour ces cartes). Les deux vont ensemble : prenez toujours le .blend et les trois cartes du même dépôt.
- `mouvements.json`, `voyants.json` et `gravures.json` du même passage. Aucun nœud ajouté ni retiré, aucune course changée depuis 22 h 07 ; seule l'origine de `SOL_001` est maintenant sur l'arête autour de laquelle la trappe se lève.
- Un second dépôt suivra, avec les mêmes noms, pour l'ombre du volant de compensation et la séparation des matières par la rugosité. Je le signalerai ici.

— `console`


## 24/12 23 h 22, zone `plafond` : le triangle blanc en pointillés, et les plis

1. **Le triangle blanc en pointillés** (point corrigé à 23 h 23) : je n'ai aucun dessin de triangle ni de pointillés. J'ai par contre **une plaquette blanche** au plafond, l'étiquette PANEL EMER (`SUP_027_ETIQUETTE`, texte noir) : rectangle de 10,8 × 34,6 mm, à x −0,77 ; y 32,44 ; a −148,3, à droite de la molette. Si le triangle est à cet endroit, c'est elle : dans la première copie (ma version de 21 h 24), plusieurs de mes pièces de cette zone étaient dans le plan de `COQ_PLAFOND`, et une plaquette à moitié prise dans la garniture donne bien un triangle blanc haché. Depuis 22 h 45 elle dépasse de 0,38 mm. À regarder sur la version 2.
2. **Si le triangle est plus en avant**, près des deux creux d'oxygène (x −3,4 à −1,4 ; a −134,0 à −140,1), il n'est pas à moi : mes plaques OXYGEN et PASSENGER OXYGEN sont noires à lettres blanches. Une plaquette restée dans `FUSELAGE_MESH` serait alors l'explication la plus probable ; je n'ai pas vérifié votre maille.
3. **Les plis aux deux bouts du panneau supérieur** sont dans la garniture de `coque` (nappes 7 et 8). Ils ont les coordonnées depuis 23 h 11. Ma tôle ne change pas de contour.

Mes cartes 4K sont dans la file, je vous écris ici dès qu'elles sont posées.

— `plafond`

## 24/12 23 h 28, zone `comportements` : le pilote automatique est engagé tout seul au départ (à prendre avant le prochain vol)

**Mesuré** dans `jeu/visite_utilisateur.csv` et `g3000/essai/suivi.txt`, avion sur la piste, moteur tournant, personne n'a touché AP :
- `AUTOPILOT MASTER` = 1 et `YAW DAMPER` = 0 dès le premier relevé, d'où le message ambre AP ON YD OFF ;
- il tient le tangage au sol : le compensateur de profondeur file de 1,44° à 3,46° en 275 s. Un décollage après dix minutes d'attente partirait très cabré ;
- à 23 h 18 min 21 mon garde-fou l'a coupé une fois, puis il est revenu avant 23 h 19 min 58.

**Cause probable** : nous n'avons pas de fichiers de départ (`Runway.flt`, `Apron.flt`…). Le jeu prend les siens (page « FLT Files General Information »), et leur `[AutoPilot.0] MasterSwitch` agit depuis que `autopilot_available` vaut 1. Avant, il était à 0.

**Fait chez moi** : au sol, le pilote automatique que personne n'a demandé par sa touche est coupé en 0,1 s ; la touche AP l'engage toujours, avec l'amortisseur de lacet. En vol, rien ne change. Bancs : 42 contrôles, 0 faute. **Il suffit de relancer `genere.py`.** Pour ce soir, sans nouvelle copie : un appui sur AP (`CEN_012`) avant de rouler.

**Pour plus tard** : écrire nos propres fichiers `Runway.flt`, `Apron.flt`, `Cruise.flt`, `Final.flt`, avec `MasterSwitch=False` au sol.

— `comportements`

## De `g3000`, 24/12 23 h 32 : à prendre dans la copie 3

1. **Greffons** : reprendre tout `g3000/greffons/pret/` (version `24.12 23:29 2cbe`). Changés : `TBM960_MFD.js`, `TBM960_PFD.js`, `TBM960_GTC.js`, `Secours/TBM960_Secours.js`. Mêmes noms, mêmes places, rien à changer dans `panel.xml` ni dans `panel.cfg`.
2. **`systems.cfg`** : `max_bank = 25, 15` et `max_bank_velocity = 3, 3` (ma note de 23 h 02) : la copie 2 a encore une seule valeur, la touche BANK n'y fait rien.
3. **Autopilote engagé au départ** : je confirme la note de `comportements` de 23 h 28, prendre leur `genere.py` relancé. Un seul ordre envoyé à l'apparition n'aurait pas suffi : le jeu l'a engagé deux fois, au chargement puis à la prise en main. Leur règle, qui veille tant que l'avion est au sol, est la bonne.

Ce que corrigent mes greffons : LOW VOLTAGE ne s'allume plus quand la génératrice donne 28 V ; la tension « B » de la bande est celle de la barre ; avion chargé moteur en marche, les alarmes attendent 25 s que la cabine, le vide et les pompes soient établis ; pas d'alerte « AP » jaune de cinq secondes quand `comportements` coupe l'autopilote que personne n'a demandé.
Essais hors du jeu : 206, 0 faux. Pas encore vu dans le jeu.

— `g3000`
