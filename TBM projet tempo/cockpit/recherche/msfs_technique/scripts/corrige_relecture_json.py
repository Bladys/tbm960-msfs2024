# Relecture du 23/12/2026 : corrections du JSON. Part toujours de la copie d'avant relecture ; importé par corrige_relecture.py.
import json, collections
R = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/msfs_technique/"
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/"
AVANT = R + "relecture/faits_msfs_technique_avant_relecture.json"

SW, BT, SI = "ASOBO_CT_Switch_Template", "ASOBO_CT_Button_Template", "ASOBO_CT_Simple_Interaction_Template"
RHEO = "HAS_AUTHORITY_OVER_SWITCH_STATE = True : sans lui le rhéostat règle la luminosité mais n'allume pas le feu"
COUPE = "ON_EVENT : pilote automatique (K:AUTOPILOT_OFF et H:Generic_Autopilot_Disc, comme le kit), automanette et trois compensateurs coupés ; ON_RELEASE : compensateurs rendus. Ne pas prendre ASOBO_AP_Trim_Disconnect_Settings_Config : sa position OFF envoie K:AUTOPILOT_ON, donc revenir à OFF rebrancherait le pilote automatique. Coupe aussi l'automanette (PIM p. 768)"
MODIFS = {
 "SUP-006": dict(note="Commande les gravures et la lampe de la console (PIM p. 813). " + RHEO),
 "SUP-027": dict(note="Éclairage de secours, BATT BUS ; type de circuit au choix (GLARESHIELD proposé [E]). " + RHEO),
 "SUP-016": dict(evenement_ou_variable="TURB ENG IGNITION SWITCH EX1:1 (0 OFF, 1 AUTO, 2 ON) ; K:TURBINE_IGNITION_SWITCH_SET1",
                 note="Garder seulement AUTO et ON. L'état OFF du simulateur n'a alors aucune position : forcer AUTO au chargement. Voyant à deux couleurs"),
 "SUP-017": dict(reglage_du_kit="", evenement_ou_variable="L:1:TBM960_AUX_BP et K:2:FUELSYSTEM_PUMP_SET (0 coupé, 1 marche, 2 auto) ; effet à écrire, exemple en 2.13",
                 note="ASOBO_Fuel_Pump_Settings_Config ne connaît que OFF et ON : la position AUTO n'y ferait rien. FUELSYSTEM PUMP SWITCH ne dit que oui ou non : garder la position du levier dans L:1:TBM960_AUX_BP"),
 "SUP-020": dict(reglage_du_kit="", evenement_ou_variable="L:1:TBM960_DEMARREUR ; notre logique FADEC envoie K:SET_STARTER1_HELD",
                 note="Positions OFF et ON, info-bulle ON/ABORT ; POS_ON_MOMENTARY_RELEASE_TARGET = OFF ; le FADEC décide marche ou abandon. ASOBO_Engine_Starter_Momentary_Settings_Config n'a aucune position : il ne va qu'à un poussoir"),
 "SUP-021": dict(note="Trois positions. Événements natifs utiles : K:AUTOPILOT_DISENGAGE_SET et K:ELEVATOR_TRIM_DISABLED_SET, K:AILERON_TRIM_DISABLED_SET, K:RUDDER_TRIM_DISABLED_SET [E]"),
 "SUP-022": dict(note="Positions du kit : ARMED (gravé ARM/OFF) et ON ; voyant rouge clignotant à faire"),
 "EXT-016": dict(note="Doit suivre SUP-022. Le réglage du kit appelle ASOBO_Watch_SimVar_Helper, nom absent du kit : ajouter ASOBO_Watch_Simvar_Helper sur ELT ACTIVATED si l'un ne suit pas l'autre"),
 "GAU-029": dict(note="Positions du kit : DOWN et UP, info-bulle DN. Tirer puis déplacer : animation 10 / 80 / 10 % ; sécurité au sol à ajouter"),
 "GAU-033": dict(note="Positions du kit : RELEASED (gravé OFF, à 12 h) et ON (à 3 h) ; quart de tour"),
 "CEN-024": dict(note="Premier paramètre 0 : accélération gérée par le G3000. Le réglage du kit, lui, écrit l'altitude directement : avec le G3000, préférer ON_EVENT_INC et ON_EVENT_DEC avec ces événements [E]"),
 "CEN-037": dict(note="Comme CEN-033 : deux molettes concentriques et un poussoir ; appui long 2 s"),
 "CEN-042": dict(note="Positions du kit : OFF (gravé OFF/RST, en bas) et ON (gravé AUTO). Cran de sécurité entre les deux (PIM p. 829) : une commande à deux positions n'a pas de cran d'origine, donc USE_SIMPLE_TOGGLE_INTERACTION = False et POS_…_GATE_DIRECTION ; à essayer"),
 "DRO-006": dict(note="Positions du kit : CLOSED (poussé) et OPEN (tiré) ; ne doit agir que sur l'instrument de secours (PIM p. 852)"),
 "CON-005": dict(reglage_du_kit="ASOBO_Flaps_States_Settings_Config",
                 note="3 crans UP / TO / LDG (0, 10, 34 degrés, PIM p. 612). Ce réglage accepte nos noms ; UP doit être POS_0, car l'indice 0 du simulateur est « rentré ». ASOBO_Flaps_Settings_Config, lui, n'accepte que des nombres (0, 10, 34)"),
 "CON-007": dict(note="Positions du kit : DECR (L), NEUTRAL, INCR (R), rappel au centre ; sens à essayer. Ajouter la procédure Aileron_Trim, sans laquelle rien ne bouge"),
 "DIS-001": dict(note="Positions du kit : ON (NORM, ligne reliée) et OFF (EMER, ligne ouverte). En EMER, seules ESS BUS 1, ESS BUS 2 et BATT BUS restent alimentées (PIM p. 799 et 807) : le schéma des lignes doit nourrir les barres essentielles par un autre chemin. Garde fermée = ON"),
 "VOL-002": dict(reglage_du_kit="ASOBO_Increment_TRIM_Axis_Settings_Positions",
                 note="Fonction à appeler dans notre TBM_Trim_Volant_Settings_Config, avec TRIM_Y_AXIS_TYPE = ELEVATOR et TRIM_X_AXIS_TYPE = RUDDER (exemple en 2.13). Positions fixes NEUTRAL, UP, DN, L, R ; pas de liste. Ajouter les procédures Elevator_Trim et Rudder_Trim"),
 "VOL-013": dict(reglage_du_kit="ASOBO_Increment_TRIM_Axis_Settings_Positions"),
 "VOL-003": dict(reglage_du_kit="", evenement_ou_variable="K:AUTOPILOT_OFF et K:…_TRIM_DISABLED_SET tant que pressé ; exemple en 2.13", note=COUPE),
 "VOL-014": dict(reglage_du_kit="", evenement_ou_variable="K:AUTOPILOT_OFF et K:…_TRIM_DISABLED_SET tant que pressé ; exemple en 2.13", note="Comme VOL-003"),
 "POR-003": dict(note="L'animation PORTE_CABINE du module extérieur enchaîne déjà poignée, porte, escalier et rampe : un clic suffit. Si la poignée intérieure est refaite à part : ASOBO_CT_Switch_Template et TBM_CLOSED_OPEN_Settings"),
 "POR-016": dict(gabarit=SW, note="Poignée qui pivote : positions CLOSED et OPEN ; ouvre l'issue du module extérieur ; condition : goupille POR-017 retirée"),
 "SOL-002": dict(gabarit=SW, note="Verrou qui se tire : positions CLOSED et OPEN ; un simple clic n'aurait pas d'animation"),
}
PA = "CEN-002 CEN-003 CEN-008 CEN-009 CEN-010 CEN-011 CEN-012 CEN-013 CEN-014 CEN-015 CEN-016 CEN-018 CEN-021"
# nom : (positions, commandes, à savoir, noms imposés par le kit) ; ordre du bas vers le haut ou de gauche à droite
REFAITS = {
 "TBM_OFF_ON_Settings": (["OFF", "ON"], "SUP-003 SUP-004 SUP-005 SUP-007 SUP-008 GAU-003 GAU-012 GAU-018 GAU-020 GAU-021 GAU-022 GAU-023 GAU-024 " + PA + " CEN-046 CON-008 POR-011 SIE-022 EXT-014",
                         "sert aussi aux disjoncteurs : ON = tiré. Sans cette liste, les touches du pilote automatique (`Button`) ne font rien", True),
 "TBM_AUTO_ON_Settings": (["AUTO", "ON"], "SUP-016", "poussoir lumineux ; forcer AUTO au chargement", True),
 "TBM_OFF_ON_AUTO_Settings": (["OFF", "ON", "AUTO"], "SUP-017", "AUTO en haut, ON au milieu ; effet `TBM_Pompe_AuxBP_Settings_Config`, exemple en 2.13", False),
 "TBM_OFF_ABORT_Settings": (["OFF", "ON"], "SUP-020", "info-bulle de ON : `'ON/ABORT'` ; ON revient tout seul : `POS_ON_MOMENTARY_RELEASE_TARGET` = OFF", False),
 "TBM_NORMAL_SECOURS_Settings": (["NORMAL", "SECOURS"], "GAU-001 DRO-004 DRO-007 SOL-003", "poussoir, ou tirette tirée = SECOURS", False),
 "TBM_OFFRST_AUTO_Settings": (["OFF", "ON"], "CEN-042", "info-bulles `'OFF/RST'` et `'AUTO'` ; cran à demander, voir 2.3", True),
 "TBM_L_NEUTRE_R_Settings": (["DECR", "NEUTRAL", "INCR"], "CON-007", "info-bulles `'L'` et `'R'` ; `POS_DECR_MOMENTARY_RELEASE_TARGET` et `POS_INCR_MOMENTARY_RELEASE_TARGET` = NEUTRAL ; procédure `Aileron_Trim`", True),
 "TBM_NORM_EMER_Settings": (["ON", "OFF"], "DIS-001", "NORM à gauche = ligne reliée = ON ; info-bulles `'NORM'` et `'EMER'` ; garde fermée = ON", True),
 "TBM_ARM_ON_Settings": (["ARMED", "ON"], "SUP-022 EXT-016", "info-bulle de ARMED : `'ARM/OFF'` ; sens haut et bas à vérifier sur photo", True),
}
NOUVEAUX = {
 "TBM_DOWN_UP_Settings": (["DOWN", "UP"], "GAU-029", "manette du train ; info-bulle de DOWN : `'DN'`", True),
 "TBM_RELEASED_ON_Settings": (["RELEASED", "ON"], "GAU-033", "frein de parc ; info-bulle de RELEASED : `'OFF'`", True),
 "TBM_UP_TO_LDG_Settings": (["UP", "TO", "LDG"], "CON-005", "volets, avec `ASOBO_Flaps_States_Settings_Config` ; UP doit rester la première : indice 0 = rentrés", False),
 "TBM_CLOSED_OPEN_Settings": (["CLOSED", "OPEN"], "DRO-006 POR-016 SOL-002 SIE-012 SIE-020 VOL-011 VOL-022", "tiré = OPEN ; noms imposés pour DRO-006 seulement ; SIE-020 : fermé en haut, donc image 0 en haut", True),
}
SANS = [
 ("à faire", "Teinte des vitres : trois touches", "VIT-001 VIT-002 VIT-003", "`ASOBO_CT_Button_Template`", "`ON_EVENT` sur une variable à nous, `L:1:TBM960_TEINTE_VITRE_n`"),
 ("à faire", "Écran tactile de la cabine", "CAB-001 CAB-002 CAB-003", "aucun : instrument HTML tactile ; sinon trois `ASOBO_CT_Button_Template`", "mêmes variables que TEMP, FAN et CABIN au poste"),
 ("à faire", "Blocage des commandes de vol", "VOL-023", "`ASOBO_CT_Simple_Interaction_Template` et `ASOBO_GT_Component_Visibility_Template`", "pièce amovible : un clic la pose ou l'enlève"),
 ("écran", "Écrans tactiles du G3000", "CEN-032 CEN-036", "aucun", "l'écran HTML reçoit lui-même la souris"),
 ("écran", "Autres écrans", "GAU-007 GAU-009 CEN-029 DRO-001", "`ASOBO_IT_Screen_Brightness_Template`", "voir partie 4"),
 ("écran", "Horamètre", "GAU-015", "`ASOBO_IT_Hourmeter_Indicator_Template`", "ou instrument HTML"),
 ("voyant", "Train sorti, trois feux", "GAU-025 GAU-026 GAU-027", "`ASOBO_Gear_Position_Indicators_Template`", ""),
 ("voyant", "Autres voyants", "SUP-023 GAU-028 GAU-030 VIT-004", "`ASOBO_IT_Info_Emissive_Template` ou `ASOBO_IT_Warning_Emissive_Template`", "petits points à fondre dans leur support"),
 ("mobile", "Repères mécaniques", "POR-004 POR-012 SIE-021", "`ASOBO_GT_Component_Anim_Template`", "suivent `INTERACTIVE POINT OPEN`, ou le débit d'oxygène"),
 ("mobile", "Pièces mobiles sans clic", "VIT-005 VOL-024 SIE-013 SIE-026", "`ASOBO_GT_Component_Anim_Template` ou `ASOBO_GT_Component_Visibility_Template`", "teinte de vitre : dépend du matériau, à essayer"),
 ("lampe", "Lampes", "SUP-028 SUP-029 SUP-031 DRO-010 CAB-004 CAB-005", "`lightdef` de `systems.cfg` ; verre : `ASOBO_IT_Power_Dependant_Emissive_Template`", "voir partie 3"),
 ("fixe", "Rien à animer (plaquettes, prises, logements, emplacements vides, équipements)", None, "aucun", "à fondre dans la coque"),
]
POSITIONS = [
 (["ASOBO_Battery_State_Settings_Config", "ASOBO_External_Power_State_Settings_Config", "ASOBO_Generator_State_Settings_Config", "ASOBO_Circuit_Switch_Settings_Config"], ["OFF", "ON"], ""),
 (["ASOBO_Line_Connection_Settings_Config"], ["OFF", "ON"], "ON = ligne reliée"),
 (["ASOBO_Line_Breaker_Settings_Config"], ["OFF", "ON"], "ON = tiré, circuit coupé"),
 (["ASOBO_Deice_Windshield_Settings_Config", "ASOBO_Deice_Structural_Settings_Config", "ASOBO_Deice_Pitot_Settings_Config", "ASOBO_Engine_Deice_Settings_Config"], ["OFF", "ON"], ""),
 (["ASOBO_Ignition_Off_Auto_On_Settings_Config_Parameters"], ["OFF", "AUTO", "ON"], ""),
 (["ASOBO_Engine_Starter_Settings_Config", "ASOBO_Engine_Starter_Held_Settings_Config"], ["OFF", "ON"], ""),
 (["ASOBO_Engine_Starter_Momentary_Settings_Config"], [], "aucune position : appui et relâchement d'un poussoir"),
 (["ASOBO_Fuel_Pump_Settings_Config"], ["OFF", "ON"], "pas d'AUTO"),
 (["ASOBO_Fuel_Valve_Settings_Config", "ASOBO_Pneumatics_Valve_Switch_Settings_Config", "ASOBO_Pneumatics_Alternate_Static_Source_Settings_Config"], ["CLOSED", "OPEN"], ""),
 (["ASOBO_Pneumatics_Engine_Bleed_Settings_Config", "ASOBO_PNEUMATICS_PACK_SWITCH_Settings_Config"], ["OFF", "ON"], ""),
 (["ASOBO_Gears_Settings_Config"], ["UP", "DOWN"], ""),
 (["ASOBO_Parking_Brake_Settings_Config"], ["RELEASED", "ON"], ""),
 (["ASOBO_Flaps_Settings_Config"], ["<degrés>"], "seulement des nombres : 0, 10, 34"),
 (["ASOBO_Flaps_States_Settings_Config"], ["<noms libres>"], "première position = volets rentrés (indice 0)"),
 (["ASOBO_ELEVATOR_Incremental_TRIM_Settings_Config", "ASOBO_AILERON_Incremental_TRIM_Settings_Config", "ASOBO_RUDDER_Incremental_TRIM_Settings_Config"], ["NEUTRAL", "INCR", "DECR"], "un seul axe"),
 (["ASOBO_Increment_TRIM_Axis_Settings_Positions"], ["NEUTRAL", "UP", "DN", "L", "R"], "deux axes, pour un manche à 4 directions"),
 (["ASOBO_ELT_State_Settings_Config"], ["ON", "ARMED", "TEST"], ""),
 (["ASOBO_Door_Toggle_Settings_Config"], ["OPEN", "CLOSED"], ""),
 (["ASOBO_Exit_Door_Settings_Config"], ["OFF", "ON"], ""),
]
EFFETS = [
 ("TBM_Trim_Volant_Settings_Config", "VOL-002 VOL-013", "appelle ASOBO_Increment_TRIM_Axis_Settings_Positions avec ELEVATOR et RUDDER ; demande les procédures Elevator_Trim et Rudder_Trim"),
 ("TBM_Pompe_AuxBP_Settings_Config", "SUP-017", "OFF 0, ON 1, AUTO 2 par K:2:FUELSYSTEM_PUMP_SET ; position gardée dans L:1:TBM960_AUX_BP"),
]
NIVEAUX = [(0, 100, 1500000, 65, 600, 250000), (1, 75, 700000, 60, 550, 140000), (2, 55, 350000, 40, 350, 75000), (3, 35, 100000, 20, 150, 30000), (4, 8, 50000, 20, 150, 1500), (5, 5, 10000, 6, 50, 300), (6, 1, 100, 1, 1, 150)]

def corrige():
    j = json.load(open(AVANT, encoding="utf-8"))
    par = {x["code"]: x for x in j["commandes"]}
    for k, m in MODIFS.items():
        for c, v in m.items():
            assert c in par[k], (k, c)
            assert par[k][c] != v, (k, c, "déjà bon")
            par[k][c] = v
    jeux = []
    for x in j["jeux_de_positions"]:
        n = x["nom"]
        p, l, s, kit = REFAITS.get(n, (x["positions"], " ".join(x["commandes"]), x["a_savoir"], False))
        jeux.append(dict(nom=n, positions=p, commandes=l.split(), a_savoir=s, noms_du_kit=kit))
    assert set(REFAITS) <= {x["nom"] for x in jeux}
    for n, (p, l, s, kit) in NOUVEAUX.items():
        jeux.append(dict(nom=n, positions=p, commandes=l.split(), a_savoir=s, noms_du_kit=kit))
    vus = [c for x in jeux for c in x["commandes"]]
    assert len(vus) == len(set(vus)), [c for c, n in collections.Counter(vus).items() if n > 1]
    assert set(vus) <= set(par), set(vus) - set(par)
    j["jeux_de_positions"] = jeux
    # commandes à positions sans liste
    cran = {SW, "ASOBO_CT_Toggleable_Button_Template", "ASOBO_CT_Knob_Template"}
    trou = [x["code"] for x in j["commandes"] if x["gabarit"] in cran and x["code"] not in vus]
    print("à positions, sans liste :", trou)
    assert set(trou) <= {"GAU-004", "GAU-013"}, trou      # planche d'avant MOD, à ne pas construire
    niv = dict(collections.Counter(x["niveau"] for x in j["commandes"]))
    assert niv == j["compte_par_niveau"], (niv, j["compte_par_niveau"])
    inv = [e["code"] for e in json.load(open(F + "faits_commandes.json", encoding="utf-8"))["elements"]]
    att = {x["code"] for k in ("commandes", "disjoncteurs", "disjoncteurs_en_option") for x in j[k]}
    reste = [c for c in inv if c not in att]
    cites = [c for s in SANS if s[2] for c in s[2].split()]
    assert len(cites) == len(set(cites)) and set(cites) <= set(reste), set(cites) - set(reste)
    fixes = [c for c in reste if c not in cites]
    j["elements_sans_gabarit"] = [dict(genre=g, groupe=t, codes=(l.split() if l else fixes), gabarit_propose=p.replace("`", ""), note=n.replace("`", "")) for g, t, l, p, n in SANS]
    assert sum(len(x["codes"]) for x in j["elements_sans_gabarit"]) == len(reste) == 67
    j["positions_imposees_par_le_kit"] = [dict(reglages=r, positions=p, note=n) for r, p, n in POSITIONS]
    j["effets_a_ecrire"] = [dict(nom=n, commandes=c.split(), contenu=t) for n, c, t in EFFETS]
    j["budget_officiel_avion_entier"] = [dict(zip(("niveau", "taille_ecran_pct", "triangles", "materiaux", "textures", "sommets"), v)) for v in NIVEAUX]
    j["poids_actuel_exterieur"] = dict(triangles=1692721, materiaux=53, ailes_comprises=False, note="somme des niveaux 0 ; plafond officiel de l'avion entier, poste compris : 1 500 000 triangles et 65 matériaux")
    j["genere_par"] = "recherche/msfs_technique/scripts/fabrique_final.py, puis corrige_relecture.py (relecture)"
    j["relecture"] = dict(date="2026-12-23", detail="relecture_technique.md", avant="recherche/msfs_technique/relecture/faits_msfs_technique_avant_relecture.json")
    return j, reste, fixes
