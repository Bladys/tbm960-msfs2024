# Essai en jeu de la copie 4 : une seule feuille, dans l'ordre

Préparée le 25/12 à 9 h 10, complétée à 9 h 22 avec les 15 gestes de comportements, **avant** la pose de la copie 4 : les places des pièces viennent de la copie 3 bis. Si la coque déplace une pièce, je corrige les poses avec la copie. Sources : `comportements/LISEZMOI.md` ch. 5, `comportements/eclairage.md` ch. 6, `g3000/A_ESSAYER.md`.

**Caméra** : écrire la ligne dans `enregistreur/camera.txt`, suivie par `Camera.exe suit camera.txt`. `vue …` prend une vue de l'avion, `pose …` place l'œil et le point visé en mètres (x vers la gauche). Cadrage des pièces à toucher vérifié par calcul ; je n'ai pas vérifié qu'aucune pièce ne passe devant. Pour cliquer : `jeu/vise_cockpit.py`.
**Volant qui gêne** : clic sur la colonne, il s'efface. Il s'efface aussi tout seul si la vue est choisie par le jeu : `choix 2 0` (écran pilote) et `choix 2 3` (train).
**À lancer avant les gestes** : `clics.sh NOM durée` (variables) et `node g3000/essai/suivi_jeu.mjs` (écrans).
**S'arrêter** si une ligne marquée ■ échoue : la suite en dépend.

## A. Avant (jeu fermé)
| N° | Geste | Attendu |
|---|---|---|
| 1 ■ | Compiler : `compiler.ps1 -Tout`, puis `PY controle.py compile` | aucune erreur ; « paquet conforme » |
| 2 ■ | Installer, **puis** lancer le jeu | il ne lit `panel.xml` et les réglages qu'à son lancement |
| 3 ■ | **Immatriculation** : avant le vol, dans le menu de l'avion, entrer un numéro **autre** que N530VX, par exemple `F-HRAY`. Livrée blanche | le menu garde le numéro |

## B. De jour, au parking, moteur arrêté : regarder
Livrée N530VX, midi, ciel clair.

| N° | Geste | Caméra | Attendu |
|---|---|---|---|
| 4 ■ | Fenêtre « Behaviors » du mode développeur | libre | `TBM960_COCKPIT` chargé, aucune erreur, aucun nœud absent |
| 5 | Vue générale | `vue PILOTE_VFR` | coque et plafond en vraies matières, plus de couleurs unies ; pas de voile gris sur les noirs |
| 6 | Coin de casquette gauche | `pose 0.25 0.62 -4.60 0.62 0.20 -4.05 60` | aucun jour, aucune tôle nue ; la toile noire va jusqu'à la vitre |
| 7 | Seuil et garniture de la porte pilote | `pose 0.20 0.55 -4.75 0.64 -0.10 -4.35 60` | **plus** de fines lignes blanches sur le seuil, plus de pièces laiton qui percent la garniture. Normal : le pêne avant et sa gâche laiton, dans leur fente près du coin de casquette, et le marchepied blanc replié sous l'accoudoir (porte de la 0.7.0, gardée jusqu'à la porte refaite) |
| 8 | Pied de la colonne gauche | `pose 0.32 0.35 -4.70 0.32 -0.15 -4.15 60` | **plus** de triangles noirs en dents de scie |
| 9 | Plafond, plaque oxygène et micro | `pose 0.05 0.45 -4.95 -0.06 0.84 -4.61 55` | **plus** de triangle blanc pointillé ; lettres nettes ; juger l'écart de teinte entre le ciel beige et les côtés gris clair, et le fin joint noir entre les deux |
| 10 | Disjoncteurs | `vue INSTRUMENT_DISJONCTEURS` | lettres lisibles, aucun jour entre les rangs |
| 11 | Sièges et raccord avec la cabine arrière | `pose 0.00 0.55 -4.15 0.00 0.20 -4.80 75`, puis `pose 0.00 0.45 -4.50 0.00 0.20 -6.00 70` | cuir et coutures nets ; raccord sans marche ni trou |
| 12 | Volants (cartes de 9 h 34, couleur en 4096) | `pose 0.32 0.45 -4.55 0.32 0.21 -4.15 45` | grain du cuir et coutures nets, lettres TBM lisibles |
| 13 | Plaque de la planche (`CEN_006_IMMAT`), numéro entré dans le menu | `vue PILOTE_VFR`, puis `pose 0.09 0.56 -4.32 0.002 0.518 -3.997 18` ; du dehors, `pose 4.00 0.30 -8.10 0.50 0.16 -8.10 40` | le numéro du menu, en blanc, sur la plaque **et** sur le flanc ; « N530VX » nulle part |
| 14 | Refaire avec un numéro court (`N1`), puis long (`N12345`, `VH-ABCD`) | la même | centré, entier, ni étiré ni coupé par le bord de la plaque |
| 15 | Même vol avec la livrée Raystudio_N530VX | la même | la plaque reste **lisible, en blanc**, avec le numéro du menu. Sur la dérive, N530VX est peint dans la livrée : normal |
| 16 | Du dehors, à 3 m de la vitre gauche | à pied, ou `pose 3.50 0.70 -4.20 0.30 0.30 -4.20 40` | poste crédible derrière les vitres, aucune pièce qui dépasse |

## C. Gestes sans courant
| N° | Geste | Caméra | Attendu |
|---|---|---|---|
| 17 ■ | Survoler STARTER, un disjoncteur, ALT SEL, puis le cache rouge, la manette, les volets | `vue PILOTE_VFR` | une bulle en français, avec la valeur ; la **pièce entière** s'éclaire, pas un petit pavé |
| 18 | Bouche d'air pilote (`GAU_034`), l'orienter | `pose 0.35 0.40 -4.60 0.568 0.141 -4.118 40` | la boule tourne dans sa bague, sans jour |
| 19 | Porte pilote : l'ouvrir d'un clic, la fermer | `vue REGARD_GAUCHE` | elle s'ouvre avec son cadre ; la bouche d'air suit ; aucun jour une fois fermée |
| 20 | Masque du pilote (paroi de droite, `SIE_023_01`) : clic, puis clic sur la coupelle vide | `pose -0.10 0.55 -4.50 -0.481 0.69 -4.932 45` | le masque disparaît de sa coupelle, puis revient |
| 21 | Trappe du plancher : verrou, trappe, tirette, pompe | `pose 0.15 0.40 -4.70 0.00 -0.42 -4.07 45` | la trappe se lève, recule et se pose à plat ; tirette et levier répondent |
| 22 | Volant : tirer le manche ; palonnier gauche | `vue PILOTE_VFR` | la colonne vient vers le pilote ; les pédales gauches avancent, les droites reculent |
| 23 | Pare-soleil et poignées de siège, à la souris | `vue PILOTE_VFR`, puis la pose du n° 11 | le mouvement suit la souris ; le pare-soleil **descend** devant la vitre (signe corrigé à 9 h 43), il ne monte pas dans le plafond |
| 24 | Accoudoirs relevés : un disjoncteur juste derrière (`DIS_038`, `DIS_047` ou `DIS_056`) | `pose 0.32 0.566 -4.72 -0.40 -0.10 -4.50 55` | le disjoncteur sort ; l'accoudoir ne bouge pas. Remettre le disjoncteur |

## D. Courant et départ
| N° | Geste | Caméra | Attendu |
|---|---|---|---|
| 25 ■ | Barre de coupure levée, SOURCE sur BATT | `vue INSTRUMENT_PLAFOND_MOTEUR` | les écrans démarrent, trois voyants verts du train |
| 26 | TEST tenu | `vue INSTRUMENT_PLAFOND_FEUX` | tous les voyants s'allument, le volant tremble |
| 27 ■ | **Panneau gauche, porte pilote fermée.** Un par un, survoler puis cliquer : DISPLAY BACKUP `GAU_001`, BARO `GAU_002`, SEATS HTRS `GAU_003`, CB LIGHT `GAU_012`, HOURMETER `GAU_014`, MICRO/MASK `GAU_016`, ICE LIGHT `GAU_018`, DE ICE `GAU_019`, INERT SEP `GAU_020`, AIRFRAME `GAU_021`, PROP `GAU_022`, WINDSHIELD `GAU_023`, PITOT `GAU_024`, bouche d'air `GAU_034`, ANCILL. `GAU_038` et son cache `GAU_039` | `pose 0.28 0.48 -4.65 0.55 0.18 -4.05 55`, puis `vue PILOTE_VFR` | chacune donne **sa** bulle et répond ; **la porte ne s'ouvre jamais**. Le calcul dit que la boîte de clic de la porte couvre 16 commandes (comportements) ; j'en retrouve 14 depuis l'œil du pilote : toutes celles de la liste sauf `GAU_016` et `GAU_024`. Sept avaient pourtant répondu le 24/12. Noter lesquelles échouent, et depuis quelle vue |
| 28 | Batterie seule : SOURCE sur OFF, puis BATT | `vue INSTRUMENT_PLAFOND_MOTEUR` | un cran par clic ; les écrans s'éteignent, puis reviennent |
| 29 | Batterie seule : cache levé, ESS BUS TIE (`DIS_001`) sur EMER, puis NORM | `vue INSTRUMENT_DISJONCTEURS` | il ne reste que les équipements essentiels ; tout revient |
| 30 | Disjoncteur CABIN (`DIS_060`) tiré, puis renfoncé ; CABIN allumé avant | `vue INSTRUMENT_DISJONCTEURS` | il sort, la bulle change, les plafonniers s'éteignent puis se rallument |
| 31 ■ | Départ d'après la liste du manuel | `vue INSTRUMENT_PLAFOND_MOTEUR` | allumage vers 17 % de Ng, démarreur coupé vers 47 %, ralenti en une demi-minute |
| 32 | **Réservoir automatique** : moteur tournant au sol, au moins 5 gallons de chaque côté, FUEL SEL (`SUP_018`) sur MAN puis sur AUTO, chronomètre au dernier clic, ne plus rien toucher | `vue INSTRUMENT_PLAFOND_MOTEUR`, puis `vue INSTRUMENT_ECRAN_CENTRAL` | AUTO en bleu ; le sélecteur change de côté après **75 secondes**, puis encore 75 secondes plus tard. À lire aussi : `L:1:TBM960_SELECTEUR` (0 ou 1) et `L:1:TBM960_FUEL_T` (compte de 0 à 75). En vol, c'est 5 minutes |
| 33 | Cache rouge levé (son bord), ENGINE MODE sur OFF ; cache toujours levé, IGNITION sur ON puis AUTO | `vue INSTRUMENT_PLAFOND_MOTEUR` | l'interrupteur bouge, pas le cache ; le moteur s'arrête ; l'inscription d'IGNITION change |
| 34 | Moteur arrêté : TO/GA (`CON_003`), puis AT DISC (`CON_004`) | `vue INSTRUMENT_PYLONE` | chaque bouton s'enfonce et revient ; TO/GA doit appeler le mode décollage (jamais vu en jeu) |
| 35 | Barre de coupure baissée, puis levée ; remettre SOURCE et GENERATOR, refaire le départ | `vue INSTRUMENT_PLAFOND_MOTEUR` | tout s'éteint ; SOURCE et GENERATOR reviennent sur OFF et se remettent |
| 36 | GENERATOR sur OFF, puis MAIN ; ensuite SOURCE sur OFF, puis BATT | la même | un cran par clic, la barre de coupure ne bouge pas ; OFF : MAIN GEN, puis LOW VOLTAGE, tension B sous 26 V ; tout revient. SOURCE : les écrans restent allumés |
| 37 | Volets : roulette, puis glisser | `vue INSTRUMENT_PYLONE` | UP, TO, LDG, un cran à la fois ; le levier suit la souris, dans le même sens |
| 38 | Manette : roulette, puis glisser du ralenti vers l'avant ; relâcher, reprendre pour l'inversion | la même | elle suit sans sauter et s'arrête au cran du ralenti |
| 39 | Roue de profondeur : roulette, puis glisser | la même | la roue tourne dans le sens du geste, l'index du trim suit. Si seule la roulette marche ici ou aux deux lignes d'avant, le défaut vient des prises, pas des commandes |
| 40 | Chapeau du volant (`VOL_002`), AP/TRIMS sur ON : clic tenu, glisser vers le haut, relâcher | `pose 0.32 0.45 -4.55 0.32 0.21 -4.15 45` | l'index du trim va vers le piqué ; relâché, le chapeau revient au milieu et le trim s'arrête |
| 41 | Frein de parc serré, puis desserré ; WARNING | `vue INSTRUMENT_TRAIN`, puis `vue PILOTE_VFR` | message rouge et carillon ; WARNING l'arrête ; desserré, le message part |

## E. G3000, moteur tournant
Les trois défauts du 24/12 d'abord.

| N° | Geste | Caméra | Attendu |
|---|---|---|---|
| 42 | Rien, dès « Ready to fly » | `vue PILOTE_VFR` | pas d'« AP » en haut ; route sur **FMS**, magenta ; aucune fausse alarme pendant 25 s |
| 43 | BARO, trois crans vers le haut, puis un appui | `pose 0.30 0.50 -4.62 0.50 0.33 -3.98 45` | calage +0,03 pouce, puis STD. Sinon : écran tactile, Display Status, ligne « Last key » |
| 44 | Disjoncteur MFD (`DIS_059`) tiré 5 s, renfoncé, puis ne rien toucher 20 s | `vue INSTRUMENT_DISJONCTEURS`, puis `vue INSTRUMENT_ECRAN_CENTRAL` | logo GARMIN, puis page d'accueil jusqu'à l'appui sur la douzième touche (`CEN_030_12`) ; les pages d'avant reviennent |
| 45 | AP deux fois, BANK, HDG, ALT SEL d'un cran | `vue INSTRUMENT_PILOTE_AUTOMATIQUE` | AP vert, puis jaune clignotant cinq secondes ; arc d'inclinaison ; cent pieds par cran |
| 46 | HOMESAFE (`CEN_001`) tenu une seconde, puis débranché | `vue PILOTE_VFR` | un seul déclenchement |
| 47 | Tirer un par un PFD 1, PFD 2, MFD, TOUCH CTRL 1, TOUCH CTRL 2, en remettant chacun | `vue INSTRUMENT_DISJONCTEURS`, puis `vue PILOTE_VFR` | l'écran nommé devient noir, et lui seul |
| 48 | Écran tactile droit : MFD, Checklist, cocher deux lignes | `vue INSTRUMENT_ECRANS_TACTILES` | les lignes passent au vert |
| 49 | HOURMETER (`GAU_014`), puis DISPLAY BACKUP deux fois | `pose 0.30 0.50 -4.62 0.50 0.33 -3.98 45` | six chiffres pendant dix secondes ; la bande moteur passe à gauche, puis revient |
| 50 | Molette de l'instrument de secours (`GAU_008`) | `vue PILOTE_VFR` | un cran = 1 hPa ou 0,01 pouce |
| 51 | Tablette sur la vitre, puis dans son logement ; sa vue rapprochée | `vue INSTRUMENT_TABLETTE` | elle ne traverse rien ; son bouton ouvre toujours sa vue |
| 52 | Display Status | `vue INSTRUMENT_ECRANS_TACTILES` | six lignes vertes, zéro défaut |

## F. De nuit, au parking
Heure 23 h, lieu sans éclairage. Commencer **tout éteint** : c'est le point le plus attendu.

| N° | Geste | Caméra | Attendu |
|---|---|---|---|
| 53 ■ | Toutes les lampes du poste à zéro | `vue REGARD_HAUT`, puis `vue PILOTE_VFR` | **aucun faisceau blanc** ne tombe du plafond. S'il y en a un, lire tout de suite `LIGHT CABIN:3`, `LIGHT POTENTIOMETER:5`, `LIGHT GLARESHIELD:1`, `LIGHT POTENTIOMETER:7` : la cause n'est pas connue |
| 54 | PANEL de zéro à fond | `vue PILOTE_VFR` | inscriptions lisibles, sans éblouir. Calcul : 4 à 6 cd/m² la nuit. **Si elles sont trop faibles**, monter le plancher d'`AMBIANCE` (comportements), pas la matière. À fond vers la gauche : tout s'éteint, sauf les écrans |
| 55 | Plaque d'immatriculation, PANEL à fond, puis plafonnier pilote | `pose 0.09 0.56 -4.32 0.002 0.518 -3.997 18` | la page du jeu n'éclaire pas ce texte : avec PANEL seul, il doit rester sombre à côté des autres inscriptions. Noter s'il se lit au plafonnier ; sinon il faudra une petite lampe |
| 56 | Plafonnier pilote (CABIN), puis CB LIGHT | `vue PILOTE_VFR`, puis `vue INSTRUMENT_DISJONCTEURS` | volant et genoux éclairés, appuie-tête pas blanc ; puis les disjoncteurs seuls |
| 57 | Éclairage de secours (`SUP_027`), tourner la tête d'un projecteur (`SUP_024`) | `pose 0.05 0.30 -4.60 0.00 0.84 -4.95 60` | la planche s'éclaire, la tache suit la tête |
| 58 | Tablette, Brightness à 70 % | `vue PILOTE_VFR` | un peu moins claire que l'écran pilote |
| 59 | Barre de coupure baissée | `vue PILOTE_VFR` | tout s'éteint ; ACCESS reste trois minutes |
| 60 | **Gardé d'un vol à l'autre** : PANEL à mi-course, TEMP tourné vers CHAUD, finir le vol normalement, en recharger un autre | `vue PILOTE_VFR` | PANEL et TEMP sont où on les a laissés. Vaut aussi pour l'oxygène dépensé et la pile de l'instrument de secours (`L:1:TBM960_OXY_CONSO`, `L:1:TBM960_MD302_PILE`). Un plantage du jeu ne garde rien |

## G. Vol court, de jour
| N° | Geste | Caméra | Attendu |
|---|---|---|---|
| 61 | Montée, HDG, NAV, ALT, VS, FLC, LVL | `vue PILOTE_VFR` | chaque mode s'engage ; AP/TRIMS sur OFF le refuse |
| 62 | Disjoncteur LDG GEAR (`DIS_007`) tiré, levier sur DN, tirette, pomper | `vue INSTRUMENT_DISJONCTEURS`, `vue INSTRUMENT_TRAIN`, puis la pose du n° 21 | trois vertes. Sinon, noter : le jeu n'accepte peut-être pas cette commande |
| 63 | 20 000 ft, BLEED sur AUTO, puis OFF | `vue PILOTE_VFR` | cabine vers 5 600 ft ; sur OFF, elle monte et les alarmes viennent |
| 64 | Nuage, moins de 0 °C, DE ICE sur AUTO | `vue PILOTE_VFR` | ICE DETECTED, puis tout se met en marche en bleu |
| 65 | Vol commencé en croisière, pilote automatique engagé | `vue PILOTE_VFR` | il reste engagé |

## H. Mesures à noter
| N° | Quoi | Comment |
|---|---|---|
| 66 | Images par seconde, copie 4 et 0.7.0 | même parking, même heure, même météo, `vue PILOTE_VFR`, 30 s chacune |
| 67 | Mémoire et appels de dessin | analyseur du SimObject, mode développeur. Calcul : environ 970 Mo si toutes les images étaient affichées en entier ; le jeu en charge moins au réglage du joueur |

**Déjà vus le 24/12, inutile de les refaire sauf doute** : liste au début du ch. 5 de `comportements/LISEZMOI.md` et de `g3000/A_ESSAYER.md`.
**Pas dans cette séance** : protections de vol, vitesses V, TAWS, poignée et verrous de la porte refaite.
