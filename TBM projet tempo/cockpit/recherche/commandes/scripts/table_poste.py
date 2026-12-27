# Table des commandes et temoins du poste (partie 1) : panneau superieur, plafond, tableaux gauche, central, droit, console
# Une ligne = un element. Appel : e(panneau, repere, figure, gravure, genre, positions, repos, mouvement, sens, fonction, lumiere, pages, source, ...)
from vocabulaire import *

T = Table()
e = T.ajoute

# ---------------------------------------------------------------- 1. PANNEAU SUPERIEUR ET PLAFOND
T.zone = "1. Panneau supérieur et plafond"
P = "TEST (poussoir seul, à gauche du bandeau)"
e(P, "12", "7.3.2", "TEST", POUS, ["relâché", "pressé"], "relâché", ENF, "presser, retour seul",
  "Essaie les voyants et les alarmes : rétroéclairage du panneau du pilote automatique, MASTER WARNING, MASTER CAUTION, leds DE ICE SYSTEM, ENGINE / FUEL et ECS, DUMP, MICRO/MASK, GND FEATHER, HomeSafe, vibreur de manche, détection incendie (option), alarme vocale de décrochage, DISPLAY BACKUP, LVL ; après modification, aussi les leds SEATS HTRS MASTER et CB LIGHT.",
  "allume tous les voyants cités ; fait vibrer le manche", [618, 625, 626, 331, 868], "D", note="La figure 7.3.2 ne porte aucune gravure ; le nom vient du texte.")

P = "EXT LIGHTS"; F = "7.9.7"
e(P, "1", F, "LDG / TAXI / OFF", ROTA, ["LDG (haut gauche)", "TAXI (gauche)", "OFF (bas gauche)"], "OFF", ROT, "trois crans ; index dessiné à 222° (0° en haut, sens horaire) sur OFF",
  "Phares : LDG = atterrissage, TAXI = roulage, dans le bord d'attaque des ailettes.", "phares extérieurs", [811, 812, 808, 327], "D ; angle M ±5°", pos=(23.0, 46.7), taille="Ø 27,4 pt")
e(P, "2", F, "PULSE (ON / OFF)", PLAT2, ["ON (haut)", "OFF (bas)"], "OFF", BAS, "bascule plate, appuyer en haut ou en bas",
  "Fait clignoter les phares d'atterrissage (Pulselite).", "phares extérieurs", [811, 812, 808], "D", pos=(57.1, 45.4), taille="20 × 30 pt", option="si installé")
e(P, "3", F, "NAV (ON / OFF)", PLAT2, ["ON (haut)", "OFF (bas)"], "OFF", BAS, "bascule plate", "Feux de navigation : deux ailettes et cône de queue.", "3 feux extérieurs", [811, 812, 808], "D", pos=(71.6, 45.4), taille="20 × 30 pt")
e(P, "4", F, "STROBE (ON / OFF)", PLAT2, ["ON (haut)", "OFF (bas)"], "OFF", BAS, "bascule plate", "Feux à éclats : deux ailettes et cône de queue. Mis sur ON juste avant le démarrage.", "3 feux extérieurs", [811, 812, 808, 334], "D", pos=(86.2, 45.4), taille="20 × 30 pt")

P = "INT LIGHTS"; F = "7.9.9 (7.9.8 avant modif.)"
e(P, "1", F, "PANEL", ROTC, ["butée gauche = éteint", "plage continue"], "à fond à gauche", ROT, "rhéostat ; index dessiné à 221° ; coin noir épais en bas à gauche, qui s'amincit vers le haut",
  "Rétroéclairage des panneaux et led de la console.", "gravures des panneaux, led de la console", [813, 819, 820, 328], "D ; angle M ±5°", pos=(25.7, 45.3), taille="Ø 26 pt",
  note="Le manuel dit « tourné à fond à gauche » puis « toutes lumières éteintes » (328). Il ne dit pas si la lumière croît ou décroît en tournant à droite ; le dessin du coin (épais à gauche) laisse un doute.")
e(P, "2", F, "CABIN (ON / OFF)", PLAT2, ["ON (haut)", "OFF (bas)"], "OFF", BAS, "bascule plate", "Autorise ou coupe les liseuses des passagers.", "liseuses de cabine", [813, 819, 820, 327], "D", pos=(69.4, 45.6), taille="case de 26,5 pt")
e(P, "3", F, "ACCESS (ON / OFF)", PLAT2, ["ON (haut)", "OFF (bas)"], "OFF", BAS, "bascule plate", "Éclairage d'accès : 2 spots cabine et poste, 2 spots de soute. Coupure automatique après 3 min si le crash lever est baissé.", "4 spots d'accès", [813, 819, 820, 327], "D", pos=(86.7, 45.6), taille="case de 26,5 pt",
  note="La clé de figure l'appelle « pushbutton » ; le dessin et la checklist montrent une bascule ON / OFF.")

P = "ELECTRIC POWER"; F = "7.9.2"
e(P, "1", F, "MAIN — GENERATOR RESET", POUS, ["relâché", "pressé"], "relâché", ENF, "presser, retour seul", "Réarme la génératrice principale après un déclenchement.", "", [795, 796, 808], "D", pos=(9.4, 17.5), taille="Ø 15,6 pt")
e(P, "2", F, "ST - BY — GENERATOR RESET", POUS, ["relâché", "pressé"], "relâché", ENF, "presser, retour seul", "Réarme la génératrice de secours.", "", [795, 796, 808, 342], "D", pos=(20.1, 17.8), taille="Ø 15,6 pt")
e(P, "3", F, "(crash lever, sans gravure ; barre à hachures noires et blanches)", LEVIER, ["haut = normal", "bas = tout isolé"], "bas à l'arrêt, haut avant démarrage", TRA, "barre tenue par deux bras qui sortent de deux fentes verticales ; tirer vers le bas",
  "Baissé : isole BATT BUS et met SOURCE et GENERATOR sur OFF. Levé : la batterie alimente l'EPS par BATT BUS, l'enregistreur LDR démarre.", "", [795, 796, 792, 797, 808, 813, 874], "D", pos=(62.0, 8.8), taille="barre de 29,7 à 94,3 % de la largeur ; fentes = 44 % de la hauteur du cadre [M]",
  seul="", note="Il pousse les deux gros basculeurs SOURCE et GENERATOR : les trois pièces doivent bouger ensemble.")
e(P, "4", F, "SOURCE (GPU / BATT / OFF)", LEV3, ["GPU (haut)", "BATT (milieu)", "OFF (bas)"], "OFF", BAS, "gros levier à boule", "Choisit la source de la barre principale : groupe de parc, batterie ou rien. OFF puis BATT réarme la batterie.", "CAS BAT OFF, GPU DOOR", [795, 796, 797, 798, 808, 330], "D", pos=(50.0, 46.6), taille="embase 28,2 × 27,8 pt", seul="ramené sur OFF par le crash lever")
e(P, "5", F, "GENERATOR (ST - BY / MAIN / OFF)", LEV3, ["ST - BY (haut, tirer pour déverrouiller)", "MAIN (milieu)", "OFF (bas)"], "OFF ; MAIN avant démarrage", BAS, "gros levier à boule, tiré pour passer sur ST - BY", "Choisit la génératrice : principale ou de secours.", "CAS MAIN GEN", [795, 796, 797, 341, 342], "D", pos=(74.8, 46.2), taille="embase 28,2 × 27,8 pt", seul="ramené sur OFF par le crash lever")

P = "ENGINE / FUEL"; F = "7.6.8"
e(P, "—", F, "ENGINE MODE (RUN / OFF)", LEV2, ["RUN (haut)", "OFF (bas)"], "OFF, gardé", BAS, "levier sous garde", "Autorise le moteur : RUN avant démarrage ; OFF arrête le moteur, aussi pendant un démarrage.", "", [755, 756, 757, 758, 759, 334], "D", pos=(11.3, 41.0), taille="33 × 12 pt", note="Propre au 960 (FADEC) : le couple RUN + STARTER remplace l'ancien démarrage à la manette.")
e(P, "—", F, "(garde d'ENGINE MODE)", GARDE, ["fermée", "ouverte"], "fermée, sur RUN comme sur OFF", PIV, "relever pour libérer le levier", "Protège ENGINE MODE.", "", [756, 759, 334], "D", pos=(11.3, 39.0), taille="28,1 × 66 pt")
e(P, "—", F, "IGNITION (AUTO/ON)", POUSL, ["AUTO", "ON"], "AUTO", ENF, "un appui change d'état", "AUTO : le FADEC commande l'allumage. ON : allumage continu.", "anneau bleu = AUTO, vert = ON ; CAS IGNITION", [756, 759, 334, 337], "D", pos=(25.7, 42.8), taille="Ø 20,3 pt, centre Ø 14,2 pt")
e(P, "1", "7.8.2", "AUX BP (AUTO / ON / OFF)", LEV3, ["AUTO (haut)", "ON (milieu)", "OFF (bas)"], "OFF ; AUTO avant démarrage", BAS, "petit levier sur embase hexagonale", "Pompe de gavage électrique.", "CAS AUX BP ON", [779, 780, 334, 307], "D", pos=(44.2, 42.4), taille="embase 33 × 29 pt")
e(P, "2", "7.8.2", "FUEL SEL (AUTO/MAN)", POUSL, ["AUTO", "MAN"], "MAN ; AUTO après démarrage", ENF, "un appui change d'état", "AUTO : le séquenceur change de réservoir et tourne lui-même le FUEL TANK SELECTOR.", "anneau bleu = AUTO, vert = MAN ; CAS AUTO SEL", [779, 780, 783, 331, 341], "D", pos=(58.3, 42.5), taille="Ø 20,3 pt, centre Ø 14,2 pt")
e(P, "3", "7.8.2", "SHIFT", POUS, ["relâché", "pressé"], "relâché", ENF, "presser, retour seul", "Fait changer de réservoir ; à l'essai, le sélecteur de la console tourne.", "", [779, 780, 783, 224, 341], "D", pos=(70.0, 42.5), taille="Ø 20,3 pt, centre Ø 14,2 pt")
e(P, "—", F, "STARTER (ON/ABORT / OFF)", LEVR, ["ON/ABORT (haut, à ressort)", "OFF (bas)"], "OFF", BAS, "monostable : revient seul sur OFF", "ON 2 s puis relâcher : le FADEC démarre le moteur. Un second appui interrompt le démarrage. Maintenu sur ON : ventilation sèche, 30 s au plus.", "CAS STARTER, ABORTING START", [756, 757, 758, 759, 334, 337, 338], "D", pos=(88.8, 42.9), taille="embase 33 × 29 pt", seul="ressort de rappel vers OFF")

P = "AP/TRIMS"
e(P, "7", "7.3.2", "AP/TRIMS (ON / AP OFF / OFF)", LEV3, ["ON (haut)", "AP OFF (milieu)", "OFF (bas)"], "OFF ; ON après démarrage", BAS, "petit levier sur embase hexagonale, dessiné vers le bas", "ON : pilote automatique, lacet, automanette et trims électriques. AP OFF : trim de tangage à la main seulement, les deux autres restent électriques. OFF : tout coupé.", "", [162, 163, 339, 341, 625, 626], "D ; ordre haut-milieu-bas E", note="Les trois positions sont citées par les procédures. Leur ordre vient du TBM 930 (forum) et du dessin, levier en bas = OFF au repos.")
P = "ELT"
e(P, "6", "7.3.2", "ELT (ON / ARM/OFF)", PLAT2, ["ON", "ARM/OFF"], "ARM/OFF", BAS, "bascule entre deux joues fixes, dans un cadre", "Télécommande de la balise ARTEX 1000. ON : émission. ARM/OFF : armée, déclenchement au choc.", "", [625, 626, 873, 874], "D ; sens haut-bas non dessiné")
e(P, "6", "7.3.2", "(voyant de l'ELT)", VOY, ["éteint", "clignote", "allumé 1 s"], "éteint", FIX, "", "Dit que la balise émet ; au réarmement il s'allume environ 1 s puis s'éteint.", "rouge", [873, 874], "D")

P = "Plafond du poste"
e(P, "1", "7.3.2", "(projecteur de secours gauche)", LAMPE, ["éteint", "allumé, gradué"], "éteint", ROT, "tête orientable", "Éclaire la planche si l'éclairage normal est perdu.", "blanc, réglé par la molette de secours", [625, 626, 814], "D")
e(P, "3", "7.3.2", "(projecteur de secours droit)", LAMPE, ["éteint", "allumé, gradué"], "éteint", ROT, "tête orientable", "Même rôle, côté droit.", "blanc, réglé par la molette de secours", [625, 626, 814], "D")
e(P, "2", "7.3.2", "(haut-parleur du GMA)", HP, [], "", FIX, "", "Alarmes vocales et radio.", "", [621, 622, 625, 626], "D", nb=2)
e(P, "4", "7.3.2", "(molette d'éclairage de secours)", MOL, ["OFF", "mini", "maxi"], "OFF", ROT, "tourner vers l'avant : OFF, puis mini, puis maxi", "Allume et règle les deux projecteurs de secours. Barre BATT BUS.", "2 projecteurs de secours", [622, 625, 626, 814], "D", note="Protégée par « PANEL EMER » selon la page 622, mais le panneau est gravé « EMER LIGHT ».")
e(P, "13", "7.3.2", "(plafonnier gauche)", LAMPE, ["éteint", "gradué"], "éteint", FIX, "toucher la lampe", "Éclaire la place pilote.", "blanc, gradable au toucher", [625, 626, 813], "D")
e(P, "5", "7.3.2", "(plafonnier droit)", LAMPE, ["éteint", "gradué"], "éteint", FIX, "toucher la lampe", "Éclaire la place droite.", "blanc, gradable au toucher", [625, 626, 813], "D")
e(P, "—", "", "(bouches d'air orientables du plafond)", BOUCHE, ["ouverte", "fermée", "orientée"], "", ROT, "orientables et réglables", "Air frais du circuit de climatisation.", "", [833], "D ; nombre non donné", note="Comptées pour 1 faute de nombre dans le manuel.")
e(P, "—", "", "(tubes d'éclairage de la casquette)", LAMPE, ["éteint", "allumé"], "éteint", FIX, "", "Cités une fois : « visor lighting tubes ».", "blanc [E]", [814], "D ; ni figure ni commande")
e(P, "—", "", "(pare-soleil)", MOB, ["relevé", "baissé"], "relevé", PIV, "", "Cités une fois : à relever au parking au soleil.", "", [898], "D ; ni figure ni nombre", nb=2, note="Deux pièces : estimation.")

P = "Oxygène (deux plaques au plafond, à droite de l'axe)"; F = "7.11.1"
e(P, "3", F, "PASSENGER OXYGEN (STBY / DEPLOY)", LEV2, ["STBY (haut)", "DEPLOY (bas)"], "STBY", BAS, "levier rond", "DEPLOY : ouvre les boîtiers et sort les 4 masques des passagers, si OXYGEN est sur ON.", "", [840, 841, 842, 843, 844, 327], "D", note="Toujours remettre STBY avant de passer OXYGEN sur ON.")
e(P, "3", F, "(garde de PASSENGER OXYGEN)", GARDE, ["fermée", "ouverte"], "fermée", PIV, "relever", "Protège PASSENGER OXYGEN.", "", [841], "D ; citée par le texte, non dessinée")
e(P, "2", F, "OXYGEN (OFF / ON)", LEV2, ["OFF (haut)", "ON (bas)"], "OFF à l'arrêt, ON avant démarrage", BAS, "levier rond ; attention, ON est en bas", "Ouvre l'oxygène aux masques de l'équipage et arme la sortie automatique des masques passagers (cabine à 13 000-14 000 ft).", "", [840, 841, 843, 844, 327, 307], "D")

# ---------------------------------------------------------------- 2. TABLEAU GAUCHE
T.zone = "2. Tableau gauche"
P = "Panneau latéral gauche"; F = "7.3.18 et 7.3.6"
e(P, "3", F, "DISPLAY BACKUP", POUSL, ["mode normal", "mode composite"], "normal", ENF, "un appui change d'état", "Ramène les paramètres moteur et le CAS sur le PFD 1.", "bouton rond rouge, rétroéclairé", [639, 640, 672, 334, 342, 169, 267], "D", pos=(70.4, 24.2), taille="Ø 21,5 pt")
e(P, "2", F, "BARO — PUSH STD", ROTP, ["rotation continue", "poussé = STD"], "", ROT, "tourner ; pousser pour STD", "Calage altimétrique du pilote.", "", [639, 640, 672, 619], "D", planche=APRES, pos=(61.6, 43.7), taille="Ø 19,2 pt")
e(P, "1", F, "SEATS HTRS MASTER (OFF / ON)", POUSL, ["OFF", "ON"], "OFF", ENF, "un appui change d'état", "Autorise le chauffage de tous les sièges. Marche seulement sur groupe de parc ou génératrice principale.", "anneau blanc = OFF, vert = ON", [639, 640, 671, 672, 674, 328], "D", planche=APRES, pos=(50.1, 88.0), taille="Ø 12,5 pt")
e(P, "1", "7.3.17 et 7.3.3", "SEATS HTRS MASTER (ON / OFF)", LEV2, ["ON (haut)", "OFF (bas)"], "OFF", BAS, "petit levier", "Autorise le chauffage de tous les sièges.", "", [627, 628, 667, 668, 674, 328], "D", planche=AVANT)

P = "Alarmes générales"; F = "7.3.11 et 7.3.6"
e(P, "4", F, "MASTER WARNING", POUSL, ["relâché", "pressé"], "éteint", ENF, "presser pour acquitter", "Acquitte les messages rouges, arrête leurs carillons, réarme GEAR UNSAFE.", "rouge clignotant", [620, 639, 640, 654, 211], "D")
e(P, "4", F, "MASTER CAUTION", POUSL, ["relâché", "pressé"], "éteint", ENF, "presser pour acquitter", "Acquitte les messages ambre ; fait taire l'alarme vocale de train.", "ambre", [620, 622, 639, 640, 654, 727], "D")

P = "MD302 (instrument de secours)"
e(P, "5", "7.3.6", "(deux écrans)", ECRAN, ["assiette et cap", "altitude et vitesse"], "allumé avec ESS BUS 2", FIX, "", "Un écran : assiette et cap magnétique ; l'autre : altitude et vitesse. Pile interne ; s'éteint seul 60 s après la coupure.", "2 écrans LCD", [639, 640, 861, 376, 852], "D", nb=2)
e(P, "5", "7.3.6", "(molette du MD302)", ROTP, ["rotation crantée", "appui bref", "appui long"], "", ROT, "16 crans par tour ; pousser", "Calage, luminosité (appui bref), menu ou arrêt (appui de 2 s).", "", [640, 376], "D pour l'existence et l'arrêt ; guide MD302 pour crans et appuis")

P = "PFD 1"
e(P, "6", "7.3.6", "GARMIN (écran)", ECRAN, [], "", FIX, "", "Écran principal gauche.", "écran", [639, 640, 619], "D")
e(P, "6", "7.3.6", "(touches sous l'écran)", TOUCHE, ["relâchée", "pressée"], "relâchée", ENF, "presser", "Fonction affichée au bas de l'écran.", "", [640, 872], "D ; nombre compté sur la figure", nb=12)
e(P, "6", "7.3.6", "(logements de carte)", FENTE, ["vide", "carte en place"], "", FIX, "", "Cartes de données.", "", [640, 644], "M : comptés sur la figure", nb=2)

P = "Bandeau sous le PFD 1"
e(P, "24", "7.3.6 et 7.9.9", "CB LIGHT (OFF / ON)", POUSL, ["OFF", "ON"], "OFF", ENF, "un appui change d'état", "Allume la réglette du panneau de disjoncteurs.", "anneau blanc = OFF, vert = ON [E]", [639, 640, 813, 819, 820, 328], "D", planche=APRES, taille="Ø 19,2 / 17,3 / 13,5 pt")
e(P, "16", "7.3.3 et 7.9.8", "CB LIGHT (ON / OFF)", LEV2, ["ON (haut)", "OFF (bas)"], "OFF", BAS, "petit levier", "Allume la réglette du panneau de disjoncteurs.", "", [627, 628, 815, 816, 328], "D", planche=AVANT)
e(P, "23", "7.3.6", "HOURMETER — DISPLAY", POUS, ["relâché", "pressé"], "relâché", ENF, "presser, retour seul", "Montre l'heure de fonctionnement sur l'afficheur.", "", [639, 640, 619], "D")
e(P, "23", "7.3.6", "HOURMETER (afficheur)", ECRAN, [], "", FIX, "", "Compteur d'heures.", "afficheur", [639, 640], "D")
e(P, "22", "7.3.6 et 7.11.1", "MICRO (MICRO/MASK)", POUSL, ["MICRO", "MASK"], "MICRO, gardé", ENF, "un appui change d'état", "Choisit le micro du casque ou celui du masque à oxygène.", "inscription verte « MICRO »", [639, 640, 841, 843, 844, 178, 331], "D ; aspect de l'état MASK non montré")
e(P, "22", "7.3.6 et 7.11.1", "(volet de MICRO/MASK)", GARDE, ["fermé", "ouvert"], "fermé", PIV, "volet à ressort", "Protège MICRO/MASK.", "", [640, 841, 844, 331], "D")

P = "DE ICE SYSTEM"; F = "7.14.1 à 7.14.3"
e(P, "18-20", F, "ICE LIGHT", POUSL, ["OFF", "ON"], "OFF", ENF, "un appui change d'état", "Projecteur du bord d'attaque de l'aile gauche.", "anneau blanc = OFF, vert = ON", [862, 863, 809, 315, 316], "D", pos=(9.8, 52.6), taille="Ø 12,7 pt")
e(P, "18-20", F, "(touche de mode, sans gravure)", POUSL, ["AUTO", "MAN"], "AUTO", ENF, "un appui change d'état", "AUTO : tout s'allume seul si du givre est détecté. MAN : tout s'allume, puis chaque circuit se commande à part. Retour en AUTO : tout s'éteint.", "« AUTO » bleu en bas, « MAN » vert en haut", [862, 863, 864, 331], "D", pos=(20.9, 52.6), taille="20,9 × 21,4 pt", seul="le mode passe seul en MAN si la carte du panneau tombe en panne", note="Un cadre blanc relie cette touche aux quatre suivantes.")
e(P, "18-20", F, "INERT SEP", POUSL, ["OFF", "ON"], "OFF", ENF, "un appui change d'état", "Séparateur inertiel de l'entrée d'air ; course d'environ 40 s.", "« OFF » blanc en bas ; « ON » bleu en haut à droite (AUTO) ; « ON » vert en haut à gauche (MAN) ; CAS INERT SEP ON, INERT SEP FAIL", [760, 761, 862, 863, 331], "D", pos=(33.3, 52.6), taille="20,9 × 21,4 pt", seul="s'allume avec le mode AUTO")
e(P, "18-20", F, "AIRFRAME DE ICE", POUSL, ["OFF", "ON"], "OFF", ENF, "un appui change d'état", "Boudins de voilure et d'empennages, cycle de 67 s.", "anneau blanc = OFF, bleu = ON en AUTO, vert = ON en MAN, rouge = panne ; CAS AFRM DEICE FAIL", [862, 863, 864], "D", pos=(45.6, 52.6), taille="Ø 12,7 pt", seul="s'allume avec le mode AUTO")
e(P, "18-20", F, "PROP DE ICE", POUSL, ["OFF", "ON"], "OFF", ENF, "un appui change d'état", "Réchauffe les pieds de pales, cycle de 180 s ; 10 s au plus moteur arrêté.", "anneau blanc, bleu, vert ou rouge ; CAS PROP DEICE FAIL, PROP DEICE ON", [862, 863, 864, 865], "D", pos=(57.6, 52.6), taille="Ø 12,7 pt", seul="s'allume avec le mode AUTO")
e(P, "18-20", F, "WIND SHIELD", POUSL, ["OFF", "ON"], "OFF", ENF, "un appui change d'état", "Pare-brise chauffant : coupe à 45 °C, reprend à 30 °C.", "anneau blanc, bleu ou vert ; pas de rouge", [862, 863, 865, 866], "D", pos=(69.6, 52.6), taille="Ø 12,7 pt", seul="s'allume avec le mode AUTO", note="Le texte écrit « WINDSHIELD » en un mot.")
e(P, "18-20", F, "PITOT L/R & STALL HTR", POUSL, ["OFF", "ON"], "OFF au sol, ON en vol", ENF, "un appui change d'état", "Réchauffe les deux pitots et la sonde de décrochage. Hors du mode AUTO/MAN.", "« ON » vert en haut ; aspect OFF non montré ; CAS PITOT NO HT L/R, PITOT HT ON L/R, STALL HEAT ON, STALL NO HEAT", [853, 862, 863, 866, 331], "D", pos=(84.8, 53.3), taille="20,9 × 21,4 pt")

P = "LANDING GEAR"; F = "7.5.1"
e(P, "1", F, "N", VOY, ["éteint", "allumé", "clignote 16 Hz (CHECK DOWN)", "clignote 1 Hz (LIGHT TEST)"], "allumé au sol", FIX, "", "Train avant verrouillé bas.", "vert", [723, 725, 726], "D", pos=(44.8, 16.2), taille="Ø 19,3 pt")
e(P, "1", F, "L", VOY, ["éteint", "allumé", "clignote 16 Hz", "clignote 1 Hz"], "allumé au sol", FIX, "", "Train gauche verrouillé bas.", "vert", [723, 725, 726], "D", pos=(31.3, 28.6), taille="Ø 19,3 pt")
e(P, "1", F, "R", VOY, ["éteint", "allumé", "clignote 16 Hz", "clignote 1 Hz"], "allumé au sol", FIX, "", "Train droit verrouillé bas.", "vert", [723, 725, 726], "D", pos=(58.1, 28.6), taille="Ø 19,3 pt")
e(P, "2", F, "GEAR UNSAFE", VOY, ["éteint", "allumé", "clignote 1 Hz (LIGHT TEST)"], "éteint", FIX, "", "Train ni haut ni bas verrouillé. Réarmé par MASTER WARNING.", "rouge", [723, 725, 726, 211], "D", pos=(44.6, 44.5), taille="64,5 × 19,3 pt")
e(P, "3", F, "UP / DN", LEVIER, ["UP (haut)", "DN (bas)"], "DN", TRA, "tirer, puis déplacer dans la fente ; pommeau en forme de roue", "Rentre ou sort le train. Un contact au sol empêche la rentrée.", "", [722, 725, 726, 727], "D", pos=(76.8, 62.2), taille="pommeau 21,1 × 47,5 pt", note="Si HomeSafe a sorti le train, le levier ne bouge pas : sa position peut être fausse (169, 884).")
e(P, "6", F, "(lampe dans le levier)", VOY, ["éteinte", "clignote"], "éteinte", FIX, "bande verticale au milieu du pommeau", "Clignote pendant que la pompe hydraulique tourne.", "ambre", [723, 725, 726], "D")
e(P, "4", F, "CHECK DOWN", POUS, ["relâché", "pressé"], "relâché", ENF, "presser", "Contre-vérifie le verrouillage par un circuit séparé : les verts clignotent à 16 Hz.", "", [723, 725, 726, 212], "D", pos=(44.2, 68.4), taille="Ø 19,1 pt")
e(P, "5", F, "LIGHT TEST", POUS, ["relâché", "pressé"], "relâché", ENF, "presser", "Essaie toutes les lampes du panneau, qui clignotent à 1 Hz.", "", [723, 725, 726], "D", pos=(44.2, 83.9), taille="Ø 19,1 pt")

P = "PARK BRAKE"
e(P, "8", "7.5.6", "PARK BRAKE (OFF / ON)", ROTA, ["OFF (12 h)", "ON (3 h)"], "ON", ROT, "quart de tour vers la droite ; bouton à barrette, arc noir qui s'épaissit vers ON", "Garde la pression des freins : presser d'abord les pédales, puis tourner.", "CAS PARK BRAKE", [639, 640, 733, 735, 736, 737, 332], "D", pos=(50.2, 79.7), taille="Ø 38,4 pt, barrette 61,7 pt", note="Placé sous l'ouverture ronde de la colonne du volant (Ø 73 % de la largeur du panneau).")

P = "Bas de planche et côté gauche"
e(P, "14", "7.3.6", "(bouche d'air ronde)", BOUCHE, ["ouverte", "fermée"], "", ROT, "réglable", "Air frais, place pilote.", "", [620, 639, 640, 833], "D")
e(P, "9", "7.3.6", "(prise USB, pictogramme)", PRISE, [], "", FIX, "", "Prise de service.", "bande bleue vue sur la figure", [639, 640], "D")
e(P, "10", "7.3.6", "(prise micro-casque de rechange)", PRISE, [], "", FIX, "", "Prise de rechange du pilote.", "", [639, 640], "D")
e(P, "15", "7.3.6", "(plaquette des conditions de vol)", PLAQ, [], "", FIX, "", "Vitesses, masses et limites ; plaquette n° 1, sous la vitre avant gauche.", "", [82, 639, 640], "D")

# ---------------------------------------------------------------- 3. TABLEAU CENTRAL
T.zone = "3. Tableau central"
P = "HomeSafe (bosse au-dessus de la casquette)"
e(P, "5", "7.3.7", "HOMESAFE — PRESS AND HOLD", POUSL, ["relâché", "pressé"], "éteint", ENF, "presser et tenir", "Atterrissage automatique d'urgence. Démarre après 15 s ; annulé par AP/TRIM DISC pressé deux fois ou par la touche AP.", "bouton rond orange ; CAS HOMESAFE RQST", [643, 644, 655, 168, 169, 882, 883], "D ; durée d'appui non donnée")
P = "Haut du tableau central"
e(P, "1", "7.3.7", "LVL", POUSL, ["relâché", "pressé"], "éteint", ENF, "presser", "Met l'avion à plat (mode Level). Au bout de 2 min, déclenche HomeSafe.", "touche carrée à inscription lumineuse", [643, 644, 169, 882], "D", planche=APRES, note="À gauche de l'AFCS, sous le micro LDR.")
e(P, "4", "7.3.4", "LVL", POUSL, ["relâché", "pressé"], "éteint", ENF, "presser", "Même rôle.", "touche à inscription lumineuse", [631, 632], "D", planche=AVANT, note="Au-dessus de l'AFCS.")
e(P, "1", "7.3.4", "BARO — PUSH STD", ROTP, ["rotation continue", "poussé = STD"], "", ROT, "tourner ; pousser pour STD", "Calage altimétrique du pilote.", "", [631, 632, 619], "D", planche=AVANT, note="À gauche de l'AFCS.")
e(P, "2", "7.3.7", "(micro de l'enregistreur LDR)", HP, [], "", FIX, "", "Micro d'ambiance ; petite grille de trous.", "", [643, 644, 874], "D")
e(P, "4", "7.3.7", "(plaque d'immatriculation)", PLAQ, [], "", FIX, "", "Immatriculation, centrée au-dessus de l'AFCS.", "", [643, 644], "D", planche=APRES)
e(P, "6", "7.3.4", "(plaque d'immatriculation)", PLAQ, [], "", FIX, "", "Immatriculation, à droite.", "", [631, 632], "D", planche=AVANT)

P = "AFCS (commande du pilote automatique)"; F = "7.3.7 et 7.3.4"
G = "guide Garmin G1000 TBM 850/900 pour le rôle"
for g, pos, fonc in (("HDG", (7.3, 12), "Mode cap."), ("APR", (14.1, 12), "Mode approche."), ("NAV", (21.5, 12), "Mode navigation."), ("FD", (29.8, 12), "Directeur de vol."),
                     ("AP", (36.6, 12), "Engage ou coupe le pilote automatique ; coupe HomeSafe quand il a pris la main (883)."), ("YD", (43.6, 12), "Amortisseur de lacet."),
                     ("ALT", (51.6, 12), "Tient l'altitude."), ("VS", (59.7, 12), "Vitesse verticale."), ("FLC", (83.9, 12), "Changement de niveau à vitesse tenue."),
                     ("AT", (40.1, 45), "Arme, engage ou coupe l'automanette (767)."), ("BC", (14.1, 79), "Radiophare arrière."), ("BANK", (29.8, 79), "Limite l'inclinaison."),
                     ("XFR", (40.1, 79), "Donne la main au PFD de gauche ou de droite (263)."), ("VNV", (59.7, 79), "Navigation verticale.")):
    e(P, "3", F, g, TOUCHE, ["relâchée", "pressée"], "relâchée", ENF, "presser",
      fonc, "gravure éclairée" + (" dans un cadre" if g in ("AP", "YD", "AT") else " et barre sous la gravure"), [643, 644, 631, 632] + ({"AP": [883], "AT": [767, 162], "XFR": [263], "FLC": [769, 773, 775], "VS": [773, 775], "ALT": [775]}.get(g, [])), "D pour la gravure ; " + G, pos=pos)
for g, pos, fonc in (("HDG — PUSH SYNC", (7.0, 54), "Cap choisi ; poussé, recale sur le cap actuel."), ("CRS1 — PUSH DIR", (21.2, 54), "Route du PFD 1 ; poussé, recentre."),
                     ("ALT SEL — PUSH SYNC", (51.6, 54), "Altitude choisie ; poussé, recale."), ("SPD — PUSH IAS-MACH", (76.5, 48), "Vitesse choisie ; poussé, passe d'IAS à Mach."),
                     ("CRS2 — PUSH DIR", (92.4, 54), "Route du PFD 2 ; poussé, recentre.")):
    e(P, "3", F, g, ROTP, ["rotation continue", "poussé"], "", ROT, "tourner ; pousser", fonc, "", [643, 644, 631, 632], "D pour la gravure ; " + G, pos=pos)
e(P, "3", F, "FMS / MAN (couronne de SPD)", ROTA, ["FMS (gauche)", "MAN (droite)"], "FMS sur la figure", ROT, "couronne à index autour de SPD", "Vitesse tenue par le FMS ou à la main.", "", [632, 644, 766, 366], "D", pos=(76.5, 48))
e(P, "3", F, "DN / UP (molette)", MOL, ["DN (haut)", "UP (bas)"], "", ROT, "molette verticale dans une fenêtre cadrée", "Règle la vitesse verticale ou l'assiette.", "", [632, 644], "D pour la gravure ; " + G, pos=(66.6, 45))

P = "MFD"
e(P, "6", "7.3.7", "GARMIN (écran)", ECRAN, [], "", FIX, "", "Écran central : moteur, CAS, carte, systèmes.", "écran", [643, 644, 619], "D")
e(P, "6", "7.3.7", "(touches sous l'écran)", TOUCHE, ["relâchée", "pressée"], "relâchée", ENF, "presser", "Fonction affichée au bas de l'écran.", "", [644, 872], "D ; nombre compté sur la figure", nb=12)
e(P, "6", "7.3.7", "(logements de carte)", FENTE, ["vide", "carte en place"], "", FIX, "", "Cartes de données.", "", [644], "M : comptés sur la figure", nb=2)
for c, quoi in (("gauche", "Menus du MFD sur la figure."), ("droit", "Radio et navigation sur la figure.")):
    P = "Contrôleur tactile " + c
    e(P, "7", "7.3.7 et 7.15.1", "(écran tactile)", ECRANT, [], "", FIX, "toucher", quoi + " Porte aussi Engine Crank, LFE, radar, audio.", "écran", [643, 644, 871, 872, 337, 345, 869], "D")
    e(P, "7", "7.3.7 et 7.15.1", "(gros bouton du haut, double)", ROTD, ["petit bouton", "grand bouton", "poussé"], "", ROT, "deux boutons concentriques ; pousser", "Rôle affiché à côté : fréquence COM1 (pousser = 1-2, tenir = échange) ou réglage du radar.", "", [644, 652, 872], "D")
    e(P, "7", "7.3.7 et 7.15.1", "PFD / MFD / NAV COM (touches de bord)", TOUCHE, ["relâchée", "pressée"], "relâchée", ENF, "presser", "Choisit l'écran commandé ; le nom est affiché à côté, sur l'écran tactile.", "trait blanc sur chaque touche", [632, 644, 872], "D", nb=3)
    e(P, "7", "7.3.7 et 7.15.1", "(bouton du bas)", ROTP, ["rotation", "poussé", "incliné [E]"], "", ROT, "tourner ; pousser", "Rôle affiché à côté : échelle de carte (pousser = déplacer) ou volume COM1 (pousser = silencieux).", "", [644, 652, 872], "D")

P = "PRESSURIZATION"; F = "7.10.4"
e(P, "6", F, "DUMP", POUSL, ["NORM", "pressé = vidange"], "NORM, gardé", ENF, "presser sous la garde", "Ouvre la vanne de régulation et dépressurise la cabine ; bloqué au-dessus de 14 300 ft cabine.", "inscription « NORM » ; aspect pressé non montré", [831, 832, 837, 838, 135, 331], "D", pos=(28.5, 24.7), taille="31,4 × 36 pt")
e(P, "6", F, "(garde de DUMP)", GARDE, ["fermée", "ouverte"], "fermée", PIV, "garde rouge à ressort, charnière en haut", "Protège DUMP.", "", [832, 838, 644], "D")
e(P, "1", F, "BLEED (AUTO / OFF/RST)", LEV2, ["AUTO (haut)", "OFF/RST (bas)"], "OFF/RST", BAS, "gros levier ; cran de blocage entre les deux positions", "Prélèvement d'air moteur, donc pressurisation et chauffage. OFF/RST puis AUTO réarme.", "CAS PRESSU OFF", [829, 830, 831, 837, 838, 331], "D", pos=(77.4, 27.0), taille="tête Ø 16,4 pt")
P = "ECS"
e(P, "5", F, "FAN (OFF / AUTO / 4 vitesses)", ROTA, ["OFF (180°)", "AUTO (249°)", "vitesse 1 (304°)", "vitesse 2 (358°)", "vitesse 3 (51°)", "vitesse 4 (120°)"], "OFF", ROT, "six positions ; sens horaire depuis OFF ; quatre hélices de plus en plus grosses", "Ventilation. OFF coupe aussi la climatisation et le panneau de cabine.", "la cabine affiche « PILOT IN CONTROL » sur OFF", [833, 837, 838, 331], "D ; angles M ±3°", pos=(29.1, 61.3), taille="Ø 21,5 pt")
e(P, "2", F, "TEMP", ROTC, ["froid (228°)", "chaud (135°)"], "", ROT, "course continue par le haut", "Température voulue au poste.", "", [829, 833, 837, 838, 245, 246, 342], "D ; angles M ±3°", pos=(72.7, 61.3), taille="Ø 21,5 pt", note="Arc bleu épais à gauche, arc rouge épais à droite ; 12 h et « Max warm » sont cités.")
e(P, "4", F, "CABIN CTRL", POUSL, ["cabine libre", "poste maître"], "", ENF, "un appui change d'état", "Impose les réglages du poste à la cabine.", "voyant dans le bouton ; couleur non donnée", [834, 837, 838], "D", pos=(30.0, 87.9), taille="Ø 15,6 pt, centre Ø 10,9 pt")
e(P, "3", F, "(désembuage, pictogramme de pare-brise)", POUSL, ["OFF", "ON"], "OFF", ENF, "un appui change d'état", "Envoie l'air chaud aux vitres pendant 10 min.", "blanc = OFF ; couleur ON non donnée", [834, 837, 838, 331, 343, 240], "D", pos=(72.9, 87.9), taille="Ø 15,6 pt, centre Ø 10,9 pt", seul="se coupe seul après 10 min", note="Le texte l'appelle DEFOG ; seul un pictogramme est gravé.")

# ---------------------------------------------------------------- 4. TABLEAU DROIT
T.zone = "4. Tableau droit"
P = "PFD 2"
e(P, "1", "7.3.8", "GARMIN (écran)", ECRAN, [], "", FIX, "", "Écran principal droit.", "écran", [647, 648], "D")
e(P, "1", "7.3.8", "(touches sous l'écran)", TOUCHE, ["relâchée", "pressée"], "relâchée", ENF, "presser", "Fonction affichée au bas de l'écran.", "", [648, 872], "D ; nombre compté sur la figure", nb=12)
e(P, "1", "7.3.8", "(logements de carte)", FENTE, ["vide", "carte en place"], "", FIX, "", "Cartes de données.", "", [648], "M : comptés sur la figure", nb=2)
P = "Panneau latéral droit"
e(P, "2", "7.3.8", "DISPLAY BACKUP", POUSL, ["mode normal", "mode composite"], "normal", ENF, "un appui change d'état", "Ramène les paramètres moteur et le CAS sur le PFD 2.", "bouton rond rouge, rétroéclairé", [647, 648, 342], "D")
e(P, "3", "7.3.8", "BARO — PUSH STD", ROTP, ["rotation continue", "poussé = STD"], "", ROT, "tourner ; pousser pour STD", "Calage altimétrique de la place droite.", "", [647, 648], "D")
P = "Bas de planche droit"
e(P, "15", "7.3.8", "ALTERNATE STATIC SOURCE — PULL TO ACTIVATE", TIRE, ["poussé = normal", "tiré = secours"], "poussé", TRA, "bouton rond ; tirer à fond", "Donne la prise statique de secours au seul MD302.", "", [647, 648, 852, 853, 85, 255, 328], "D")
e(P, "14", "7.3.8", "EMERGENCY RAM AIR — PULL TO OPEN", TIRE, ["poussé = fermé, verrouillé", "tiré = ouvert"], "poussé", TRA, "presser le verrou, puis tirer", "Laisse entrer l'air extérieur dans la cabine ; réduire d'abord la pression différentielle.", "", [647, 648, 834, 85, 329], "D", note="Tirette gris clair sous la planche.")
e(P, "14", "7.3.8", "(verrou d'EMERGENCY RAM AIR)", POUS, ["relâché", "pressé"], "relâché", ENF, "presser", "Libère la tirette.", "", [834], "D")
e(P, "12", "7.3.8", "(prises USB, pictogramme)", PRISE, [], "", FIX, "", "Deux prises de service l'une au-dessus de l'autre, dans un cadre.", "", [647, 648], "D", nb=2)
e(P, "11", "7.3.8", "(réglette du panneau de disjoncteurs)", LAMPE, ["éteinte", "allumée"], "éteinte", FIX, "", "Éclaire les disjoncteurs ; commandée par CB LIGHT.", "blanc", [647, 648, 813], "D")
e(P, "8", "7.3.8", "(bouche d'air ronde)", BOUCHE, ["ouverte", "fermée"], "", ROT, "réglable", "Air frais, place droite.", "", [620, 647, 648, 833], "D")
e(P, "—", "7.3.8", "(logement vide en haut à droite)", PLAQ, [], "", FIX, "", "Emplacement des équipements en option.", "", [619, 620, 648], "D")
e(P, "13", "7.3.5", "(Crew music : bouton)", POUS, ["relâché", "pressé"], "relâché", ENF, "", "Musique de l'équipage.", "", [635, 636], "D", planche=AVANT)
e(P, "13", "7.3.5", "(Crew music : prise ronde)", PRISE, [], "", FIX, "", "Entrée de musique.", "", [635, 636], "D", planche=AVANT)

# ---------------------------------------------------------------- 5. CONSOLE CENTRALE
T.zone = "5. Console centrale"
P = "Console"; F = "7.3.9"
e(P, "1", F, "THROTTLE (MAX / IDLE / REV)", LEVIER, ["MAX (avant)", "IDLE", "REV (arrière)"], "IDLE", PIV, "pousser = plus de puissance ; IDLE est une butée, passée en levant la gâchette", "Manette unique : le FADEC règle puissance, hélice et inversion. Au sol, réponse adoucie près d'IDLE ; en vol, réponse droite.", "CAS SET PWR TO IDLE", [651, 652, 745, 746, 747, 748, 83], "D ; part de course M ±3 %", seul="tirée par le servomoteur de l'automanette ; tenue sur IDLE après GND FEATHER", note="Repères gravés des deux côtés. Sur la plaquette n° 6 : IDLE-MAX = 55 % de la course, IDLE-REV = 45 % [M]. Propre au 960 (pas de manette d'hélice ni de mélange).")
e(P, "2", "7.6.3", "(gâchette d'inverseur)", GACH, ["relâchée", "levée"], "relâchée", TRA, "barre sous le pommeau, à lever", "Laisse passer la manette sous IDLE, vers REV.", "", [746, 747, 652], "D")
e(P, "3", "7.6.3", "TO/GA", POUS, ["relâché", "pressé"], "relâché", ENF, "presser", "Mode décollage ou remise des gaz ; automanette en TO si elle est engagée.", "", [747, 652, 774], "D", note="Bout gauche du pommeau.")
e(P, "4", "7.6.3", "AT DISC", POUS, ["relâché", "pressé"], "relâché", ENF, "presser", "Coupe l'automanette et acquitte son alarme.", "", [747, 652, 767, 768], "D", note="Face avant du pommeau.")
e(P, "2", F, "FLAPS (UP / TO / LDG)", LEVIER, ["UP (avant)", "TO", "LDG (arrière)"], "UP", PIV, "grille en zigzag : un écart de côté à chaque cran", "Volets.", "", [651, 652, 83, 332, 727], "D", note="Si HomeSafe a sorti les volets, le levier ne bouge pas (169, 884).")
e(P, "6", F, "NOSE DOWN / NOSE UP (volant de trim)", VOLA, ["vers l'avant = piquer", "vers l'arrière = cabrer"], "", ROT, "roue verticale à trous, à gauche de la console", "Trim de tangage à la main, relié par câbles et chaîne.", "position lue à l'écran", [651, 652, 701, 709, 710, 83, 345], "D", seul="tourne avec le trim électrique et le pilote automatique [E]")
e(P, "5", F, "AILERON TRIM (L / R)", CURS, ["L", "neutre", "R"], "neutre", BAS, "curseur à rappel, de côté", "Trim de roulis électrique.", "position lue à l'écran", [651, 652, 692, 699, 700, 83, 345], "D ; rappel au centre E", seul="revient au centre [E]")
e(P, "7", "7.6.9", "GND FEATHER", POUSL, ["OFF", "ON"], "OFF, gardé", ENF, "presser sous la garde", "Met l'hélice en drapeau au sol, moteur en marche, manette sur IDLE depuis 5 s.", "« ON » ambre ; CAS FEATHER MISMATCH, FEATHER SECURED", [651, 652, 763, 764, 331, 339], "D", note="Propre au 960. Automanette embrayée pour tenir la manette sur IDLE.")
e(P, "7", "7.6.9", "(garde de GND FEATHER)", GARDE, ["fermée", "ouverte"], "fermée", PIV, "garde transparente à croisillon", "Protège GND FEATHER.", "", [652, 763, 764], "D")
e(P, "4", "7.8.3", "FUEL TANK SELECTOR (L / R / OFF, PULL TO CLOSE)", ROTA, ["L (-64°)", "R (+64°)", "OFF (180°)"], "OFF à l'arrêt, L ou R avant vol", ROT, "sens horaire L, R, OFF ; tirer pour passer sur OFF", "Choisit le réservoir ; OFF ferme le carburant.", "CAS FUEL OFF", [651, 652, 781, 782, 783, 898], "D ; angles M ±2°", seul="tourne seul en AUTO : toutes les 1 min 15 s au sol, toutes les 5 min en vol", note="Face arrière de la console ; « 553L 146 us gal » de chaque côté ; point noir = index.")
