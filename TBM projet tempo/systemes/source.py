# -*- coding: utf-8 -*-
"""Les systemes du TBM 960, ecrits une seule fois : traduits en RPN pour le jeu (assemble.py) et executes en Python pour les essais (essais.py).
Marques : [O] manuel du TBM 960 (PIM), [M] films du vrai avion ou mesure dans le jeu, [E] estimation. Noms partages : CONTRAT.md. SYS_xxx = variables internes."""

SIM = {
    "TEMPS": "(E:SIMULATION TIME, second)",
    "FEU": "(A:GENERAL ENG COMBUSTION:1, Bool)",
    "DEMAR": "(A:GENERAL ENG STARTER ACTIVE:1, Bool)",
    "VANNE": "(A:FUELSYSTEM VALVE SWITCH:1, Bool)",
    "N1": "(A:TURB ENG N1:1, percent)",
    "N1C": "(A:TURB ENG CORRECTED N1:1, percent)",
    "COUPLE": "(A:ENG TORQUE:1, foot pounds)",
    "NP": "(A:PROP RPM:1, rpm)",
    "MANETTE": "(A:GENERAL ENG THROTTLE LEVER POSITION:1, percent)",
    "SOL": "(A:SIM ON GROUND, Bool)",
    "OAT": "(A:AMBIENT TEMPERATURE, celsius)",
    "PAMB": "(A:AMBIENT PRESSURE, millibars)",
    "DENS": "(A:AMBIENT DENSITY, slugs per cubic feet)",
    "MACH": "(A:AIRSPEED MACH, mach)",
    "IAS": "(A:AIRSPEED INDICATED, knots)",
    "VSOL": "(A:GROUND VELOCITY, knots)",
    "HUILEP": "(A:GENERAL ENG OIL PRESSURE:1, psi)",
    "HUILET": "(A:GENERAL ENG OIL TEMPERATURE:1, celsius)",
    "BUS": "(A:ELECTRICAL BUS VOLTAGE:1, volts)",
    "PARC": "(A:EXTERNAL POWER ON:1, Bool)",
    "BOUGIE": "(A:TURB ENG IGNITION SWITCH EX1:1, Enum)",
    "FREIN_G": "(A:BRAKE LEFT POSITION EX1, percent)",
    "FREIN_D": "(A:BRAKE RIGHT POSITION EX1, percent)",
    "FREIN_GT": "(A:BRAKE LEFT TEMPERATURE, celsius)",
    "FREIN_DT": "(A:BRAKE RIGHT TEMPERATURE, celsius)",
    "ROUE_N": "(A:CENTER WHEEL RPM, rpm)",
    "ROUE_G": "(A:LEFT WHEEL RPM, rpm)",
    "ROUE_D": "(A:RIGHT WHEEL RPM, rpm)",
    "TOUCHER": "(A:PLANE TOUCHDOWN NORMAL VELOCITY, feet per second)",
    "G": "(A:G FORCE, gforce)",
    "ALPHA": "(A:INCIDENCE ALPHA, degrees)",
    "ALPHA_D": "(A:STALL ALPHA, degrees)",
    "GIVRE": "(A:STRUCTURAL ICE PCT, percent)",
    "DEGIVRE_H": "(A:PROP DEICE SWITCH:1, Bool)",
    "SURFACE": "(A:SURFACE TYPE, Enum)",
    "VOLETS": "(A:TRAILING EDGE FLAPS LEFT ANGLE, degrees)",
    "TRAIN": "(A:GEAR LEFT POSITION, percent)",
    "PROF": "(A:YOKE Y POSITION, position)",
    "GAUCH": "(A:YOKE X POSITION, position)",
    "DIR": "(A:RUDDER PEDAL POSITION, position)",
    "SEPAR": "(A:ENG ANTI ICE:1, Bool)",
    "QDYN": "(A:DYNAMIC PRESSURE, psf)",
    "FREIN_PARC": "(A:BRAKE PARKING POSITION, Bool)",
    "TRACTION": "(A:PROP THRUST:1, pounds)",
    "ETAT_SOL": "(A:SURFACE CONDITION, Enum)",
    "A_MOI": "(A:IS USER SIM, Bool)",
}
ECRIT = {
    "NG_ORDRE": "(&gt;A:TURB ENG COMMANDED N1:1, percent)",
    "NG_ACTIF": "(&gt;A:TURB ENG COMMANDED N1 OVERRIDE ACTIVE:1, Bool)",
    "VITESSE_Z": "(&gt;A:VELOCITY BODY Z, feet per second)",
}

TABLES = {
    # puissance corrigee (% de 895 ch) -> temperature de turbine en atmosphere standard : films du TBM 960 jusqu'a 100 [M], au-dela calcule pour 850 C a 1 825 ch, puissance thermique du moteur [E]
    "ITT": [(0, 512), (8, 535), (16, 580), (25, 592), (40, 613), (55, 630), (68, 636), (80, 650), (90, 672), (100, 700), (136, 748), (251, 938), (274, 997), (287, 1008)],
    # Ng -> temperature au demarrage : deux films [M]
    "ITT_DEP": [(8, 60), (15, 230), (20.3, 367), (25, 548), (30.4, 639), (35.6, 625), (42.5, 617), (48.3, 612), (57, 600)],
    # puissance demandee (fraction de 100 %) -> Ng corrige : l'inverse de n1_to_shaft_torque_table de engines.cfg
    "NGC": [(0.0041, 58.6), (0.019, 71), (0.08, 80.6), (0.183, 84.9), (0.39, 88.9), (0.595, 91.9), (0.805, 94.4), (1.01, 96.8), (1.1, 97.8)],
    # densite de l'air -> part du couple encore disponible dans le jeu : density_on_torque_table de engines.cfg
    "SEP": [(0, 1), (10, 0.965), (20, 0.96), (30, 0.915), (37, 0.82), (45, 0.71)],
    "DENS": [(0.000587, 0.6), (0.000857, 0.92), (0.000889, 0.96), (0.000922, 0.99), (0.000957, 1)],
    # Ng -> acceleration permise, % par seconde : 8 au plus sur le film [M], moins pres du ralenti (pompage) et pres du maximum [E]
    "ACC": [(57, 4.5), (64, 7), (72, 9), (86, 8), (97, 5)],
    # manque d'huile (quarts) -> part de la pression : plus rien d'utilisable a 6 [O], la pompe aspire de l'air au-dela [E]
    "HUILE": [(6, 1), (7.5, 0.55), (9, 0.05)],
}

# ----------------------------------------------------------------------------------------------------------------- 1. valeurs du moteur (30 Hz)
MOTEUR = """
dt = min(max(A_TEMPS - L_SYS_T1, 0), 0.25)
L_SYS_T1 = A_TEMPS
q = 1 + 0.2 * A_MACH * A_MACH
th = (A_OAT + 273.15) * q / 288.15
de = A_PAMB / 1013.25 * pow(q, 3.5)
tq = A_COUPLE / 24.42
pc = max(tq * A_NP / 1925, 0) / (de * sqrt(th))
usu = 0.3 * L_U_COMPR + 0.35 * L_U_CHAUD
pose = (T(pc, "ITT") + 273.15) * th - 273.15 + usu * min(1, 0.25 + pc / 130)
n1 = A_N1
if L_SYS_INIT < 1:
    L_SYS_INIT = 1
    L_SYS_ITT_FEU = A_FEU
    L_SYS_N1 = n1
    if A_FEU:
        L_SYS_ITT_DEP = n1 < 50
        L_ITT_C = pose if n1 >= 50 else T(n1, "ITT_DEP")
    else:
        L_ITT_C = A_OAT
if dt > 0:
    if A_FEU:
        if not L_SYS_ITT_FEU:
            L_SYS_ITT_DEP = 1
            L_SYS_ITT_RESTE = 0
            L_SYS_ITT_CHAUD = 0.2 * max(0, L_ITT_C - A_OAT)
        if L_SYS_ITT_DEP and A_N1C >= 57:
            L_SYS_ITT_DEP = 0
            L_SYS_ITT_RESTE = max(0, L_ITT_C - pose)
        L_SYS_NG_ACC += ((n1 - L_SYS_N1) / dt - L_SYS_NG_ACC) * (1 - exp(-dt / 0.4))
        L_SYS_ITT_RESTE *= exp(-dt / 14)
        if L_SYS_ITT_DEP:
            but = T(n1, "ITT_DEP") + (L_SYS_ITT_CHAUD + 0.028 * L_U_BATT * L_U_BATT * (1 - A_PARC) + usu) * min(1, max(0, n1 - 12) / 14)
        else:
            but = pose + L_SYS_ITT_RESTE + min(110, max(0, 10 * L_SYS_NG_ACC))
        L_ITT_C += (but - L_ITT_C) * (1 - exp(-dt / (0.8 if but > L_ITT_C else 1.2)))
    else:
        if L_SYS_ITT_FEU:
            L_SYS_ITT_LENT = 0.366 * (L_ITT_C - A_OAT)
            L_SYS_ITT_VIF = L_ITT_C - A_OAT - L_SYS_ITT_LENT
        L_SYS_ITT_VIF *= exp(-dt / (3 if n1 > 3 else 1.5))
        L_SYS_ITT_LENT *= exp(-dt / (95 if L_VENTIL_T <= 0 else 12))
        L_ITT_C = A_OAT + L_SYS_ITT_VIF + L_SYS_ITT_LENT
        L_SYS_NG_ACC = ((n1 - L_SYS_N1) / dt - L_SYS_NG_ACC) * 0.1 + L_SYS_NG_ACC
    L_SYS_ITT_FEU = A_FEU
    L_SYS_N1 = n1
mel = min(1, max(0, (tq - 5) / 10)) * min(1, max(0, (A_NP - 1200) / 500)) if (A_FEU and n1 > 57) else 0
ngc = 96.8 * exp(ln(max(pc, 1) / 100) / 8.6) if pc > 100 else T(pc / 100, "NGC")
L_NG_PCT = n1 + (ngc * sqrt(th) * (1 + 0.00015 * L_U_COMPR) - n1) * mel
L_TRQ_PCT = tq
L_NP_TR = A_NP
L_HUILE_PSI = A_HUILEP * T(L_U_HUILE, "HUILE")
L_HUILE_C = A_HUILET + 5 * max(0, L_U_HUILE - 3)
L_ITT_T850 = L_ITT_T850 + dt if L_ITT_C > 850 else 0
L_ITT_T900 = L_ITT_T900 + dt if L_ITT_C > 900 else 0
L_NG_T104 = L_NG_T104 + dt if L_NG_PCT > 104 else 0
L_TRQ_T103 = L_TRQ_T103 + dt if tq > 103 else 0
L_NP_T2030 = L_NP_T2030 + dt if A_NP > 2030 else 0
"""

# ----------------------------------------------------------------------------------------------------------------- 2. sequences du FADEC (10 Hz)
SEQUENCE = """
dt = min(max(A_TEMPS - L_SYS_T2, 0), 0.5)
L_SYS_T2 = A_TEMPS
if L_FADEC_VOIE < 1:
    L_FADEC_VOIE = 1
etat = L_FADEC_ETAT
marche = A_FEU and A_N1C >= 57
courant = A_BUS > (10 if L_FADEC_ETAT > 0 else 18) or A_N1 > 45
if not courant:
    if etat == 3 or etat == 5 or etat == 7:
        K("STARTER1_SET", 0)
        K("FUELSYSTEM_VALVE_CLOSE", 1)
    etat = 0
    L_SYS_AUTOTEST = 0
    L_VENTIL_T = 0
    L_VENTIL_MANUELLE = 0
elif etat == 0:
    etat = 1
if marche:
    etat = 4
if etat == 1:
    L_SYS_AUTOTEST += dt
    if L_SYS_AUTOTEST >= 3:
        etat = 2
if L_DEM_ATTENTE > 0 and not A_DEMAR:
    L_DEM_ATTENTE = max(0, L_DEM_ATTENTE - dt)
if A_DEMAR or etat == 3 or etat == 5:
    L_SYS_REPOS = 0
else:
    L_SYS_REPOS += dt
    if L_SYS_REPOS > 1800:
        L_DEM_NB = 0
L_SYS_REPRISE_T = L_SYS_REPRISE_T + dt if (etat == 6 and A_DEMAR) else 0
if etat == 6 and (L_VENTIL_MANUELLE or L_SYS_REPRISE_T > 0.5):
    etat = 2
if etat <= 2 and L_VENTIL_MANUELLE:
    etat = 7
    L_VENTIL_T = 30
    L_DEM_T = 0
    L_FADEC_CAUSE = 0
if courant and etat <= 2 and A_DEMAR and L_VENTIL_T <= 0:
    etat = 3
    L_DEM_T = 0
    L_SYS_FEU_T = 0
    L_SYS_PLAT_T = 0
    L_FADEC_CAUSE = 0
    L_ABANDON_DEMANDE = 0
    L_FADEC_VOIE = 3 - L_FADEC_VOIE
    L_DEM_NB = min(4, L_DEM_NB + 1)
    L_SYS_DEP_COMPTE = 1
    L_SYS_DEP_ATTENTE = L_DEM_ATTENTE > 0
cause = 0
if etat == 3:
    L_DEM_T += dt
    if not A_FEU and L_DEMARREUR_T > 6.75:
        L_SYS_FEU_T += dt
    if A_FEU and A_N1 < 46 and L_SYS_NG_ACC < 0.2:
        L_SYS_PLAT_T += dt
    else:
        L_SYS_PLAT_T = 0
    cause = 5 if L_DEMARREUR_T > 80 else cause
    if A_SOL:
        cause = 2 if L_SYS_PLAT_T > 4 else cause
        cause = 1 if L_SYS_FEU_T > 13 else cause
        cause = 3 if L_ITT_C > 945 else cause
    cause = 4 if L_ABANDON_DEMANDE else cause
    if cause > 0:
        etat = 5
        L_FADEC_CAUSE = cause
        L_VENTIL_T = min(30, max(0, 80 - L_DEMARREUR_T))
        K("FUELSYSTEM_VALVE_CLOSE", 1)
    elif not A_DEMAR and not A_FEU and A_N1 < 14:
        etat = 6
if etat == 5 or etat == 7:
    L_DEM_T += dt
    L_VENTIL_T = max(0, L_VENTIL_T - dt)
    L_SYS_COUPE_T = 0 if A_DEMAR else L_SYS_COUPE_T + dt
    if A_VANNE:
        K("FUELSYSTEM_VALVE_CLOSE", 1)
    if not A_DEMAR and L_SYS_COUPE_T > 0.4 and L_SYS_COUPE_T < 1 and not L_ARRET_POSTE:
        K("STARTER1_SET", 1)
    if L_VENTIL_T <= 0 or L_SYS_COUPE_T > 3 or L_ARRET_POSTE:
        L_VENTIL_T = 0
        L_VENTIL_MANUELLE = 0
        if A_DEMAR:
            K("STARTER1_SET", 0)
        etat = 6
if etat == 4 and not A_FEU:
    etat = 6
if etat == 6 and A_N1 < 12 and not A_DEMAR:
    etat = 2
if (L_FADEC_ETAT == 3 or L_FADEC_ETAT == 5 or L_FADEC_ETAT == 7) and etat != 3 and etat != 5 and etat != 7:
    L_DEM_ATTENTE = 60 if L_DEM_NB <= 1 else 300 if L_DEM_NB == 2 else 1800
L_ABANDON_DEMANDE = 0
L_FADEC_ETAT = etat
"""

# ----------------------------------------------------------------------------------------------------------------- 3. loi de puissance du FADEC (30 Hz)
LOI = """
dt = min(max(A_TEMPS - L_SYS_T3, 0), 0.25)
L_SYS_T3 = A_TEMPS
q = 1 + 0.2 * A_MACH * A_MACH
th = (A_OAT + 273.15) * q / 288.15
de = A_PAMB / 1013.25 * pow(q, 3.5)
dec = 1 + 0.4 * min(1, max(0, (de - 0.66) / 0.06))
if A_SEPAR:
    pi = pow(A_PAMB / 1013.25, 0.190263)
    ecart = A_OAT + 273.15 - 288.15 * pi
    coin = max(0, 1 - abs(ecart - 30) / 7) * (0.035 - 1.27 * (1 - pi))
    dispo = 100 * (8.9556 - 10.3884 * th + 2.7937 * th * th) * pow(de, 1.2128) * sqrt(th) * (1 + 0.0281 * A_MACH) * (1 + (T(ecart, "SEP") + coin - 1) * A_SOL)
else:
    dispo = 100 * (4.6815 + 1.9738 * th - 4.8939 * th * th) * pow(de, 1.2096) * sqrt(th) * (1 + 0.2915 * A_MACH) * dec
dispo = min(100, max(20, dispo * (1 - 0.0007 * L_U_COMPR - 0.0004 * L_U_CHAUD)))
L_TRQ_DISPO = dispo
if L_FADEC_ETAT == 4 and A_FEU and not L_SYS_HORS:
    vol = 0 if A_SOL else 1
    L_SYS_LOI += min(dt / 2.5, max(-dt / 2.5, vol - L_SYS_LOI))
    t = min(1, A_MANETTE / 100)
    rt = min(1.15, max(0.8, A_N1 / A_N1C)) if A_N1C > 20 else 1
    rs = 58.6 * rt
    ral = max(rs, 70) if vol else rs
    if t < -0.002:
        but = rs + ((83.5 - 9 * (th - 1)) * rt - rs) * min(1, -t / 0.25)      # a fond : helice vers 1 810 tr/min. Au-dela de 1 925 en inversion, le jeu coupe le carburant et le regime pompe
        L_SYS_TRIM = 0
    else:
        t = max(0, t)
        cs = t - 0.9 * t * max(0, 1 - t / 0.45)
        cons = min(cs + (t - cs) * L_SYS_LOI, dispo / 100)
        ec = cons * 100 - A_COUPLE / 24.42
        but = T(cons / T(A_DENS, "DENS"), "NGC") * rt + L_SYS_TRIM
        if t > 0.1 and A_NP > 1850 and abs(ec) < 8 and abs(L_SYS_ORDRE - A_N1) < 0.6 and abs(but - L_SYS_ORDRE) < 0.6 and L_SYS_PROT <= 0:
            L_SYS_TRIM = min(4, max(-4, L_SYS_TRIM + 0.035 * ec * dt))
        elif t < 0.05:
            L_SYS_TRIM *= exp(-dt / 2)
        if L_PROT_TRQ or L_PROT_NG or L_PROT_NP:
            L_SYS_PROT = min(12, L_SYS_PROT + 4 * dt)
        else:
            L_SYS_PROT = max(0, L_SYS_PROT - 1 * dt)
        but = max(ral, min(but, min(104, A_N1 + 103.8 - L_NG_PCT)) - L_SYS_PROT)
    if L_SYS_ORDRE < 40 or not L_SYS_ACTIF:
        L_SYS_ORDRE = A_N1
    monte = T(L_SYS_ORDRE, "ACC") * dt
    L_SYS_ORDRE += min(monte, max(-(7 if L_SYS_ORDRE < 72 else 13) * dt, (but - L_SYS_ORDRE) * min(1, 3 * dt)))
    L_SYS_DNG += ((A_N1 - L_SYS_N1P) / max(dt, 0.01) - L_SYS_DNG) * min(1, 8 * dt)
    L_SYS_N1P = A_N1
    A_NG_ORDRE = L_SYS_ORDRE - (0.66 * min(12, max(-12, L_SYS_DNG)) if t < -0.002 else 0)
    A_NG_ACTIF = 1
    L_SYS_ACTIF = 1
else:
    if L_SYS_ACTIF:
        A_NG_ACTIF = 0
        L_SYS_ACTIF = 0
    L_SYS_TRIM = 0
    L_SYS_PROT = 0
L_PROT_TRQ = A_COUPLE / 24.42 > (101.5 if L_PROT_TRQ else 103)
L_PROT_NG = L_NG_PCT > (103.5 if L_PROT_NG else 104)
L_PROT_NP = A_NP > (1980 if L_PROT_NP else 2030)
L_PROT_PAS = L_INVERSION_DEMANDE < -6
"""

# ----------------------------------------------------------------------------------------------------------------- 4. messages et depassements (5 Hz)
MESSAGES = """
dt = min(max(A_TEMPS - L_SYS_T4, 0), 4) if L_SYS_T4 > 0 else 0
L_SYS_T4 = A_TEMPS
tourne = A_FEU and A_N1 > 50
dep = L_FADEC_ETAT == 3
itt = L_ITT_C
if dep:
    L_CAS_ITT = 3 if (itt > 1000 or L_ITT_T900 > 5 or L_ITT_T850 > 20 or (L_CAS_ITT == 3 and itt > 850)) else 2 if itt > 850 else 0
else:
    L_CAS_ITT = 3 if (itt > 900 or L_ITT_T850 > 20 or (L_CAS_ITT == 3 and itt > 850)) else 2 if itt > 850 else 0
L_CAS_NG = 3 if (L_NG_PCT > 104.3 or L_NG_T104 > 20 or (L_CAS_NG == 3 and L_NG_PCT > 104)) else 2 if L_NG_PCT > 104 else 0
L_CAS_PROP = 3 if (A_NP >= 2100 or L_NP_T2030 > 20 or (L_CAS_PROP == 3 and A_NP > 2030)) else 2 if A_NP > 2030 else 0
p = L_HUILE_PSI
L_SYS_P135 = L_SYS_P135 + dt if p > 135 else 0
L_SYS_P60 = L_SYS_P60 + dt if (tourne and p < 60) else 0
L_SYS_P100 = L_SYS_P100 + dt if (tourne and p < 100 and L_NG_PCT > 72) else 0
L_SYS_H104 = L_SYS_H104 + dt if L_HUILE_C > 104 else 0
L_CAS_HUILE_P = 3 if (p > 175 or L_SYS_P135 > 20 or (tourne and p < 40) or L_SYS_P60 > 20 or L_SYS_P100 > 20 or (L_CAS_HUILE_P == 3 and (p > 135 or (tourne and p < 100)))) else 2 if (p > 135 or (tourne and p < 100 and not dep)) else 0
L_CAS_HUILE_T = 3 if (L_HUILE_C > 110 or L_SYS_H104 > 600 or L_HUILE_C < -40 or (L_CAS_HUILE_T == 3 and (L_HUILE_C > 104 or (tourne and L_HUILE_C < 15)))) else 2 if (L_HUILE_C > 104 or (tourne and L_HUILE_C < 15)) else 0
L_SYS_PROT_T = L_SYS_PROT_T + dt if (L_PROT_TRQ or L_PROT_NG or L_PROT_NP) else 0
L_CAS_ENGPROT = 2 if L_SYS_PROT_T > 0.4 else 0
L_CAS_ABORT = 1 if L_FADEC_ETAT == 5 else 0
veut = L_GND_FEATHER or not tourne
L_SYS_FEATH_T = L_SYS_FEATH_T + dt if (L_GND_FEATHER_DEMANDE and A_BUS > 18 and (L_BETA < 80 or not tourne)) else 0
L_CAS_FEATHER_MISM = 2 if L_SYS_FEATH_T > 10 else 0
L_CAS_FEATHER_SEC = 1 if (L_GND_FEATHER and tourne and L_BETA > 84) else 0
L_CAS_FILTRE = (3 if L_U_FILTRE >= 100 else 2 if L_U_FILTRE >= 85 else 0) if A_BUS > 18 else 0
L_CAS_CHIP = 2 if (L_U_CHAUD >= 95 or L_SYS_SEC_T > 5) and A_BUS > 18 else 0
v = 0
if tourne:
    if L_TRQ_PCT > 118 or L_TRQ_T103 > 20:
        L_DEP_TRQ_MAX = max(L_DEP_TRQ_MAX, L_TRQ_PCT)
        L_DEP_TRQ_S += dt
        v = v + 1
    if L_CAS_NG == 3:
        L_DEP_NG_MAX = max(L_DEP_NG_MAX, L_NG_PCT)
        L_DEP_NG_S += dt
        v = v + 1
    if L_CAS_PROP == 3:
        L_DEP_NP_MAX = max(L_DEP_NP_MAX, A_NP)
        L_DEP_NP_S += dt
        v = v + 1
if A_FEU and L_CAS_ITT == 3:
    L_DEP_ITT_MAX = max(L_DEP_ITT_MAX, itt)
    L_DEP_ITT_S += dt
    v = v + 1
if A_IAS > 268 and not A_SOL:
    L_DEP_VMO_MAX = max(L_DEP_VMO_MAX, A_IAS)
    L_DEP_VMO_S += dt
    v = v + 1
if v > 0 and L_SYS_DEP_AVANT <= 0:
    L_DEP_NB += 1
L_SYS_DEP_AVANT = 5 if v > 0 else L_SYS_DEP_AVANT - dt
L_CAS_EXCEED = 2 if (L_DEP_NB > 0 and A_SOL and A_N1 < 10 and A_BUS > 18) else 0
"""

# ----------------------------------------------------------------------------------------------------------------- 5. usure (5 Hz)
USURE = """
dt = min(max(A_TEMPS - L_SYS_T5, 0), 4) if L_SYS_T5 > 0 else 0
L_SYS_T5 = A_TEMPS
h = dt / 3600
v = max(1, L_U_VITESSE) if L_U_ACTIF else 0
tourne = A_FEU and A_N1 > 50
if not A_SOL:
    L_U_H_CELL += h
    L_SYS_VOL_T += dt
if tourne:
    L_U_H_MOT += h
    pui = L_TRQ_PCT / 100
    L_U_HUILE = min(9, L_U_HUILE + v * h * (0.05 + 0.0004 * L_U_CHAUD))
    L_U_COMPR = min(100, L_U_COMPR + v * h * (0.33 + (60 if (A_SOL and A_MANETTE < -5 and A_IAS < 40) else 0)))
    chaud = 0.057 * exp((L_ITT_C - 760) / 45) if L_ITT_C > 640 else 0.004
    L_U_CHAUD = min(100, L_U_CHAUD + v * h * min(5, chaud) + v * dt * (0.5 if L_ITT_C > 900 else 0.03 if L_ITT_C > 855 else 0))
    L_U_HELICE = min(100, L_U_HELICE + v * h * (0.033 + (8 if (A_SOL and (A_MANETTE < -5 or pui > 0.5) and A_IAS < 40) else 0)))
    L_U_FILTRE = min(100, L_U_FILTRE + v * h * 0.25)
    L_U_HYDRAU = min(100, L_U_HYDRAU + v * h)
    if A_BOUGIE == 2:
        L_U_BOUGIES = min(100, L_U_BOUGIES + v * h)
if L_FADEC_ETAT == 3 and A_FEU and L_ITT_C > 900:
    L_U_CHAUD = min(100, L_U_CHAUD + v * dt * (5 if L_ITT_C > 1000 else 0.4))
if L_SYS_DEP_COMPTE:
    L_SYS_DEP_COMPTE = 0
    L_U_DEPARTS += 1
    L_U_DEMAR = min(100, L_U_DEMAR + v * (0.06 + (3 if L_SYS_DEP_ATTENTE else 0)))
    L_U_BOUGIES = min(100, L_U_BOUGIES + v * 0.1)
    L_U_BATT = min(100, L_U_BATT + v * (0.02 if A_PARC else 0.1))
if A_SOL:
    if L_SYS_VOL_T > 8:
        vz = abs(A_TOUCHER) * 60
        dur = vz > 360
        L_U_ATTER += 1
        L_U_DURS += dur
        L_SYS_TOUCHE = vz
        choc = 0.4 + 0.000004 * vz * vz
        L_U_PNEU_G = min(100, L_U_PNEU_G + v * choc)
        L_U_PNEU_D = min(100, L_U_PNEU_D + v * choc)
        L_U_PNEU_N = min(100, L_U_PNEU_N + v * (0.25 + choc * 0.2))
    L_SYS_VOL_T = 0
    kt = A_VSOL
    if kt > 3:
        bloc = kt * 5.4
        L_U_PNEU_G = min(100, L_U_PNEU_G + v * dt * (0.00002 * kt + (1.5 if (A_ROUE_G < bloc * 0.4 and A_FREIN_G > 20) else 0)))
        L_U_PNEU_D = min(100, L_U_PNEU_D + v * dt * (0.00002 * kt + (1.5 if (A_ROUE_D < bloc * 0.4 and A_FREIN_D > 20) else 0)))
        L_U_PNEU_N = min(100, L_U_PNEU_N + v * dt * 0.00002 * kt)
        L_U_FREIN_G = min(100, L_U_FREIN_G + v * dt * 0.000009 * kt * A_FREIN_G)
        L_U_FREIN_D = min(100, L_U_FREIN_D + v * dt * 0.000009 * kt * A_FREIN_D)
L_FREIN_G_C = A_FREIN_GT
L_FREIN_D_C = A_FREIN_DT
if tourne and v > 0 and L_HUILE_PSI < 40 and L_U_HUILE > 6:
    L_SYS_SEC_T += dt
    L_U_CHAUD = min(100, L_U_CHAUD + 0.6 * dt)
    if L_SYS_SEC_T > 120 and A_VANNE:
        K("FUELSYSTEM_VALVE_CLOSE", 1)
else:
    L_SYS_SEC_T = 0
"""

# ----------------------------------------------------------------------------------------------------------------- 6. entretien (4 Hz)
ENTRETIEN = """
o = L_ENTRETIEN_ORDRE
if o > 0:
    r = o
    if not A_SOL or A_VSOL > 0.5:
        r = -1
    elif A_FEU or A_N1 > 5:
        r = -2
    if r > 0:
        tout = o == 13 or o == 99
        if o == 1 or tout:
            L_U_HUILE = 0
        if o == 2 or tout:
            L_U_PNEU_N = 0
            L_U_PNEU_G = 0
            L_U_PNEU_D = 0
        if o == 3 or tout:
            L_U_FREIN_G = 0
            L_U_FREIN_D = 0
        if o == 4 or tout:
            L_U_BATT = 0
        if o == 5 or tout:
            L_U_DEMAR = 0
        if o == 6 or tout:
            L_U_BOUGIES = 0
        if o == 7 or tout:
            L_U_FILTRE = 0
        if o == 8 or tout:
            L_U_HYDRAU = 0
        if o == 9 or tout:
            L_U_COMPR = 0
        if o == 10 or tout:
            L_U_CHAUD = 0
        if o == 11 or tout:
            L_U_HELICE = 0
        if o == 12 or tout:
            L_DEP_NB = 0
            L_DEP_TRQ_MAX = 0
            L_DEP_TRQ_S = 0
            L_DEP_NG_MAX = 0
            L_DEP_NG_S = 0
            L_DEP_ITT_MAX = 0
            L_DEP_ITT_S = 0
            L_DEP_NP_MAX = 0
            L_DEP_NP_S = 0
            L_DEP_VMO_MAX = 0
            L_DEP_VMO_S = 0
        if o == 99:
            L_U_H_CELL = 0
            L_U_H_MOT = 0
            L_U_DEPARTS = 0
            L_U_ATTER = 0
            L_U_DURS = 0
    L_ENTRETIEN_REPONSE = r
    L_ENTRETIEN_ORDRE = 0
"""

# ----------------------------------------------------------------------------------------------------------------- 7. vibrations (30 Hz)
VIBRATIONS = """
dt = min(max(A_TEMPS - L_SYS_T7, 0), 0.25)
L_SYS_T7 = A_TEMPS
np = A_NP
x = np / 1925
L_SYS_GIVRE_H = min(100, max(0, L_SYS_GIVRE_H + dt * (0.6 if (A_GIVRE > 5 and not A_DEGIVRE_H and A_BUS < 18) else -4)))
bal = 5 + 0.25 * L_U_HELICE + 0.5 * L_SYS_GIVRE_H
hel = min(100, bal * x * x)
r = np / 640
r2 = r * r
amp = r2 / sqrt((1 - r2) * (1 - r2) + 0.0256 * r2)
res = min(100, max(0, bal * 1.6 * (amp - 1.15))) if np > 200 else 0
L_VIB_HELICE = hel
L_VIB_RESON = res
L_VIB_PALES = min(100, max(0, 0.06 * L_TRQ_PCT * x + (4 if (A_MANETTE < -5 and np > 1000) else 0)))
ra = A_ALPHA / max(4, A_ALPHA_D)
L_VIB_DECRO = min(100, max(0, (ra - 0.86) * 520)) if (not A_SOL and A_IAS > 35) else 0
rug = 1 if (A_SURFACE == 0 or A_SURFACE == 4 or A_SURFACE == 9 or A_SURFACE == 10 or (A_SURFACE >= 16 and A_SURFACE <= 20) or A_SURFACE == 23) else 2.6
pn = (L_U_PNEU_N + L_U_PNEU_G + L_U_PNEU_D) / 300
L_VIB_SOL = min(100, rug * (0.22 + 0.5 * pn * pn) * A_VSOL * (1 + 0.6 * exp(-(A_VSOL - 38) * (A_VSOL - 38) / 60))) if A_SOL else 0
exc = max(0, A_IAS - 266) * 2.5
sor = 0 if A_SOL else 0.00035 * A_IAS * A_IAS * (A_TRAIN / 100 + A_VOLETS / 34)
rap = hel * hel + res * res + L_VIB_PALES * L_VIB_PALES + L_VIB_DECRO * L_VIB_DECRO + L_VIB_SOL * L_VIB_SOL + exc * exc + sor * sor
niv = min(100, sqrt(rap))
L_VIB_NIV += (niv - L_VIB_NIV) * (1 - exp(-dt / 0.15))
L_VIB_HZ = 9 if L_VIB_DECRO > max(hel, res) else np / 60
L_SYS_PHASE = L_SYS_PHASE + dt * min(13, L_VIB_HZ if L_VIB_HZ > 3 else 3) * 6.28318
if L_SYS_PHASE > 628.318:
    L_SYS_PHASE -= 628.318
a = 0.018 * L_VIB_NIV
L_VIB_X = a * 0.6 * (sin(L_SYS_PHASE * 1.31) + 0.5 * sin(L_SYS_PHASE * 0.53 + 1))
L_VIB_Y = a * (sin(L_SYS_PHASE) + 0.6 * (ALEA() - 0.5))
"""

# ----------------------------------------------------------------------------------------------------------------- 8. efforts aux commandes (15 Hz)
EFFORTS = """
kq = min(1, A_QDYN / 8.5)
L_EFFORT_PROF = A_PROF * (4 + 71 * kq)
L_EFFORT_GAUCH = A_GAUCH * (2.5 + 47.5 * min(1, A_QDYN / 24.5))
L_EFFORT_DIR = A_DIR * (10 + 140 * min(1, A_QDYN / 24.5))
"""

# ----------------------------------------------------------------------------------------------------------------- 9. tenue a l'arret (30 Hz)
# Le manuel fait mettre le couple maximal avant de lacher les freins (decollage court, des 5 512 lb) [O]. Le jeu plafonne l'adherence des pneus : sous 5 900 lb environ, l'avion partait avant la pleine puissance [M].
# Arrete, les deux pedales a fond (ou le frein de parc), sur piste dure et seche, sa vitesse vers l'avant est remise a zero : il reste en place. Une seule pedale, une pedale relachee, l'herbe ou une piste mouillee : le jeu fait seul.
TENUE = """
dur = A_SURFACE == 0 or A_SURFACE == 4 or A_SURFACE == 9 or A_SURFACE == 10 or (A_SURFACE >= 16 and A_SURFACE <= 20) or A_SURFACE == 23
serre = A_FREIN_PARC or min(A_FREIN_G, A_FREIN_D) > 90
L_SYS_TENUE = A_A_MOI and A_SOL and dur and A_ETAT_SOL == 0 and serre and A_VSOL < 0.6 and A_TRACTION > 800
if L_SYS_TENUE:
    A_VITESSE_Z = 0
"""

# debit de carburant du vrai avion, ralenti compris : debit_960.py
import debit_960
SIM.update(debit_960.SIM); ECRIT.update(debit_960.ECRIT); TABLES.update(debit_960.TABLES)
COMPOSANTS = [("SYS_MOTEUR", 30, MOTEUR), ("SYS_SEQUENCE", 10, SEQUENCE), ("SYS_LOI", 30, LOI), ("SYS_MESSAGES", 5, MESSAGES), ("SYS_USURE", 5, USURE), ("SYS_ENTRETIEN", 4, ENTRETIEN), ("SYS_VIBRATIONS", 30, VIBRATIONS), ("SYS_EFFORTS", 15, EFFORTS), ("SYS_TENUE", 30, TENUE), ("SYS_DEBIT", 5, debit_960.DEBIT)]

# gardees d'un vol a l'autre, avec leur valeur de depart : [LocalVars_EX1] de systems.cfg
GARDEES = [("TAB_VISIBLE", 1), ("TAB_ALLUMEE", 1), ("TAB_LUM", 70), ("TAB_UNITES", 0), ("SIMBRIEF_ID", 0), ("FADEC_VOIE", 1), ("U_ACTIF", 1), ("U_VITESSE", 1), ("U_H_CELL", 0), ("U_H_MOT", 0), ("U_DEPARTS", 0), ("U_ATTER", 0), ("U_DURS", 0), ("U_HUILE", 0),
           ("U_PNEU_N", 0), ("U_PNEU_G", 0), ("U_PNEU_D", 0), ("U_FREIN_G", 0), ("U_FREIN_D", 0), ("U_BATT", 0), ("U_DEMAR", 0), ("U_BOUGIES", 0), ("U_FILTRE", 0), ("U_HYDRAU", 0), ("U_COMPR", 0), ("U_CHAUD", 0), ("U_HELICE", 0),
           ("DEP_NB", 0), ("DEP_TRQ_MAX", 0), ("DEP_TRQ_S", 0), ("DEP_NG_MAX", 0), ("DEP_NG_S", 0), ("DEP_ITT_MAX", 0), ("DEP_ITT_S", 0), ("DEP_NP_MAX", 0), ("DEP_NP_S", 0), ("DEP_VMO_MAX", 0), ("DEP_VMO_S", 0)]
