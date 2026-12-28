# -*- coding: utf-8 -*-
"""Écrit commandes.json : une ligne par pièce du poste (disposition C du catalogue), les voyants, les animations liées et les automatismes.
C'est ici qu'on change une commande ; genere.py en tire TBM960_COCKPIT.xml. Lancer : python ecrit_commandes.py"""
import time, os
from base_commandes import *
from systemes_poste import AUTOS as AUTOS_POSTE
from memoire_poste import AUTOS_MEMOIRE
AUTOS = AUTOS_POSTE + AUTOS_MEMOIRE

OV, PA, PE, CO = "OVERHEAD", "PANEL", "PEDESTAL", "CONTROLS"
TEMPS = "(E:SIMULATION TIME, second)"

# ================================================================== PLAFOND : panneau électrique, moteur, carburant, éclairage
reprise("SUP_001", "TEST", effet="Tenu : allume tous les voyants cités par le manuel et fait trembler le volant", circuit=PAN, son=(OV, 3), nom="Essai des voyants")
reprise("SUP_002", "FEUX_EXT", jeu="Phares", retire=("POS_OFF_ANIM_PERCENT", "POS_TAXI_ANIM_PERCENT", "POS_LDG_ANIM_PERCENT"), bulle="Phares : arrêt, roulage, atterrissage", effet="Phare de roulage du train avant, puis les deux phares d’atterrissage", circuit=("CircuitPhareTrain", "CircuitAtterrissage", "CircuitAtterrissageDroit"), son=(OV, 7))
reprise("SUP_003", "FEUX_PULSE", jeu="Marche", bulle="PULSE : phares alternés", effet="Les deux phares d’atterrissage battent tour à tour, sauf sur LDG", circuit=("Circuit_PULSE_SYST", "CircuitAtterrissage", "CircuitAtterrissageDroit"), son=(OV, 2))
reprise("SUP_004", "FEUX_NAV", jeu="Marche", effet="Trois feux de position", circuit="CircuitNavigation", son=(OV, 2))
reprise("SUP_005", "FEUX_ECLATS", jeu="Marche", effet="Trois feux à éclats", circuit="CircuitEclats", son=(OV, 2))
reprise("SUP_006", "LUM_PANNEAU", bulle="PANEL : éclairage des inscriptions", effet="Règle les gravures éclairées, l’éclairage du pylône et la luminosité des voyants ; à fond à gauche : éteint", circuit=("Circuit_PANEL_LIGHT", "Circuit_PEDESTAL"), son=(OV, 5), zone={"0": "MINI", "100": "MAXI"})
reprise("SUP_007", "LUM_CABINE", jeu="Marche", bulle="CABIN : plafonniers et liseuses", effet="Autorise les deux plafonniers du poste et allume les six lampes de cabine", circuit=("CircuitCabine", "Circuit_CABIN", "Circuit_PLAFONNIER_G", "Circuit_PLAFONNIER_D"), son=(OV, 2))
reprise("SUP_008", "LUM_ACCES", jeu="Marche", bulle="ACCESS : éclairage d’accès", effet="Spots de l’entrée et de la soute, sur la barre directe de la batterie ; coupés seuls après 3 min quand la barre de coupure est baissée", circuit=("CircuitCoffre", "Circuit_ACCESS"), son=(OV, 2))
reprise("SUP_009", "RESET_MAIN", effet="Remet la génératrice principale en ligne si GENERATOR est sur MAIN", son=(OV, 3))
reprise("SUP_010", "RESET_STBY", change={"ON_EVENT": None}, effet="Remet la génératrice de secours en ligne si GENERATOR est sur ST-BY", son=(OV, 3))
C[-1]["codes"] = O(ON_EVENT="10 " + M("ELEC_CMD")); C[-1]["parametres"] = O()
reprise("SUP_011", "BARRE_SECOURS", jeu="Barre", zone={"ISOLE": "BAS", "NORMAL": "HAUT"}, effet="Baissée : ramène SOURCE et GENERATOR sur OFF et coupe la barre directe de la batterie ; tout s’éteint", circuit=("BatteriePrincipale", "BatterieDirecte"), son=(OV, 1), repos="NORMAL")
reprise("SUP_012", "SOURCE", jeu="Source", effet="Batterie, ou batterie et groupe de parc (s’il est branché)", circuit=("BatteriePrincipale", "GroupeParc"), son=(OV, 1))
reprise("SUP_013", "GENERATRICE", jeu="Generatrice", zone={"OFF": "OFF", "MAIN": "MAIN", "STBY": "ST_BY"}, effet="Génératrice principale (300 A), ou de secours (100 A)", circuit=("GeneratricePrincipale", "GeneratriceSecours"), son=(OV, 1))
reprise("SUP_014", "ENGINE_MODE", jeu="Mode_Moteur", effet="OFF ferme le carburant et arrête le moteur ; RUN autorise le démarrage", circuit=("Circuit_FADEC_CH_A", "Circuit_FADEC_CH_B"), son=(OV, 1))
reprise("SUP_015", "CAPOT_MOTEUR", mention=BOUGE, effet="Cache rouge de ENGINE MODE, à lever avant de le toucher", son=(OV, 9))
reprise("SUP_016", "ALLUMAGE", effet="Bougies : automatique (pendant le démarrage) ou en continu", circuit="Circuit_IGNITION", son=(OV, 3))
reprise("SUP_017", "AUX_BP", jeu="Pompe", effet="Pompe auxiliaire de carburant ; sur AUTO elle tourne pendant le démarrage", circuit="CircuitPompeCarburant", son=(OV, 1))
reprise("SUP_018", "FUEL_SEL", effet="Change de réservoir tout seul : toutes les 75 s au sol, toutes les 5 min en vol", circuit="Circuit_FUEL_SEL", son=(OV, 3))
reprise("SUP_019", "SHIFT", effet="Passe à l’autre réservoir", circuit="Circuit_FUEL_SEL", son=(OV, 3))
reprise("SUP_020", "DEMARREUR", jeu="Demarreur", zone={"OFF": "OFF", "ON": "ON_ABORT"}, effet="Lance le démarreur ; un second appui abandonne ; ENGINE MODE sur OFF : ventilation de 30 s", circuit=("CircuitDemarreur", PAN), son=(OV, 1))
reprise("SUP_021", "AP_TRIMS", jeu="AP_Trims", effet="ON : pilote automatique et trois trims électriques ; AP OFF : ni pilote automatique ni trim électrique de profondeur ; OFF : rien", circuit=("Circuit_AP_CTRL", "Circuit_AP_SERVOS"), son=(OV, 1))
inter("SUP_022", "BALISE", ("SAFETY", "ELT"), "ELT : balise de détresse", "Balise", "ELT", O(POS_ARM_CODE="0 (>K:ELT_SET) 1 " + M("ELT_FLASH"), POS_ON_CODE="1 (>K:ELT_SET)"), zone={"ARM": "ARM", "ON": "ON"}, effet="ON : la balise émet ; ARM : elle attend un choc", repos="ARM")
decor("SUP_023", "Voyant rouge de la balise : voir la liste des voyants")
for k, (c, cote) in enumerate((("SUP_024", "gauche"), ("SUP_025", "droit"))):
    inter(c, "PROJECTEUR_%s" % "GD"[k], ("LIGHTING", "PROJECTEUR_%s" % "GD"[k]), "Projecteur de secours %s : orientation" % cote, "Trois_Hauteurs", "PROJECTEUR_%s" % "GD"[k], gabarit="ASOBO_CT_Knob_Template", son=(OV, 6), zone={"P0": "HAUT", "P1": "REPOS", "P2": "BAS"}, repos="P1", effet="La tête tourne de 8° vers le haut ou le bas et le faisceau la suit")
decor("SUP_026", "Haut-parleurs du plafond")
rheostat("SUP_027", "MOLETTE_SECOURS", ("LIGHTING", "EMER_LIGHT"), "Éclairage de secours", "LUM_SECOURS", son=(OV, 6), circuit="Circuit_EMER_LIGHT", zone={"0": "OFF", "100": "MAXI"}, effet="Allume et règle les deux projecteurs de secours ; reste alimentée par la barre directe de la batterie")
for c, x, cote in (("SUP_028", "G", "gauche"), ("SUP_029", "D", "droit")):
    ligne(c, "PLAFONNIER_" + x, "ASOBO_CT_Simple_Interaction_Template", ("LIGHTING", "PLAFONNIER_" + x), "Plafonnier %s : toucher pour régler" % cote, noeud=c + "_LUM", circuit="Circuit_PLAFONNIER_" + x, effet="Chaque toucher : 100 %, 60 %, 30 %, éteint ; CABIN doit être sur ON",
          codes=O(ON_EVENT="%s 1 + 4 %% %s" % (L("PLAF_" + x), M("PLAF_" + x))), bulle_valeur="%s 0 == if{ 'Éteint' } els{ %s 1 == if{ '100 %%' } els{ %s 2 == if{ '60 %%' } els{ '30 %%' } } }" % ((L("PLAF_" + x),) * 3))
for k in (1, 2):
    inter("SUP_030", "BOUCHE_PLAFOND_%d" % k, ("PNEUMATICS", "BOUCHE_PLAFOND_%d" % k), "Bouche d’air du plafond", "Trois_Sens", "BOUCHE_PLAFOND_%d" % k, noeud="SUP_030_%02d" % k, gabarit="ASOBO_CT_Knob_Template", mention=BOUGE, son=(OV, 6), zone={"P0": "AVANT", "P1": "REPOS", "P2": "ARRIERE"}, repos="P1", effet="S’oriente ; le débit n’est pas simulé")
decor("SUP_031", "Tubes sous la casquette : leur lumière suit PANEL (lampes du poste)")
for k, x in ((1, "G"), (2, "D")):
    reprise("SUP_032", "PARE_SOLEIL_" + x, noeud="SUP_032_%02d" % k, mention=BOUGE, effet="S’abaisse et se relève d’un clic", son=(CO, 12))
inter("SUP_033", "OXYGENE_PASSAGERS", ("SAFETY", "PASSENGER_OXYGEN"), "PASSENGER OXYGEN : masques des passagers", "Masques_Passagers", "OXY_PASSAGERS_POS", son=(OV, 1), circuit="Circuit_PASS_MASKS", zone={"DEPLOY": "DEPLOY", "STBY": "STBY"}, repos="STBY", effet="DEPLOY sort les masques des passagers et consomme l’oxygène ; STBY : ils sortent seuls si la cabine dépasse 13 500 ft")
garde("SUP_034", "CAPOT_OXYGENE", ("SAFETY", "CAPOT_OXYGENE"), "Cache de PASSENGER OXYGEN", "OXY_CACHE", son=(OV, 9), effet="Se lève d’un clic ; rabattu, il ramène PASSENGER OXYGEN sur STBY")
inter("SUP_035", "OXYGENE", ("SAFETY", "OXYGEN"), "OXYGEN : bouteille", "Oxygene", "OXYGENE_POS", son=(OV, 1), zone={"ON": "ON", "OFF": "OFF"}, repos="OFF", effet="Ouvre la bouteille d’oxygène : masques du poste et des passagers")

# ================================================================== PANNEAU DE DISJONCTEURS
inter("DIS_001", "BARRE_LIAISON", ("ELECTRICAL", "ESS_BUS_TIE"), "ESS BUS TIE : liaison des barres", "Barre_Liaison", "ESS_TIE", son=(PA, 1), zone={"NORM": "NORM", "EMER": "EMER"}, circuit="Ligne_TIE", effet="EMER : sans génératrice, la batterie ne nourrit plus que les barres essentielles")
garde("DIS_002", "CAPOT_LIAISON", ("ELECTRICAL", "CAPOT_ESS_BUS_TIE"), "Cache de ESS BUS TIE", "TIE_CACHE", effet="Se lève d’un clic ; rabattu, il ramène ESS BUS TIE sur NORM")
CHARGE = {"reseau": "toute une barre"}
for code, d in ELEC["disjoncteurs"].items():
    grav = (CAT[code].get("gravure") or d["ligne"].replace("Ligne_", "").replace("_", " ")).strip()
    coupe = ", ".join(d["circuits"]) or ("la barre " + str(d.get("barre_protegee") or ""))
    ligne(code, "DISJ_" + code[4:], "ASOBO_CT_Toggleable_Button_Template", ("ELECTRICAL", "BREAKER_" + code[4:]), "%s : disjoncteur de %s A" % (grav.replace("'", "’"), str(d["calibre"]).replace(".", ",")), jeu="Disjoncteur", reglage="ASOBO_Line_Breaker_Settings_Config",
          parametres=O(LINE_ID="'%s'_n" % d["ligne"]), variable="A:LINE BREAKER PULLED:'%s'_n" % d["ligne"], circuit=d["circuits"], son=(PA, 8), effet="Tiré : coupe vraiment " + coupe, zone={"OFF": "ENFONCE", "ON": "TIRE"}, repos="OFF", nom="Disjoncteur " + grav)
for c in ("DIS_044", "DIS_076"): decor(c, "Trou bouché")
for c in ("DIS_036", "DIS_037", "DIS_081"): decor(c, "Plaque sans disjoncteur")

# ================================================================== PLANCHE GAUCHE
for c, k in (("GAU_001", 1), ("DRO_004", 2)):
    ligne(c, "AFFICHAGE_SECOURS_%d" % k, "ASOBO_CT_Toggleable_Button_Template", ("INSTRUMENT", "DISPLAY_BACKUP_%d" % k), "DISPLAY BACKUP : affichage de secours", jeu="Affichage", variable="L:1:TBM960_BACKUP_%d_POS" % k, son=(PA, 3), circuit="Circuit_PFD_%d" % k, repos="NORMAL",
          effet="Enfoncé : l’écran de pilotage montre aussi le bandeau moteur")
for c, k, cote in (("GAU_002", 1, "gauche"), ("DRO_005", 2, "droit")):
    molette(c, "BARO_%d" % k, ("INSTRUMENT", "BARO_%d" % k), "BARO : calage de l’altimètre %s" % cote, si("Circuit_PFD_%d" % k, "(>H:AS3000_PFD_%d_BARO_INC)" % k), si("Circuit_PFD_%d" % k, "(>H:AS3000_PFD_%d_BARO_DEC)" % k),
            si("Circuit_PFD_%d" % k, "(>H:AS3000_PFD_%d_BARO_PUSH)" % k), "Appui : 1013 hPa (STD)", circuit="Circuit_PFD_%d" % k, effet="Calage de l’altimètre du PFD %s ; appui : calage standard" % cote)
pous("GAU_003", "SIEGES_MASTER", ("PNEUMATICS", "SEATS_HTRS_MASTER"), "SEATS HTRS MASTER : sièges chauffants", bascule("SIEGES"), valeur=texte(L("SIEGES"), "Autorisés (ON)", "Coupés (OFF)"), circuit="Circuit_MASTER", effet="Autorise le chauffage des sièges, avec la génératrice principale ou le groupe de parc")
VU_R = "%s %s %s %s (>K:MASTER_WARNING_ACKNOWLEDGE)" % (L("ROUGES"), M("ROUGES_VUS"), L("ROUGES_B"), M("ROUGES_B_VUS")); VU_A = "%s %s %s %s (>K:MASTER_CAUTION_ACKNOWLEDGE)" % (L("AMBRES"), M("AMBRES_VUS"), L("AMBRES_B"), M("AMBRES_B_VUS"))
reprise("GAU_005", "MASTER_WARNING", effet="Éteint le voyant et acquitte les alarmes rouges", circuit=PAN, son=(PA, 3)); C[-1]["codes"] = O(ON_EVENT=VU_R); C[-1]["evenements"] = ["K:MASTER_WARNING_ACKNOWLEDGE"]
reprise("GAU_006", "MASTER_CAUTION", effet="Éteint le voyant et acquitte les alarmes ambre", circuit=PAN, son=(PA, 3)); C[-1]["codes"] = O(ON_EVENT=VU_A); C[-1]["evenements"] = ["K:MASTER_CAUTION_ACKNOWLEDGE"]
decor("GAU_007", "Les deux écrans de l’instrument de secours : l’image vient de la page de secours (zone g3000)", nom="Instrument de secours MD302")
PAS_MD = "%s 0 > if{ %s } els{ 1 }" % (L("MD302_PAS"), L("MD302_PAS"))          # 1 hPa ou 0,01 pouce : la page de l'instrument écrit la valeur d'un cran
molette("GAU_008", "MD302", ("INSTRUMENT", "MD302"), "Instrument de secours MD302", "%s l0 %s * + 1100 min %s" % (L("MD302_CALAGE"), PAS_MD, M("MD302_CALAGE")), "%s l0 %s * + 745 max %s" % (L("MD302_CALAGE"), PAS_MD, M("MD302_CALAGE")), appui=bascule("MD302_MENU"), long_="%s ! if{ %s }" % (CIR("Circuit_STBY_INSTR"), bascule("MD302")), bulle_appui="Appui : réglage de la lumière ; 2 s : marche ou arrêt, sur la pile seulement",
        bulle_valeur="%s if{ %s } els{ %s }" % (L("MD302_HPA"), format_(L("MD302_CALAGE"), "%d hPa"), format_(L("MD302_CALAGE") + " 0.0295299831 *", "%.2f inHg")), circuit="Circuit_STBY_INSTR",
        effet="Calage de l’altimètre de secours, réglage de sa lumière ; marche et arrêt quand il n’a plus que sa pile (une heure)")
decor("GAU_009", "Écran PFD gauche : l’image vient du G3000", nom="Écran PFD gauche")
for c, nom, evt, circ in (("GAU_010", "PFD gauche", "PFD_1", "Circuit_PFD_1"), ("CEN_030", "MFD", "MFD", "Circuit_MFD"), ("DRO_002", "PFD droit", "PFD_2", "Circuit_PFD_2")):
    for k in range(1, 13):
        pous(c, "TOUCHE_%s_%02d" % (evt, k), ("INSTRUMENT", "%s_SOFTKEY_%02d" % (evt, k)), "%s : touche %d" % (nom, k), si(circ, "(>H:AS3000_%s_SOFTKEYS_%d)" % (evt, k)), noeud="%s_%02d" % (c, k), son=(PA, 4), circuit=circ, effet="Touche %d sous l’écran : la fonction écrite au-dessus d’elle" % k)
for c in ("GAU_011", "CEN_031", "DRO_003"): decor(c, "Logements de carte du G3000")
pous("GAU_012", "LUM_DISJONCTEURS", ("LIGHTING", "CB_LIGHT"), "CB LIGHT : éclairage des disjoncteurs", bascule("LUM_DISJ"), valeur=texte(L("LUM_DISJ"), "Allumé (ON)", "Éteint (OFF)"), circuit="Circuit_CB_LIGHT", effet="Allume la réglette au-dessus du panneau de disjoncteurs")
pous("GAU_014", "HORAMETRE", ("INSTRUMENT", "HOURMETER"), "HOURMETER : heures de la cellule", "10 " + M("HORAMETRE_T"), valeur=format_(L("U_H_CELL"), "%.1f h"), effet="Montre pendant 10 s les heures de la cellule, sur l’afficheur et dans la bulle")
decor("GAU_015", "Afficheur des heures : gris au repos, chiffres pendant 10 s après le poussoir DISPLAY")
visible("HORAMETRE_VITRE", "GAU_015_VERRE", L("HORAMETRE_ECRAN"), "Chiffres du compteur d’heures, seulement pendant l’affichage")
garde("GAU_017", "CAPOT_MICRO", ("AUDIO", "CAPOT_MICRO"), "Cache de MICRO/MASK", "MICRO_CACHE")
pous("GAU_016", "MICRO", ("AUDIO", "MICRO_MASK"), "MICRO/MASK : choix du micro", bascule("MICRO_MASQUE"), valeur=texte(L("MICRO_MASQUE"), "Micro du masque (MASK)", "Micro du casque (MICRO)"), mention=BOUGE, circuit="Circuit_AUDIO", effet="Change d’inscription ; la voix n’est pas simulée")
pous("GAU_018", "PHARE_GIVRE", ("LIGHTING", "ICE_LIGHT"), "ICE LIGHT : phare d’aile", bascule("LUM_GIVRE"), valeur=texte(L("LUM_GIVRE"), "Allumé (ON)", "Éteint (OFF)"), circuit="CircuitGivre", effet="Éclaire le bord d’attaque de l’aile gauche")

MODE = R("""
if CIR("CircuitPanneau"):
    if L_DEGIV_MAN:
        L_DEGIV_MAN = 0
        L_SEPARATEUR = L_GIVRE
    else:
        L_DEGIV_MAN = 1
        L_SEPARATEUR = 1
        L_BOUDINS = 1
        L_HELICE_DEGIV = 1
        L_PAREBRISE = 1
        L_GIVRE_T = 0
""")
SEPA = R("""
if CIR("CircuitPanneau") and (L_DEGIV_MAN or not L_GIVRE): L_SEPARATEUR = not L_SEPARATEUR
""")
def en_man(var): return R('if CIR("CircuitPanneau") and L_DEGIV_MAN: L_%s = not L_%s' % (var, var))
def etat_man(var): return "%s if{ 'En marche%s' } els{ 'Arrêt%s' }" % (L(var), "", "")
AIDE = " (sur AUTO : appuyer d’abord sur la touche de mode)"
pous("GAU_019", "DEGIV_MODE", ("DEICE", "DEICE_MODE"), "DE ICE : mode automatique ou manuel", MODE, valeur=texte(L("DEGIV_MAN"), "Manuel (MAN)", "Automatique (AUTO)"), circuit=("Circuit_ICE_DETEC", PAN), effet="AUTO : tout se met en marche dès que le détecteur voit du givre ; MAN : tout part en marche, puis chaque touche agit seule")
pous("GAU_020", "SEPARATEUR", ("DEICE", "INERT_SEP"), "INERT SEP : séparateur inertiel", SEPA, valeur="%s 99.9 > if{ 'Sorti (ON)' } els{ %s 0.1 < if{ 'Rentré (OFF)' } els{ 'En mouvement' } }" % (L("SEPARATEUR_POS"), L("SEPARATEUR_POS")), circuit="Circuit_INERT_DE_ICE", effet="Volet de l’entrée d’air du moteur, 40 s de course ; sur AUTO avec du givre il ne peut pas rentrer")
for c, comp, evt, nom, var, circ, quoi in (("GAU_021", "BOUDINS", "AIRFRAME", "AIRFRAME : boudins des ailes et des empennages", "BOUDINS", "Circuit_AIRFRAME_DE_ICE", "Boudins gonflés par cycles de 67 s"),
                                           ("GAU_022", "HELICE_DEGIV", "PROP", "PROP : dégivrage de l’hélice", "HELICE_DEGIV", "Circuit_PROP_DE_ICE", "Pales chauffées par cycles de 180 s"),
                                           ("GAU_023", "PAREBRISE", "WINDSHIELD", "WINDSHIELD : pare-brise chauffant", "PAREBRISE", "Circuit_L_WS_DE_ICE", "Vitres chauffées jusqu’à 45 °C")):
    pous(c, comp, ("DEICE", evt), nom, en_man(var), valeur="%s if{ %s if{ 'En marche (MAN)' } els{ 'En marche (AUTO)' } } els{ %s if{ 'Arrêt (MAN)' } els{ 'Prêt (AUTO)' } }" % (L(var), L("DEGIV_MAN"), L("DEGIV_MAN")), circuit=(circ,) + (("Circuit_R_WS_DE_ICE",) if comp == "PAREBRISE" else ()), effet=quoi + " ; la touche agit seule en mode MAN")
pous("GAU_024", "PITOTS", ("DEICE", "PITOT_STALL"), "PITOT et STALL HTR : sondes chauffées", bascule("PITOT"), valeur=texte(L("PITOT"), "En marche (ON)", "Arrêt (OFF)"), circuit=("Circuit_PITOT_L", "Circuit_PITOT_R_STALL"), effet="Chauffe les deux pitots et la palette de décrochage")
for c, n in (("GAU_025", "avant"), ("GAU_026", "gauche"), ("GAU_027", "droit")): decor(c, "Voyant vert du train %s : voir la liste des voyants" % n, nom="Voyant du train " + n)
decor("GAU_028", "Voyant rouge du train : voir la liste des voyants")
reprise("GAU_029", "TRAIN", jeu="Train", effet="Rentre et sort le train ; bloqué sorti quand l’avion est au sol", circuit=("CircuitTrain", "Circuit_LDG_CONT"), son=(PA, 11), zone={"DOWN": "DN", "UP": "UP"})
decor("GAU_030", "Lampe ambre dans la palette du levier : voir la liste des voyants")
reprise("GAU_031", "CHECK_DOWN", effet="Tenu : les vertes des jambes verrouillées scintillent", circuit="Circuit_LDG_SIG")
reprise("GAU_032", "LIGHT_TEST", effet="Tenu : tous les voyants du train clignotent", circuit="Circuit_LDG_SIG")
reprise("GAU_033", "FREIN_PARC", jeu="Frein_Parc", effet="Serre et desserre les freins", son=(PA, 7), zone={"RELEASED": "OFF", "ON": "ON"})
def bouche(c, comp, var, qui):
    """bouche d'air ronde : une seule zone de clic, cinq orientations ; la première animation monte et descend, la seconde va de gauche à droite"""
    inter(c, comp, ("PNEUMATICS", comp), "Bouche d’air (%s)" % qui, "Bouche_Ronde", var, gabarit="ASOBO_CT_Knob_Template", mention=BOUGE, son=(CO, 6), zone={"P0": "BAS", "P1": "NEUTRE", "P2": "NEUTRE", "P3": "NEUTRE", "P4": "HAUT"}, repos="P2", effet="S’oriente ; le débit n’est pas simulé")
    anime(comp + "_LATERAL", c + "_ROTATION2", "%s 1 == if{ {%s_ROTATION2:GAUCHE} } els{ %s 3 == if{ {%s_ROTATION2:DROITE} } els{ {%s_ROTATION2:NEUTRE} } }" % (L(var), c, L(var), c, c), 300, "La bouche tourne à gauche ou à droite")


bouche("GAU_034", "BOUCHE_PILOTE", "BOUCHE_PILOTE", "pilote"); decor("GAU_035", "Prise USB"); decor("GAU_036", "Prise de micro-casque"); decor("GAU_037", "Plaquette")
pous("GAU_038", "ANCILL", ("COMMON", "ANCILL"), "ANCILL.", bascule("ANCILL"), valeur=texte(L("ANCILL"), "Marche (ON)", "Arrêt (OFF)"), mention=BOUGE, circuit=PAN, effet="Change d’inscription ; le manuel ne dit pas ce que la touche commande")
garde("GAU_039", "CAPOT_ANCILL", ("COMMON", "CAPOT_ANCILL"), "Cache de ANCILL.", "ANCILL_CACHE")

# ================================================================== CENTRE : HomeSafe, panneau du pilote automatique, MFD
ENGAGE = "3 %s (>K:YAW_DAMPER_ON)" % M("PA_VOULU")          # PA_VOULU : la touche a demandé le pilote automatique ; sans elle, AUTO_PILOTE le coupe au sol. L’amortisseur de lacet s’engage avec lui
APON = "(A:AUTOPILOT MASTER, Bool) ! %s 2 == and if{ %s (>K:AP_MASTER) } (>K:AP_WING_LEVELER_ON) (>K:AP_PITCH_LEVELER_ON)" % (L("AP_TRIMS"), ENGAGE)
pous("CEN_001", "HOMESAFE", ("SAFETY", "HOMESAFE"), "HOMESAFE : tenir appuyé une seconde", "", RELACHE_LONG, codes=O(ON_LONG_PRESS_EVENT=une_fois(si("Circuit_HOME_SAFE", "1 %s 0 %s %s" % (M("HOMESAFE"), M("HOMESAFE_T"), APON))), LONG_PRESS_DURATION="1"), circuit="Circuit_HOME_SAFE", son=(PA, 3), effet="Met l’avion à plat et affiche le message pendant 15 s ; l’atterrissage automatique n’est pas simulé ; deux appuis sur AP/TRIM DISC l’annulent")
pous("CEN_002", "NIVEAU", ("AUTOPILOT", "LVL"), "LVL : remettre l’avion à plat", si("Circuit_AP_CTRL", APON), circuit="Circuit_AP_CTRL", effet="Le pilote automatique remet les ailes à plat et arrête la montée ou la descente (mode LVL)")
decor("CEN_005", "Micro de l’enregistreur"); decor("CEN_006", "Plaque d’immatriculation")
XFR = bascule("XFR")
AP = [("CEN_008", "HDG", "HDG : suivre le cap", "(>K:AP_PANEL_HEADING_HOLD)", "Tient le cap affiché"), ("CEN_009", "APR", "APR : approche", "(>K:AP_APR_HOLD)", "Arme l’approche"), ("CEN_010", "NAV", "NAV : suivre la route", "(>K:AP_NAV1_HOLD)", "Suit la route du plan de vol ou de la radio"),
      ("CEN_011", "FD", "FD : directeur de vol", "1 (>K:TOGGLE_FLIGHT_DIRECTOR)", "Montre ou cache les barres du directeur de vol"), ("CEN_012", "AP", "AP : pilote automatique", "%s 2 == if{ (A:AUTOPILOT MASTER, Bool) ! if{ %s } (>K:AP_MASTER) }" % (L("AP_TRIMS"), ENGAGE), "Engage le pilote automatique et l’amortisseur de lacet, ou coupe le pilote automatique ; AP/TRIMS doit être sur ON"), ("CEN_013", "YD", "YD : amortisseur de lacet", "%s 2 == if{ (>K:YAW_DAMPER_TOGGLE) }" % L("AP_TRIMS"), "Engage ou coupe l’amortisseur de lacet"),
      ("CEN_014", "ALT", "ALT : tenir l’altitude", "(>K:AP_PANEL_ALTITUDE_HOLD)", "Tient l’altitude présente"), ("CEN_015", "VS", "VS : vitesse verticale", "(>K:AP_PANEL_VS_HOLD)", "Tient la vitesse verticale réglée par la molette DN/UP"), ("CEN_016", "FLC", "FLC : monter ou descendre à vitesse constante", "(>K:FLIGHT_LEVEL_CHANGE)", "Tient la vitesse en changeant d’altitude"),
      ("CEN_017", "AT", "AT : manette automatique", "(>K:AUTO_THROTTLE_ARM)", "Au sol : arme le mode décollage (TO). En vol : engage ou débraye la manette automatique"), ("CEN_018", "BC", "BC : approche en route inverse", "(>K:AP_BC_HOLD)", "Approche en route inverse"), ("CEN_019", "BANK", "BANK : inclinaison limitée", "(>K:AP_MAX_BANK_INC)", "Limite l’inclinaison, si l’avion déclare deux valeurs"),
      ("CEN_021", "VNV", "VNV : descente du plan de vol", "(L:XMLVAR_VNAVButtonValue, Bool) ! (>L:XMLVAR_VNAVButtonValue, Bool)", "Suit le profil de descente du plan de vol")]
for c, x, b, k, eff in AP: pous(c, "AP_" + x, ("AUTOPILOT", "AFCS_" + x), b, si("Circuit_AP_CTRL", k), circuit="Circuit_AP_CTRL", son=(PA, 4), effet=eff)
pous("CEN_020", "AP_XFR", ("AUTOPILOT", "AFCS_XFR"), "XFR : PFD suivi par le pilote automatique", si("Circuit_AP_CTRL", XFR), valeur=texte(L("XFR"), "PFD droit", "PFD gauche"), circuit="Circuit_AP_CTRL", son=(PA, 4), mention=BOUGE, effet="La flèche change de côté ; le pilote automatique du jeu ne suit qu’un seul PFD")
MACH = "(A:AUTOPILOT MANAGED SPEED IN MACH, Bool)"
CAP = "1 (A:AUTOPILOT HEADING LOCK DIR:1, degrees) l0 + dnor (>K:2:HEADING_BUG_SET)"
VIT = "(L:XMLVAR_SpeedIsManuallySet, Bool) if{ %s if{ 1 (A:AUTOPILOT MACH HOLD VAR:1, mach) 0.01 l0 * + 100 * (>K:2:AP_MACH_VAR_SET) } els{ 1 (A:AUTOPILOT AIRSPEED HOLD VAR:1, knots) l0 + 0 max (>K:2:AP_SPD_VAR_SET) } }" % MACH
G = lambda k: si("Circuit_AP_CTRL", k)
molette("CEN_022", "CAP", ("AUTOPILOT", "HEADING"), "HDG : cap voulu", G(CAP), G(CAP), G("(>H:Garmin_AP_HDG_Sync)"), "Appui : prend le cap présent (SYNC)", circuit="Circuit_AP_CTRL", bulle_valeur=format_("(A:AUTOPILOT HEADING LOCK DIR:1, degrees)", "%03d°"), effet="Règle le cap que suit HDG")
for c, k in (("CEN_023", 1), ("CEN_026", 2)):
    molette(c, "ROUTE_%d" % k, ("AUTOPILOT", "COURSE_%d" % k), "CRS%d : route voulue" % k, G("(>H:AS3000_PFD_%d_CRS_INC)" % k), G("(>H:AS3000_PFD_%d_CRS_DEC)" % k), G("(>H:AS3000_PFD_%d_CRS_PUSH)" % k), "Appui : route directe (DIR)", circuit="Circuit_AP_CTRL", effet="Règle la route du PFD %s" % ("gauche" if k == 1 else "droit"))
molette("CEN_024", "ALTITUDE", ("AUTOPILOT", "ALTITUDE"), "ALT SEL : altitude voulue", G("0 100 (>K:2:AP_ALT_VAR_INC)"), G("0 100 (>K:2:AP_ALT_VAR_DEC)"), G("(A:INDICATED ALTITUDE, feet) (>K:AP_ALT_VAR_SET_ENGLISH)"), "Appui : prend l’altitude présente (SYNC)", circuit="Circuit_AP_CTRL", bulle_valeur=format_("(A:AUTOPILOT ALTITUDE LOCK VAR:0, feet)", "%d ft"), effet="Règle l’altitude à atteindre, par cent pieds")
molette("CEN_025", "VITESSE", ("AUTOPILOT", "SPEED"), "SPD : vitesse voulue", G(VIT), G(VIT), G("(>K:AP_MANAGED_SPEED_IN_MACH_TOGGLE) %s (>L:XMLVAR_AirSpeedIsInMach)" % MACH), "Appui : nœuds ou Mach", circuit="Circuit_AP_CTRL", bulle_valeur="(L:XMLVAR_SpeedIsManuallySet, Bool) if{ (A:AUTOPILOT AIRSPEED HOLD VAR:1, knots) '%d kt' (F:Format) } els{ 'Donnée par le FMS' }", effet="Règle la vitesse ; la bague doit être sur MAN")
ligne("CEN_027", "BAGUE_VITESSE", "ASOBO_CT_Knob_Template", ("AUTOPILOT", "SPEED_FMS_MAN"), "FMS ou MAN : qui donne la vitesse", jeu="Vitesse_Voulue", zone={"FMS": "FMS (gauche)", "MAN": "MAN (droite)"}, son=(PA, 7), circuit="Circuit_AP_CTRL", variable="L:XMLVAR_SpeedIsManuallySet", effet="Vitesse donnée par le plan de vol, ou par la molette SPD",
      codes=O(POS_FMS_CHECK="(L:XMLVAR_SpeedIsManuallySet, Bool) !", POS_MAN_CHECK="(L:XMLVAR_SpeedIsManuallySet, Bool)", POS_FMS_CODE="0 (>L:XMLVAR_SpeedIsManuallySet, Bool)", POS_MAN_CODE="1 (>L:XMLVAR_SpeedIsManuallySet, Bool)"))
DNUP = "(A:AUTOPILOT FLIGHT LEVEL CHANGE, Bool) if{ %s if{ (A:AUTOPILOT MACH HOLD VAR, number) 100 * l0 - 0 max (>K:AP_MACH_VAR_SET) } els{ (A:AUTOPILOT AIRSPEED HOLD VAR, knots) l0 - 0 max (>K:AP_SPD_VAR_SET) } } els{ (A:AUTOPILOT VERTICAL HOLD:1, Bool) if{ 1 (A:AUTOPILOT VERTICAL HOLD VAR:1, feet per minute) 100 l0 * + (>K:2:AP_VS_VAR_SET_ENGLISH) } els{ (A:AUTOPILOT PITCH HOLD, Bool) if{ (A:AUTOPILOT PITCH HOLD REF, degrees) 0.2 l0 * - 25 / 1 min -1 max 16384 * (>K:AP_PITCH_REF_SET) } } }" % MACH
molette("CEN_028", "MOLETTE_VERTICALE", ("AUTOPILOT", "PITCH_WHEEL"), "DN/UP : vitesse verticale, vitesse ou assiette", G(DNUP), G(DNUP), circuit="Circuit_AP_CTRL", effet="Selon le mode : vitesse verticale (VS), vitesse (FLC) ou assiette")
decor("CEN_029", "Écran MFD : l’image vient du G3000", nom="Écran MFD")

# ================================================================== contrôleurs tactiles
for k, (ecr, haut, cote, touches, bas) in enumerate((("CEN_032", "CEN_033", "gauche", "CEN_034", "CEN_035"), ("CEN_036", "CEN_037", "droit", "CEN_038", "CEN_039")), 1):
    H, cir = "AS3000_TSC_Horizontal_%d_" % k, "Circuit_TOUCH_CTRL_%d" % k; h = lambda n, cir=cir, H=H: si(cir, "(>H:%s%s)" % (H, n))
    decor(ecr, "Le doigt ou la souris touche l’image du G3000 : aucun composant ici", nom="Écran tactile " + cote); C[-1]["mention"] = AGIT
    molette(haut, "GTC_%d_GRANDE" % k, ("INSTRUMENT", "GTC_%d_TOP_LARGE" % k), "Écran tactile %s : grande molette" % cote, h("TopKnob_Large_INC"), h("TopKnob_Large_DEC"), circuit=cir, effet="Fréquences et choix dans les pages")
    molette(haut, "GTC_%d_PETITE" % k, ("INSTRUMENT", "GTC_%d_TOP_SMALL" % k), "Écran tactile %s : petite molette" % cote, h("TopKnob_Small_INC"), h("TopKnob_Small_DEC"), appui=h("TopKnob_Push"), long_=h("TopKnob_Push_Long"), bulle_appui="Appui : valider ou changer de radio ; 2 s : échanger", noeud=haut + "_PETIT", circuit=cir, effet="Fréquences et choix dans les pages ; appui court et appui long")
    for j, n in enumerate(("PFD", "MFD", "NAV/COM"), 1):
        pous(touches, "GTC_%d_TOUCHE_%d" % (k, j), ("INSTRUMENT", "GTC_%d_KEY_%d" % (k, j)), "Écran tactile %s : %s" % (cote, n), h("SoftKey_%d" % j), noeud="%s_%02d" % (touches, j), son=(PA, 4), circuit=cir, effet="Donne à l’écran tactile la main sur : " + n)
    molette(bas, "GTC_%d_BASSE" % k, ("INSTRUMENT", "GTC_%d_BOTTOM" % k), "Écran tactile %s : molette du bas" % cote, h("BottomKnob_Small_INC"), h("BottomKnob_Small_DEC"), h("BottomKnob_Push"), "Appui : valider", circuit=cir, effet="Échelle de la carte ou volume")

# ================================================================== CENTRE : pressurisation, air
pous("CEN_040", "DUMP", ("PNEUMATICS", "DUMP"), "DUMP : vider la pression de cabine", bascule("DUMP"), valeur=texte(L("DUMP"), "Pression vidée (DUMP)", "Normal (NORM)"), circuit=("Circuit_CPCS_PWR1", "Circuit_CPCS_PWR2"), effet="Fait monter la cabine jusqu’à l’altitude de l’avion, 14 300 ft au plus")
garde("CEN_041", "CAPOT_DUMP", ("PNEUMATICS", "CAPOT_DUMP"), "Cache de DUMP", "DUMP_CACHE", effet="Se lève d’un clic ; rabattu, il ramène DUMP sur NORM")
inter("CEN_042", "AIR_MOTEUR", ("PNEUMATICS", "BLEED"), "BLEED : air pris au moteur", "Air_Moteur", "BLEED", son=(PA, 1), zone={"OFF": "OFF/RST", "AUTO": "AUTO"}, circuit="Circuit_CAB_BLEED", effet="AUTO : le moteur met la cabine en pression et la chauffe ; OFF : la cabine monte avec l’avion")
inter("CEN_043", "VENTILATION", ("PNEUMATICS", "FAN"), "FAN : ventilation", "Ventilation", "FAN", gabarit="ASOBO_CT_Knob_Template", son=(PA, 7), zone={"OFF": "OFF", "AUTO": "AUTO", "V1": "V1", "V2": "V2", "V3": "V3", "V4": "V4"}, circuit="Circuit_AIR_COND", effet="Règle la vitesse à laquelle la température du poste et de la cabine rejoint la valeur voulue")
rheostat("CEN_044", "TEMPERATURE", ("PNEUMATICS", "TEMP"), "TEMP : température voulue", "TEMP", son=(PA, 5), circuit="Circuit_AIR_COND", zone={"0": "FROID", "100": "CHAUD"}, bulle_valeur=format_("%s 0.14 * 16 + near" % L("TEMP"), "%d °C"), effet="De 16 à 30 °C ; affichée à l’écran")
pous("CEN_045", "CABINE_CTRL", ("PNEUMATICS", "CABIN_CTRL"), "CABIN CTRL : qui règle la cabine", bascule("CABINE_CTRL"), valeur=texte(L("CABINE_CTRL"), "Le poste", "La cabine"), circuit="Circuit_AIR_COND", effet="Allumé : TEMP règle aussi la cabine ; éteint : la cabine reste à 22 °C")
pous("CEN_046", "DESEMBUAGE", ("PNEUMATICS", "DEFOG"), "DEFOG : air chaud sur les vitres", bascule("DESEMBUAGE"), valeur=texte(L("DESEMBUAGE"), "En marche (10 min)", "Arrêt"), circuit="Circuit_AIR_COND", effet="S’arrête tout seul après 10 minutes ; la buée n’est pas simulée", mention=BOUGE)

# ================================================================== PLANCHE DROITE
decor("DRO_001", "Écran PFD droit : l’image vient du G3000", nom="Écran PFD droit")
inter("DRO_006", "STATIQUE", ("INSTRUMENT", "ALTERNATE_STATIC"), "ALTERNATE STATIC : prise statique de secours", "Tirette", "STATIQUE_POS", gabarit="ASOBO_CT_Lever_Template", son=(PA, 12), zone={"CLOSED": "POUSSE", "OPEN": "TIRE"}, effet="Tirée, l’instrument de secours prend la pression du poste : sa vitesse et son altitude changent un peu")
inter("DRO_007", "AIR_SECOURS", ("PNEUMATICS", "RAM_AIR"), "EMERGENCY RAM AIR : air du dehors", "Tirette", "RAM_AIR", gabarit="ASOBO_CT_Lever_Template", son=(PA, 12), zone={"CLOSED": "POUSSE", "OPEN": "TIRE"}, effet="Ouvre une prise d’air : la pression de cabine tombe")
ligne("DRO_008", "VERROU_AIR_SECOURS", "ASOBO_CT_Simple_Interaction_Template", ("PNEUMATICS", "RAM_AIR_LOCK"), "Verrou de EMERGENCY RAM AIR", codes=O(ON_EVENT=bascule("RAM_AIR")), son=(PA, 3), effet="Presser le verrou libère la tirette : elle sort ou rentre")
anime("VERROU_AIR_SECOURS_MOUVEMENT", "DRO_008", "%s if{ {DRO_008:TIRE} } els{ {DRO_008:RELACHE} }" % L("RAM_AIR"), 300, "Le verrou suit la tirette")
decor("DRO_009", "Prises USB"); decor("DRO_010", "Réglette du panneau de disjoncteurs : allumée par CB LIGHT"); bouche("DRO_011", "BOUCHE_DROITE", "BOUCHE_DROITE", "place droite"); decor("DRO_012", "Logement vide")

# ================================================================== CONSOLE
reprise("CON_001", "MANETTE", change={"IDLE_ANIM_PERCENT": "{CON_001:IDLE}"}, effet="Puissance, ralenti et inversion ; cran au ralenti : relâcher puis reprendre pour passer en inversion", circuit=(), son=(PE, 10))
anime("MANETTE_TOILE", "CON_001_TOILE", "(B:ENGINE_THROTTLE_1, percent over 100) sp0 l0 0.2 < if{ l0 5 * {CON_001_TOILE:IDLE} {CON_001_TOILE:REV} - * {CON_001_TOILE:REV} + } els{ l0 0.2 - 1.25 * {CON_001_TOILE:MAX} {CON_001_TOILE:IDLE} - * {CON_001_TOILE:IDLE} + }", 100, "La toile de la fente suit la manette")
C.append(O(code="CON_002", noeud="CON_002", composant="GACHETTE", nom="Gâchette de la manette", gravure="", zone="CON", mention=AGIT, effet="Se lève d’elle-même quand la manette passe sous le ralenti (inversion)", gabarit="ASOBO_GT_Anim_Template", evenements=[], circuit=[], liee=True))
anime("GACHETTE", "CON_002", ancien("GACHETTE")[1]["ANIM_CODE"], 400, "La gâchette se lève sous le ralenti")
pous("CON_003", "TOGA", ("ENGINE", "TOGA"), "TO/GA : décollage ou remise des gaz", "(>K:AUTO_THROTTLE_TO_GA)", circuit="Circuit_AP_CTRL", son=(PE, 3), effet="Appelle le mode décollage ou remise des gaz du directeur de vol")
pous("CON_004", "AT_DISC", ("ENGINE", "AT_DISC"), "AT DISC : couper la manette automatique", "0 (>K:AUTO_THROTTLE_DISCONNECT)", circuit="Circuit_AP_CTRL", son=(PE, 3), effet="Débraye la manette automatique, ou acquitte son annonce")
reprise("CON_005", "VOLETS", jeu="Volets", effet="Volets : rentrés, décollage, atterrissage", circuit=("CircuitVolets", "Circuit_FLAPS_SIG"), son=(PE, 1))
anime("VOLETS_CRAN", "CON_005_TRANSLATION", "%s 0 > if{ {CON_005_TRANSLATION:PASSAGE} } els{ {CON_005_TRANSLATION:CRAN} }" % L("VOLETS_T"), 500, "Le levier sort de son cran pendant le passage")
reprise("CON_006", "COMPENSATEUR_PROFONDEUR", effet="Compensateur de profondeur à la main, sans courant", son=(PE, 13))
reprise("CON_007", "COMPENSATEUR_AILERONS", jeu="Comp_Ailerons", zone={"LEFT": "L", "NEUTRAL": "NEUTRE", "RIGHT": "R"}, effet="Compensateur électrique des ailerons ; revient seul au milieu", circuit="Circuit_AIL_TRIM", son=(PE, 1), repos="NEUTRAL")
reprise("CON_008", "GND_FEATHER", effet="Drapeau au sol : hélice en drapeau, avion arrêté et ralenti depuis 5 s", circuit=("Circuit_FADEC_CH_A", "Circuit_FADEC_CH_B"), son=(PE, 3))
reprise("CON_009", "GND_FEATHER_GARDE", mention=BOUGE, effet="Cache du bouton GND FEATHER", son=(PE, 9))
reprise("CON_010", "SELECTEUR_CARBURANT", jeu="Selecteur", zone={"LEFT": "L", "RIGHT": "R", "OFF": "OFF"}, effet="Réservoir gauche, droit, ou fermé (OFF coupe le moteur)", son=(PE, 7))
anime("SELECTEUR_TIRE", "CON_010_TRANSLATION", "%s 0 > if{ {CON_010_TRANSLATION:TIRE} } els{ {CON_010_TRANSLATION:ENFONCE} }" % L("SELECTEUR_T"), 500, "La poignée se tire pour aller sur OFF ou en revenir")

# ------------------------------------------------------------------ trappe de secours du train
ligne("SOL_001", "TRAPPE_POMPE", "ASOBO_CT_Toggle_Interaction_Template", ("LANDING", "TRAPPE_POMPE"), "Trappe de la pompe du train", mention=BOUGE, son=(PE, 9), anim="SOL_001_TRANSLATION", variable="L:1:TBM960_TRAPPE_POMPE", effet="S’ouvre sur la pompe à main et le sélecteur",
      parametres=O(ANIM_NAME="SOL_001_TRANSLATION", VAR_NAME="TBM960_TRAPPE_POMPE", VAR_SCOPE="L:1", LERP_MANUALLY="True", PROGRESS_VAR_NAME="TBM960_TRAPPE_POMPE_POSITION", PROGRESS_PER_SECOND="0.5",
                   GET_PROGRESS_VAR_IN_PERCENT="(L:1:TBM960_TRAPPE_POMPE_POSITION) 0.22 - 0.56 / 0 max 1 min 100 *", RESET_CONDITION="%s ! %s ! and" % (L("BYPASS"), L("POMPE_MAIN"))))      # se lève (0 à 0,2), glisse (0,22 à 0,78), se rabat (0,8 à 1) ; ne se referme que tirette poussée et levier couché
anime("TRAPPE_POMPE_LEVEE", "SOL_001", "%s 5 * 1 min 1 %s - 5 * 1 min * 100 *" % (L("TRAPPE_POMPE_POSITION"), L("TRAPPE_POMPE_POSITION")), 0, "La trappe se soulève d’abord, glisse une fois levée, puis se rabat à plat")
ligne("SOL_002", "VERROU_TRAPPE", "ASOBO_CT_Button_Template", ("LANDING", "VERROU_TRAPPE"), "Verrou de la trappe", mention=BOUGE, son=(PE, 12), codes=O(ON_EVENT="%s ! %s ! %s ! and or if{ %s }" % (L("TRAPPE_POMPE"), L("BYPASS"), L("POMPE_MAIN"), bascule("TRAPPE_POMPE"))), effet="Tirer le verrou ouvre ou ferme la trappe ; elle ne se referme que tirette poussée")
inter("SOL_003", "SELECTEUR_POMPE", ("LANDING", "BYPASS"), "Sélecteur de secours du train", "Selecteur_Secours", "BYPASS", gabarit="ASOBO_CT_Lever_Template", son=(PE, 12), zone={"NORMAL": "NORMAL", "SECOURS": "SECOURS"}, effet="Tiré : l’huile de la pompe à main va au train")
ligne("SOL_004", "POMPE_TRAIN", "ASOBO_CT_Simple_Interaction_Template", ("LANDING", "POMPE_TRAIN"), "Pompe à main du train : tenir le clic pour pomper", son=(PE, 12), codes=O(ON_EVENT="%s if{ 1 %s }" % (L("TRAPPE_POMPE"), M("POMPE_MAIN")), ON_RELEASE="0 " + M("POMPE_MAIN")), circuit=(), effet="Sort le train sans courant : levier sur DN, disjoncteur LDG GEAR tiré, sélecteur tiré, puis pomper")
anime("POMPE_TRAIN_LEVIER", "SOL_004", "%s if{ {SOL_004:POMPAGE_HAUT} {SOL_004:POMPAGE_BAS} - %s 6.2832 * cos 1 + 2 / * {SOL_004:POMPAGE_BAS} + } els{ {SOL_004:COUCHE} }" % (L("POMPE_MAIN"), L("POMPE_PHASE")), 200, "Va-et-vient du levier")
C[-1]["evenements"] = []; C[-1]["evenements_par"] = {"AUTO_GESTES": ["K:GEAR_PUMP"]}          # les coups de pompe partent de la boucle, au rythme du geste

# ================================================================== VOLANTS ET PALONNIERS
COLS = (("VOL_001", "G", "pilote", 0), ("VOL_012", "D", "place droite", 11))
# YOKE Y POSITION est positif quand on tire (relevé dans le jeu : relecture_070/verdicts/usure.json). La zone livre tiré = 0 %, neutre = 78,6 %, poussé = 100 % : deux pentes de part et d'autre du neutre
TANGAGE = "(A:YOKE Y POSITION, percent) s0 0 > if{ {@:tiré} {@:neutre} - l0 * 100 / {@:neutre} + } els{ {@:neutre} {@:poussé} - l0 * 100 / {@:neutre} + }"
for c, x, qui, dec in COLS:
    n = lambda k, dec=dec: "VOL_%03d" % (k + dec)
    C.append(O(code=c, noeud=c + "_COLONNE", composant="VOLANT" + ("S" if x == "G" else "_D"), nom="Volant (%s)" % qui, gravure="TBM", zone="VOL", mention=AGIT, effet="Suit le manche du joueur en roulis et en tangage ; tremble quand le vibreur marche", gabarit="ASOBO_IT_HANDLING_Single_Yoke_Template", evenements=[], circuit=["Circuit_SHAKER"], liee=True,
             parametres=O(NODE_ID=c + "_COLONNE", PART_ID="HANDLING_YOKE", ANIM_NAME_YOKE_X=c, ANIM_NAME_YOKE_Y=c + "_COLONNE", ANIM_CODE_Y=TANGAGE.replace("@", c + "_COLONNE")
                          + " %s if{ %s 97 * sin 0.7 * + } 0 max 100 min" % (L("VIBREUR"), TEMPS))))
    reprise(c, "MASQUE_VOLANT_" + x, noeud=c + "_FIXE", mention=BOUGE, bulle="Volant (%s) : masquer ou montrer" % qui, effet="Clic sur le collier de la planche : le volant disparaît ou revient")
    visible("VOLANT_%s_VISIBLE" % x, c + "_COLONNE", "%s !" % L("VOLANT_%s_MASQUE" % x), "Volant masqué par son collier")
    e = reprise(n(2), "COMPENSATEURS_VOLANT_" + x, retire=("NODE_ID", "PART_ID", "ANIM_NAME_L_R", "ANIM_NAME_DN_UP"), bulle="Compensateurs de profondeur et de direction", effet="Vers l’avant pique, vers l’arrière cabre, à gauche et à droite la direction", circuit=("Circuit_AP_SERVOS", "Circuit_RUD_TRIM"), son=(CO, 1))
    e["parametres"] = O([("NODE_ID", n(2)), ("PART_ID", n(2)), ("ANIM_NAME_L_R", "{ANIM_GD:%s}" % n(2)), ("ANIM_NAME_DN_UP", "{ANIM_AVAR:%s}" % n(2))]); e["codes"] = O((k, v) for k, v in e["codes"].items())
    DISC = "1 %s (>K:AUTOPILOT_OFF) (A:AUTOPILOT YAW DAMPER, Bool) if{ (>K:YAW_DAMPER_OFF) } 0 (>K:AUTO_THROTTLE_DISCONNECT) (>H:Generic_Autopilot_Disc) %s 0 > if{ %s 1 + %s %s 2 >= if{ 0 %s } }" % (M("TRIM_BLOQUE"), L("HOMESAFE"), L("HOMESAFE_N"), M("HOMESAFE_N"), L("HOMESAFE_N"), M("HOMESAFE"))
    e = reprise(n(3), "DISC_VOLANT_" + x, bulle="AP/TRIM DISC : tout débrancher", effet="Débranche le pilote automatique, l’amortisseur de lacet et la manette automatique ; tenu, arrête les compensateurs ; deux appuis annulent HomeSafe", son=(CO, 3))
    e["codes"] = O(ON_EVENT=DISC, ON_RELEASE="0 " + M("TRIM_BLOQUE")); e["evenements"] = sorted(set(re.findall(r"\(>([KH]:(?:2:)?[A-Za-z0-9_]+)", DISC)))
    pous(n(4), "CWS_" + x, ("AUTOPILOT", "CWS_" + x), "CWS : prendre l’assiette présente", si("Circuit_AP_CTRL", "(>K:SYNC_FLIGHT_DIRECTOR_PITCH)"), circuit="Circuit_AP_CTRL", son=(CO, 3), effet="Le directeur de vol prend l’assiette présente")
    pous(n(5), "PTT_" + x, ("AUDIO", "PTT_" + x), "Alternat radio (PTT)", "1 " + M("PTT"), "0 " + M("PTT"), son=(CO, 3), mention=BOUGE, effet="S’enfonce ; la voix n’est pas simulée")
    pous(n(6), "COM_ECHANGE_" + x, ("RADIO", "COM_SWAP_" + x), "COM : échanger les fréquences", si("Circuit_COM_2" if x == "D" else "Circuit_COM_1", "(>K:COM2_RADIO_SWAP)" if x == "D" else "(>K:COM1_RADIO_SWAP)"), circuit="Circuit_COM_2" if x == "D" else "Circuit_COM_1", son=(CO, 3), effet="La fréquence en attente devient active")
    pous(n(7), "CHECK_" + x, ("INSTRUMENT", "CHECK_" + x), "CHECK : ligne suivante de la liste", si("Circuit_MFD", "(>H:TBM960_CHECK)"), circuit="Circuit_MFD", son=(CO, 3), effet="Coche la ligne en cours de la liste de vérification du MFD")
    pous(n(9), "IDENT_" + x, ("RADIO", "IDENT_" + x), "IDENT : identification du transpondeur", si("Circuit_XPDR_1", "(>K:XPNDR_IDENT_ON)"), circuit="Circuit_XPDR_1", son=(CO, 3), effet="Envoie l’impulsion d’identification")
    CH = R("""
if L_CHRONO_MARCHE: L_CHRONO_MARCHE = 0
elif L_CHRONO > 0: L_CHRONO = 0
else: L_CHRONO_MARCHE = 1
""")
    pous(n(10), "CHRONO_" + x, ("INSTRUMENT", "TIMER_" + x), "TIMER : chronomètre", CH, son=(CO, 3), effet="Départ, arrêt, remise à zéro ; affiché sur le PFD")
    garde(n(11), "PINCE_" + x, ("COMMON", "PINCE_" + x), "Pince à papier", "PINCE_" + x, son=(CO, 9))
decor("VOL_023", "Blocage des commandes, rangé en soute")
C.append(O(code="VOL_024", noeud=None, composant="VIBREUR", nom="Vibreur de manche", gravure="", zone="VOL", mention=AGIT, effet="Fait trembler les deux volants au décrochage, et pendant TEST", gabarit=None, evenements=[], circuit=["Circuit_SHAKER"], liee=True))

PED = (("PAL_001", "PAL_002", "GG", "gauche", "pilote"), ("PAL_003", "PAL_004", "GD", "droite", "pilote"), ("PAL_006", "PAL_007", "DG", "gauche", "place droite"), ("PAL_008", "PAL_009", "DD", "droite", "place droite"))
for p, f, x, cote, qui in PED:
    C.append(O(code=p, noeud=p, composant="PALONNIER_" + x, nom="Pédale %s (%s)" % (cote, qui), gravure="", zone="PAL", mention=AGIT, effet="Suit la direction du joueur", gabarit="ASOBO_GT_Anim_Template", evenements=[], circuit=[], liee=True))
    anime("PALONNIER_" + x, p, "(A:RUDDER PEDAL POSITION, percent) 100 + 0.5 * %s" % ("100 - neg" if cote == "gauche" else ""), 0, "Pédale %s" % cote); g_, d_ = ("avancée", "reculée") if cote == "gauche" else ("reculée", "avancée")          # palonnier à gauche : la pédale gauche avance, la droite recule
    A[-1]["code"] = "(A:RUDDER PEDAL POSITION, percent) 100 + 0.005 * {%s:%s} {%s:%s} - * {%s:%s} +" % (p, d_, p, g_, p, g_)
    anime("FREIN_PEDALE_" + x, f, "(A:BRAKE %s POSITION EX1, Percent)" % ("LEFT" if cote == "gauche" else "RIGHT"), 0, "Haut de pédale : frein %s" % cote)
    reprise(f, "FREIN_SOURIS_" + x, bulle="Freins : maintenir le clic", effet="Bascule au freinage ; clic tenu : les deux roues freinent", nom="Frein, pédale %s (%s)" % (cote, qui))
for c, x in (("PAL_005", "G"), ("PAL_010", "D")):
    inter(c, "REGLAGE_PALONNIER_" + x, ("HANDLING", "REGLAGE_PALONNIER_" + x), "Réglage des pédales", "Tirette", "REGLAGE_PALONNIER_" + x, gabarit="ASOBO_CT_Lever_Template", son=(CO, 12), mention=BOUGE, effet="La poignée bouge ; les pédales restent à la même place"); C[-1]["positions"] = O(CLOSED="Bloquée", OPEN="Libérée"); C[-1]["jeu"] = "Poignee"
JEUX["Poignee"] = [("CLOSED", "Bloquée"), ("OPEN", "Libérée")]

# ================================================================== SIÈGES ET MASQUES (01 = pilote, à gauche)
for k, x, qui in ((1, "G", "pilote"), (2, "D", "place droite")):
    s = "_%02d" % k; mq = s              # zone sieges, 21 h 40 : masque _01 = celui du pilote, sur la paroi DROITE ; _02 = celui de la place droite, sur la paroi GAUCHE
    inter("SIE_001", "SIEGE_CHAUFFANT" + s, ("PNEUMATICS", "SEAT_HEAT" + s), "Siège chauffant (%s)" % qui, "Chauffage_Siege", "SIEGE%s_POS" % s, noeud="SIE_001" + s, son=(PE, 2), zone={"LOW": "LOW", "OFF": "OFF", "HI": "HI"}, repos="OFF", circuit=("Circuit_MASTER", "Circuit_SEATS_HEATERS"), effet="Chauffe le siège si SEATS HTRS MASTER est sur ON")
    for c, v, anim_, b, eff in (("SIE_002", "AVANCE", "SIE_005" + s, "avancer ou reculer", "Le siège glisse sur ses rails"), ("SIE_003", "HAUTEUR", "SIE_005%s_ASSISE" % s, "monter ou descendre", "Le siège monte ou descend"), ("SIE_004", "DOSSIER", "SIE_005%s_DOSSIER" % s, "incliner le dossier", "Le dossier et le harnais s’inclinent")):
        ligne(c, "SIEGE%s_%s" % (s, v), "ASOBO_CT_Knob_Finite_Template", ("HANDLING", "SEAT%s_%s" % (s, v)), "Siège (%s) : %s" % (qui, b), noeud=c + s, anim=anim_, variable="L:1:TBM960_SIEGE%s_%s" % (s, v), son=(PE, 12), mention=BOUGE, effet=eff + " à la roulette ou en glissant sur la poignée ; la vue du joueur ne change pas", parametres=O(ANIM_NAME=anim_, IE_INCREMENT="5"), repos="{%s:repos}" % anim_)
        anime("POIGNEE%s_%s" % (s, v), c + s, "%s 0 > 100 *" % L("SIEGE%s_%s_T" % (s, v)), 300, "La poignée se lève pendant le réglage")
    anime("HARNAIS" + s, "SIE_013%s_HARNAIS" % s, L("SIEGE%s_DOSSIER" % s), 100, "Le harnais suit le dossier")
    garde("SIE_006", "ACCOUDOIR" + s, ("COMMON", "ACCOUDOIR" + s), "Accoudoir (%s)" % qui, "ACCOUDOIR" + s, noeud="SIE_006" + s, son=(PE, 9))
    garde("SIE_012", "BOUCLE" + s, ("SAFETY", "BOUCLE" + s), "Boucle de ceinture (%s)" % qui, "BOUCLE" + s, vitesse=4, noeud="SIE_012" + s, son=(PE, 12), effet="La boucle tourne ; les sangles restent en place")
    MET = "%s ! sp9 l9 %s 10 %s l9 if{ %s 5 max %s }" % (L("MASQUE" + s), M("MASQUE" + s), M("MASQUE%s_T" % s), L("MASQUE%s_ESSAI" % s), M("MASQUE%s_ESSAI" % s))
    ligne("SIE_023", "MASQUE" + s, "ASOBO_CT_Simple_Interaction_Template", ("SAFETY", "MASQUE" + s), "Masque à oxygène (%s) : mettre ou ranger" % qui, noeud="SIE_023%s_MASQUE" % mq, son=(CO, 12), codes=O(ON_EVENT=MET), bulle_valeur=texte(L("MASQUE" + s), "Mis", "Rangé"), effet="Mis : il consomme l’oxygène de la bouteille si OXYGEN est sur ON")
    ligne("SIE_023", "COUPELLE" + s, "ASOBO_CT_Simple_Interaction_Template", ("SAFETY", "COUPELLE" + s), "Coupelle du masque (%s) : mettre ou ranger le masque" % qui, noeud="SIE_023" + mq, son=(CO, 12), codes=O(ON_EVENT=MET), bulle_valeur=texte(L("MASQUE" + s), "Mis", "Rangé"), effet="Quand le masque est mis, un clic sur la coupelle vide le range")
    visible("MASQUE%s_VISIBLE" % s, "SIE_023%s_MASQUE" % mq, L("MASQUE" + s) + " !", "Masque sorti de sa coupelle quand il est mis")
    for j in ((1, 2) if k == 1 else (3, 4)):
        ligne("SIE_016", "AILETTE_%02d" % j, "ASOBO_CT_Simple_Interaction_Template", ("SAFETY", "AILETTE_%02d" % j), "Ailettes du masque (%s) : pincer pour mettre" % qui, noeud="SIE_016_%02d" % j, son=(CO, 12), codes=O(ON_EVENT=MET), effet="Pincer les ailettes met ou range le masque")
        anime("AILETTE_%02d_MOUVEMENT" % j, "SIE_016_%02d" % j, "%s 0 > 100 *" % L("MASQUE%s_T" % s), 150, "Les ailettes se pincent quand on prend le masque")
    inter("SIE_017", "MELANGE" + s, ("SAFETY", "MELANGE" + s), "Masque (%s) : air mêlé ou oxygène pur" % qui, "Melange", "MASQUE%s_PUR" % s, noeud="SIE_017" + mq, son=(CO, 2), zone={"N": "N", "PUR": "100 %"}, effet="Change la consommation d’oxygène")
    inter("SIE_018", "SURPRESSION" + s, ("SAFETY", "SURPRESSION" + s), "Masque (%s) : EMERGENCY" % qui, "Surpression", "MASQUE%s_URG" % s, noeud="SIE_018" + mq, gabarit="ASOBO_CT_Knob_Template", son=(CO, 7), zone={"NORMAL": "normal", "EMERGENCY": "EMERGENCY"}, effet="Surpression contre la fumée : la bouteille se vide plus vite")
    pous("SIE_019", "ESSAI_MASQUE" + s, ("SAFETY", "ESSAI_MASQUE" + s), "Masque (%s) : PRESS TO TEST" % qui, "%s if{ 10 %s }" % (L("OXYGENE"), M("MASQUE%s_ESSAI" % s)), noeud="SIE_019" + mq, son=(CO, 3), effet="Essai du débit : le témoin du tuyau devient rouge un instant si OXYGEN est sur ON")
    inter("SIE_020", "LUNETTES" + s, ("SAFETY", "LUNETTES" + s), "Masque (%s) : air des lunettes" % qui, "Ferme_Ouvert", "MASQUE%s_LUNETTES" % s, noeud="SIE_020" + mq, son=(CO, 2), zone={"CLOSED": "ferme", "OPEN": "ouvert"}, mention=BOUGE, effet="Le curseur glisse ; les lunettes ne sont pas simulées")
    C.append(O(code="SIE_021", noeud="SIE_021" + mq, composant="TEMOIN_DEBIT" + s, nom="Témoin de débit du masque (%s)" % qui, gravure="", zone="SIE", mention=AGIT, effet="Rouge quand l’oxygène passe", gabarit="ASOBO_GT_Anim_Template", evenements=[], circuit=[], liee=True))
    anime("TEMOIN_DEBIT" + s, "SIE_021" + mq, "%s 0 > %s %s and or if{ {SIE_021%s:rouge} } els{ {SIE_021%s:transparent} }" % (L("MASQUE%s_ESSAI" % s), L("MASQUE" + s), L("OXYGENE"), mq, mq), 300, "Pastille rouge pendant le débit")
    inter("SIE_022", "ANTI_BRUIT" + s, ("SAFETY", "ANTI_BRUIT" + s), "Masque (%s) : NOISE REDUCTION" % qui, "Marche", "MASQUE%s_BRUIT" % s, noeud="SIE_022" + mq, son=(CO, 2), zone={"OFF": "OFF", "ON": "ON"}, mention=BOUGE, effet="Le curseur glisse ; le bruit de respiration n’est pas simulé")
C.append(O(code="SIE_005", noeud="SIE_005_01 et SIE_005_02", composant=None, nom="Sièges avant", gravure="", zone="SIE", mention=BOUGE, effet="Glissent, montent et s’inclinent par leurs trois poignées", gabarit=None, evenements=[], circuit=[], liee=True))
C.append(O(code="SIE_013", noeud="SIE_013_01_HARNAIS et SIE_013_02_HARNAIS", composant=None, nom="Harnais", gravure="", zone="SIE", mention=DECOR, effet="Suit le dossier", gabarit=None, evenements=[], circuit=[], liee=True))
for c, t in (("SIE_007", "Tiroir sous le siège : fermé"), ("SIE_014", "Plaquette"), ("SIE_024", "Lunettes anti-fumée : dans leur tiroir, non modélisées")): decor(c, t)

# ================================================================== PORTES (côté intérieur), divers
PT, OUV = "INTERACTIVE POINT GOAL:'PortePilote'_n, Percent", "(A:INTERACTIVE POINT OPEN:'PortePilote'_n, Percent)"
pous("POR_010", "PORTE_DEVERROUILLAGE", ("SAFETY", "PORTE_DEVERROUILLAGE"), "HOLD TO UNLOCK : libère la poignée de la porte du pilote", "1 %s 10 %s" % (M("PORTE_LIBRE"), M("PORTE_LIBRE_T")), son=(CO, 3), effet="Libère la poignée intérieure pendant dix secondes")
ligne("POR_011", "PORTE_PILOTE", "ASOBO_CT_Simple_Interaction_Template", ("SAFETY", "PORTE_PILOTE_INT"), "Porte du pilote : poignée intérieure", son=(CO, 12), effet="Ouvre et ferme la porte du pilote, avion au sol et cabine sans pression ; pour ouvrir, presser d’abord HOLD TO UNLOCK",
      codes=O(ON_EVENT="(A:%s) 1 > if{ 0 (>A:%s) } els{ %s (A:SIM ON GROUND, Bool) and %s 0.3 < and if{ 100 (>A:%s) } els{ 1.5 %s } }" % (PT, PT, L("PORTE_LIBRE"), L("CAB_DP"), PT, M("POIGNEE_PORTE_T"))),
      bulle_valeur="(A:%s) 1 > if{ 'Ouverte' } els{ (A:SIM ON GROUND, Bool) ! %s 0.3 > or if{ 'Bloquée : avion en vol ou cabine sous pression' } els{ %s if{ 'Libre : cliquer pour ouvrir' } els{ 'Bloquée : presser HOLD TO UNLOCK' } } }" % (PT, L("CAB_DP"), L("PORTE_LIBRE")))
TOUR = "%s 10 * 100 min" % OUV                       # la poignée finit de tourner quand la porte est entrouverte de 10 %
anime("PORTE_PILOTE_POIGNEE", "POR_011", "%s 0.01 * {POR_011:OUVERT} {POR_011:FERME} - * {POR_011:FERME} +" % TOUR, 300, "La poignée tourne quand la porte s’ouvre")
anime("PORTE_PILOTE_TIREE", "POR_011_TRANSLATION", "%s 1 > %s 99 < and %s 0 > or if{ {POR_011_TRANSLATION:TIRE} } els{ {POR_011_TRANSLATION:RENTRE} }" % (TOUR, TOUR, L("POIGNEE_PORTE_T")), 300, "La poignée se tire avant de tourner ; bloquée, elle vient seulement de trois millimètres")
anime("PORTE_PILOTE_GARNITURE", "POR_013", "%s 0.01 * {POR_013:OUVERTE} {POR_013:FERMEE} - * {POR_013:FERMEE} +" % OUV, 0, "La garniture suit la porte du pilote, qui appartient au fuselage")
for k in range(1, 5): anime("PORTE_PILOTE_REPERE_%d" % k, "POR_012_%02d" % k, "%s 0.01 * {POR_012_%02d:OUVERT} {POR_012_%02d:VERROUILLE} - * {POR_012_%02d:VERROUILLE} +" % (TOUR, k, k, k), 300, "Repère vert quand le verrou est engagé, rouge quand il est sorti")
C.append(O(code="POR_012", noeud="POR_012_01 à POR_012_04", composant=None, nom="Repères des verrous de la porte du pilote", gravure="", zone="POR", mention=AGIT, effet="Verts quand la porte est verrouillée, rouges sinon", gabarit=None, evenements=[], circuit=[], liee=True))
C.append(O(code="POR_013", noeud="POR_013", composant=None, nom="Porte du pilote, côté intérieur", gravure="", zone="POR", mention=AGIT, effet="Suit la porte du fuselage", gabarit=None, evenements=[], circuit=[], liee=True))
for c in ("POR_003", "POR_016"): hors(c, "poignée dans la cabine arrière : prochaine étape ; la porte et l’issue s’ouvrent déjà de l’extérieur")
for c in ("DIV_001", "DIV_002", "DIV_003"): decor(c, "Prises de micro-casque")
decor("DIV_004", "Extincteur"); decor("DIV_005", "Trousse de secours")

# ================================================================== pièces du catalogue absentes du poste de ce soir
for c in CAT:
    if c.startswith("EXT_"): hors(c, "extérieur : déjà traité par les pièces de l’avion (fuselage, train, groupe de parc)")
for c in ("GAU_004", "GAU_013", "CEN_003", "CEN_004", "CEN_007", "DRO_013", "DRO_014", "VOL_008", "VOL_019"): hors(c, "ancienne planche (avant MOD70-0800-00) : absente de la disposition C")
for c in ("SIE_008", "SIE_009", "SIE_010", "SIE_011", "SIE_015", "SIE_025", "SIE_026"): hors(c, "cabine arrière : prochaine étape" + (" ; les masques des passagers sortent déjà dans le calcul (MASQUES_SORTIS)" if c in ("SIE_025", "SIE_026") else ""))
for c in CAT:
    if c.startswith(("VIT_", "CAB_")): hors(c, "cabine : prochaine étape")
for c in ("POR_001", "POR_002", "POR_004", "POR_005", "POR_006", "POR_007", "POR_008", "POR_009", "POR_014", "POR_015", "POR_017", "POR_018", "POR_019"): hors(c, "portes : pièce Fuselage de l’avion, ou habillage de cabine (prochaine étape)")

# ================================================================== VOYANTS
NUIT = L("LUM_GRAVURES")
for c in ("SUP_001", "SUP_009", "SUP_010", "SUP_019"): voyant(c + "_LUM", None, None, "blanc", cache=False, code="%s 0.15 * %s %s %s * * max" % (NUIT, L("TEST_VOYANTS"), CIR(PAN), L("LUM_VOYANTS")), quand="Anneau : éclairage des inscriptions (PANEL)")
voyant("CEN_GMC711_LUM", None, None, "blanc", cache=False, code="%s 0.15 *" % NUIT, quand="Anneaux des boutons du panneau du pilote automatique : éclairage des inscriptions (PANEL)", comp="ANNEAUX_GMC711")
IGN = "(A:TURB ENG IGNITION SWITCH EX1:1, Enum)"
voyant("SUP_016_LUM_BLEU", IGN + " 1 ==", couleur="bleu", quand="IGNITION sur AUTO", comp="LEGENDE_ALLUMAGE_AUTO"); voyant("SUP_016_LUM_VERT", IGN + " 2 ==", couleur="vert", quand="IGNITION sur ON", comp="LEGENDE_ALLUMAGE_ON")
voyant("SUP_018_LUM_BLEU", L("FUEL_MAN") + " !", "Circuit_FUEL_SEL", "bleu", quand="FUEL SEL sur AUTO", comp="LEGENDE_FUEL_AUTO"); voyant("SUP_018_LUM_VERT", L("FUEL_MAN"), "Circuit_FUEL_SEL", "vert", quand="FUEL SEL sur MAN", comp="LEGENDE_FUEL_MAN")
voyant("SUP_023_LUM", "(A:ELT ACTIVATED, Bool) %s 1 %% 0.5 < and %s 0 > or" % (TEMPS, L("ELT_FLASH")), None, "rouge", essai=False, cache=False, quand="La balise émet : clignote ; au réarmement : une seconde")
LAMPE = "%s %s 0 > and" 
for x, c in (("G", "SUP_028"), ("D", "SUP_029")): voyant(c + "_LUM", None, "Circuit_PLAFONNIER_" + x, "blanc", essai=False, cache=False, code="(A:LIGHT CABIN:'Circuit_PLAFONNIER_%s'_n, Bool) %s * (A:LIGHT POTENTIOMETER:%d, percent over 100) * %s *" % (x, CIR("Circuit_PLAFONNIER_" + x), 5 if x == "G" else 6, L("LUM_VOYANTS")), quand="Plafonnier allumé")
for c in ("SUP_024", "SUP_025"): voyant(c + "_LUM", None, "Circuit_EMER_LIGHT", "blanc", essai=False, cache=False, code="%s 0.4 > %s * %s 100 / 0.3 max * %s *" % (L("LUM_SECOURS"), CIR("Circuit_EMER_LIGHT"), L("LUM_SECOURS"), L("LUM_VOYANTS")), quand="Projecteurs de secours allumés")
voyant("DRO_010_LUM", L("LUM_DISJ"), "Circuit_CB_LIGHT", "blanc", essai=False, cache=False, quand="CB LIGHT sur ON")
for c in ("GAU_001", "DRO_004"): voyant(c + "_LUM", "%s 0.35 max" % L("BACKUP_%d_POS" % (1 if c == "GAU_001" else 2)), couleur="rouge", cache=False, quand="Dès que le réseau est alimenté ; plus fort quand le secours est choisi"); V[-1]["code"] = "%s 0.35 max %s max %s %s * *" % (L("BACKUP_%d_POS" % (1 if c == "GAU_001" else 2)), L("TEST_VOYANTS"), CIR(PAN), L("LUM_VOYANTS")); V[-1]["essai"] = True


def deux(c, var, circuit, quoi, on="_LUM_VERT", off="_LUM_BLANC"):
    voyant(c + off, L(var) + " !", circuit, "blanc", quand=quoi + " sur OFF"); voyant(c + on, L(var), circuit, "vert", quand=quoi + " sur ON")


deux("GAU_003", "SIEGES", "Circuit_MASTER", "SEATS HTRS MASTER"); deux("GAU_012", "LUM_DISJ", "Circuit_CB_LIGHT", "CB LIGHT"); deux("GAU_018", "LUM_GIVRE", PAN, "ICE LIGHT"); deux("GAU_024", "PITOT", PAN, "PITOT", "_LUM_ON", "_LUM_OFF"); deux("GAU_038", "ANCILL", PAN, "ANCILL.", "_LUM_ON", "_LUM_OFF")
deux("CEN_045", "CABINE_CTRL", "Circuit_AIR_COND", "CABIN CTRL"); deux("CEN_046", "DESEMBUAGE", "Circuit_AIR_COND", "DEFOG")
voyant("GAU_016_LUM_MICRO", L("MICRO_MASQUE") + " !", "Circuit_AUDIO", "vert", quand="Micro du casque"); voyant("GAU_016_LUM_MASK", L("MICRO_MASQUE"), "Circuit_AUDIO", "blanc", quand="Micro du masque")
voyant("GAU_019_LUM_MAN", L("DEGIV_MAN"), couleur="vert", quand="Dégivrage en mode MAN"); voyant("GAU_019_LUM_AUTO", L("DEGIV_MAN") + " !", couleur="bleu", quand="Dégivrage en mode AUTO")
voyant("GAU_020_LUM_ON_VERT", "%s 0 > %s and" % (L("SEPARATEUR_POS"), L("DEGIV_MAN")), couleur="vert", quand="Séparateur sorti, mode MAN"); voyant("GAU_020_LUM_ON_BLEU", "%s 0 > %s ! and" % (L("SEPARATEUR_POS"), L("DEGIV_MAN")), couleur="bleu", quand="Séparateur sorti, mode AUTO"); voyant("GAU_020_LUM_OFF", L("SEPARATEUR_POS") + " 100 <", couleur="blanc", quand="Séparateur rentré")
for c, var, panne in (("GAU_021", "BOUDINS", "CAS_BOUDINS"), ("GAU_022", "HELICE_DEGIV", "CAS_HELICE_DEGIV"), ("GAU_023", "PAREBRISE", None)):
    ok = " %s ! and" % L(panne) if panne else ""
    voyant(c + "_LUM_BLANC", L(var) + " !", couleur="blanc", quand="Arrêt"); voyant(c + "_LUM_BLEU", "%s %s ! and%s" % (L(var), L("DEGIV_MAN"), ok), couleur="bleu", quand="Marche, mode AUTO"); voyant(c + "_LUM_VERT", "%s %s and%s" % (L(var), L("DEGIV_MAN"), ok), couleur="vert", quand="Marche, mode MAN")
    if panne: voyant(c + "_LUM_ROUGE", L(panne), couleur="rouge", quand="Panne : marche demandée sans courant ou sans air")
TR = ("LDG_SIG",)
for c, ident in (("GAU_025_LUM", "VERTE_N"), ("GAU_026_LUM", "VERTE_L"), ("GAU_027_LUM", "VERTE_R"), ("GAU_028_LUM", "GEAR_UNSAFE"), ("GAU_030_LUM", "LEVIER_TRAIN")):
    P = ancien(ident, 0, ("(A:CIRCUIT ON:'CircuitPanneau'_n, Bool)", CIR("Circuit_LDG_SIG")))[1]
    voyant(c, None, "Circuit_LDG_SIG", {"GEAR_UNSAFE": "rouge", "LEVIER_TRAIN": "ambre"}.get(ident, "vert"), cache=False, code=P["EMISSIVE_CODE"], comp=ident, quand={"GEAR_UNSAFE": "Le train ne suit pas le levier depuis 15 s", "LEVIER_TRAIN": "Clignote pendant la manœuvre du train"}.get(ident, "Jambe sortie et verrouillée")); V[-1]["essai"] = True
voyant("GAU_005_LUM", "%s %s 0.5 %% 0.25 < and" % (L("MASTER_R"), TEMPS), couleur="rouge", quand="Alarme rouge nouvelle : clignote jusqu’à l’appui", comp="LUEUR_WARNING"); voyant("GAU_006_LUM", L("MASTER_A"), couleur="ambre", quand="Alarme ambre nouvelle, jusqu’à l’appui", comp="LUEUR_CAUTION")
voyant("CEN_001_LUM", "%s 0 > %s 1 %% 0.5 < and" % (L("HOMESAFE"), TEMPS), "Circuit_HOME_SAFE", "orange", quand="HomeSafe demandé"); voyant("CEN_002_LUM", None, "Circuit_AP_CTRL", "cyan", code="(A:AUTOPILOT WING LEVELER, Bool) %s or 0.5 * 0.5 + %s * %s *" % (L("TEST_VOYANTS"), CIR("Circuit_AP_CTRL"), L("LUM_VOYANTS")), quand="Lettres LVL allumées dès que le circuit est alimenté, à pleine force quand le mode à plat est engagé (photos en vol, planche_centre)"); V[-1]["essai"] = True
ETATS = {"CEN_008": "(A:AUTOPILOT HEADING LOCK, Bool)", "CEN_009": "(L:WTAP_Garmin_Approach_Mode_On, Bool)", "CEN_010": "(L:WTAP_Garmin_Nav_Mode_On, Bool)", "CEN_012": "(A:AUTOPILOT MASTER, Bool)", "CEN_013": "(A:AUTOPILOT YAW DAMPER, Bool)", "CEN_014": "(A:AUTOPILOT ALTITUDE LOCK, Bool)",
         "CEN_015": "(A:AUTOPILOT VERTICAL HOLD, Bool)", "CEN_016": "(A:AUTOPILOT FLIGHT LEVEL CHANGE, Bool)", "CEN_017": "(L:1:TBM960_AT_ETAT, number) 1 == (L:1:TBM960_AT_ETAT, number) 2 == or", "CEN_018": "(A:AUTOPILOT BACKCOURSE HOLD, Bool)", "CEN_019": "(A:AUTOPILOT MAX BANK, degrees) 20 <", "CEN_021": "(L:XMLVAR_VNAVButtonValue, Bool)"}
for c, k in ETATS.items(): voyant(c + "_LUM", k, "Circuit_AP_CTRL", "blanc", quand="Mode en marche")
voyant("CEN_020_LUM_GAUCHE", L("XFR") + " !", "Circuit_AP_CTRL", "blanc", quand="Le PFD gauche a la main"); voyant("CEN_020_LUM_DROITE", L("XFR"), "Circuit_AP_CTRL", "blanc", quand="Le PFD droit a la main")
voyant("CEN_040_LUM_NORM", L("DUMP") + " !", None, "vert", quand="Pression normale"); voyant("CEN_040_LUM_DUMP", L("DUMP"), None, "ambre", quand="Pression vidée")
for v in V[-2:]: v["code"] = "%s %s or %s %s or %s * *" % (L("DUMP") + (" !" if "NORM" in v["noeud"] else ""), L("TEST_VOYANTS"), CIR("Circuit_CPCS_PWR1"), CIR("Circuit_CPCS_PWR2"), L("LUM_VOYANTS")); v["circuit"] = ["Circuit_CPCS_PWR1", "Circuit_CPCS_PWR2"]
voyant("CON_008_LUM", "%s (A:PROP FEATHER SWITCH:1, Bool) or" % L("GND_FEATHER_DEMANDE"), couleur="ambre", quand="Drapeau au sol demandé", comp="LEGENDE_GND_FEATHER")
# écrans : réglage de la page Lighting du G3000 dès qu'il existe, sinon la luminosité selon le jour du poste actuel
# Force des vitres : 20 000 cd/m² dans la matière. Réglage AUTO (LUM_… = 0) : LUM_ECRANS, la règle mesurée dans le jeu le 24/12 (1,15 fois le capteur de lumière, plancher 66 cd/m² la nuit). Réglage à la main dans la page Lighting Config, 5 à 100 % : loi de l'œil (puissance 2,2)
ECRANS = [("TBM960_ECRAN_G", "ECRAN_G", "TBM960_LUM_PFD1", "Circuit_PFD_1", "PFD gauche"), ("TBM960_ECRAN_C", "ECRAN_C", "TBM960_LUM_MFD", "Circuit_MFD", "MFD"), ("TBM960_ECRAN_D", "ECRAN_D", "TBM960_LUM_PFD2", "Circuit_PFD_2", "PFD droit"),
          ("TBM960_ECRAN_TAC_G", "ECRAN_TAC_G", "TBM960_LUM_GTC1", "Circuit_TOUCH_CTRL_1", "Écran tactile gauche"), ("TBM960_ECRAN_TAC_D", "ECRAN_TAC_D", "TBM960_LUM_GTC2", "Circuit_TOUCH_CTRL_2", "Écran tactile droit")]
for m, comp, var, circ, nom in ECRANS:
    voyant("{MATIERE:%s}" % m, None, circ, "", essai=False, cache=False, comp=comp, quand=nom + " alimenté", code="%s (L:1:%s, number) s0 0 > if{ l0 100 / 0.05 max 1 min 2.2 pow } els{ %s } *" % (CIR(circ), var, L("LUM_ECRANS")))
voyant("{MATIERE:TBM960_ECRAN_SEC}", None, "Circuit_STBY_INSTR", "", essai=False, cache=False, comp="ECRAN_SEC", quand="Instrument de secours alimenté, ou sur sa pile", code="%s %s 0 > or %s *" % (CIR("Circuit_STBY_INSTR"), L("MD302"), L("LUM_ECRANS")))
voyant("{MATIERE:TBM960_ECRAN_HOR}", None, "", "", essai=False, cache=False, comp="ECRAN_HOR", quand="Compteur d’heures affiché", code="%s %s *" % (L("HORAMETRE_ECRAN"), L("LUM_ECRANS")))

# ================================================================== mouvements et automatismes
anime("POSTE_VIBRATION_X", "COCKPIT_VIB_X", ancien("POSTE_VIBRATION", 0)[1]["ANIM_CODE"], 0, "Le poste tremble avec le moteur et la piste"); anime("POSTE_VIBRATION_Y", "COCKPIT_VIB_Y", ancien("POSTE_VIBRATION", 1)[1]["ANIM_CODE"], 0, "Le poste tremble avec le moteur et la piste")
auto_ancien("FREINS_SOURIS", "Freins à la souris : montée en 0,7 s, relâchés dès que le clic cesse")
P_ = "(L:1:TBM960_TRIM_PROFONDEUR, number)"
auto_ancien("COMPENSATEURS", "Trims électriques : profondeur si AP/TRIMS est sur ON, direction et ailerons aussi sur AP OFF ; chacun avec son disjoncteur",
            ("%s if{ " % P_, "%s 0 != %s 2 == and %s and if{ " % (P_, L("AP_TRIMS"), CIR("Circuit_AP_SERVOS"))), ("(L:1:TBM960_TRIM_DIRECTION, number) if{ ", "(L:1:TBM960_TRIM_DIRECTION, number) 0 != %s and if{ " % CIR("Circuit_RUD_TRIM")), ("1 - s0 if{ ", "1 - s0 0 != %s and if{ " % CIR("Circuit_AIL_TRIM")))
auto_ancien("TRAIN_SURVEILLANCE", "Durée du désaccord entre le levier et les jambes du train", ("(E:SIMULATION TIME, second) (>L:1:TBM960_FUEL_H, number)", ""))
auto_ancien("ALARMES", "Première série d’alarmes, une par bit")
auto_ancien("AUTO_ELECTRICITE", "Batterie, génératrice principale, groupe de parc, barre de coupure ; au départ la barre est baissée si l’avion est froid au sol, levée sinon", ("(L:1:TBM960_POSTE_PRET, number) ! if{ 1 (>L:1:TBM960_BARRE, number)", "(L:1:TBM960_POSTE_PRET, number) ! if{ (A:SIM ON GROUND, Bool) (A:GENERAL ENG COMBUSTION:1, Bool) ! and ! (>L:1:TBM960_BARRE, number)"))
auto_ancien("AUTO_MOTEUR", "ENGINE MODE, coupure du carburant, pompe auxiliaire ; Ctrl+E met aussi l’air, la ventilation, l’oxygène et les pitots en route", ("1 (>L:1:TBM960_ENGINE_MODE, number)", "1 (>L:1:TBM960_ENGINE_MODE, number) 1 (>L:1:TBM960_DEPART_AUTO, number)"))
auto_ancien("AUTO_CARBURANT", "Sélecteur et changement automatique de réservoir", ("(A:GENERAL ENG COMBUSTION:1, Bool) and (A:CIRCUIT ON:'CircuitPanneau'_n, Bool) and if{", "(A:GENERAL ENG COMBUSTION:1, Bool) and %s and if{" % CIR("Circuit_FUEL_SEL")))
AUTO[-1]["code"] += "\n(E:SIMULATION TIME, second) (>L:1:TBM960_FUEL_H, number)"          # l'heure s'écrit ici, après sa lecture : dans l'ancien poste, la boucle du train l'écrivait juste avant et le compte n'avançait pas
auto_ancien("AUTO_FEUX", "Phares, navigation, éclats, cabine, coffre ; laisse les phares à PULSE quand il marche", ("l1 2 == l3 != if{", "l1 2 == l3 != %s ! and if{" % L("PULSE_ACTIF")), ("s6 l1 != if{", "s6 l1 != %s ! and if{" % L("PULSE_ACTIF")))
auto_ancien("AUTO_LENT", "Allumage remis sur AUTO ; luminosité des écrans et des voyants selon le jour")
for ident, hz, effet, source in AUTOS: AUTO.append(O(id=ident, hz=float(hz), effet=effet, origine="nouveau (outils/systemes_poste.py)", code=re.sub(r"[ \t]+", " ", html.unescape(traduit(source)[0])).strip()))

# ================================================================== caches : baissés, ils refusent la souris et elle seule
# Le clic, la roulette et le glissement d'une commande à deux positions ou d'un poussoir passent par trois paramètres « Default » du kit (Interaction_XStates_ParametersFn.xml, ASOBO_Get_Interaction_2States_Parameters).
# On les remplace avec une condition. Les événements B:, les listes de vérification, le clavier et nos boucles ne passent pas par là : ils agissent toujours.
CACHES = O(ENGINE_MODE="CAPOT_MOTEUR", OXYGENE_PASSAGERS="OXY_CACHE", BARRE_LIAISON="TIE_CACHE", MICRO="MICRO_CACHE", ANCILL="ANCILL_CACHE", DUMP="DUMP_CACHE", GND_FEATHER="GND_FEATHER_GARDE", SELECTEUR_POMPE="TRAPPE_POMPE")
for comp, var in CACHES.items():
    e, = [x for x in C if x.get("composant") == comp]; ident = "%s_%s" % tuple(e["ie"]); e["cache"] = "L:1:TBM960_" + var; e["codes"] = O(e.get("codes") or {})
    assert e["gabarit"] in ("ASOBO_CT_Switch_Template", "ASOBO_CT_Button_Template", "ASOBO_CT_Lever_Template") and len(e.get("positions") or "12") == 2, comp
    for k, x in (("ON_ENTER_LOCK_INTERACTION", "(>B:%s_Toggle)"), ("ON_INCREASE", "1 (>B:%s_Inc)"), ("ON_DECREASE", "1 (>B:%s_Dec)")): e["codes"][k] = "%s if{ %s }" % (L(var), x % ident)

# ================================================================== contrôles et écriture
vus = {}
for e in C:
    if e.get("composant"): assert e["composant"] not in vus or e.get("liee"), "composant en double : " + e["composant"]; vus[e["composant"]] = 1
ies = [tuple(e["ie"]) for e in C if e.get("ie")]; assert len(ies) == len(set(ies)), "nom d’événement en double : " + str([x for x in ies if ies.count(x) > 1][:5])
couverts = {e["code"] for e in C}; dehors = {h["code"] for h in HORS}; manque = [c for c in CAT if c not in couverts and c not in dehors]; double = couverts & dehors
assert not manque, "sans ligne : " + str(manque); assert not double, "des deux côtés : " + str(double)
ordre = {c: k for k, c in enumerate(CAT)}; C.sort(key=lambda e: ordre[e["code"]])
S = O(titre="Commandes du poste du TBM 960, disposition C", ecrit=time.strftime("%d/%m/%Y %H:%M"), par="outils/ecrit_commandes.py (ne pas corriger ce fichier à la main)",
      mode_d_emploi={"mention": "l’une des trois : " + AGIT + " ; " + BOUGE + " ; " + DECOR, "codes": "langage du simulateur, sans échappement XML ; {NŒUD:POSITION} = pour cent de l’animation à cette position", "son": "[groupe, classe] : nom Wwise <GROUPE>_<GENRE>_TYPE_<classe> ; classes de 1 à 13, voir LISEZMOI.md", "liee": "pièce qui bouge avec une autre, sans clic propre"},
      jeux_de_positions=O((k, O(v)) for k, v in JEUX.items()), commandes=C, voyants=V, animations=A, automatismes=AUTO, hors_poste=HORS)
f = D + "commandes.json"; open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(json.dumps(S, ensure_ascii=False, indent=1)); os.replace(f + ".neuf", f)
pieces = O()
for e in C: pieces.setdefault(e["code"], set()).add(e["mention"])
n = lambda m: sum(1 for x in pieces.values() if (AGIT if AGIT in x else BOUGE if BOUGE in x else DECOR) == m)
print("%d lignes pour %d codes du catalogue ; pièces : %d agissent, %d bougent, %d décor ; %d voyants, %d mouvements liés, %d automatismes, %d codes hors du poste" % (len(C), len(pieces), n(AGIT), n(BOUGE), n(DECOR), len(V), len(A), len(AUTO), len(HORS)))
