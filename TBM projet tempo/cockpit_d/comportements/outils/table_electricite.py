# -*- coding: utf-8 -*-
"""Table électrique du poste : barres, lignes, disjoncteurs, circuits, et leurs noms.

Une seule source pour les noms cités par TBM960_COCKPIT.xml et par systems.cfg.
Écrit  comportements/electricite.json          (lu par genere.py et essais.py)
       comportements/electricite_proposee.cfg  (section [ELECTRICAL] prête à fondre, pour la zone g3000)

Sources : faits_systemes.md 2.1 et 3 (barres), faits_commandes (calibres lus sur les photos),
faits_msfs_technique (types de circuit). [E] = notre choix.
"""
import json, os, datetime

D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/comportements/"

# code du panneau, suffixe, barre, calibre A (None = non lu), circuits [(nom, type, conso A [E])], ce que coupe le disjoncteur
# conso : courant tiré quand le circuit est en marche, estimé, volontairement léger pour ne pas vider la batterie avant le démarrage
G = "CIRCUIT_"
DISJ = [
 ("DIS_003", "AP_SERVOS",         "BUS_1",     7.5, [("Circuit_AP_SERVOS", "AUTOPILOT", 1.0)],                 "servos du pilote automatique et compensateur électrique de profondeur"),
 ("DIS_004", "FLAPS",             "BUS_1",     20,  [("CircuitVolets", "FLAP_MOTOR", 8.6)],                   "moteur des volets"),
 ("DIS_005", "AIL_TRIM",          "BUS_1",     3,   [("Circuit_AIL_TRIM", "XML", 0.2)],                       "compensateur électrique des ailerons"),
 ("DIS_006", "RUD_TRIM",          "BUS_1",     3,   [("Circuit_RUD_TRIM", "XML", 0.2)],                       "compensateur électrique de direction"),
 ("DIS_007", "LDG_GEAR",          "BUS_2",     35,  [("CircuitTrain", "GEAR_MOTOR", 8.6)],                    "groupe hydraulique du train"),
 ("DIS_008", "MASTER",            "BUS_4",     1,   [("Circuit_MASTER", "XML", 0.1)],                         "commande générale des sièges chauffants [E]"),
 ("DIS_010", "PFD_1",             "ESS_BUS_1", 5,   [("Circuit_PFD_1", "PFD", 1.6)],                          "écran pilote gauche"),
 ("DIS_011", "COM_1",             "ESS_BUS_1", 7.5, [("Circuit_COM_1", "COM", 0.8)],                          "radio 1"),
 ("DIS_012", "GPS_NAV_1",         "ESS_BUS_1", 5,   [("Circuit_GPS_NAV_1", "NAV", 0.8), ("Circuit_GPS_1", "GPS", 0.2)], "navigation 1 et GPS 1"),
 ("DIS_013", "ADC_1",             "ESS_BUS_1", 3,   [("Circuit_ADC_1", "ADC_AHRS", 0.5)],                     "centrale anémométrique 1"),
 ("DIS_014", "ENGINE_AIRFRAME_1", "ESS_BUS_1", 5,   [("Circuit_ENGINE_AIRFRAME_1", "XML", 0.5)],              "mesures d'huile, de couple et d'hélice"),
 ("DIS_015", "ENGINE_AIRFRAME_2", "ESS_BUS_1", 5,   [("Circuit_ENGINE_AIRFRAME_2", "XML", 0.5)],              "mesures de Ng, de débit et d'ITT"),
 ("DIS_016", "FUEL_GAGE_1",       "ESS_BUS_1", 3,   [("Circuit_FUEL_GAGE_1", "XML", 0.2)],                    "jauge gauche"),
 ("DIS_017", "FUEL_GAGE_2",       "ESS_BUS_1", 3,   [("Circuit_FUEL_GAGE_2", "XML", 0.2)],                    "jauge droite"),
 ("DIS_018", "FADEC_CH_A",        "ESS_BUS_1", 7.5, [("Circuit_FADEC_CH_A", "XML", 1.0)],                     "voie A du FADEC"),
 ("DIS_020", "PASS_MASKS",        "ESS_BUS_2", 3,   [("Circuit_PASS_MASKS", "XML", 0.1)],                     "ouverture des boîtes à masques des passagers"),
 ("DIS_021", "STBY_INSTR",        "ESS_BUS_2", 3,   [("Circuit_STBY_INSTR", "XML", 0.5)],                     "charge de l'instrument de secours MD302"),
 ("DIS_022", "AUDIO",             "ESS_BUS_2", 5,   [("Circuit_AUDIO", "AUDIO", 0.5)],                        "boîte audio"),
 ("DIS_023", "TOUCH_CTRL_1",      "ESS_BUS_2", 3,   [("Circuit_TOUCH_CTRL_1", "XML", 0.8)],                   "contrôleur tactile gauche"),
 ("DIS_024", "XPDR_1",            "ESS_BUS_2", 3,   [("Circuit_XPDR_1", "XPNDR", 0.5)],                       "transpondeur 1"),
 ("DIS_025", "AHRS_1",            "ESS_BUS_2", 3,   [("Circuit_AHRS_1", "ADC_AHRS", 0.5)],                    "centrale d'attitude 1"),
 ("DIS_026", "LDG_SIG",           "ESS_BUS_2", 3,   [("Circuit_LDG_SIG", "GEAR_WARNING", 0.2)],               "voyants et alarme du train"),
 ("DIS_027", "CPCS_PWR1",         "ESS_BUS_2", 2,   [("Circuit_CPCS_PWR1", "XML", 0.3)],                      "pressurisation, alimentation 1"),
 ("DIS_028", "CAB_BLEED",         "ESS_BUS_2", 5,   [("Circuit_CAB_BLEED", "XML", 0.5)],                      "prélèvement d'air de la cabine"),
 ("DIS_029", "AP_CTRL",           "BUS_1",     5,   [("Circuit_AP_CTRL", "XML", 0.8)],                        "panneau et calculateur du pilote automatique"),
 ("DIS_030", "PFD_2",             "BUS_1",     5,   [("Circuit_PFD_2", "PFD", 1.6)],                          "écran pilote droit"),
 ("DIS_031", "COM_2",             "BUS_1",     7.5, [("Circuit_COM_2", "COM", 0.8)],                          "radio 2"),
 ("DIS_032", "GPS_NAV_2",         "BUS_1",     5,   [("Circuit_GPS_NAV_2", "NAV", 0.8), ("Circuit_GPS_2", "GPS", 0.2)], "navigation 2 et GPS 2"),
 ("DIS_033", "ADC_2",             "BUS_1",     3,   [("Circuit_ADC_2", "ADC_AHRS", 0.5)],                     "centrale anémométrique 2"),
 ("DIS_034", "XPDR_2",            "BUS_1",     3,   [("Circuit_XPDR_2", "XML", 0.5)],                         "transpondeur 2 (le jeu n'en a qu'un)"),
 ("DIS_035", "VDL",               "BUS_1",     10,  [("Circuit_VDL", "XML", 0.3)],                            "liaison de données avec le contrôle"),
 ("DIS_038", "IGNITION",          "ESS_BUS_2", 7.5, [("Circuit_IGNITION", "XML", 0.5)],                       "allumeurs"),
 ("DIS_039", "AIRFRAME_DE_ICE",   "BUS_1",     5,   [("Circuit_AIRFRAME_DE_ICE", "XML", 0.3)],                "boudins des ailes et de l'empennage"),
 ("DIS_040", "INERT_DE_ICE",      "BUS_1",     2,   [("Circuit_INERT_DE_ICE", "XML", 0.2)],                   "volet du séparateur inertiel"),
 ("DIS_041", "R_WS_DE_ICE",       "BUS_1",     10,  [("Circuit_R_WS_DE_ICE", "XML", 0.3)],                    "réchauffage du pare-brise droit"),
 ("DIS_042", "PITOT_L",           "BUS_1",     10,  [("Circuit_PITOT_L", "PITOT_HEAT", 4.0)],                 "réchauffage du pitot gauche"),
 ("DIS_043", "TOUCH_CTRL_2",      "BUS_1",     3,   [("Circuit_TOUCH_CTRL_2", "XML", 0.8)],                   "contrôleur tactile droit"),
 ("DIS_045", "AHRS_2",            "BUS_1",     3,   [("Circuit_AHRS_2", "ADC_AHRS", 0.5)],                    "centrale d'attitude 2"),
 ("DIS_046", "STROBE_LIGHT",      "BUS_1",     7.5, [("CircuitEclats", "LIGHT_STROBE", 0.5)],                 "feux à éclats"),
 ("DIS_047", "SHAKER",            "BUS_1",     2,   [("Circuit_SHAKER", "XML", 0.1)],                         "vibreur de manche"),
 ("DIS_048", "HOME_SAFE",         "BUS_1",     5,   [("Circuit_HOME_SAFE", "XML", 0.2)],                      "HomeSafe"),
 ("DIS_049", "ICE_DETEC",         "BUS_2",     15,  [("Circuit_ICE_DETEC", "XML", 0.5)],                      "détecteur de givre"),
 ("DIS_050", "PROP_DE_ICE",       "BUS_2",     15,  [("Circuit_PROP_DE_ICE", "PROP_DEICE", 9.0)],             "réchauffage de l'hélice"),
 ("DIS_051", "ICE_LIGHT",         "BUS_2",     3,   [("CircuitGivre", "LIGHT_WING", 0.5)],                    "phare de bord d'attaque"),
 ("DIS_052", "FLAPS_SIG",         "BUS_2",     3,   [("Circuit_FLAPS_SIG", "XML", 0.2)],                      "indication des volets et des compensateurs"),
 ("DIS_053", "AIR_COND",          "BUS_2",     5,   [("Circuit_AIR_COND", "XML", 0.5)],                       "ventilation et climatisation"),
 ("DIS_054", "CPCS_PWR2",         "BUS_2",     2,   [("Circuit_CPCS_PWR2", "XML", 0.3)],                      "pressurisation, alimentation 2"),
 ("DIS_055", "A_C_COMP",          "BUS_2",     5,   [("Circuit_A_C_COMP", "XML", 0.3)],                       "embrayage du compresseur de climatisation"),
 ("DIS_056", "NAV_RECOG_LIGHT",   "BUS_2",     3,   [("CircuitNavigation", "LIGHT_NAV", 0.5), ("CircuitReconnaissance", "LIGHT_RECOGNITION", 0.5)], "feux de position et de reconnaissance"),
 ("DIS_057", "CABIN_DOORS",       "BUS_2",     3,   [("Circuit_CABIN_DOORS", "XML", 0.2)],                    "moteur de la porte de cabine"),
 ("DIS_058", "FADEC_CH_B",        "BUS_2",     7.5, [("Circuit_FADEC_CH_B", "XML", 1.0)],                     "voie B du FADEC"),
 ("DIS_059", "MFD",               "BUS_2",     5,   [("Circuit_MFD", "MFD", 1.6)],                            "écran central"),
 ("DIS_060", "CABIN",             "BUS_2",     3,   [("CircuitCabine", "LIGHT_RECOGNITION", 0.7), ("Circuit_CABIN", "LIGHT_CABIN", 0.4), ("Circuit_PLAFONNIER_G", "LIGHT_CABIN", 0.2), ("Circuit_PLAFONNIER_D", "LIGHT_CABIN", 0.2)], "liseuses et éclairage de la cabine"),
 ("DIS_061", "PANEL_LIGHT",       "BUS_2",     3,   [("Circuit_PANEL_LIGHT", "LIGHT_PANEL", 0.7), ("Circuit_PEDESTAL", "LIGHT_PEDESTAL", 0.2), ("Circuit_CB_LIGHT", "LIGHT_PANEL", 0.2)], "éclairage de la planche, du pylône et des disjoncteurs"),
 ("DIS_062", "TAS",               "BUS_2",     7.5, [("Circuit_TAS", "XML", 0.5)],                            "système de trafic"),
 ("DIS_063", "WXR",               "BUS_2",     5,   [("Circuit_WXR", "XML", 0.5)],                            "radar météo"),
 ("DIS_064", "DATA_LINK",         "BUS_2",     5,   [("Circuit_DATA_LINK", "XML", 0.3)],                      "liaison de données"),
 ("DIS_065", "LDG_CONT",          "BUS_2",     3,   [("Circuit_LDG_CONT", "XML", 0.2)],                       "commande du train"),
 ("DIS_066", "SATCOM",            "BUS_2",     3,   [("Circuit_SATCOM", "XML", 0.3)],                         "téléphone satellite"),
 ("DIS_067", "SATCOM_HEATER",     "BUS_2",     3,   [("Circuit_SATCOM_HEATER", "XML", 0.1)],                  "réchauffage du téléphone satellite"),
 ("DIS_068", "OXYGEN_PRESS",      "BUS_3",     3,   [("Circuit_OXYGEN_PRESS", "XML", 0.1)],                   "indication de pression d'oxygène"),
 ("DIS_069", "L_WS_DE_ICE",       "BUS_3",     10,  [("Circuit_L_WS_DE_ICE", "XML", 0.3)],                    "réchauffage du pare-brise gauche"),
 ("DIS_070", "PITOT_R_STALL",     "BUS_3",     15,  [("Circuit_PITOT_R_STALL", "PITOT_HEAT", 6.0)],           "réchauffage du pitot droit et de la palette de décrochage"),
 ("DIS_071", "AOA",               "BUS_3",     2,   [("Circuit_AOA", "XML", 0.2)],                            "mesure d'incidence"),
 ("DIS_072", "RADIO_ALTI",        "BUS_3",     3,   [("Circuit_RADIO_ALTI", "XML", 0.4)],                     "radioaltimètre"),
 ("DIS_073", "DME",               "BUS_3",     3,   [("Circuit_DME", "ADF_DME", 0.4)],                        "DME"),
 ("DIS_074", "FUEL_SEL",          "BUS_3",     3,   [("Circuit_FUEL_SEL", "XML", 0.2)],                       "changement automatique de réservoir"),
 ("DIS_075", "AUX_BP",            "BUS_3",     5,   [("CircuitPompeCarburant", "FUEL_PUMP", 2.0)],            "pompe auxiliaire"),
 ("DIS_077", "EMER_LIGHT",        "BATT_BUS",  3,   [("Circuit_EMER_LIGHT", "LIGHT_GLARESHIELD", 0.4)],       "projecteurs de secours du plafond"),
 ("DIS_078", "GND_CLR",           "BATT_BUS",  3,   [("Circuit_GND_CLR", "XML", 0.1)],                        "clairance au sol (radio 1 sans le reste)"),
 ("DIS_079", "ACCESS",            "BATT_BUS",  5,   [("CircuitCoffre", "LIGHT_LOGO", 0.7), ("Circuit_ACCESS", "LIGHT_CABIN", 0.4)], "éclairage d'accès et de coffre"),
 ("DIS_080", "EPS",               "BATT_BUS",  7.5, [("Circuit_EPS", "XML", 0.2)],                            "coffret électrique : ordres SOURCE, GENERATOR et RESET"),
 ("DIS_082", "TAXI_LIGHT",        "BUS_3",     3,   [("CircuitPhareTrain", "LIGHT_TAXI", 1.6)],               "phares de roulage"),
 ("DIS_083", "LH_LDG_LIGHT",      "BUS_3",     3,   [("CircuitAtterrissage", "LIGHT_LANDING", 1.5)],          "phare d'atterrissage gauche"),
 ("DIS_084", "RH_LDG_LIGHT",      "BUS_3",     3,   [("CircuitAtterrissageDroit", "LIGHT_LANDING", 1.5)],     "phare d'atterrissage droit"),
 ("DIS_085", "PULSE_SYST",        "BUS_3",     3,   [("Circuit_PULSE_SYST", "XML", 0.1)],                     "clignotement alterné des phares"),
]
# disjoncteurs de barre : la ligne va de la barre principale à la barre protégée
BARRES_PROTEGEES = [
 ("DIS_009", "ESS_BUS_1", 40, "toute la barre essentielle 1"),
 ("DIS_019", "ESS_BUS_2", 10, "toute la barre essentielle 2"),
]
# BUS 4 : disjoncteurs des cadres C13bis et C15, hors du poste. Lignes sans commande, circuits lus par nos comportements
HORS_POSTE = [
 ("EXT_001", "GND_FAN", 5, 0.2), ("EXT_002", "CKPT_FAN", 5, 0.5), ("EXT_003", "CAB_FAN", 5, 0.5), ("EXT_004", "COND_FAN", 5, 0.2),
 ("EXT_005", "CABINET", 5, 0.1), ("EXT_006", "115_VAC_INVERTER", 10, 0.2), ("EXT_007", "USB", 5, 0.3), ("EXT_008", "SEATS_HEATERS", 15, 0.5),
 ("EXT_009", "DATA_HUB", 5, 0.2), ("EXT_010", "DIM_WINDOWS", 5, 0.2), ("EXT_011", "115_VAC_PLUG", 5, 0.1), ("EXT_012", "HEATERS_CMD", 5, 0.1),
]
# sans disjoncteur au panneau : ceux d'aujourd'hui, à garder tels quels sur la barre principale
SANS_DISJ = [
 ("LignePanneau", "CircuitPanneau", "GENERAL_PANEL", "ConsoLegere"),
 ("LigneDemarreur", "CircuitDemarreur", "STARTER", "ConsoDemarreur"),
 ("LigneAvionique", "CircuitAvionique", "AVIONICS", "ConsoLegere"),
]
# l'ordre des circuits de même type compte : le premier d'un type est celui que visent Index:1 et les événements sans numéro
RANG = {
 "LIGHT_RECOGNITION": ["CircuitCabine", "CircuitReconnaissance"],
 "LIGHT_LANDING": ["CircuitAtterrissage", "CircuitAtterrissageDroit"],
 "LIGHT_CABIN": ["Circuit_CABIN", "Circuit_ACCESS", "Circuit_PLAFONNIER_G", "Circuit_PLAFONNIER_D"],
 "LIGHT_PANEL": ["Circuit_PANEL_LIGHT", "Circuit_CB_LIGHT"],
 "PITOT_HEAT": ["Circuit_PITOT_L", "Circuit_PITOT_R_STALL"],
 "COM": ["Circuit_COM_1", "Circuit_COM_2"], "NAV": ["Circuit_GPS_NAV_1", "Circuit_GPS_NAV_2"], "GPS": ["Circuit_GPS_1", "Circuit_GPS_2"],
 "PFD": ["Circuit_PFD_1", "Circuit_PFD_2"], "ADC_AHRS": ["Circuit_ADC_1", "Circuit_AHRS_1", "Circuit_ADC_2", "Circuit_AHRS_2"],
}
BARRES = ["BusPrincipal", "BATT_BUS", "ESS_BUS_1", "ESS_BUS_2", "BusDeleste", "BUS_1", "BUS_2", "BUS_3", "BUS_4", "BUS_5"]


def table():
    t = {"titre": "TBM 960 : noms électriques du poste", "ecrit": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
         "barres": BARRES, "batteries": ["BatteriePrincipale", "BatterieDirecte"], "generatrices": ["GeneratricePrincipale", "GeneratriceSecours"],
         "parc": ["GroupeParc"], "ligne_tie": "Ligne_TIE", "disjoncteurs": {}, "circuits": {}, "lignes": {}, "petites_barres": []}
    def circuit(nom, typ, amp, barre, ligne):
        t["circuits"][nom] = {"type": G + typ, "amperes": amp, "barre": barre, "ligne": ligne}
    for code, suf, barre, cal, circ, quoi in DISJ:
        ligne = "Ligne_" + suf
        t["disjoncteurs"][code] = {"ligne": ligne, "barre": barre, "calibre": cal, "circuits": [c[0] for c in circ], "coupe": quoi}
        if len(circ) == 1:
            t["lignes"][ligne] = [barre, circ[0][0], cal]
        else:
            petite = "Bus_" + suf
            t["petites_barres"].append(petite)
            t["lignes"][ligne] = [barre, petite, cal]
            for c in circ:
                t["lignes"]["Fil_" + c[0].replace("Circuit_", "").replace("Circuit", "")] = [petite, c[0], None]
        for c in circ:
            circuit(c[0], c[1], c[2], barre, ligne)
    for code, barre, cal, quoi in BARRES_PROTEGEES:
        t["disjoncteurs"][code] = {"ligne": "Ligne_" + barre, "barre": "BusPrincipal", "calibre": cal, "circuits": [], "coupe": quoi, "barre_protegee": barre}
        t["lignes"]["Ligne_" + barre] = ["BusPrincipal", barre, cal]
    for code, suf, cal, amp in HORS_POSTE:
        t["lignes"]["Ligne_" + suf] = ["BUS_4", "Circuit_" + suf, cal]
        circuit("Circuit_" + suf, "XML", amp, "BUS_4", "Ligne_" + suf)
        t["circuits"]["Circuit_" + suf]["hors_poste"] = code
    for ligne, c, typ, conso in SANS_DISJ:
        t["lignes"][ligne] = ["BusPrincipal", c, None]
        t["circuits"][c] = {"type": G + typ, "conso": conso, "barre": "BusPrincipal", "ligne": ligne}
    t["lignes"]["LigneBatterie"] = ["BatteriePrincipale", "BusPrincipal", None]
    t["lignes"]["LigneBatterieDirecte"] = ["BatterieDirecte", "BATT_BUS", None]
    t["lignes"]["LigneBattBus"] = ["BusPrincipal", "BATT_BUS", None, "DiodeBattBus"]
    t["lignes"]["LigneGeneratrice"] = ["GeneratricePrincipale", "BusPrincipal", None]
    t["lignes"]["LigneGeneratriceSecours"] = ["GeneratriceSecours", "BusPrincipal", None]
    t["lignes"]["LigneGroupeParc"] = ["GroupeParc", "BusPrincipal", None]
    t["lignes"]["Ligne_TIE"] = ["BusPrincipal", "BusDeleste", None]
    for b in ("BUS_1", "BUS_2", "BUS_3", "BUS_4", "BUS_5"):
        t["lignes"]["Ligne_" + b] = ["BusDeleste", b, None]
    # contrôle : un composant qui n'est pas une barre n'a qu'une ligne
    vus = {}
    barres = set(BARRES) | set(t["petites_barres"])
    for l, x in t["lignes"].items():
        for bout in x[:2]:
            if bout not in barres:
                assert bout not in vus, (bout, l, vus[bout])
                vus[bout] = l
    for typ, noms in RANG.items():
        assert sorted(noms) == sorted(n for n, c in t["circuits"].items() if c["type"] == G + typ), (typ, noms)
    t["rang"] = RANG
    return t


def cfg(t):
    """section [ELECTRICAL] complète, dans l'ordre demandé par la documentation : tout composant est défini avant d'être cité"""
    s = []
    a = s.append
    a("; TBM 960 : section [ELECTRICAL] proposée par la zone comportements, écrite par outils/table_electricite.py le " + t["ecrit"])
    a("; [O] officiel  [D] documentation du SDK  [E] estimation. Noms à garder : TBM960_COCKPIT.xml les cite")
    a("[ELECTRICAL]"); a("Major = 2"); a("Minor = 3"); a("")
    a("supplier.1 = Name:AlimBatterie #SType:Battery #BatteryType:LeadAcid")
    a("supplier.2 = Name:AlimGeneratrice #SType:AC #Vrms:28 #PowerRating:8.4 #GovernedRPM:[data.simvar(TURB ENG N1:1, percent)] #TensionDropRPM:50")
    a("supplier.3 = Name:AlimParc #SType:DC #Voltage:28")
    a("; génératrice de secours : 100 A au plus en vol [O PIM p. 230]")
    a("supplier.4 = Name:AlimGeneratriceSecours #SType:AC #Vrms:28 #PowerRating:2.8 #GovernedRPM:[data.simvar(TURB ENG N1:1, percent)] #TensionDropRPM:50")
    a("")
    a("consumer.1 = Name:ConsoBatterie #CType:Battery #Capacity:42 #Voltage:24 #Wattage:250")
    a("consumer.2 = Name:ConsoDemarreur #Voltage:24 #Wattage:3500")
    a("consumer.3 = Name:ConsoLegere #Voltage:24 #Wattage:5")
    amps = sorted({c["amperes"] for c in t["circuits"].values() if "amperes" in c})
    nom_conso = {}
    for i, x in enumerate(amps):
        nom_conso[x] = "Conso_%s_A" % str(x).replace(".", "_")
        a("consumer.%d = Name:%s #Voltage:28 #Amperage:%s #MinVoltage:18" % (4 + i, nom_conso[x], x))
    a("")
    a("; BatterieDirecte : la même batterie que BatteriePrincipale, vue par BATT BUS, que SOURCE n'isole pas [E] ; seule la barre de coupure l'éteint")
    a("battery.1 = Name:BatteriePrincipale #SupplierCfg:AlimBatterie #ConsumerCfg:ConsoBatterie")
    a("battery.2 = Name:BatterieDirecte #SupplierCfg:AlimBatterie #ConsumerCfg:ConsoBatterie")
    a("generator.1 = Name:GeneratricePrincipale #SupplierCfg:AlimGeneratrice")
    a("generator.2 = Name:GeneratriceSecours #SupplierCfg:AlimGeneratriceSecours")
    a("externalpower.1 = Name:GroupeParc #SupplierCfg:AlimParc"); a("")
    a("; BusPrincipal doit rester bus.1 : le moteur et les écrans lisent ELECTRICAL BUS VOLTAGE:1")
    a("; BusDeleste : tout ce que ESS BUS TIE sur EMER abandonne")
    for i, b in enumerate(t["barres"] + t["petites_barres"]):
        a("bus.%d = Name:%s" % (i + 1, b))
    a("")
    cal = sorted({x[2] for x in t["lignes"].values() if x[2]})
    nom_cal = {c: "Calibre_%s_A" % str(c).replace(".", "_") for c in cal}
    for i, c in enumerate(cal):
        a("breaker.%d = Name:%s #RatedCurrent:%s #TripCurveType:IEC_Vinv" % (i + 1, nom_cal[c], c))
    a("diode.1 = Name:DiodeBattBus #ForwardVoltage:0"); a("")
    # circuits : les quatorze d'aujourd'hui gardent leur nom ; le rang dans un type suit RANG
    ordre = [c for _, c, _, _ in SANS_DISJ]
    reste = [n for n in t["circuits"] if n not in ordre]
    faits = set()
    for n in reste:
        typ = t["circuits"][n]["type"].replace(G, "")
        for m in (RANG.get(typ) or [n]):
            if m not in faits:
                faits.add(m); ordre.append(m)
    for i, n in enumerate(ordre):
        c = t["circuits"][n]
        a("circuit.%d = Name:%s #Type:%s #ConsumerCfg:%s" % (i + 1, n, c["type"], c.get("conso") or nom_conso[c["amperes"]]))
    a("")
    for i, (l, x) in enumerate(t["lignes"].items()):
        comp = []
        if x[2]: comp.append(nom_cal[x[2]])
        if len(x) > 3: comp.append(x[3])
        a("line.%d = Name:%s%s #Connection:%s,%s" % (i + 1, l, " #Components:" + ",".join(comp) if comp else "", x[0], x[1]))
    return "\n".join(s) + "\n"


def ecrit(chemin, texte):
    with open(chemin + ".neuf", "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)
    os.replace(chemin + ".neuf", chemin)


if __name__ == "__main__":
    t = table()
    ecrit(D + "electricite.json", json.dumps(t, ensure_ascii=False, indent=1) + "\n")
    ecrit(D + "electricite_proposee.cfg", cfg(t))
    au_courant = sum(c.get("amperes", 0) for c in t["circuits"].values())
    print("disjoncteurs", len(t["disjoncteurs"]), "circuits", len(t["circuits"]), "lignes", len(t["lignes"]), "barres", len(t["barres"]) + len(t["petites_barres"]), "tout en marche", round(au_courant, 1), "A")
