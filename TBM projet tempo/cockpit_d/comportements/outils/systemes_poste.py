# -*- coding: utf-8 -*-
"""Automatismes nouveaux du poste, écrits en Python simple et traduits en RPN par langage.py. Les anciens (électricité, moteur, carburant, feux, trims, alarmes) sont repris du poste essayé dans le jeu par ecrit_commandes.py.
AUTOS : (identifiant, fréquence en Hz, ce qu'il fait, source). [E] = valeur estimée, non donnée par le manuel."""
import sys
sys.dont_write_bytecode = True
from langage import rpnc, impose, accorde, potentiometre, traduit

# altitude de cabine selon l'altitude de l'avion (pieds) : courbe basse de la page 418 du manuel, ± 30 ft
rpnc.TABLES["CABINE"] = [(3300, 0), (6500, 1200), (14500, 3800), (27000, 7930), (31000, 9800)]

DT = "dt = min(max(A_TEMPS - L_%s_H, 0), 5)\nL_%s_H = A_TEMPS\n"          # secondes écoulées depuis le dernier passage, 5 au plus (pause, chargement)
SIEGE_REPOS = {"AVANCE": 62.5, "HAUTEUR": 38.462, "DOSSIER": 0}        # pour cent de l'animation à la position « repos » de la zone sieges (vérifié par essais.py)
REGLAGES = ["SIEGE_%02d_%s" % (k, v) for k in (1, 2) for v in SIEGE_REPOS]
AUTOS = []


def auto(ident, hz, effet, *morceaux):
    assert ident not in [a[0] for a in AUTOS], ident
    AUTOS.append((ident, hz, effet, "\n".join(m.strip("\n") for m in morceaux) + "\n"))


# ================ départ
auto("AUTO_DEPART", 10, "Positions de départ des commandes ; après un démarrage automatique (Ctrl+E) ou un vol commencé moteur en marche, met BLEED, FAN, OXYGEN et PITOT comme après la liste « après démarrage »", """
if L_COCKPIT_PRET == 0:
    L_SIEGE_01_POS = 1
    L_SIEGE_02_POS = 1
    L_OXYGENE_POS = 1
    L_OXY_PASSAGERS_POS = 1
    L_TEMP = 50
    L_GIVRE_T = 1000
    L_MD302_CALAGE = 1013.25
    L_BOUCHE_PILOTE = 2
    L_BOUCHE_DROITE = 2
""" + "".join("    L_%s = %s\n" % (r, SIEGE_REPOS[r[9:]]) for r in REGLAGES if SIEGE_REPOS[r[9:]]) + """L_COCKPIT_PRET = min(L_COCKPIT_PRET + 1, 100)
if L_DEPART_AUTO and A_COMB and A_NG > 55:
    L_DEPART_AUTO = 0
    L_BLEED = 1
    if L_FAN == 0: L_FAN = 1
    L_OXYGENE_POS = 0
    L_PITOT = 1
    L_CAB_N = 0
""")

# ================ électricité : ce que AUTO_ELECTRICITE ne connaît pas (deuxième batterie, génératrice de secours, barre ESS BUS TIE)
auto("AUTO_ELECTRICITE_2", 10, "Batterie directe avec la barre de coupure ; GENERATOR sur ST-BY branche la génératrice de secours ; ESS BUS TIE sur EMER sépare les barres normales quand aucune génératrice ne débite",
     "bar = L_BARRE > 0\n" + impose("A_BAT2", "bar", 'K("MASTER_BATTERY_ON", 2)', 'K("MASTER_BATTERY_OFF", 2)', "BATT2", (3, 50, 150)), """
gs = L_GENERATRICE == 2 and L_SOURCE != 2
if A_GEN2 != gs:
    if L_ELEC_CMD > 0 or L_GEN2_T > 0:
        L_GEN2_T = min(L_GEN2_T + 1, 1000)
        if L_GEN2_T == 1 or L_GEN2_T == 20 or L_GEN2_T == 100:
            if gs: K("ALTERNATOR_ON", 2)
            else: K("ALTERNATOR_OFF", 2)
    else:
        if A_GEN2:
            if L_GENERATRICE == 0 and not A_GEN1 and L_SOURCE != 2:
                L_BARRE = 1
                L_GENERATRICE = 2
            else: L_GEN2_T = 1
            if L_GEN2_T == 1: K("ALTERNATOR_OFF", 2)
        else: L_GENERATRICE = 0
else: L_GEN2_T = 0
debit = A_GPU or (A_GEN1 and A_VGEN1 > 20) or (A_GEN2 and A_VGEN2 > 20)
L_DEBIT = debit
lien = L_ESS_TIE == 0 or debit
""", impose("A_TIE", "lien", 'K("ELECTRICAL_LINE_CONNECTION_TOGGLE", N("Ligne_TIE"))', 'K("ELECTRICAL_LINE_CONNECTION_TOGGLE", N("Ligne_TIE"))', "TIE", (3, 50)))

# ================ phares : aile droite et PULSE
auto("AUTO_PHARES", 10, "Le phare d'atterrissage droit suit le gauche ; PULSE les allume tour à tour, trois changements toutes les deux secondes [E], tant que les phares ne sont pas sur LDG", """
pul = L_PULSE > 0 and L_PHARES != 2 and CIR("Circuit_PULSE_SYST")
if pul != L_PULSE_ACTIF:
    L_PULSE_ACTIF = pul
    L_PULSE_PH = 2
    L_FEUX_CMD = 10
if pul:
    ph = floor(A_TEMPS * 1.5) % 2
    if ph != L_PULSE_PH:
        L_PULSE_PH = ph
        L_PHARE_ATTERRISSAGE = ph
        K2("LANDING_LIGHTS_SET", N("CircuitAtterrissage"), ph)
        K2("LANDING_LIGHTS_SET", N("CircuitAtterrissageDroit"), 1 - ph)
        if A_ROULAGE != (L_PHARES > 0): K2("TAXI_LIGHTS_SET", N("CircuitPhareTrain"), L_PHARES > 0)
    L_PHARE_D_T = 0
else:
    if A_PHARE_D != A_PHARE_G:
        L_PHARE_D_T = min(L_PHARE_D_T + 1, 1000)
        if L_PHARE_D_T == 3 or L_PHARE_D_T == 30 or L_PHARE_D_T == 150: K2("LANDING_LIGHTS_SET", N("CircuitAtterrissageDroit"), A_PHARE_G)
    else: L_PHARE_D_T = 0
""")


def feu(evt, circuit): return 'K2("%s", N("%s"), 1)' % (evt, circuit), 'K2("%s", N("%s"), 0)' % (evt, circuit)


# ================ éclairage du poste
auto("AUTO_ECLAIRAGE", 10, "Rhéostat PANEL, CB LIGHT, CABIN, plafonniers, projecteurs de secours, phare d'aile, ACCESS (coupé après 3 min barre baissée), éclat des inscriptions, lueur des trois grands écrans dans le poste", DT % ("ECL", "ECL"),
     accorde("A_F_PANNEAU", "LUM_PANNEAU", 60, *feu("PANEL_LIGHTS_SET", "Circuit_PANEL_LIGHT"), nom="F_PAN"),
     impose("A_F_PUPITRE", "L_LUM_PANNEAU > 0.4", *feu("PEDESTRAL_LIGHTS_SET", "Circuit_PEDESTAL"), nom="F_PUP"),
     potentiometre(3, "L_LUM_PANNEAU", "R_PAN"),
     impose("A_F_DISJ", "L_LUM_DISJ > 0", *feu("PANEL_LIGHTS_SET", "Circuit_CB_LIGHT"), nom="F_DIS"),
     potentiometre(8, "100 if L_LUM_DISJ > 0 else 0", "R_DIS"),
     accorde("A_F_CABINE", "LUM_CABINE", 1, *feu("CABIN_LIGHTS_SET", "Circuit_CABIN"), nom="F_CAB"),
     potentiometre(4, "100 if L_LUM_CABINE > 0 else 0", "R_CAB"), """
pg = L_PLAF_G > 0 and L_LUM_CABINE > 0
pd = L_PLAF_D > 0 and L_LUM_CABINE > 0
ng = (100 if L_PLAF_G < 2 else (60 if L_PLAF_G == 2 else 30)) if pg else 0
nd = (100 if L_PLAF_D < 2 else (60 if L_PLAF_D == 2 else 30)) if pd else 0
""", impose("A_F_PLAF_G", "pg", *feu("CABIN_LIGHTS_SET", "Circuit_PLAFONNIER_G"), nom="F_PLG"), potentiometre(5, "ng", "R_PLG"),
     impose("A_F_PLAF_D", "pd", *feu("CABIN_LIGHTS_SET", "Circuit_PLAFONNIER_D"), nom="F_PLD"), potentiometre(6, "nd", "R_PLD"),
     impose("A_F_SECOURS", "L_LUM_SECOURS > 0.4", *feu("GLARESHIELD_LIGHTS_SET", "Circuit_EMER_LIGHT"), nom="F_SEC"), potentiometre(7, "L_LUM_SECOURS", "R_SEC"),
     accorde("A_F_AILE", "LUM_GIVRE", 1, *feu("WING_LIGHTS_SET", "CircuitGivre"), nom="F_AIL"), """
if L_LUM_ACCES > 0 and L_BARRE == 0: L_ACCES_T = min(L_ACCES_T + dt, 1000)
else: L_ACCES_T = 0
acc = L_LUM_ACCES > 0 and L_ACCES_T < 180
""", impose("A_F_ACCES", "acc", *feu("CABIN_LIGHTS_SET", "Circuit_ACCESS"), nom="F_ACC"), """
if L_ACCES_OK != acc:
    L_ACCES_OK = acc
    K2("LOGO_LIGHTS_SET", N("CircuitCoffre"), acc or L_ECLAIRAGE_COFFRE)
cap = A_CAPTEUR
if cap < 1 and A_JOUR == 1: cap = 5000
L_AMBIANCE = min(max(cap * 0.000085, 0.0154), 1)
L_LUM_GRAVURES = CIR("Circuit_PANEL_LIGHT") * pow(max(L_LUM_PANNEAU, 0) / 100, 1.5) * L_AMBIANCE
eg = CIR("Circuit_PFD_1") * min(102.7 * (pow(min(max(L_LUM_PFD1 / 100, 0.05), 1), 2.2) if L_LUM_PFD1 > 0 else L_LUM_ECRANS), 1) * 100
ec = CIR("Circuit_MFD") * min(102.7 * (pow(min(max(L_LUM_MFD / 100, 0.05), 1), 2.2) if L_LUM_MFD > 0 else L_LUM_ECRANS), 1) * 100
ed = CIR("Circuit_PFD_2") * min(102.7 * (pow(min(max(L_LUM_PFD2 / 100, 0.05), 1), 2.2) if L_LUM_PFD2 > 0 else L_LUM_ECRANS), 1) * 100
""", potentiometre(9, "eg", "R_ECG"), potentiometre(10, "ec", "R_ECC"), potentiometre(11, "ed", "R_ECD"))

# ================ cabine : air, pression
auto("AUTO_CABINE", 4, "Pressurisation : air du moteur par BLEED, altitude de cabine d'après le programme du manuel, 6,2 psi au plus, secours à 9 800 ft, DUMP jusqu'à 14 300 ft, RAM AIR, messages", DT % ("CAB", "CAB"), """
L_CAB_N = min(L_CAB_N + 1, 1000)
elec = CIR("CircuitPanneau")
L_BLEED_AIR = L_BLEED > 0 and A_COMB and A_NG > 50 and CIR("Circuit_CAB_BLEED")
un = CIR("Circuit_CPCS_PWR1")
deux = CIR("Circuit_CPCS_PWR2")
calcul = CIR("Circuit_ADC_1") or CIR("Circuit_ADC_2")
L_CPCS = (1 if calcul else 2) if (un or deux) else 0
if L_LFE_SOURCE > 0: L_LFE = L_LFE_SAISIE
else:
    if A_SOL and A_VSOL < 30: L_LFE = A_SOLALT
ext = max(A_ALTP, -1500)
p = 14.696 * pow(max(1 - 0.0000068756 * ext, 0.05), 5.2559)
bas = (1 - pow(min((p + 6.2) / 14.696, 1.2), 0.190263)) / 0.0000068756
porte = A_PORTE_CAB > 1 or A_PORTE_PIL > 1 or A_ISSUE > 1
voulu = 9800 if L_CPCS == 2 else max(T(ext, "CABINE"), L_LFE)
voulu = min(max(voulu, bas), ext)
monte = 700
descend = 500
if A_SOL:
    voulu = ext
    monte = 2000
    descend = 2000
if not L_BLEED_AIR or L_CPCS == 0:
    voulu = ext
    monte = max(min(abs(ext - L_CAB_ALT) * 0.5, 2000), 60)
    descend = monte
if L_RAM_AIR > 0:
    voulu = ext
    monte = 5000
    descend = 5000
if L_DUMP > 0 and L_CPCS > 0:
    voulu = min(ext, max(L_CAB_ALT, 14300))
    monte = 10000
    descend = 10000
if porte or L_CAB_N < 24 or abs(ext - L_CAB_EXT) > 3000:
    if porte: voulu = ext
    L_CAB_VZ = 0
    L_CAB_ALT = voulu
else:
    avant = L_CAB_ALT
    apres = min(avant + min(max(voulu - avant, descend * dt / -60), monte * dt / 60), max(ext, avant - 100 * dt))
    L_CAB_ALT = apres
    L_CAB_VZ = L_CAB_VZ + ((apres - avant) / max(dt, 0.05) * 60 - L_CAB_VZ) * 0.3
L_CAB_EXT = ext
L_CAB_DP = max(14.696 * pow(max(1 - 0.0000068756 * L_CAB_ALT, 0.05), 5.2559) - p, 0)
haut = L_CAB_ALT > 10000 or (L_CAS_CAB_ALT > 0 and L_CAB_ALT > 9800)
L_CAS_CAB_ALT = 3 if (haut and elec) else 0
L_CAS_USE_OXY = 2 if (haut and elec) else 0
L_CAS_CAB_DP = 3 if (L_CAB_DP > 6.4 and elec) else 0
L_CAS_PRESSU_OFF = 3 if (elec and not L_BLEED_AIR) else 0
L_CAS_PRESSU_BACKUP = 2 if (elec and L_CPCS == 2) else 0
L_CAS_ECS = 2 if (elec and A_COMB and (not CIR("Circuit_AIR_COND") or not un or not deux)) else 0
""")

# ================ température
auto("AUTO_TEMPERATURE", 1, "Température du poste et de la cabine selon TEMP, FAN, BLEED et CABIN CTRL ; DEFOG coupé seul après 10 min ; vitre et ventilateurs", DT % ("TMP", "TMP"), """
L_TEMP_VOULUE = 16 + L_TEMP * 0.14
if L_TEMP_PRET == 0:
    L_TEMP_PRET = 1
    L_POSTE_TEMP = L_TEMP_VOULUE if A_COMB else max(min(A_OAT, 45), -20)
    L_CAB_TEMP = L_POSTE_TEMP
souffle = L_FAN > 0 and CIR("Circuit_AIR_COND")
froid = souffle and CIR("Circuit_A_C_COMP") and L_DEBIT
ecart = L_TEMP_VOULUE - L_POSTE_TEMP
reg = 0
if souffle: reg = min(25 + abs(ecart) * 8, 100) if L_FAN == 1 else (L_FAN - 1) * 25
L_FAN_REGIME = reg
force = (0.01 + reg * 0.0006) * dt
L_POSTE_TEMP = L_POSTE_TEMP + (min(ecart, force * 1.3) if ecart > 0 else max(ecart, force * -1)) * ((L_BLEED_AIR > 0) if ecart > 0 else froid) + (A_OAT - L_POSTE_TEMP) * dt / 1800
vc = L_TEMP_VOULUE if L_CABINE_CTRL > 0 else 22
ecc = vc - L_CAB_TEMP
L_CAB_TEMP = L_CAB_TEMP + (min(ecc, force * 1.3) if ecc > 0 else max(ecc, force * -1)) * ((L_BLEED_AIR > 0) if ecc > 0 else froid) + (A_OAT - L_CAB_TEMP) * dt / 1800
if L_DESEMBUAGE > 0:
    L_DESEMBUAGE_T = L_DESEMBUAGE_T + dt
    if L_DESEMBUAGE_T >= 600 or not CIR("Circuit_AIR_COND"): L_DESEMBUAGE = 0
else: L_DESEMBUAGE_T = 0
""")

# ================ givre
auto("AUTO_GIVRE", 5, "Panneau DE ICE : détecteur, modes AUTO et MAN, séparateur (40 s), boudins (67 s), hélice (180 s), pare-brise (45 et 30 °C), pitots et palette, et leurs messages", DT % ("GIV", "GIV"), """
elec = CIR("CircuitPanneau")
glace = A_GLACE
detecteur = CIR("Circuit_ICE_DETEC")
vu = detecteur and ((A_NUAGE and A_OAT < 1 and A_OAT > -35 and A_IAS > 40) or glace > L_GLACE_AV + 0.002)
if abs(A_TEMPS - L_GLACE_H) > 2:
    L_GLACE_H = A_TEMPS
    L_GLACE_AV = glace
if vu:
    L_GIVRE = 1
    L_GIVRE_T = 0
else:
    L_GIVRE_T = min(L_GIVRE_T + dt, 1000)
    if L_GIVRE_T > 60: L_GIVRE = 0
if not L_DEGIV_MAN:
    if L_GIVRE != L_GIVRE_AV: L_SEPARATEUR = L_GIVRE
    L_BOUDINS = L_GIVRE
    L_HELICE_DEGIV = L_GIVRE
    L_PAREBRISE = L_GIVRE
L_GIVRE_AV = L_GIVRE
L_CAS_GIVRE = (2 if (L_GIVRE and not L_DEGIV_MAN) else (1 if (L_DEGIV_MAN and L_GIVRE_T > 60) else 0)) if (elec and detecteur) else 0
L_CAS_GIVRE_PANNE = 2 if (elec and not detecteur) else 0
but = 100 if L_SEPARATEUR > 0 else 0
if CIR("Circuit_INERT_DE_ICE"): L_SEPARATEUR_POS = L_SEPARATEUR_POS + min(max(but - L_SEPARATEUR_POS, dt * -2.5), dt * 2.5)
if abs(but - L_SEPARATEUR_POS) > 0.1: L_SEPARATEUR_T = min(L_SEPARATEUR_T + dt, 1000)
else: L_SEPARATEUR_T = 0
L_CAS_SEPARATEUR = (2 if L_SEPARATEUR_T > 50 else (1 if L_SEPARATEUR_POS > 99.9 else 0)) if elec else 0
air = A_COMB and A_NG > 50
boud = L_BOUDINS > 0 and CIR("Circuit_AIRFRAME_DE_ICE") and air
L_BOUDINS_T = (L_BOUDINS_T + dt) % 67 if boud else 0
L_CAS_BOUDINS = 2 if (elec and L_BOUDINS > 0 and not boud) else 0
hel = L_HELICE_DEGIV > 0 and CIR("Circuit_PROP_DE_ICE")
L_HELICE_DEGIV_T = (L_HELICE_DEGIV_T + dt) % 180 if hel else 0
L_CAS_HELICE_DEGIV = 2 if (elec and L_HELICE_DEGIV > 0 and not hel) else 0
L_CAS_HELICE_SOL = 2 if (elec and hel and not A_COMB) else 0
vit = L_PAREBRISE > 0 and (CIR("Circuit_L_WS_DE_ICE") or CIR("Circuit_R_WS_DE_ICE"))
if L_PAREBRISE_PRET == 0:
    L_PAREBRISE_PRET = 1
    L_PAREBRISE_T = A_OAT
L_PAREBRISE_CH = vit and (L_PAREBRISE_T < 30 or (L_PAREBRISE_CH > 0 and L_PAREBRISE_T < 45))
L_PAREBRISE_T = L_PAREBRISE_T + (A_OAT - L_PAREBRISE_T) * dt / 150 + L_PAREBRISE_CH * dt * 0.9
gauche = L_PITOT > 0 and CIR("Circuit_PITOT_L")
droite = L_PITOT > 0 and CIR("Circuit_PITOT_R_STALL")
marche = elec and A_COMB
arret = elec and not A_COMB
L_CAS_PITOT_FROID = (1 - gauche + (1 - droite) * 2) * marche
L_CAS_PITOT_CHAUD = (gauche + droite * 2) * arret
L_CAS_PALETTE_FROIDE = (1 - droite) * 2 * marche
L_CAS_PALETTE_CHAUDE = droite * 2 * arret
L_CAS_VIDE = 2 if (elec and not air) else 0
""", impose("A_D_CELLULE", "boud", 'K("TOGGLE_STRUCTURAL_DEICE")', 'K("TOGGLE_STRUCTURAL_DEICE")', "D_CEL", (1, 30)),
     impose("A_D_HELICE", "hel", 'K("TOGGLE_PROPELLER_DEICE")', 'K("TOGGLE_PROPELLER_DEICE")', "D_HEL", (1, 30)),
     impose("A_D_VITRE", "vit", 'K("WINDSHIELD_DEICE_SET", 1)', 'K("WINDSHIELD_DEICE_SET", 0)', "D_VIT"),
     impose("A_D_MOTEUR", "L_SEPARATEUR_POS > 50", 'K("ANTI_ICE_SET_ENG1", 1)', 'K("ANTI_ICE_SET_ENG1", 0)', "D_MOT"),
     accorde("A_PITOT_G", "PITOT", 1, 'K("PITOT_HEAT_TOGGLE", 1)', 'K("PITOT_HEAT_TOGGLE", 1)', "D_PIG", (1, 30)),
     impose("A_PITOT_D", "L_PITOT > 0", 'K("PITOT_HEAT_TOGGLE", 2)', 'K("PITOT_HEAT_TOGGLE", 2)', "D_PID", (1, 30)))

# ================ oxygène
auto("AUTO_OXYGENE", 1, "Bouteille de 1 425 litres : débit des masques avant et passagers, pression ; masques passagers sortis par DEPLOY ou au-dessus de 13 500 ft de cabine", DT % ("OXY", "OXY"), """
L_OXYGENE = L_OXYGENE_POS == 0
L_OXY_PASSAGERS = L_OXY_PASSAGERS_POS == 0
if L_OXY_PRET == 0:
    L_OXY_PRET = 1
    if A_SOL and not A_COMB and L_OXY_CONSO > 650: L_OXY_CONSO = 0
if L_OXYGENE > 0 and (L_OXY_PASSAGERS > 0 or (L_CAB_ALT > 13500 and CIR("Circuit_PASS_MASKS"))): L_MASQUES_SORTIS = 1
if A_SOL and A_VSOL < 1 and L_OXY_PASSAGERS == 0 and L_CAB_ALT < 13000: L_MASQUES_SORTIS = 0
plein = L_OXYGENE > 0 and L_OXY_CONSO < 1258 and not L_OXY_ROBINET_FERME
L_CAS_O2_CYL = 3 if (L_OXY_ROBINET_FERME > 0 and CIR("CircuitPanneau")) else 0
d1 = (20 if L_MASQUE_01_URG > 0 else (12 if L_MASQUE_01_PUR > 0 else 5.6)) * (L_MASQUE_01 > 0)
d2 = (20 if L_MASQUE_02_URG > 0 else (12 if L_MASQUE_02_PUR > 0 else 5.6)) * (L_MASQUE_02 > 0)
debit = (d1 + d2 + L_MASQUES_SORTIS * 8.8) * plein
L_OXY_DEBIT = debit
L_OXY_CONSO = min(L_OXY_CONSO + debit * dt / 60, 1425)
L_OXY_PSI = 1850 * (1425 - L_OXY_CONSO) / 1425
""")

# ================ pilote automatique et fonctions de sécurité
# Vu dans le jeu le 24/12/2026 à 23 h 20 : un vol commencé sur la piste arrive avec le pilote automatique engagé (fichier de départ générique du jeu), et le compensateur de profondeur file de 0,4 degré par minute.
auto("AUTO_PILOTE", 10, "Pilote automatique et amortisseur de lacet refusés si AP/TRIMS n'est pas sur ON ou si leur disjoncteur est tiré (deux secondes après l'apparition, le temps que AP/TRIMS se place) ; au sol, le pilote automatique que personne n'a demandé par sa touche se coupe ; décompte de 15 s de HomeSafe", DT % ("PIL", "PIL"), """
if A_PA:
    if not A_SOL and A_IAS > 50 and L_COCKPIT_PRET >= 20: L_PA_VOULU = 3
else: L_PA_VOULU = max(L_PA_VOULU - dt, 0)
permis = L_AP_TRIMS == 2 and CIR("Circuit_AP_CTRL") and CIR("Circuit_AP_SERVOS") and (L_PA_VOULU > 0 or not A_PA or not A_SOL)
if (A_PA or A_YD) and not permis and L_COCKPIT_PRET >= 20:
    L_PA_T = min(L_PA_T + 1, 1000)
    if L_PA_T == 1 or L_PA_T == 10 or L_PA_T == 50:
        if A_PA: K("AUTOPILOT_OFF")
        if A_YD: K("YAW_DAMPER_OFF")
else: L_PA_T = 0
if L_HOMESAFE > 0:
    L_HOMESAFE_T = L_HOMESAFE_T + dt
    if L_HOMESAFE_T > 15 or not CIR("Circuit_HOME_SAFE"): L_HOMESAFE = 0
else:
    L_HOMESAFE_T = 0
    L_HOMESAFE_N = 0
L_CAS_HOMESAFE = 3 if L_HOMESAFE > 0 else 0
""")

# ================ gestes : petits mouvements qui accompagnent une commande
auto("AUTO_GESTES", 10, "Petits mouvements : cran des volets, poignée du sélecteur, poignées des sièges, ailettes des masques ; vibreur de manche ; pompe à main du train (un coup par seconde)", DT % ("GES", "GES"), """
L_VIBREUR = ((A_DECRO and not A_SOL) or L_TEST_VOYANTS > 0) and CIR("Circuit_SHAKER")
v = A_VOLETS
if v != L_VOLETS_AV:
    L_VOLETS_AV = v
    L_VOLETS_T = 0.4
else: L_VOLETS_T = max(L_VOLETS_T - dt, 0)
h = L_SELECTEUR == 2
if h != L_SELECTEUR_HORS:
    L_SELECTEUR_HORS = h
    L_SELECTEUR_T = 0.6
else: L_SELECTEUR_T = max(L_SELECTEUR_T - dt, 0)
L_ELT_FLASH = max(L_ELT_FLASH - dt, 0)
L_PORTE_LIBRE_T = max(L_PORTE_LIBRE_T - dt, 0)
if L_PORTE_LIBRE_T <= 0: L_PORTE_LIBRE = 0
L_POIGNEE_PORTE_T = max(L_POIGNEE_PORTE_T - dt, 0)
if L_POMPE_MAIN > 0 and L_TRAPPE_POMPE == 0: L_POMPE_MAIN = 0
if L_POMPE_MAIN > 0:
    p = L_POMPE_PHASE + dt
    if p >= 1:
        p = p % 1
        if L_BYPASS > 0 and A_TRAIN_BAS: K("GEAR_PUMP")
    L_POMPE_PHASE = p
""", "".join("""
if abs(L_%s - L_%s_AV) > 0.01:
    L_%s_AV = L_%s
    L_%s_T = 0.6
else: L_%s_T = max(L_%s_T - dt, 0)""" % ((r,) * 7) for r in REGLAGES), "".join("""
L_MASQUE_%02d_T = max(L_MASQUE_%02d_T - dt * 10, 0)
L_MASQUE_%02d_ESSAI = max(L_MASQUE_%02d_ESSAI - dt * 10, 0)""" % ((k,) * 4) for k in (1, 2)))

# ================ petites fonctions
auto("AUTO_CHRONO", 5, "Chronomètre du volant (TIMER)", DT % ("CHR", "CHR"), """
if L_CHRONO_MARCHE > 0: L_CHRONO = L_CHRONO + dt
""")

auto("AUTO_DIVERS", 2, "Sièges chauffants, instrument de secours et sa pile d'une heure, compteur d'heures, balise de détresse, statique de secours, caches refermés", DT % ("DIV", "DIV"), """
courant = CIR("Circuit_MASTER") and CIR("Circuit_SEATS_HEATERS") and (A_GPU or (A_GEN1 and A_VGEN1 > 20)) and L_SIEGES > 0
s1 = (0 if L_SIEGE_01_POS == 1 else (100 if L_SIEGE_01_POS == 2 else 50)) * courant
s2 = (0 if L_SIEGE_02_POS == 1 else (100 if L_SIEGE_02_POS == 2 else 50)) * courant
L_SIEGE_CHAUD_01 = L_SIEGE_CHAUD_01 + (s1 - L_SIEGE_CHAUD_01) * dt / 90
L_SIEGE_CHAUD_02 = L_SIEGE_CHAUD_02 + (s2 - L_SIEGE_CHAUD_02) * dt / 90
secteur = CIR("Circuit_STBY_INSTR")
if secteur:
    if L_MD302_SECTEUR == 0: L_MD302 = 1
    L_MD302_PILE = max(L_MD302_PILE - dt, 0)
    L_MD302_PERTE = 0
else:
    if L_MD302 > 0:
        L_MD302_PILE = L_MD302_PILE + dt
        L_MD302_PERTE = L_MD302_PERTE + dt
        if L_MD302_PILE > 3600 or (L_MD302_PERTE > 60 and A_IAS < 40): L_MD302 = 0
L_MD302_SECTEUR = secteur
L_HORAMETRE = L_U_H_CELL
L_HORAMETRE_T = max(L_HORAMETRE_T - dt, 0)
L_HORAMETRE_ECRAN = L_HORAMETRE_T > 0
L_STATIQUE_SECOURS = L_STATIQUE_POS > 0
L_DISPLAY_BACKUP_1 = L_BACKUP_1_POS > 0
L_DISPLAY_BACKUP_2 = L_BACKUP_2_POS > 0
if L_DUMP_CACHE == 0 and L_DUMP_CACHE_AV > 0: L_DUMP = 0
L_DUMP_CACHE_AV = L_DUMP_CACHE
if L_OXY_CACHE == 0 and L_OXY_CACHE_AV > 0: L_OXY_PASSAGERS_POS = 1
L_OXY_CACHE_AV = L_OXY_CACHE
if L_TIE_CACHE == 0 and L_TIE_CACHE_AV > 0: L_ESS_TIE = 0
L_TIE_CACHE_AV = L_TIE_CACHE
""", impose("A_ELT", "L_ELT == 1 or (A_ELT and L_ELT == 0)", 'K("ELT_SET", 1)', 'K("ELT_SET", 0)', "ELT_O", (1, 4, 60)))

# ================ alarmes
R_B = ["L_CAS_PRESSU_OFF == 3", "L_CAS_CAB_ALT == 3", "L_CAS_CAB_DP == 3", "L_CAS_HOMESAFE == 3", "L_CAS_O2_CYL == 3"]
A_B = ["L_CAS_PRESSU_BACKUP == 2", "L_CAS_ECS == 2", "L_CAS_USE_OXY == 2", "L_CAS_GIVRE == 2", "L_CAS_GIVRE_PANNE == 2", "L_CAS_SEPARATEUR == 2", "L_CAS_BOUDINS == 2", "L_CAS_HELICE_DEGIV == 2",
       "L_CAS_HELICE_SOL == 2", "L_CAS_PITOT_FROID > 0", "L_CAS_PITOT_CHAUD > 0", "L_CAS_PALETTE_FROIDE == 2", "L_CAS_PALETTE_CHAUDE == 2", "L_CAS_VIDE == 2"]


def bits(reg, L): return "%s = 0\n" % reg + "".join("if %s: %s = %s + %d\n" % (c, reg, reg, 1 << k) for k, c in enumerate(L))


auto("ALARMES_B", 5, "Seconde série de messages (cabine, givre, oxygène, HomeSafe) pour MASTER WARNING et MASTER CAUTION ; quand les écrans tournent, les deux voyants suivent leur moteur de messages", DT % ("ALB", "ALB"),
     bits("r", R_B), """
L_ROUGES_B = r
L_ROUGES_B_VUS = ET(r, L_ROUGES_B_VUS)
""", bits("a", A_B), """
L_AMBRES_B = a
L_AMBRES_B_VUS = ET(a, L_AMBRES_B_VUS)
if L_CAS_PRET != L_CAS_PRET_AV:
    L_CAS_PRET_AV = L_CAS_PRET
    L_CAS_MUET = 0
else: L_CAS_MUET = min(L_CAS_MUET + dt, 100)
vivant = L_CAS_PRET > 0 and L_CAS_MUET < 5
L_MASTER_R = A_MW if vivant else (L_ROUGES != L_ROUGES_VUS or L_ROUGES_B != L_ROUGES_B_VUS)
L_MASTER_A = A_MC if vivant else (L_AMBRES != L_AMBRES_VUS or L_AMBRES_B != L_AMBRES_B_VUS)
""")


if __name__ == "__main__":
    import json
    E = json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/comportements/electricite.json", encoding="utf-8")); connus = set(E["circuits"]) | set(E["lignes"]) | set(E["disjoncteurs"])
    for ident, hz, effet, source in AUTOS:
        r, t = traduit(source); inconnus = sorted(n for n in t.noms if n not in connus)
        print("%-20s %2d Hz %5d car. %2d registres  événements %s%s" % (ident, hz, len(r), len(t.reg), ",".join(sorted(t.evts)), "  NOMS INCONNUS " + str(inconnus) if inconnus else ""))
