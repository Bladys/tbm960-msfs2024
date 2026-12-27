# Table des commandes et temoins (partie 2) : disjoncteurs, volants, palonniers, sieges, masques, vitres, portes, secours, prises, cabine, hors poste
import json
import os
from vocabulaire import *
from table_poste import T

e = T.ajoute
ICI = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 6. PANNEAU DE DISJONCTEURS
T.zone = "6. Panneau de disjoncteurs"
FONC = {
    "AP SERVOS": "Servomoteurs du pilote automatique et trim de tangage électrique", "FLAPS": "Moteur des volets", "AIL TRIM": "Trim d'ailerons",
    "RUD TRIM": "Trim de direction (la table 7.9.2 écrit « Pitch trim », la page 711 dit direction)", "LDG GEAR": "Alimentation générale du train ; à tirer pour la sortie de secours",
    "ESS BUS 1": "Protection de la barre ESS BUS 1", "PFD 1": "Écran PFD 1", "COM 1": "Radio VHF 1", "GPS/NAV 1": "GPS et NAV 1", "ADC 1": "Centrale anémométrique 1",
    "ENGINE AIRFRAME 1": "Mesures moteur : huile, couple, hélice", "ENGINE AIRFRAME 2": "Mesures moteur : Ng, débit, ITT", "FUEL GAGE 1": "Jauge gauche", "FUEL GAGE 2": "Jauge droite",
    "FADEC CH.A": "Canal A du FADEC", "ESS BUS 2": "Protection de la barre ESS BUS 2", "PASS MASKS": "Masques des passagers", "STBY INSTR": "Instrument de secours MD302",
    "AUDIO": "Panneau audio", "TOUCH CTRL 1": "Contrôleur tactile 1", "XPDR 1": "Transpondeur 1", "AHRS 1": "Centrale d'attitude 1", "LDG SIG": "Signalisation du train",
    "CPCS PWR1": "Pressurisation, alimentation 1", "CAB BLEED": "Prélèvement d'air", "IGNITION": "Allumage", "AP CTRL": "Calculateur du pilote automatique", "PFD 2": "Écran PFD 2",
    "COM 2": "Radio VHF 2", "GPS/NAV 2": "GPS et NAV 2", "ADC 2": "Centrale anémométrique 2", "XPDR 2": "Transpondeur 2", "VDL": "Liaison de données avec le contrôle",
    "AIRFRAME DE ICE": "Boudins de voilure et d'empennages", "INERT DE ICE": "Séparateur inertiel", "R WS DE ICE": "Pare-brise droit chauffant", "PITOT L": "Pitot gauche",
    "TOUCH CTRL 2": "Contrôleur tactile 2", "STORM": "Stormscope", "AHRS 2": "Centrale d'attitude 2", "STROBE LIGHT": "Feux à éclats", "SHAKER": "Vibreur de manche",
    "HOME SAFE": "HomeSafe", "ICE DETEC": "Détecteur de givre", "PROP DE ICE": "Dégivrage de l'hélice", "ICE LIGHT": "Projecteur d'aile et essai des voyants",
    "FLAPS SIG": "Régulateur des trims et des volets", "AIR COND": "Ventilation et climatisation", "CPCS PWR2": "Pressurisation, alimentation 2", "A/C COMP": "Embrayage du compresseur",
    "NAV/RECOG LIGHT": "Feux de navigation et de reconnaissance", "CABIN DOORS": "Moteur de la porte de cabine", "FADEC CH.B": "Canal B du FADEC", "MFD": "Écran central",
    "CABIN": "Liseuses des passagers", "PANEL LIGHT": "Éclairage des instruments", "TAS": "Alerte de trafic", "WXR": "Radar météo", "DATA LINK": "Liaison de données",
    "LDG CONT": "Commande du train", "SATCOM": "Téléphone par satellite", "SATCOM HEATER": "Réchauffage du SATCOM", "OXYGEN PRESS": "Mesure de pression d'oxygène",
    "L WS DE ICE": "Pare-brise gauche chauffant", "PITOT R & STALL": "Pitot droit et sonde de décrochage", "AOA": "Calculateur d'incidence", "RADIO ALTI": "Radioaltimètre",
    "DME": "DME", "FUEL SEL": "Séquenceur de carburant", "AUX BP": "Pompe de gavage électrique", "ADF": "ADF", "TAXI LIGHT": "Phare de roulage", "LH LDG LIGHT": "Phare d'atterrissage gauche",
    "RH LDG LIGHT": "Phare d'atterrissage droit", "PULSE SYST": "Clignotement des phares", "EMER LIGHT": "Éclairage de secours de la planche", "GND CLR": "Radio au sol (Ground clearance)",
    "ACCESS": "Éclairage d'accès", "EPS": "Boîtier de puissance électrique"}
SI_INSTALLE = {"XPDR 2", "VDL", "STORM", "TAS", "RADIO ALTI", "DATA LINK", "SATCOM", "SATCOM HEATER", "DME", "ADF", "PULSE SYST"}
SERIE_VIDE = {"SHAKER", "HOME SAFE", "ICE DETEC", "AOA"}


def barre(rang, col):
    if rang == "Bandeau":
        return "BUS 1" if col <= 4 else "BUS 2"
    if rang == "R1":
        return "ESS BUS 1"
    if rang == "R2":
        return "ESS BUS 2"
    if rang == "R3":
        return "BUS 1" if col <= 7 else "ESS BUS 2"
    if rang == "R4":
        return "BUS 1"
    if rang in ("R5", "R6"):
        return "BUS 2"
    if rang == "R7":
        return "BUS 3"
    return "BATT BUS" if col <= 5 else "BUS 3"


e("Bandeau supérieur", "—", "7.9.3 et 7.3.10", "ESS. BUS TIE (NORM / EMER)", LEV2, ["NORM", "EMER"], "NORM, gardé", BAS, "levier couché, sous garde ; NORM à gauche, EMER à droite sur la figure 7.9.3",
  "NORM : barres essentielles sur la barre principale. EMER : seules ESS BUS 1, ESS BUS 2 et BATT BUS restent alimentées.", "", [793, 794, 799, 803, 807, 653, 329], "D",
  note="Contradiction : le schéma 7.9.1 (793) place EMER à gauche et NORM à droite.")
e("Bandeau supérieur", "—", "7.9.3 et 7.3.10", "(garde d'ESS. BUS TIE)", GARDE, ["fermée", "ouverte"], "fermée", PIV, "relever", "Bloque ESS. BUS TIE sur NORM.", "", [799, 803, 653, 648], "D", note="Rouge sur la planche 7.3.8.")
with open(os.path.join(ICI, "..", "disjoncteurs_positions.json"), encoding="utf-8") as f:
    POSD = json.load(f)
for d in POSD:
    g, r, c = d["gravure"], d["rangee"], d["colonne"]
    b = barre(r, c)
    nom_r = "Bandeau supérieur" if r == "Bandeau" else "Rangée " + r[1:]
    monte = d["monte_sur_figure"]
    note = "x et y en part du cadre 7.9.3."
    opt = "si installé" if g in SI_INSTALLE else ""
    if g in SERIE_VIDE:
        note += " Dessiné vide, mais le texte décrit le système sans « si installé » : à monter [E]."
        genre = DISJ
    elif monte:
        genre = DISJ
    else:
        genre = TROU
        note += " Dessiné vide." if g else " Trou sans gravure."
    if g in SI_INSTALLE and monte:
        note += " Dessiné monté."
    e(nom_r, f"{'B' if r == 'Bandeau' else r}-{c}", "7.9.3", g or "(sans gravure)", genre, ["enfoncé = en marche", "tiré = coupé"] if genre == DISJ else [], "enfoncé" if genre == DISJ else "",
      TRA if genre == DISJ else FIX, "tirer pour couper, pousser pour remettre" if genre == DISJ else "", (FONC.get(g, "") + f" — barre {b}") if g else f"Réserve — barre {b}", "",
      [803, 798] + ([653] if r == "Bandeau" else []) + {"BUS 1": [799, 800] if r == "Bandeau" else [800] if r == "R3" or g in ("AIRFRAME DE ICE", "INERT DE ICE") else [801], "BUS 2": [799] if r == "Bandeau" else [802] if g.startswith("SATCOM") else [801],
                    "ESS BUS 1": [799, 800], "ESS BUS 2": [800], "BUS 3": [802], "BATT BUS": [802]}[b],
      "D", pos=(round(d["x_rel"] * 100, 1), round(d["y_rel"] * 100, 1)), option=opt, note=note)

# ---------------------------------------------------------------- 7. VOLANTS
T.zone = "7. Volants"
for cote, fig, clefs, pages, trimext in (
        ("gauche", "7.3.6", dict(trim="17", disc="16", cws="19", ptt="18", com="25", chk="26", idt="27", tim="28", pin="21", sto="23"), [639, 640], "corne gauche (extérieure)"),
        ("droit", "7.3.8", dict(trim="4", disc="7", cws="6", ptt="5", com="19", chk="18", idt="17", tim="16", pin="13", sto="19 (7.3.5)"), [647, 648], "corne droite (extérieure)")):
    P = "Volant " + cote
    interne = "corne droite (intérieure)" if cote == "gauche" else "corne gauche (intérieure)"
    e(P, "—", fig, "TBM (volant)", MOB, ["roulis", "tangage"], "neutre", ROT, "tourne pour le roulis, avance et recule pour le tangage ; les deux volants sont liés",
      "Ailerons, spoilers et profondeur.", "", pages + [692, 695, 696, 701, 706], "D ; angles et course non donnés", seul="bouge avec l'autre volant, le pilote automatique et le couplage roulis-lacet ; vibre au décrochage")
    e(P, clefs["trim"], fig, "NOSE UP / NOSE DOWN / Y L / Y R", CURS, ["NOSE UP", "NOSE DOWN", "Y L", "Y R", "neutre"], "neutre", BAS, "gros bouton cylindrique à quatre directions, sur la " + trimext,
      "Trims électriques de tangage et de direction.", "", pages + [701, 709, 710, 711, 717, 720, 163], "D ; retour au neutre E")
    e(P, clefs["disc"], fig, "AP/TRIM DISC", POUS, ["relâché", "pressé", "tenu"], "relâché", ENF, "presser ; sous le trim, sur la " + trimext,
      "Coupe pilote automatique, lacet et automanette ; tenu, coupe aussi les trois trims. Deux appuis annulent HomeSafe.", "bouton rouge, non lumineux", pages + [155, 163, 883], "D")
    e(P, clefs["cws"], fig, "CWS", POUS, ["relâché", "pressé"], "relâché", ENF, "presser ; petit bouton sous AP/TRIM DISC", "Pilotage au volant à travers le pilote automatique (rôle non décrit par ce manuel).", "", pages, "D pour l'existence ; rôle E")
    e(P, clefs["ptt"], fig, "PTT", GACH, ["relâchée", "pressée"], "relâchée", ENF, "gâchette sur l'avant de la " + trimext, "Émission radio.", "", pages, "D ; gravure illisible sur la figure")
    e(P, clefs["com"], fig, "COM 2 (Standby / Active)", GACH, ["relâchée", "pressée"], "relâchée", ENF, "gâchette sur l'avant de la " + interne, "Échange les fréquences active et d'attente de COM 2.", "", pages, "D ; gravure illisible sur la figure")
    e(P, clefs["chk"], fig, "CHECK…", POUS, ["relâché", "pressé"], "relâché", ENF, "presser ; gros bouton de la " + interne, "Coche la ligne en cours de la checklist électronique.", "", pages, "D ; fin de la gravure illisible", planche=APRES)
    e(P, clefs["sto"], "7.3.3" if cote == "gauche" else "7.3.5", "(Stormscope clear)", POUS, ["relâché", "pressé"], "relâché", ENF, "presser ; même place", "Efface l'écran du Stormscope.", "", [627, 628] if cote == "gauche" else [635, 636], "D", planche=AVANT)
    e(P, clefs["idt"], fig, "IDENT", POUS, ["relâché", "pressé"], "relâché", ENF, "presser ; " + interne, "Impulsion d'identification du transpondeur.", "", pages, "D")
    e(P, clefs["tim"], fig, "TIMER", POUS, ["relâché", "pressé"], "relâché", ENF, "presser ; " + interne, "Départ, arrêt et remise à zéro du chronomètre.", "", pages, "D ; suite des appuis non décrite")
    e(P, clefs["pin"], fig, "(pince à papier)", MOB, ["fermée", "ouverte"], "fermée", PIV, "au moyeu du volant", "Tient une carte d'approche.", "", pages, "D")
e("Colonne de volant", "—", "8.6.2", "(blocage des commandes de vol)", EQUIP, ["posé", "retiré"], "retiré en vol", FIX, "se pose à la main ; rangé en soute avant", "Bloque volant et palonniers au parking (0,41 kg).", "", [902, 597, 312], "D")
e("Colonne de volant", "8", "7.4.5", "(vibreur de manche)", MOB, ["arrêt", "vibre"], "arrêt", FIX, "caché, fixé au levier de tangage", "Fait vibrer le volant près du décrochage ; aussi essayé par TEST.", "", [701, 703, 868, 618, 331], "D", seul="vibration commandée par le calculateur d'incidence")

# ---------------------------------------------------------------- 8. PALONNIERS
T.zone = "8. Palonniers"
for cote, rep, rpoi, pages in (("pilote", "11", "12", [639, 640]), ("place droite", "—", "10", [647, 648])):
    P = "Palonniers " + cote
    for ped in ("gauche", "droite"):
        e(P, rep, "7.3.6" if cote == "pilote" else "7.3.8", f"(pédale {ped})", MOB, ["reculée", "neutre", "avancée"], "neutre", TRA, "avance quand l'autre recule ; les deux paires sont liées", "Gouverne de direction, et roue avant quand le train est sorti.", "", pages + [711, 713, 715, 716], "D ; course non donnée", seul="bouge avec l'autre place, le pilote automatique et le couplage roulis-lacet")
        e(P, rep, "7.3.6" if cote == "pilote" else "7.3.8", f"(haut de pédale {ped} : frein)", MOB, ["relâché", "pressé"], "relâché", PIV, "pivote sous la pointe du pied", f"Frein de la roue {ped}.", "", pages + [732, 733], "D ; angle non donné")
    e(P, rpoi, "7.3.6" if cote == "pilote" else "7.3.8", "(poignée de réglage des palonniers)", TIRE, ["bloquée", "libérée"], "bloquée", PIV, "levier clair dans un creux, contre la cloison, sous la planche", "Libère les pédales : six positions.", "", pages + [711], "D ; sens du geste non donné")

# ---------------------------------------------------------------- 9. SIEGES, CEINTURES, MASQUES
T.zone = "9. Sièges, ceintures et masques"
P = "Chauffage des sièges"
e(P, "4", "7.3.18", "II O I (HI / OFF / LOW)", PLAT3, ["HI (droite, « II »)", "OFF (centre, « O »)", "LOW (gauche, « I »)"], "OFF", BAS, "bascule sur le côté du siège, un par siège", "Chauffe l'assise et le dossier. Une sonde coupe en cas de surchauffe.", "", [665, 671, 672, 674, 675], "D", nb=6, note="Le texte met HI à droite, le dessin écrit II à gauche. Deux repères au toucher (5) sous l'interrupteur.")
P = "Sièges avant (2)"; F = "7.3.19"
e(P, "7", F, "(poignée d'avance et recul)", TIRE, ["bloquée", "tirée vers le haut"], "bloquée", PIV, "à l'avant de l'assise ; lever", "Libère le siège sur ses rails.", "", [675, 677, 678], "D", nb=2)
e(P, "8", F, "(poignée de hauteur)", TIRE, ["bloquée", "tirée vers le haut"], "bloquée", PIV, "sur le côté, à l'avant ; lever en soulageant le siège", "Règle la hauteur.", "", [675, 677, 678], "D", nb=2)
e(P, "9", F, "(poignée de dossier)", TIRE, ["bloquée", "tirée vers le haut"], "bloquée", PIV, "sur le côté, à l'arrière ; lever", "Incline le dossier.", "", [675, 677, 678], "D", nb=2)
e(P, "1-2", F, "(siège mobile)", MOB, ["avance / recule", "monte / descend", "dossier incliné"], "", TRA, "sur rails", "Siège du pilote et siège avant droit.", "", [675, 677, 678], "D ; courses dans les figures 8.9", nb=2)
e(P, "—", F, "(accoudoir)", MOB, ["baissé", "relevé"], "", PIV, "charnière au dossier, côté couloir", "Appui du bras.", "", [675, 678], "D", nb=2)
e(P, "10", F, "(tiroir)", MOB, ["fermé", "ouvert"], "fermé", TRA, "sous l'avant du siège", "Range les sacs d'aisance.", "", [677, 678], "D", option="si installé")
P = "Sièges intermédiaires (2)"
e(P, "11", F, "(poignée de dossier)", TIRE, ["bloquée", "tirée vers le haut"], "bloquée", PIV, "sur le côté ; lever", "Incline le dossier.", "", [675, 677, 678, 676, 679, 680], "D", nb=2, note="Dos à la marche en six places ; face à la marche en quatre places (figure 7.3.20).")
P = "Banquette arrière (2)"
e(P, "12", F, "(poignée de dossier)", TIRE, ["bloquée", "tirée vers le haut"], "bloquée", PIV, "à l'avant gauche de chaque siège ; lever", "Bascule le dossier vers l'avant.", "", [675, 677, 678, 923], "D", nb=2, note="La page 923 place celle du siège droit derrière son dossier.")
e(P, "13", F, "(commande de bascule du siège gauche)", TIRE, ["bloquée", "tirée vers l'avant"], "bloquée", TRA, "à l'arrière de l'assise ; tirer", "Bascule tout le siège gauche pour atteindre la soute.", "", [675, 676, 677, 678], "D")
e(P, "14", F, "(poignée de réglage)", TIRE, ["bloquée", "tirée vers le haut"], "bloquée", PIV, "à l'avant droit ; lever", "Avance et recul de la banquette.", "", [676, 677, 678], "D ; une seule montrée, « seat(s) » dans la clé", nb=2)
P = "Ceintures avant (2 jeux)"
e(P, "—", "7.3.22", "(boucle centrale rotative)", ROTA, ["fermée", "tournée = libérée"], "", ROT, "couronne crantée à tourner", "Libère d'un coup sangles et harnais.", "", [683, 684, 685, 686], "D", nb=2)
e(P, "—", "7.3.22", "(sangles et harnais)", MOB, ["bouclés", "rangés"], "", FIX, "2 sangles, 2 harnais à enrouleur et un positionneur par siège", "Retenue en quatre points ; coussins gonflables en option.", "", [683, 684, 685, 686], "D", nb=2)
e(P, "33", "2.9", "SEAT BUCKLE POSITIONER ONLY", PLAQ, [], "", FIX, "", "Sur les deux faces de chaque positionneur de boucle.", "", [92, 683, 686], "D", nb=2)
P = "Ceintures des passagers (4 jeux)"
e(P, "—", "7.3.22", "(boucle à verrou)", POUS, ["bouclée", "libérée"], "", ENF, "presser [E] ; la figure ne montre que l'encliquetage", "Ceinture à trois points avec harnais à enrouleur.", "", [684, 685], "D ; geste d'ouverture E", nb=4)
P = "Masques de l'équipage (2)"; F = "7.11.2"
e(P, "1", F, "(ailettes rouges)", GACH, ["relâchées", "pincées"], "relâchées", ENF, "pincer les deux", "Gonflent le harnais pour passer le masque d'une main.", "rouges", [178, 845, 846], "D", nb=4)
e(P, "2", F, "N / 100% PUSH", GLIS, ["N", "100 %"], "N", TRA, "languette ; pousser vers le masque", "N : air de cabine et oxygène. 100 % : oxygène pur.", "", [178, 841, 842, 845, 846], "D", nb=2)
e(P, "3", F, "EMERGENCY", ROTA, ["normal", "EMERGENCY"], "normal", ROT, "molette crantée, sens horaire", "Donne une surpression contre la fumée.", "", [178, 841, 842, 845, 846], "D", nb=2)
e(P, "4", F, "PRESS TO TEST", POUS, ["relâché", "pressé"], "relâché", ENF, "au centre de la molette", "Essaie le débit ; le témoin du tuyau devient rouge un instant.", "", [327, 841, 845, 846], "D", nb=2)
e(P, "5", F, "KEEP CLOSED WITHOUT GOGGLES", GLIS, ["fermé (haut)", "ouvert (bas)"], "fermé", TRA, "curseur sur l'arête du nez ; tirer vers le bas", "Envoie de l'air aux lunettes.", "", [178, 841, 842, 845, 846], "D", nb=2)
e(P, "—", "", "(témoin de débit sur le tuyau)", VOY, ["transparent", "rouge"], "transparent", FIX, "pastille mécanique", "Montre le passage de l'oxygène.", "rouge ; non lumineux", [178, 327, 842], "D ; non dessiné", nb=2)
e(P, "—", "7.11.3", "NOISE REDUCTION (OFF / ON) — OFF WHEN STOWED", GLIS, ["OFF", "ON"], "OFF rangé", TRA, "curseur sur un boîtier du cordon", "Réduit le bruit de respiration.", "", [841, 847], "D", nb=2)
e(P, "—", "", "(coupelle de rangement)", EQUIP, ["masque rangé", "masque sorti"], "masque rangé", FIX, "sur la paroi, derrière chaque siège avant", "Masque du pilote à droite, masque de droite à gauche.", "", [841, 178], "D ; non dessinée", nb=2)
e(P, "—", "", "(lunettes anti-fumée)", EQUIP, ["rangées", "portées"], "rangées", FIX, "dans le tiroir du meuble, derrière le siège avant droit", "Deux paires.", "", [841, 178], "D ; non dessinées", nb=2)
P = "Masques des passagers"
e(P, "27", "2.9", "OXYGEN MASKS (volet de boîtier au plafond)", MOB, ["fermé", "ouvert"], "fermé", PIV, "s'ouvre vers le bas", "Libère les masques.", "", [90, 842], "D ; ouverture non dessinée", nb=2, seul="s'ouvre seul quand la cabine dépasse 13 000-14 000 ft et qu'OXYGEN est sur ON")
e(P, "—", "", "(masque à cordon et goupille)", EQUIP, ["rangé", "pendu", "goupille tirée"], "rangé", FIX, "tirer le cordon", "Le sac vert se gonfle quand l'oxygène passe.", "", [842], "D ; non dessiné", nb=4)

# ---------------------------------------------------------------- 10. VITRES A TEINTE REGLABLE
T.zone = "10. Vitres à teinte réglable"
P = "Panneau tactile sous chaque hublot"; F = "7.3.16"; N7 = "D ; nombre de vitres E (7 hublots de cabine sur l'avion modélisé)"
e(P, "—", F, "−", ECRANT, ["repos", "touché"], "éteint", TOU, "toucher", "Éclaircit ou assombrit d'un pas (sens non écrit).", "s'allume au toucher, s'éteint après quelques secondes", [664], N7, nb=7, option="si installé")
e(P, "—", F, "+", ECRANT, ["repos", "touché"], "éteint", TOU, "toucher", "Pas inverse.", "s'allume au toucher, s'éteint après quelques secondes", [664], N7, nb=7, option="si installé")
e(P, "—", F, "CABIN", ECRANT, ["cette vitre", "toutes les vitres"], "cette vitre", TOU, "toucher", "Règle toutes les vitres ensemble.", "s'allume au toucher, s'éteint après quelques secondes", [664], N7, nb=7, option="si installé")
e(P, "—", F, "(cinq points)", VOY, ["5 niveaux"], "éteints", FIX, "", "Niveau de teinte ; le troisième point est entouré d'un carré.", "5 points", [664], N7, nb=7, option="si installé")
e(P, "—", F, "(vitre)", MOB, ["0 %", "50 %"], "50 % sans courant", FIX, "la teinte change, rien ne bouge", "Opacité de 0 à 50 %. Barre BUS 4.", "", [664], N7, nb=7, option="si installé")

# ---------------------------------------------------------------- 11. PORTES ET ISSUE
T.zone = "11. Portes et issue (côté cabine)"
P = "Porte de cabine"
e(P, "21", "2.9", "CLOSE DOOR", POUS, ["relâché", "pressé"], "relâché", ENF, "presser ; dans la cabine, devant la porte", "Le moteur descend la porte presque jusqu'à la fermeture.", "", [88, 655], "D")
e(P, "22", "2.9", "HOLD TO UNLOCK", POUS, ["relâché", "tenu"], "relâché", ENF, "tenir ; à gauche de la poignée", "Libère la poignée intérieure.", "", [88, 656], "D")
e(P, "22", "2.9", "PULL & TURN (poignée intérieure)", TIRE, ["bas = verrouillée", "haut = ouverte"], "bas", ROT, "tirer vers soi, puis tourner vers le haut", "Sort ou rentre les pênes et les crochets.", "", [88, 655, 656], "D")
e(P, "—", "", "(repères verts de verrouillage)", VOY, ["visibles", "cachés"], "visibles", FIX, "", "Montrent chaque pêne et chaque crochet engagé.", "verts ; non lumineux", [655, 656], "D ; nombre non donné")
e(P, "—", "7.3.12", "(porte)", MOB, ["fermée", "ouverte vers le haut"], "fermée", PIV, "charnière en haut ; deux vérins la tiennent ouverte", "Accès principal, derrière l'aile gauche.", "CAS DOOR", [655, 656, 657], "D", seul="descend par moteur après CLOSE DOOR")
e(P, "1", "7.3.12", "(verrou de l'escalier)", POUS, ["relâché", "pressé"], "relâché", ENF, "presser sur le limon", "Libère la poignée de l'escalier.", "", [655, 657], "D")
e(P, "2", "7.3.12", "(poignée escamotable de l'escalier)", TIRE, ["couchée", "relevée"], "couchée", PIV, "relever, puis tirer l'escalier", "Remonte l'escalier dans la cabine.", "", [655, 657], "D")
e(P, "—", "7.3.12", "(escalier et rampe)", MOB, ["rentrés", "sortis"], "rentrés", PIV, "l'escalier bascule, deux vérins le freinent ; la rampe suit", "Montée à bord.", "", [655, 656, 657], "D", seul="la rampe se déplie avec l'escalier")
e(P, "26", "2.9", "(plaquette de la dernière marche)", PLAQ, [], "", FIX, "", "Consigne en pictogramme.", "", [89, 90], "D")
P = "Porte pilote"; O = "si installée"
e(P, "23", "2.9", "HOLD TO UNLOCK", POUS, ["relâché", "tenu"], "relâché", ENF, "tenir ; à droite de la poignée, sous un arc rouge et blanc", "Libère la poignée intérieure.", "", [88, 640, 658], "D", option=O)
e(P, "—", "7.3.13", "(poignée intérieure)", TIRE, ["bas = verrouillée", "haut = ouverte"], "bas", ROT, "tirer vers soi, puis tourner vers le haut", "Sort ou rentre les pênes.", "", [658, 660], "D", option=O)
e(P, "—", "", "(repères verts de verrouillage)", VOY, ["visibles", "cachés"], "visibles", FIX, "", "Montrent chaque pêne engagé.", "verts ; non lumineux", [658], "D ; nombre non donné", option=O)
e(P, "—", "7.3.13", "(porte)", MOB, ["fermée", "ouverte vers l'avant"], "fermée", PIV, "charnière à l'avant", "Accès du pilote. Jamais moteur tournant.", "CAS DOOR", [658, 660], "D", option=O)
e(P, "—", "7.3.13", "(marchepied)", MOB, ["replié", "sorti"], "replié", PIV, "se déplie en deux temps", "Marche d'accès ; deux montants clairs visibles au pied de la porte sur la planche 7.3.6 [E].", "", [658, 660, 640], "D", option=O)
P = "Issue de secours (côté droit)"
e(P, "24", "2.9", "PULL COVER", MOB, ["en place", "retiré"], "en place", TRA, "tirer", "Cache de la poignée.", "", [88], "D ; plaquette", planche=DEUX, note="Avant MOD70-0793-25, il faut d'abord arracher à deux mains le panneau d'habillage (661, 663).")
e(P, "24", "2.9", "PULL TO OPEN (poignée intérieure)", TIRE, ["fermée", "tirée"], "fermée", PIV, "tirer, puis basculer l'issue vers l'intérieur", "Ouvre l'issue.", "", [88, 661, 662, 663, 173], "D")
e(P, "—", "7.3.14", "REMOVE BEFORE FLIGHT (goupille antivol)", EQUIP, ["posée", "retirée"], "retirée en vol", TRA, "goupille à flamme rouge", "Bloque la poignée au parking.", "", [661, 662, 317], "D ; texte de la flamme relevé en figure")
e(P, "—", "7.3.14", "(issue)", MOB, ["fermée", "basculée vers l'intérieur"], "fermée", PIV, "bascule de haut en bas", "Évacuation.", "", [661, 662], "D")
e(P, "25", "2.9", "EXIT", PLAQ, [], "", FIX, "", "Au-dessus de l'issue.", "", [89], "D")

# ---------------------------------------------------------------- 12. COMMANDES DE SECOURS AU PLANCHER
T.zone = "12. Commandes de secours au plancher"
P = "Sortie de secours du train (derrière la console)"; F = "7.5.2"
e(P, "3", "7.3.9", "LDG GEAR EMERGENCY ACCESS PULL (trappe)", MOB, ["en place", "ouverte"], "en place", TRA, "tirer le verrou, soulever le panneau", "Donne accès à la pompe et au sélecteur.", "", [84, 651, 652, 727, 211, 312], "D", note="Ne se referme que si le sélecteur est enfoncé à fond.")
e(P, "—", F, "(verrou de la trappe)", TIRE, ["fermé", "tiré"], "fermé", TRA, "tirer", "Libère la trappe.", "", [651, 652], "D")
e(P, "—", F, "Bypass selector", TIRE, ["enfoncé = normal", "tiré et verrouillé = secours"], "enfoncé à fond", TRA, "bouton rond sur tige ; tirer à fond et verrouiller", "Envoie l'huile de la pompe à main vers les vérins du train.", "", [211, 213, 312, 727, 729], "D")
e(P, "—", F, "Emergency pump handle", LEVIER, ["couché", "pompage"], "couché", PIV, "va-et-vient, jusqu'à 110 coups, jusqu'au durcissement", "Pompe à main du train.", "", [211, 212, 312, 728, 729], "D")

# ---------------------------------------------------------------- 13. PRISES, EXTINCTEUR ET DIVERS
T.zone = "13. Prises, extincteur et divers"
P = "Prises micro-casque"
e(P, "13", "7.3.6", "(prises du pilote)", PRISE, [], "", FIX, "sous l'accoudoir gauche, dans un creux", "Casque du pilote.", "", [620, 639, 640], "D ; nombre de trous non montré")
e(P, "9", "7.3.8", "(prises de la place droite)", PRISE, [], "", FIX, "sous l'accoudoir droit, dans un creux", "Casque de droite.", "", [620, 647, 648], "D ; nombre de trous non montré")
e(P, "—", "", "(prises de cabine)", PRISE, [], "", FIX, "à droite du siège intermédiaire droit, à l'accoudoir du siège arrière droit", "Casques des passagers.", "", [620, 923], "D ; non dessinées", nb=2)
P = "Extincteur"
e(P, "—", "7.3.8", "(extincteur)", EQUIP, ["en place", "retiré"], "en place", FIX, "sur l'habillage droit, derrière les disjoncteurs", "Extincteur de cabine, rouge, collier clair.", "manomètre", [636, 648, 869, 317], "D", note="« FIRE STAR » et « EXTINCTEUR » lus sur la figure.")
P = "Trousse"
e(P, "—", "", "(trousse de secours, lampe, hache)", EQUIP, [], "", FIX, "", "Aucune mention dans ce manuel ; une lampe est seulement demandée pour voler la nuit.", "", [310], "D : absence constatée", nb=0)

# ---------------------------------------------------------------- 14. CABINE
T.zone = "14. Cabine : éclairage et air"
P = "Commande tactile au-dessus de la table"; F = "7.10.4"
e(P, "7", F, "(température de cabine)", ECRANT, ["froid", "chaud"], "", TOU, "arc à curseur triangulaire", "Température voulue en cabine.", "écran ; affiche « PILOT IN CONTROL » quand le poste a la main", [813, 824, 834, 837, 838], "D")
e(P, "8", F, "(ventilation de cabine : OFF, AUTO, 4 niveaux)", ECRANT, ["OFF", "AUTO", "4 niveaux"], "", TOU, "quatre segments", "Vitesse d'air en cabine.", "écran", [813, 824, 834, 837, 838], "D")
e(P, "—", "", "(éclairages d'accès, liseuses, ambiance de cabine et de soute)", ECRANT, ["éteint", "allumé"], "", TOU, "", "Commande les lumières.", "écran", [813, 834], "D ; pages d'écran non dessinées")
P = "Lumières de cabine"
e(P, "—", "", "(liseuse individuelle)", LAMPE, ["éteinte", "graduée"], "éteinte", FIX, "toucher la lampe", "Une par place arrière, coupées par CABIN.", "blanc, gradable au toucher", [813], "D ; non dessinée", nb=6)
e(P, "—", "", "(spot d'accès)", LAMPE, ["éteint", "allumé"], "éteint", FIX, "", "Deux pour la cabine et le poste, deux pour la soute.", "blanc [E]", [813], "D ; non dessiné", nb=4)
P = "Équipements de cabine"
e(P, "—", "", "(bouches d'air orientables du plafond)", BOUCHE, ["ouverte", "fermée", "orientée"], "", ROT, "orientables et réglables", "Air frais en cabine.", "", [833], "D ; nombre non donné")
e(P, "—", "", "(prise 115 V, 250 W)", PRISE, [], "", FIX, "à l'arrière droit, dans une poche", "Courant alternatif.", "", [822], "D ; non dessinée")
e(P, "12", "2.9", "(table repliable)", MOB, ["rangée", "sortie"], "rangée", PIV, "", "Table des passagers ; rangée au décollage et à l'atterrissage.", "", [85, 813, 824], "D ; geste non dessiné")
e(P, "11-12", "2.9", "(plaquettes : interdit de fumer ; table)", PLAQ, [], "", FIX, "", "Sous le hublot du siège intermédiaire gauche ; au-dessus de la table.", "", [85], "D", nb=2)
e(P, "—", "", "(meubles bas ou hauts, à tiroirs)", EQUIP, [], "", FIX, "un à gauche, un à droite, derrière les sièges avant", "Rangement ; le tiroir de droite contient les lunettes anti-fumée.", "", [597, 681, 841], "D ; non dessinés", nb=2, option="au choix du client")
e(P, "31", "2.9", "MAX WEIGHT CAPACITY 1,6kg - 3,5 lbs (patère)", EQUIP, [], "", FIX, "", "Crochet à manteau et à casque.", "", [91], "D ; nombre non donné")

# ---------------------------------------------------------------- 15. HORS POSTE
T.zone = "15. Hors poste"
P = "Disjoncteurs de cabine (cadres C13bis et C15)"
for g, f in (("GND FAN", "Ventilateur de refroidissement au sol"), ("CKPT FAN", "Ventilateur du poste"), ("CAB FAN", "Ventilateur de cabine"), ("COND FAN", "Ventilateur du condenseur"), ("CABINET", "Meuble"),
             ("115 VAC INVERTER", "Convertisseur 115 V"), ("USB", "Prises USB"), ("SEATS HEATERS", "Chauffage des sièges"), ("DATA HUB", "Concentrateur de données"), ("DIM WINDOWS", "Vitres à teinte réglable"),
             ("115 VAC PLUG", "Prise 115 V"), ("HEATERS CMD", "Commande du chauffage des sièges [E]")):
    e(P, "—", "3.9.2 et 7.9.5", g, DISJ, ["enfoncé = en marche", "tiré = coupé"], "enfoncé", TRA, "tirer pour couper", f + " — barre BUS 4", "", [149, 805], "D ; ordre et place non dessinés", option="si installé" if g == "DIM WINDOWS" else "")
P = "Soute avant"
e(P, "—", "", "(disjoncteurs des barres essentielles et de BATT BUS)", DISJ, ["enfoncé", "tiré"], "enfoncé", TRA, "", "Cadre C2 : à droite, barres essentielles ; à gauche, BATT BUS.", "", [799], "D ; non dessinés", nb=2)
e(P, "—", "", "(lampe du coffre avant)", PLAT2, ["éteint", "allumé"], "éteint", BAS, "en haut du cadre de porte", "Éclaire le coffre.", "plafonnier", [809], "D ; genre E")
P = "Compartiment du bloc carburant"
e(P, "—", "", "(éclairage du témoin de colmatage)", POUS, ["relâché", "pressé"], "relâché", ENF, "à côté de la trappe de visite", "Éclaire le témoin rouge du filtre.", "lampe", [786, 809], "D")
P = "Balise de détresse (fuselage arrière)"
e(P, "—", "", "ON / ARM/OFF (sur la balise)", LEV2, ["ON", "ARM/OFF"], "ARM/OFF", BAS, "derrière la trappe droite", "Commande la balise sur place.", "voyant rouge au-dessus", [873, 874], "D ; genre E")
P = "Portes, côté extérieur"
e(P, "19", "2.9", "PUSH / TURN TO OPEN (porte de cabine)", TIRE, ["rentrée", "sortie", "tournée vers le haut"], "rentrée", ROT, "pousser l'avant de la poignée, puis tourner vers le haut", "Ouvre la porte de cabine.", "", [87, 655, 656], "D")
e(P, "18", "2.9", "PUSH / TURN TO OPEN (porte pilote)", TIRE, ["rentrée", "sortie", "tournée vers le bas"], "rentrée", ROT, "pousser l'avant de la poignée, puis tourner vers le bas", "Ouvre la porte pilote.", "", [86, 87, 658], "D", option="si installée")
e(P, "20", "2.9", "PRESS TO CLOSE THE DOOR", POUS, ["relâché", "pressé"], "relâché", ENF, "sur le fuselage, à droite de la porte", "Le moteur descend la porte.", "", [87, 88, 656], "D")
e(P, "—", "", "(serrures à clé)", EQUIP, ["ouverte", "fermée"], "ouverte", ROT, "une même clé", "Porte de cabine, porte pilote, coffre avant.", "", [659], "D ; non dessinées", nb=3)
e(P, "—", "7.3.14", "(poignée extérieure de l'issue)", TIRE, ["fermée", "tirée"], "fermée", PIV, "en haut du cadre", "Ouvre l'issue du dehors.", "", [661, 662], "D")
P = "Prises extérieures"
e(P, "17", "2.9", "EXTERNAL POWER 28 VOLTS D.C.", PRISE, [], "", FIX, "derrière une trappe", "Groupe de parc.", "CAS GPU DOOR", [86, 798], "D")
e(P, "—", "", "(prise BatteryMINDer)", PRISE, [], "", FIX, "à côté de la prise de parc", "Chargeur d'entretien.", "", [822], "D")
