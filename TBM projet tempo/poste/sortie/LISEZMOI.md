# Poste de pilotage simple du TBM 960

Volants, palonniers, freins, manette, volets, train, frein de parc, compensateurs, interrupteurs du plafond, feux, pare-soleil et trois écrans : 46 commandes à la souris et 12 voyants. De quoi démarrer, décoller, voler et se poser à la main.

**Essayé dans le jeu le 24/12/2026 : les évènements envoyés par les commandes.** 59 ordres sur 60 donnent l'effet attendu, démarrage à la main compris, du démarreur au ralenti ; le dernier était un témoin du simulateur qui reste allumé moteur arrêté, corrigé (voir « Appris dans le jeu »). Les 70 variables lues par les écrans existent toutes. Restent à voir : les clics à la souris, les titres des infobulles et l'image des écrans. Le reste a été contrôlé sur les fichiers : géométrie, sens des mouvements, formules, gabarits développés, vols simulés.

Marques : [O] manuel du TBM 960, [D] documentation MSFS 2024, [M] mesuré, [E] estimé.

## Contenu

| Dossier | Fichiers |
|---|---|
| `model/` | `TBM960_POSTE.xml` et quatre niveaux `TBM960_POSTE_LOD0..3` (13 752, 1 636, 171 et 8 triangles) |
| `fuselage/` | `TBM960_FUSELAGE_LOD0..4` sans les pièces déplacées. À poser **avec** le poste : l'un sans l'autre laisse des trous ou des commandes en double |
| `config/` | `panel.cfg` et `texture.cfg` du module ; extraits à recopier : `attached_objects_extrait.cfg`, `cameras_instruments_extrait.cfg`, `oeil_extrait.cfg` |

## Installer

`essai_2312/poste_060.py <poste/sortie> <avion/projet>` fait les étapes 1 à 4. Joué en entier avec ces fichiers sur une copie du projet, puis `paquet.py` : « tout est conforme », avec les six vues aussi [M].

1. Copier `model/` et `fuselage/` dans `avion/projet/model`.
2. Nouveau module `attachments/Rays/TBM960_Poste` : `panel/panel.cfg` et `texture/texture.cfg`.
3. Ajouter `[SIM_ATTACHMENT.11]` à la fin de `attached_objects.cfg` (0 à 10 sont pris ; les numéros se suivent sans trou).
4. `avion/src/paquet.py` : le poste partage les images du fuselage (`PARTAGE`).
5. **À la main** : ajouter les six vues de `cameras_instruments_extrait.cfg` à la fin de `common/config/cameras.cfg` (numéros 29 à 34). L'œil est déjà le bon dans la copie de travail (-15.484, -1.050, 1.858).
6. **À la main** : ne pas garder en même temps l'affichage posé directement sur l'écran du PC (`ecran/sortie/integration/2_panel_affichage_direct.cfg`).

`panel.cfg` : le nom de la vitre s'écrit **sans `$`**. La consigne disait `$TBM960_ECRAN_G` ; la page panel.cfg de MSFS 2024 dit que le `$` désigne maintenant une matière de collision [D].

## Les commandes

Gestes à la souris : **un clic** change une commande à deux positions. Sur une commande à trois positions, clic sur la moitié haute (ou droite) pour avancer, sur la moitié basse (ou gauche) pour reculer. La **roulette** marche partout. Ces gestes sont ceux du mode « hérité » ; en mode « verrouillage », les gabarits d'Asobo les adaptent.

### Vol

| Commande | Geste | Effet |
|---|---|---|
| Volants | aucun, ils suivent votre manche | tangage et roulis, les deux ensemble |
| Collier noir du volant, à la planche | clic | cache ou ramène le volant. **Le volant du pilote masque la poignée PARK BRAKE** : c'est le moyen de l'atteindre |
| Palonniers | aucun, ils suivent vos commandes | les deux places ensemble ; les pédales basculent de 15° au freinage |
| Une pédale, n'importe laquelle | clic **maintenu** | freine les deux roues ensemble, à fond en 0,7 s ; relâché, plus rien |
| Manipulateur gris du volant | glisser et tenir | vers le haut : à piquer ; vers le bas : à cabrer ; côtés : direction. 1,5 et 2 degrés par seconde [E] |
| Bouton rouge AP/TRIM DISC | clic maintenu | arrête les compensateurs |

### Pylône

| Commande | Geste | Effet |
|---|---|---|
| Manette des gaz | glisser, ou roulette (5 % par cran) | s'arrête au ralenti. Relâcher une demi-seconde, puis reprendre vers l'arrière : inversion jusqu'à -25 %, la gâchette se lève. La manette suit votre accessoire et ne lui renvoie rien |
| Volets | glisser, ou roulette (vers l'avant = rentrer) | UP, TO (10°), LDG (34°) |
| Molette de profondeur | glisser vers le haut, ou roulette vers l'avant | à piquer ; l'inverse à cabrer. Marche même sans courant |
| Basculeur des ailerons | clic maintenu à gauche ou à droite | revient seul au centre |
| Sélecteur de carburant | clic ou roulette | gauche, droite, fermé. Fermé n'est accepté qu'une seconde et demie après le dernier changement |
| GND FEATHER | clic sur le cache, puis sur le bouton | drapeau au sol, au ralenti depuis 5 s |

### Planche

| Commande | Geste | Effet |
|---|---|---|
| Levier de train | clic | trois vertes : jambes verrouillées ; bague du levier clignotante : manœuvre ; GEAR UNSAFE : le train ne suit pas depuis 15 s |
| CHECK DOWN, LIGHT TEST | clic maintenu | essai des voyants du train |
| PARK BRAKE | clic | serré ou desserré |
| WARNING, CAUTION | clic | éteint l'alarme ; une nouvelle la rallume |

### Plafond

| Commande | Effet |
|---|---|
| Barre jaune | baissée : SOURCE et GENERATOR reviennent sur OFF. Relevée : normal |
| SOURCE : OFF, BATT, GPU | batterie ; GPU : groupe de parc, s'il est sorti et branché. Allume aussi les écrans et l'avionique |
| GENERATOR : OFF, MAIN, ST-BY | génératrice ; débranchée tant que SOURCE est sur GPU [O] |
| ENGINE MODE, sous le cache rouge | RUN autorise le démarrage, OFF arrête le moteur |
| STARTER | un clic démarre ; un second clic pendant le démarrage l'abandonne |
| IGNITION | AUTO ou ON ; se met seul sur AUTO dès qu'il y a du courant |
| AUX BP : OFF, ON, AUTO | pompe auxiliaire ; AUTO : pendant le démarrage |
| FUEL SEL, SHIFT | AUTO change de réservoir toutes les 75 s au sol, 5 min en vol [O] ; SHIFT change tout de suite |
| AP/TRIMS : OFF, AP OFF, ON | OFF coupe les compensateurs électriques |
| EXT LIGHTS : OFF, TAXI, LDG ; NAV ; STROBE | feux |
| CABIN, ACCESS, PANEL | cabine, coffre avant, luminosité des voyants la nuit |
| TEST | allume tous les voyants tant qu'il est tenu |

**Pare-soleil** : relevés au départ, un clic les abaisse. Film fumé à la place du verre laiteux.

**Écrans** : noirs sans courant, allumés dès 18 V à la barre, moins lumineux la nuit.

Si vous employez le clavier, Ctrl+E ou un accessoire, les interrupteurs du poste se placent tout seuls. Une commande déplacée à la souris s'impose pendant une seconde, puis suit de nouveau le simulateur.

## Appris dans le jeu

- **Voyant GENERATOR** : `ELECTRICAL GENERATOR ACTIVE` reste à 1 et la tension à 28 V, interrupteur coupé ou moteur arrêté. Le voyant et l'écran testent donc « tension sous 20 V ou interrupteur sur OFF ».
- **Bougies** : elles restaient allumées tout le temps ; `ignition_auto_type=Starter` dans `engines.cfg` les réserve au démarreur, comme sur l'avion en AUTO.
- **Feux** : par SimConnect, les évènements comptent les feux par rang dans leur type. Les comportements les nomment, donc rien à changer ici.
- **Levier de volets** (vu à la relecture, pas dans le jeu) : sur LDG, le bas du bouton s'enfonçait de 2 mm dans le pylône ; il se lève maintenant de 2,5 mm en fin de course.

## Un vol à la main

1. Clic sur le collier du volant, PARK BRAKE serré, second clic sur le collier. La vue « train et frein de parc » efface le volant toute seule.
2. SOURCE sur BATT, GENERATOR sur MAIN, STROBE et NAV sur ON.
3. Cache rouge levé, ENGINE MODE sur RUN. AUX BP sur AUTO. Sélecteur à gauche ou à droite, manette au ralenti.
4. STARTER : un clic. Le démarreur se coupe seul, ralenti établi en une minute environ [E].
5. AP/TRIMS sur ON, volets TO, phares sur LDG, frein de parc desserré.
6. Rotation à 90 kt à la masse maximale, moins si l'avion est léger. Train rentré sous 150 kt, volets UP au-dessus de 115 kt [O 4.2, 4.4].
7. Approche : train et volets TO sous 178 kt, volets LDG sous 122 kt, 85 kt en finale [O 4.2]. Prendre la vue « atterrissage ».
8. Arrêt : manette au ralenti, ENGINE MODE sur OFF, puis SOURCE et GENERATOR sur OFF.

Plus court : Ctrl+E.

## Vues

- **Œil du pilote** : celui réglé d'après l'image de l'utilisateur est gardé. WARNING et CAUTION visibles à 100 % (WARNING : 46 % avec l'ancien œil), écrans à 98, 98 et 96 %, trois vertes à 100 % [M]. Droit devant, on voit jusqu'à 1,6° sous l'horizontale, soit le sol à partir de 71 m.
- **Atterrissage** : 5,8° sous l'horizontale droit devant, sol à partir de 19 m, WARNING encore à 95 % [M].
- **Variante**, si la piste manque : œil 3,8 cm plus haut, 4,8° et 23 m, WARNING à 99 % [M]. Valeurs en commentaire dans `oeil_extrait.cfg`.
- **Six vues d'instruments** : écran du pilote, écran central, pylône, train et frein de parc, plafond moteur, plafond éclairage. Les vues « écran du pilote » et « train » effacent le volant tant qu'elles sont choisies.

Mesures faites sur le modèle, avion à plat, au champ de vision du jeu (49° x 78°, zoom 0,35). Images dans `poste/images` : `oeil_jeu_*.jpg` et `v1` à `v6`.

## Essais à faire dans le jeu

| Essai | Attendu | Sinon |
|---|---|---|
| Passer la souris sur une commande | main et titre en français | aucune réaction nulle part : revoir l'accroche `interior`. Titre vide ou `TT:` : voir « Infobulles » |
| Clic sur le collier, PARK BRAKE | volant effacé, poignée qui tourne d'un quart de tour | |
| SOURCE sur BATT, avion froid | trois écrans allumés | remplacer `alim=bus` par `alim=non` dans `panel.cfg` : si l'image vient, c'est la page qui se croyait sans courant ; sinon, c'est la vitre |
| Démarrage à la main, puis Ctrl+E | les deux marchent, les interrupteurs suivent | |
| Clic sur les légendes AUTO de IGNITION et de FUEL SEL, sur la gâchette de la manette | la commande répond | la documentation ne dit pas si le clic remonte de la pièce fille à sa mère |
| Manette à la souris, puis avec l'accessoire | cran au ralenti, inversion ; l'axe n'est jamais contrarié | |
| Volets, train en vol, compensateurs | bons sens, vertes éteintes puis allumées | molette à l'envers : enlever `INVERT_DRAG_SCALAR` et `MR_INVERT_MOUSE_DRAG_INTERACTION` de `COMPENSATEUR_PROFONDEUR` |
| Palonnier au sol, vue extérieure | la roue avant tourne | son animation lit déjà `GEAR CENTER STEER ANGLE` |
| Clic maintenu sur une pédale en roulant | l'avion freine droit | |
| Sélecteur à gauche, puis à droite | seul le réservoir choisi baisse | |
| Vue extérieure, de près puis de loin | aucun volant en double, aucun trou | |
| Vues d'instruments | bon cadrage, volant effacé puis revenu | si la vue du plafond montre le plancher, inverser le signe du premier nombre d'`InitialPbh` dans `cameras.cfg` |
| Nuit | écrans et voyants lisibles, sans éblouir | plancher dans `AUTO_LENT` |

## Ce qui n'est pas simulé, ou diffère de l'avion

- Génératrice de secours : ST-BY débranche la principale sans la remplacer. RESET ST-BY et PULSE bougent, sans effet.
- Pas encore de pilote automatique : AP/TRIMS ne règle que les compensateurs.
- PANEL ne règle que les voyants ; l'éclairage des inscriptions n'est pas modélisé.
- CHECK DOWN scintille à 8 Hz au lieu de 16 [O].
- Rien n'empêche de passer en inversion en vol.
- Après un démarrage sur groupe, remettre SOURCE sur BATT : la génératrice ne débite qu'alors.
- Après un démarrage à la main, AP/TRIMS reste où vous l'avez mis ; après Ctrl+E, il passe sur ON.
- Course de la manette : 63 % pour l'inversion et 37 % de IDLE à MAX, comme la gravure du modèle ; une plaque du manuel donne une autre répartition (55/45).
- Abaissé, le film du pare-soleil entre un peu dans l'habillage du montant, et le bord des pédales extérieures touche les caissons : le dessin de départ le faisait déjà.

## Pour l'atelier

**Infobulles**, écriture valable pour toutes les pièces de l'avion :

```xml
<SaveParameters ID="Interaction_Parameters">
	<TOOLTIPS_TITLE>'Frein de parc'</TOOLTIPS_TITLE>
	<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>
</SaveParameters>
```

Le titre est une formule : texte entre apostrophes simples, donc sans apostrophe droite dedans (’ est permise). `TOOLTIPS_TITLE_ID` attend un identifiant de traduction. Laisser `<TOOLTIPS_TITLE_ID/>` vide à côté du titre donne exactement le même code une fois développé (0 ligne de différence sur 5 359). Piège : ne jamais passer un paramètre nommé `ID` au gabarit de clic, il remplace le titre.

**Accroche** : `attach_to_model="interior"` est celle des instruments d'Asobo à poser dans un poste, qui se cliquent [D]. Une pièce accrochée à une autre pièce perd ses clics : garder l'accroche dans le preset.

**Vu de l'extérieur** : `withExterior_showInterior_hideFirstLod=true` cache le niveau 0, donc le poste y montre au mieux le niveau 1. Mettre `false` dans `model.cfg` si les volants paraissent trop simples de près.

**Accessoires** : chaque commande a son évènement, par exemple `(>B:LANDING_GEAR_UP)`. Noms : `HANDLING_FLAPS` (UP, TO, LDG), `LANDING_GEAR` (UP, DOWN), `LANDING_PARKING_BRAKE` (ON, RELEASED), `ELECTRICAL_SOURCE` (OFF, BATT, GPU), `ELECTRICAL_GENERATOR` (OFF, MAIN, STBY), `ENGINE_MODE` (OFF, RUN), `ENGINE_STARTER` (ON), `ENGINE_IGNITION` (Push), `FUEL_AUX_BP` (OFF, ON, AUTO), `FUEL_SELECTOR` (LEFT, RIGHT, OFF), `AUTOPILOT_AP_TRIMS` (OFF, AP_OFF, ON), `SAFETY_CRASH_LEVER` (ISOLE, NORMAL), `LIGHTING_EXT_LIGHTS` (OFF, TAXI, LDG), `LIGHTING_NAV`, `LIGHTING_STROBE`, `LIGHTING_CABIN`, `LIGHTING_ACCESS` (OFF, ON).

**Sons** : les gabarits appellent déjà ces noms, muets tant que `sound.xml` ne les déclare pas dans `AnimationSounds` : `OVERHEAD_`, `PANEL_` et `PEDESTAL_` suivis de `Switch`, `Button`, `Knob` ou `Lever`, puis `_TYPE_1` ; `CONTROLS_Button_TYPE_1` ; chacun aussi avec `_Forward` et `_Backward`.

**Couple** : lu dans `ENG TORQUE:1`, 2 442 livres-pied pour 100 %, comme les écrans.

**Si le fuselage change**, refaire dans `poste/outils`, avec le Python de l'atelier : `separe_tout.py`, `commandes.py`, `comportements.py`, `notes_dev.py <xml> <texte>` (0 note attendue), `controle.py`, `verifie_sortie.py`, `formules.py`, `scenarios.py`. Fuselage employé ici : fichiers du 23/12/2026, niveaux 0, 3 et 4 de 20 h 03, niveau 2 de 23 h 28, niveau 1 de 23 h 39.

## Contrôles passés

| Contrôle | Résultat [M] |
|---|---|
| Triangles du fuselage, avant = gardés + retirés | 595 792 = 585 996 + 9 796 ; 89 661 = 88 151 + 1 510 ; 26 016 = 25 851 + 165 ; 11 553 = 11 545 + 8 ; 6 224 inchangé |
| Triangles retirés du niveau 0 | 9 476 repris tels quels, 320 redessinés ; 4 180 triangles visibles ajoutés |
| Pièces reprises, au repos | écart 0,000 015 mm au plus ; normales et textures : écart nul |
| Reste du fuselage | identique au bit près, animations et matières comprises |
| Écrans | 10,340 x 6,4625 pouces, proportion 1,6 ; textures de 0 à 1 exactement |
| Butées de toutes les commandes | 104 vues relues, `images/q1` à `q4` |
| Pièces qui se croisent en bougeant | aucune ne traverse la planche |
| Formules | 8 boucles sur 600 états, 12 voyants et 3 écrans sur 300 états : aucun écart entre `atelier/commun/rpn.py` et un second évaluateur. La boucle `AUTO_LENT` et deux lignes de `ALARMES` emploient des opérateurs absents du premier : vérifiées par le second seul |
| Vols simulés | 221 contrôles, 0 échec : à froid, Ctrl+E, en piste, en vol, groupe de parc, abandon, sélecteur, barre jaune |
| Gabarits développés | aucune erreur, 62 nœuds et 48 animations cités, tous présents |
| Mise en paquet, sur une copie du projet | tous les contrôles de `paquet.py` passent : images, vitres des écrans, page emballée, volumes de collision, dates |
