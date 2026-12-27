# Tablette k6 : moteur animé, état du moteur et batterie

25/12/2026. Dossier : `tablette/ecran_k6/`. Images : `tablette/ecran_k6_images/`. Rien n'est installé ni compilé, et rien n'a été vu dans le jeu.

## Ce qui est fait
- **Page Engine, deux onglets** : `Live` (nouveau, ouvert d'abord) et `Gauges` (la page d'avant). Les boutons sont dans le bandeau, à droite du titre : la page Gauges occupe toute la hauteur, une barre dans la page l'aurait fait retoucher. Ils se cachent pendant les 6 s d'un message, qui passe au même endroit. `TAB_PAGE` garde ses numéros 1 à 9.
- **Coupe du PT6E-66XT**, dessin original en SVG : air pris à l'arrière, 4 étages axiaux et 1 centrifuge, chambre annulaire à flux inversé, 1 turbine de générateur de gaz, 2 turbines de puissance, 2 échappements, réducteur, 5 pales.
  - Le générateur de gaz suit Ng ; turbines de puissance, réducteur et hélice suivent Np, en sens inverse. Vitesses très ralenties.
  - Pales : largeur et petit profil tournés du calage réel, avec le mot FEATHER, FLIGHT, BETA ou REVERSE.
  - Flèches d'air et de gaz à la vitesse de Ng, gaz colorés par l'ITT ; flamme quand la combustion est vraie ; étincelles quand les bougies sont excitées.
  - Carburant (bleu) avec débit, huile (violet) avec pression et température ; S, G, FADEC A ou B et IGNITION s'allument.
- **Toucher une pièce** montre son usure, une phrase et le bouton `Service page`. Un point de couleur sur chaque pièce dit son état.

## État du moteur (« Engine condition »)
Indicateur maison, pas une donnée du constructeur :

`état = 100 - usure de la pièce la plus usée`

- Six pièces : huile, démarreur-génératrice, bougies, filtre à carburant, compresseur, partie chaude. L'huile (en quarts manquants) est convertie en % par la règle de la page Service.
- Motif : une seule pièce finie suffit à clouer l'avion, et le chiffre, la barre et la couleur disent toujours la même chose.
- Couleurs : ambre à 40 % ou moins, rouge à 15 % ou moins, donc les seuils de la page Service (usure de 60 et 85 %).
- Arrondi vers le haut : une usure de 59,6 % donne 41 % en vert, jamais 40 % en vert. L'usure d'une pièce, elle, garde l'arrondi de la page Service et peut y afficher « 60% » en vert entre 59,5 et 60.
- Exemples : toutes les pièces à 59 donnent 41 %, vert ; une seule à 60 donne 40 %, ambre ; une seule à 100 donne 0 %, rouge.
- Hélice et batterie ne comptent pas dans ce chiffre ; elles se touchent à part.
- Usure désactivée : un tiret et « Wear simulation is off ».

## Batterie
- **`battery.1`, BatteriePrincipale**, est la vraie dans les deux avions. La 0.7.0 n'a qu'elle ; `battery.2` du cockpit d'essai est décrite dans son `systems.cfg` comme la même batterie, vue par la barre BATT BUS.
- **Charge** : `ELECTRICAL BATTERY ESTIMATED CAPACITY PCT:1` (`percent over 100`), et `ELECTRICAL BATTERY LEVEL:1` si la première ne répond pas. Vert dès 50 %, ambre dès 25 %, rouge dessous [estimation].
- **Tension** : celle de la barre quand la batterie y est reliée, sinon `ELECTRICAL BATTERY VOLTAGE:1` ; même règle que l'instrument de secours du cockpit.
- **Courant** : `ELECTRICAL BATTERY LOAD:1`, signe - en décharge, + en charge.
- **Limite du jeu** : d'après la documentation, sur le système électrique récent (le nôtre), `LOAD` et `VOLTAGE` ne sont donnés que quand la batterie fournit. En charge, le courant peut donc rester un tiret. CHARGING ou DISCHARGING vient d'abord de l'évolution de la charge mesurée sur 8 s, puis du signe du courant.
- **Health** : 100 - `U_BATT`, à part.
- La tendance est oubliée dès qu'une source change (batterie, groupe de parc, démarreur, génératrice) : le signe du courant décide alors jusqu'à la nouvelle mesure, environ 8 s plus tard.
- Valeur illisible : tiret et « NO DATA ». Une charge de 0 n'est crue que si une charge positive a déjà été lue depuis l'ouverture de la tablette ; une batterie déjà à plat à ce moment donne donc « NO DATA ».
- Batterie coupée : tension en tiret, courant « 0 A ».

## Pas des pales
Même calcul que le modèle 3D (`TBM960_HELICE.xml`) : `PROP BETA:1`, ou `L:1:TBM960_BETA` si elle dépasse 11 et lui est supérieure. C'est l'angle du jeu : il est décalé de quelques degrés par rapport au manuel (petit pas 20,5 au lieu de 19,5, inversion jusqu'à -13 au lieu de -9,3).

## Contrôles faits hors du jeu
| Contrôle | Résultat |
|---|---|
| `verifie_moteur.js` : 9 états de marche et de batterie, usure forte, usure désactivée, tirets, arrêt de l'animation, lectures, comparaison avec k5 | 326 contrôles, 0 échec |
| `CONTROLE.moteur()` dans Edge : 198 écrans, textes d'au moins 24 px, chevauchements, contrastes, zones de 60 px | 0 défaut |
| `verifie_constats.js` (défauts des relectures passées) | 122 contrôles, 0 échec |
| `verifie_simbrief.js`, `verifie_pistes.js`, `verifie_vol.js`, `verifie_perfs.js` | 0 échec |
| `CONTROLE.tout()` : 432 écrans des neuf pages | 0 défaut |
| Images Edge k5 et k6, avion au parking | huit pages identiques au pixel près ; Gauges aussi, sauf les deux boutons du bandeau |
| Animation : autre onglet, autre page, tablette éteinte, tablette rangée | 0 image dessinée ensuite, reprise au retour |

- **Temps par image** : 0,011 ms de calcul en boucle, 0,037 ms avec la mise en page, 0,08 et 0,15 ms en marche réelle (deux mesures, PC chargé) à 29,8 images par seconde. Mesuré dans Edge, sans compter la peinture des pixels.
- Après les corrections de la vérification séparée (charge muette, tendance au retrait du groupe, règle de l'état), les suites, les contrôles dans Edge et les onze images ont été refaits et regardés. Le temps par image vaut alors 0,015 ms, et 0,046 ms avec la mise en page, PC chargé. La comparaison d'images avec k5 et la mesure en marche réelle datent de la version d'avant ; la comparaison des éléments avec k5 a été refaite, sans écart.
- Chaque correction a été retirée une à une : les nouveaux contrôles échouent bien sans elle.
- Les cas simulés suivent la documentation : `VOLTAGE` et `LOAD` à 0 quand la batterie ne fournit pas.
- `CONTROLE.comparer()` signale toujours « bouton non prévu : zoom » : le bouton Zoom existe dans k5 et manque à la liste attendue du banc.
- Le banc a été complété : variables de caméra et de la batterie, et passage par l'onglet Gauges dans l'essai P23.

## Pas prouvé, à voir dans le jeu
1. Que `ESTIMATED CAPACITY PCT` et `LEVEL` répondent et bougent avec notre `systems.cfg`.
2. Le signe et la valeur de `LOAD`, surtout en charge.
3. `TURB ENG IS IGNITING`, `GENERATOR AMPS` et `PROP BETA` lus depuis la page.
4. La fluidité dans Coherent GT et le coût pour le jeu : les temps ci-dessus viennent d'Edge.
5. La lisibilité depuis le siège.
6. Le dessin SVG lui-même. Toutes les fonctions à risque repérées servent déjà ailleurs dans le projet : `fill-opacity`, absent, a été remplacé par `rgba()`, et la moitié basse du moteur est calculée au lieu d'être retournée par le navigateur.

## Gestes à essayer dans le jeu
1. Engine, onglet Live, avion froid. BATT OFF : SWITCHED OFF et un tiret pour la tension, c'est normal. BATT ON : comparer la tension avec celle du poste.
2. Batterie sur ON, moteur coupé, 2 minutes : la charge doit baisser, DISCHARGING, courant négatif. Comparer les ampères avec le poste : il montre `LOAD` tel quel, la tablette en retourne le signe.
3. Brancher le groupe de parc, attendre 10 s : GPU ON puis CHARGING ; le courant peut rester un tiret. Le débrancher : DISCHARGING doit venir en une seconde environ.
4. Démarrer : S et IGNITION s'allument, étincelles, flamme, ITT, puis G ; les pales quittent le drapeau.
5. Passer l'inversion au sol : REVERSE et angle négatif.
6. Couper l'usure dans Service, revenir : tiret ; la remettre.
7. Regarder les images par seconde du jeu avec Live, puis Gauges, puis tablette rangée.

## Poser la page
Trois fichiers seulement, `TBM960_Tablette.html`, `.css`, `.js`. Attention : les chemins diffèrent aussi dans le HTML et le CSS, pas seulement dans un commentaire du JS.
- **Avion 0.7.0** : fichiers de `ecran_k6/`, vers `avion/projet/paquet/PackageSources/Copys/rays-aircraft-tbm960-nez/Tablette/`, ou `integre_tablette.py avion/projet ecran=tablette/ecran_k6`, puis compilation. Essai sans compiler sur l'avion installé : `pose_page.ps1 -Dossier <ecran_k6>`.
- **Cockpit d'essai** : fichiers de `ecran_k6/pour_cockpit_essai/` (dossier `Rays/TBM960C`), vers `cockpit_d/integration/essai/paquet/PackageSources/Copys/rays-aircraft-tbm960-cockpit/Tablette/`. `pose_page.ps1` ne vise pas cet avion.
- **Projet `cockpit_d/integration/final`** : il porte aujourd'hui la page k5 au chemin `Rays/TBM960` ; prendre les fichiers de `ecran_k6/`.
`construire.py` refait `pour_cockpit_essai/` à chaque assemblage. Aucune nouvelle variable à déclarer.

## Sources
- Manuel du pilote (PIM TBM 960, `refs/pim_txt.txt`), descriptif général et pages 7.6.1 et 7.6.2 : flux inversé, étages, turbines, sens inverse, échappements, deux bougies, boîtier d'accessoires à l'arrière.
- Fiche de type UK CAA de la série PT6A-67/PT6E : https://caa.co.uk/Documents/Download/3939/984aa08e-5352-4da9-824b-309ec7cec37d/3176 (l'outil de lecture a enregistré ce PDF de lui-même dans son dossier de résultats, hors du projet).
- AOPA, entrée d'air à l'arrière et échappement à l'avant : https://aopa.org/news-and-media/all-news/2018/march/pilot/turbine-denali-pt6
- SimVars électriques : https://docs.flightsimulator.com/msfs2024/retail/programming-apis/simvars/aircraft-simvars/aircraft-electrics-variables/
- SimVars moteur : https://docs.flightsimulator.com/msfs2024/retail/programming-apis/simvars/aircraft-simvars/aircraft-engine-variables/
- Idée de départ (vidéo non regardée ici, seulement la description reçue) : https://youtu.be/VW57bPucfO8
