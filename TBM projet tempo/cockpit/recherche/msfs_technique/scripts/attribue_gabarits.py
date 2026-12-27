# Attribue à chaque commande relevée (faits_commandes.json) le gabarit EX1 du kit, le réglage, l'événement et le module.
# Lecture seule sur la liste des commandes ; écrit faits_msfs_technique.json. Relancer si la liste change.
import json, re, sys, collections

FAITS = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/"
KIT = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/msfs_technique/kit/gabarits_du_kit.json"
DOC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/msfs_technique/doc/"

cmd = json.load(open(FAITS + "faits_commandes.json", encoding="utf-8"))
kit = json.load(open(KIT, encoding="utf-8"))["Asobo_EX1"]

T = {
    "poussoir": "ASOBO_CT_Button_Template",
    "maintien": "ASOBO_CT_Toggleable_Button_Template",
    "inter": "ASOBO_CT_Switch_Template",
    "rota": "ASOBO_CT_Knob_Template",
    "borne": "ASOBO_CT_Knob_Finite_Template",
    "fin": "ASOBO_CT_Knob_Infinite_Template",
    "roue": "ASOBO_CT_Wheel_Template",
    "levier": "ASOBO_CT_Lever_Template",
    "croix": "ASOBO_CT_Joystick_Template",
    "zone": "ASOBO_CT_Simple_Interaction_Template",
    "point": "ASOBO_CT_Interactive_Point_Toggle_Template",
    "volet": "ASOBO_Add_Cover_Helper",
    "surbouton": "ASOBO_Add_Button_Helper",
    "anim": "ASOBO_GT_Anim_Template",
    "volants": "ASOBO_IT_HANDLING_Double_Yoke_Template",
    "palonniers": "ASOBO_IT_HANDLING_Double_Rudder_Pedals_Template",
}

# code : (gabarit, réglage du kit ou "", événement ou variable, niveau, note)
# niveau : kit = réglage prêt ; kit+maison = réglage prêt et logique à nous ; G3000 = événement H vers l'avionique ;
#          maison = logique à nous (variable L:1 ou WASM) ; decor = pièce mobile sans système derrière ; fait = déjà dans le module extérieur
R = {
 "SUP-001": ("poussoir", "", "L:1:TBM960_TEST tant que pressé", "maison", "Chaque voyant ajoute « ou TEST » à sa condition ; le vibreur et l'alarme de décrochage partent aussi"),
 "SUP-002": ("rota", "", "LIGHT LANDING et LIGHT TAXI", "kit+maison", "3 positions ; code maison qui écrit les deux feux (ASOBO_Landing_/Taxi_Light_State_Settings_Config en modèle)"),
 "SUP-003": ("inter", "", "L:1:TBM960_PULSE", "maison", "Option ; fait clignoter les phares d'atterrissage"),
 "SUP-004": ("inter", "ASOBO_Navigation_Light_State_Settings_Config", "B:LIGHTING_NAVIGATION", "kit", ""),
 "SUP-005": ("inter", "ASOBO_Strobe_Light_State_Settings_Config", "B:LIGHTING_STROBE", "kit", ""),
 "SUP-006": ("borne", "ASOBO_Panel_Light_Intensity_Settings_Config", "LIGHT_POTENTIOMETER du panneau", "kit", "Commande les gravures et la lampe de la console (PIM p. 813)"),
 "SUP-007": ("inter", "ASOBO_Cabin_Light_State_Settings_Config", "LIGHT CABIN:1", "kit", "Coupe les liseuses ; circuit CABIN, BUS 2"),
 "SUP-008": ("inter", "ASOBO_Cabin_Light_State_Settings_Config", "LIGHT CABIN:2 (ACCESS)", "kit+maison", "BATT BUS ; coupure après 3 min si la manette d'arrêt général est en bas (PIM p. 813)"),
 "SUP-009": ("poussoir", "", "L:1:TBM960_REARME_MAIN", "maison", "Réarme la génératrice principale après une coupure de protection"),
 "SUP-010": ("poussoir", "", "L:1:TBM960_REARME_STBY", "maison", "Réarme la génératrice de secours"),
 "SUP-011": ("levier", "", "ligne BATT BUS, puis SOURCE et GENERATOR ramenés à OFF", "maison", "2 positions ; appelle B:…_Set des deux sélecteurs, comme la barre réelle"),
 "SUP-012": ("inter", "", "BATTERY et EXTERNAL POWER", "kit+maison", "3 positions GPU/BATT/OFF ; code tiré d'ASOBO_Battery_State_ et ASOBO_External_Power_State_Settings_Config"),
 "SUP-013": ("inter", "", "GENERATOR 1 (MAIN) et 2 (ST-BY)", "kit+maison", "3 positions ; ST-BY demande de tirer : cran POS_STBY_GATE_DIRECTION ; code tiré d'ASOBO_Generator_State_Settings_Config"),
 "SUP-014": ("inter", "", "L:1:TBM960_MODE_MOTEUR (FADEC)", "maison", "RUN/OFF sous garde ; pilote la logique FADEC et l'arrivée de carburant"),
 "SUP-015": ("volet", "", "couvre SUP-014", "kit", "Append_With_Cover"),
 "SUP-016": ("maintien", "ASOBO_Ignition_Off_Auto_On_Settings_Config_Parameters", "TURBINE IGNITION SWITCH", "kit+maison", "Garder seulement AUTO et ON ; voyant à deux couleurs"),
 "SUP-017": ("inter", "ASOBO_Fuel_Pump_Settings_Config", "K:2:FUELSYSTEM_PUMP_SET (0 coupé, 1 marche, 2 auto)", "kit+maison", "Le réglage du kit n'a que OFF/ON : ajouter AUTO"),
 "SUP-018": ("maintien", "", "L:1:TBM960_FUEL_SEL_AUTO", "maison", "Séquenceur : change de réservoir toutes les 1 min 15 s au sol et toutes les 5 min en vol (PIM p. 783)"),
 "SUP-019": ("poussoir", "", "demande de changement de réservoir", "maison", "Le sélecteur de la console doit tourner tout seul"),
 "SUP-020": ("inter", "ASOBO_Engine_Starter_Momentary_Settings_Config", "L:1:TBM960_DEMARREUR", "kit+maison", "ON/ABORT à rappel : POS_ON_MOMENTARY_RELEASE_TARGET = OFF ; le FADEC décide marche ou abandon"),
 "SUP-021": ("inter", "", "autorise PA et compensateurs", "maison", "3 positions ON / AP OFF / OFF"),
 "SUP-022": ("inter", "ASOBO_ELT_State_Settings_Config", "ELT ACTIVATED", "kit+maison", "Garder ON et ARMED ; voyant rouge clignotant à faire"),
 "SUP-024": ("levier", "", "orientation de la lampe", "decor", "La lumière vient de SUP-027"),
 "SUP-025": ("levier", "", "orientation de la lampe", "decor", "La lumière vient de SUP-027"),
 "SUP-027": ("borne", "ASOBO_Glareshield_Light_Intensity_Settings_Config", "potentiomètre de secours", "kit", "Éclairage de secours, BATT BUS ; type de circuit au choix (GLARESHIELD proposé [E])"),
 "SUP-030": ("borne", "", "—", "decor", "Sans réglage : l'état reste dans O:…_Value"),
 "SUP-032": ("levier", "", "—", "decor", "Bras : trajectoire ; éviter ON_EVENT_INC/DEC (forum 18788)"),
 "SUP-033": ("inter", "", "L:1:TBM960_O2_PASSAGERS", "maison", "STBY/DEPLOY sous garde ; ouvre les boîtiers du plafond"),
 "SUP-034": ("volet", "", "couvre SUP-033", "kit", ""),
 "SUP-035": ("inter", "", "L:1:TBM960_O2", "maison", ""),
 "GAU-001": ("maintien", "", "L:1:TBM960_SECOURS_ECRAN_1", "maison", "Mode composite : aucun support dans la documentation du G3000 de base ; module PFD à écrire"),
 "GAU-002": ("fin", "", "H:AS3000_PFD_1_BARO_INC / _DEC / _PUSH", "G3000", "Poussoir ajouté par Append_With_Button"),
 "GAU-003": ("maintien", "", "L:1:TBM960_SIEGES_CHAUFFANTS", "maison", ""),
 "GAU-004": ("inter", "", "L:1:TBM960_SIEGES_CHAUFFANTS", "maison", "Planche d'avant MOD70-0800-00 : à ne pas construire"),
 "GAU-005": ("poussoir", "", "K:MASTER_WARNING_ACKNOWLEDGE ; état L:Generic_Master_Warning_Active", "G3000", "Voyant : ASOBO_IT_Info_Emissive_Template ou famille Warning"),
 "GAU-006": ("poussoir", "", "K:MASTER_CAUTION_ACKNOWLEDGE ; état L:Generic_Master_Caution_Active", "G3000", "Coupe aussi les alarmes vocales du train (PIM p. 622)"),
 "GAU-008": ("fin", "", "H: de l'instrument de secours maison", "maison", "MD302 : instrument HTML à écrire"),
 "GAU-010": ("poussoir", "", "H:AS3000_PFD_1_SOFTKEYS_1 à 12", "G3000", "Boucle Loop de 1 à 12"),
 "GAU-012": ("maintien", "", "circuit de la lampe des disjoncteurs", "kit+maison", "ASOBO_Circuit_Switch_Settings_Config utilisable"),
 "GAU-013": ("inter", "", "circuit de la lampe des disjoncteurs", "kit+maison", "Planche d'avant MOD70-0800-00 : à ne pas construire"),
 "GAU-014": ("poussoir", "", "affichage de l'horamètre", "maison", "Compteur en [LocalVars_EX1] pour qu'il reste entre deux vols"),
 "GAU-016": ("maintien", "", "L:1:TBM960_MICRO_MASQUE", "maison", "Sous volet"),
 "GAU-017": ("volet", "", "couvre GAU-016", "kit", ""),
 "GAU-018": ("maintien", "ASOBO_Wing_Light_State_Settings_Config", "LIGHT WING", "kit", ""),
 "GAU-019": ("maintien", "", "L:1:TBM960_DEGIVRAGE_MAN", "maison", "AUTO/MAN : la bascule vers MAN met tout en marche (PIM p. 863)"),
 "GAU-020": ("maintien", "ASOBO_Engine_Deice_Settings_Config", "ENG ANTI ICE:1", "kit+maison", "Volets du séparateur : course de 40 s (PIM p. 760), procédure d'interpolation"),
 "GAU-021": ("maintien", "ASOBO_Deice_Structural_Settings_Config", "STRUCTURAL DEICE SWITCH", "kit+maison", "Cycle de gonflage de 67 s (PIM p. 864)"),
 "GAU-022": ("maintien", "", "K:TOGGLE_PROPELLER_DEICE ; PROP DEICE SWITCH:1", "kit+maison", "Aucun réglage prêt pour l'hélice ; cycle de 180 s (PIM p. 864)"),
 "GAU-023": ("maintien", "ASOBO_Deice_Windshield_Settings_Config", "WINDSHIELD DEICE SWITCH", "kit+maison", ""),
 "GAU-024": ("maintien", "ASOBO_Deice_Pitot_Settings_Config", "PITOT HEAT", "kit", ""),
 "GAU-029": ("inter", "ASOBO_Gears_Settings_Config", "GEAR HANDLE POSITION", "kit", "Tirer puis déplacer : animation 10 / 80 / 10 % ; sécurité au sol à ajouter"),
 "GAU-031": ("poussoir", "", "L:1:TBM960_CHECK_DOWN", "maison", "Voyants verts à 16 Hz pendant l'appui (PIM p. 723)"),
 "GAU-032": ("poussoir", "", "L:1:TBM960_TEST_TRAIN", "maison", "Tous les voyants du panneau à 1 Hz (PIM p. 723)"),
 "GAU-033": ("rota", "ASOBO_Parking_Brake_Settings_Config", "BRAKE PARKING POSITION", "kit", "2 positions, quart de tour"),
 "GAU-034": ("borne", "", "—", "decor", ""),
 "CEN-001": ("poussoir", "", "ON_LONG_PRESS_EVENT ; L:1:TBM960_HOMESAFE", "maison", "L'atterrissage automatique n'existe pas dans le G3000 de base : à faire soi-même ou à laisser inerte"),
 "CEN-002": ("poussoir", "ASOBO_Autopilot_Leveler_Config_Parameters", "K:AP_WING_LEVELER", "G3000", ""),
 "CEN-003": ("poussoir", "ASOBO_Autopilot_Leveler_Config_Parameters", "K:AP_WING_LEVELER", "G3000", ""),
 "CEN-004": ("fin", "", "H:AS3000_PFD_1_BARO_INC / _DEC / _PUSH", "G3000", "Planche d'avant MOD70-0800-00 : à ne pas construire"),
 "CEN-008": ("poussoir", "ASOBO_Autopilot_Heading_Mode_Config_Parameters", "K:AP_PANEL_HEADING_HOLD", "G3000", ""),
 "CEN-009": ("poussoir", "ASOBO_Autopilot_Approach_Config_Parameters", "K:AP_APR_HOLD", "G3000", ""),
 "CEN-010": ("poussoir", "ASOBO_Autopilot_Navigation_Config_Parameters", "K:AP_NAV1_HOLD", "G3000", ""),
 "CEN-011": ("poussoir", "ASOBO_Autopilot_Flight_Director_Config_Parameters", "K:TOGGLE_FLIGHT_DIRECTOR", "G3000", ""),
 "CEN-012": ("poussoir", "ASOBO_Autopilot_AP_Master_Config_Parameters", "K:AP_MASTER", "G3000", ""),
 "CEN-013": ("poussoir", "ASOBO_Autopilot_YawDamper_Config_Parameters", "K:YAW_DAMPER_TOGGLE", "G3000", ""),
 "CEN-014": ("poussoir", "ASOBO_Autopilot_Altitude_Mode_Config_Parameters", "K:AP_PANEL_ALTITUDE_HOLD", "G3000", ""),
 "CEN-015": ("poussoir", "ASOBO_Autopilot_VerticalSpeed_Mode_Config_Parameters", "K:AP_PANEL_VS_HOLD", "G3000", ""),
 "CEN-016": ("poussoir", "ASOBO_Autopilot_FlightLevelChange_Config_Parameters", "K:FLIGHT_LEVEL_CHANGE", "G3000", ""),
 "CEN-017": ("poussoir", "", "K:AUTO_THROTTLE_ARM", "maison", "Automanette : seulement par un module TypeScript (autothrottle_available = 0)"),
 "CEN-018": ("poussoir", "ASOBO_Autopilot_BackCourse_Config_Parameters", "K:AP_BC_HOLD", "G3000", ""),
 "CEN-019": ("poussoir", "", "K:AP_MAX_BANK_INC", "maison", "Sans effet s'il n'y a qu'une valeur dans max_bank"),
 "CEN-020": ("poussoir", "", "choix du PFD directeur", "maison", "Aucun événement H officiel trouvé"),
 "CEN-021": ("poussoir", "ASOBO_Autopilot_Vertical_Navigation_Config_Parameters", "L:XMLVAR_VNAVButtonValue ou K selon réglage", "G3000", "À vérifier dans le réglage du kit"),
 "CEN-022": ("fin", "ASOBO_Autopilot_Heading_Setting_Config_Parameters", "K:2:HEADING_BUG_SET ; appui H:Garmin_AP_HDG_Sync", "G3000", ""),
 "CEN-023": ("fin", "", "H:AS3000_PFD_1_CRS_INC / _DEC / _PUSH", "G3000", ""),
 "CEN-024": ("fin", "ASOBO_Autopilot_Altitude_Setting_Config_Parameters", "K:2:AP_ALT_VAR_INC / _DEC ; appui K:AP_ALT_VAR_SET_ENGLISH", "G3000", "Premier paramètre 0 : accélération gérée par le G3000"),
 "CEN-025": ("fin", "", "K:AP_SPD_VAR_SET ou K:AP_MACH_VAR_SET ; appui IAS/Mach", "G3000", "Même logique que WT_G3000_Knob_Speed_Template"),
 "CEN-026": ("fin", "", "H:AS3000_PFD_2_CRS_INC / _DEC / _PUSH", "G3000", ""),
 "CEN-027": ("rota", "", "L:XMLVAR_SpeedIsManuallySet (1 = MAN)", "G3000", "Couronne autour de SPD, 2 positions"),
 "CEN-028": ("roue", "", "K:2:AP_VS_VAR_SET_ENGLISH ou K:AP_PITCH_REF_SET ou vitesse selon le mode", "G3000", "Même logique que WT_G3000_Knob_VerticalSpeed_Template"),
 "CEN-030": ("poussoir", "", "H:AS3000_MFD_SOFTKEYS_1 à 12", "G3000", "Envoyé par le gabarit officiel, mais absent de la liste H officielle : effet à vérifier"),
 "CEN-033": ("fin", "", "H:AS3000_TSC_Horizontal_1_TopKnob_Large_/_Small_INC/DEC, _Push, _Push_Long", "G3000", "Deux molettes concentriques et un poussoir ; appui long 2 s"),
 "CEN-034": ("poussoir", "", "H:AS3000_TSC_Horizontal_1_SoftKey_1 à 3", "G3000", "1 = PFD, 2 = MFD, 3 = NAV/COM"),
 "CEN-035": ("fin", "", "H:AS3000_TSC_Horizontal_1_BottomKnob_Small_INC/DEC, _Push", "G3000", "Aucun événement d'inclinaison pour le GTC horizontal"),
 "CEN-037": ("fin", "", "H:AS3000_TSC_Horizontal_2_TopKnob_Large_/_Small_INC/DEC, _Push, _Push_Long", "G3000", ""),
 "CEN-038": ("poussoir", "", "H:AS3000_TSC_Horizontal_2_SoftKey_1 à 3", "G3000", ""),
 "CEN-039": ("fin", "", "H:AS3000_TSC_Horizontal_2_BottomKnob_Small_INC/DEC, _Push", "G3000", ""),
 "CEN-040": ("maintien", "", "K:PRESSURIZATION_PRESSURE_DUMP_SWITCH ; PRESSURIZATION DUMP SWITCH", "kit+maison", "Sous garde"),
 "CEN-041": ("volet", "", "couvre CEN-040", "kit", ""),
 "CEN-042": ("inter", "ASOBO_Pneumatics_Engine_Bleed_Settings_Config", "BLEED AIR ENGINE:1", "kit+maison", "Cran de sécurité entre AUTO et OFF/RST (PIM p. 829)"),
 "CEN-043": ("rota", "", "L:1:TBM960_VENTILATION (0 à 5)", "maison", "6 positions OFF, AUTO, 1 à 4 ; OFF interdit le froid (PIM p. 833)"),
 "CEN-044": ("borne", "ASOBO_PNEUMATICS_AREA_TEMPERATURE_SELECT_Settings_Config", "K:2:PNEUMATICS_AREA_TEMPERATURE_SET", "kit", "AREA_NAME à donner : zone poste"),
 "CEN-045": ("maintien", "", "L:1:TBM960_CABIN_CTRL", "maison", ""),
 "CEN-046": ("maintien", "", "L:1:TBM960_DESEMBUAGE", "maison", "S'arrête seul après 10 min (PIM p. 834)"),
 "DRO-002": ("poussoir", "", "H:AS3000_PFD_2_SOFTKEYS_1 à 12", "G3000", ""),
 "DRO-004": ("maintien", "", "L:1:TBM960_SECOURS_ECRAN_2", "maison", "Comme GAU-001"),
 "DRO-005": ("fin", "", "H:AS3000_PFD_2_BARO_INC / _DEC / _PUSH", "G3000", ""),
 "DRO-006": ("levier", "ASOBO_Pneumatics_Alternate_Static_Source_Settings_Config", "ALTERNATE STATIC SOURCE OPEN", "kit", "2 positions tirées/poussées ; ne doit agir que sur l'instrument de secours (PIM p. 852)"),
 "DRO-007": ("levier", "", "L:1:TBM960_AIR_SECOURS", "maison", "Verrou à presser : condition sur DRO-008"),
 "DRO-008": ("surbouton", "", "déverrouille DRO-007", "maison", "Append_With_Button"),
 "DRO-011": ("borne", "", "—", "decor", ""),
 "DRO-013": ("poussoir", "", "—", "decor", ""),
 "CON-001": ("levier", "ASOBO_Throttle_With_Reverser_Settings_Config_Parameters", "GENERAL ENG THROTTLE LEVER POSITION:1", "kit+maison", "Cran IDLE, inverseur, loi au sol et en vol différente (PIM p. 745) ; crans repris sur l'axe matériel"),
 "CON-002": ("surbouton", "", "condition de passage sous IDLE", "maison", "Gâchette levée tant que la manette est sous IDLE ; animation ajoutée par ASOBO_Add_Animation_Helper"),
 "CON-003": ("poussoir", "", "K:AUTO_THROTTLE_TO_GA", "G3000", "Nœud enfant de la manette"),
 "CON-004": ("poussoir", "", "K:AUTO_THROTTLE_DISCONNECT", "maison", "Nœud enfant de la manette ; à relier au module d'automanette"),
 "CON-005": ("levier", "ASOBO_Flaps_Settings_Config", "FLAPS HANDLE INDEX", "kit", "3 crans UP / TO / LDG (0, 10, 34 degrés, PIM p. 612)"),
 "CON-006": ("roue", "ASOBO_Elevator_Trim_Settings_Config", "ELEVATOR TRIM POSITION", "kit", "Tourne aussi avec le PA et le trim électrique"),
 "CON-007": ("inter", "ASOBO_AILERON_Incremental_TRIM_Settings_Config", "AILERON TRIM", "kit", "3 positions à rappel au centre + procédure Get_Procedure_Aileron_Trim_Parameters"),
 "CON-008": ("maintien", "", "K:TOGGLE_FEATHER_SWITCH_1", "kit+maison", "Conditions : sol 5 s, moteur en marche, manette sur IDLE 5 s (PIM p. 763)"),
 "CON-009": ("volet", "", "couvre CON-008", "kit", ""),
 "CON-010": ("rota", "", "K:2:FUELSYSTEM_JUNCTION_SET et vanne", "maison", "3 positions L / R / OFF, OFF demande de tirer ; tourne tout seul en AUTO"),
 "DIS-001": ("inter", "ASOBO_Line_Connection_Settings_Config", "ligne ESS_BUS_TIE", "kit+maison", "EMER coupe BUS 1 à 5 (PIM p. 794)"),
 "DIS-002": ("volet", "", "couvre DIS-001", "kit", ""),
 "VOL-001": ("volants", "", "YOKE X/Y POSITION WITH AP", "kit", "Un seul composant pour les deux volants"),
 "VOL-012": ("volants", "", "YOKE X/Y POSITION WITH AP", "kit", "Même composant que VOL-001"),
 "VOL-002": ("croix", "ASOBO_ELEVATOR_Incremental_TRIM_Settings_Config", "ELEVATOR TRIM et RUDDER TRIM", "kit+maison", "4 directions à rappel ; procédures Elevator et Rudder"),
 "VOL-013": ("croix", "ASOBO_ELEVATOR_Incremental_TRIM_Settings_Config", "ELEVATOR TRIM et RUDDER TRIM", "kit+maison", "Comme VOL-002"),
 "VOL-003": ("poussoir", "ASOBO_AP_Trim_Disconnect_Settings_Config", "K:AUTOPILOT_OFF et coupure des compensateurs", "kit+maison", "Coupe aussi l'automanette (PIM p. 768)"),
 "VOL-014": ("poussoir", "ASOBO_AP_Trim_Disconnect_Settings_Config", "K:AUTOPILOT_OFF et coupure des compensateurs", "kit+maison", ""),
 "VOL-004": ("poussoir", "", "K:SYNC_FLIGHT_DIRECTOR_PITCH pendant l'appui", "maison", "CWS absent de la documentation du G3000 de base"),
 "VOL-015": ("poussoir", "", "K:SYNC_FLIGHT_DIRECTOR_PITCH pendant l'appui", "maison", ""),
 "VOL-005": ("poussoir", "", "—", "decor", "Alternat : animation et son seulement"),
 "VOL-016": ("poussoir", "", "—", "decor", ""),
 "VOL-006": ("poussoir", "", "K:COM2_RADIO_SWAP", "kit+maison", ""),
 "VOL-017": ("poussoir", "", "K:COM2_RADIO_SWAP", "kit+maison", ""),
 "VOL-007": ("poussoir", "", "coche la ligne de la liste du G3000", "maison", "Aucun événement H officiel trouvé"),
 "VOL-018": ("poussoir", "", "coche la ligne de la liste du G3000", "maison", ""),
 "VOL-008": ("poussoir", "", "—", "decor", "Stormscope en option"),
 "VOL-019": ("poussoir", "", "—", "decor", ""),
 "VOL-009": ("poussoir", "ASOBO_Transponder_Ident_Event_Settings_Config", "K:XPNDR_IDENT_ON", "kit", ""),
 "VOL-020": ("poussoir", "ASOBO_Transponder_Ident_Event_Settings_Config", "K:XPNDR_IDENT_ON", "kit", ""),
 "VOL-010": ("poussoir", "", "chronomètre du PFD", "maison", "Aucun événement H officiel trouvé : module PFD"),
 "VOL-021": ("poussoir", "", "chronomètre du PFD", "maison", ""),
 "VOL-011": ("inter", "", "—", "decor", ""), "VOL-022": ("inter", "", "—", "decor", ""),
 "PAL-005": ("levier", "", "L:1:TBM960_PALONNIER_G", "decor", "6 positions réelles (PIM p. 711)"),
 "PAL-010": ("levier", "", "L:1:TBM960_PALONNIER_D", "decor", ""),
 "SIE-001": ("inter", "", "L:1:TBM960_CHAUFFAGE_SIEGE_n", "maison", "6 exemplaires : IE_NAME_UID distinct"),
 "SOL-001": ("zone", "", "trappe : visible ou non", "decor", ""),
 "SOL-002": ("zone", "", "—", "decor", ""),
 "SOL-003": ("levier", "", "L:1:TBM960_DERIVATION_TRAIN", "maison", ""),
 "SOL-004": ("levier", "", "K:GEAR_PUMP à chaque aller-retour", "kit+maison", "Jusqu'à 110 coups de pompe (PIM p. 728)"),
 "POR-001": ("poussoir", "", "INTERACTIVE POINT GOAL de la porte", "kit+maison", "Moteur de fermeture"),
 "EXT-014": ("inter", "", "circuit de la lampe du coffre", "kit+maison", "Déjà présent sur le module extérieur"),
 "SIE-005": ("levier", "", "L:1:TBM960_SIEGE_n", "decor", "Le personnage visible ne suit pas un siège qui bouge (forum 14915)"),
 "SIE-017": ("inter", "", "L:1:TBM960_MASQUE_n_100", "maison", "Oxygène : aucune variable du simulateur trouvée"),
 "SIE-018": ("rota", "", "L:1:TBM960_MASQUE_n_SECOURS", "maison", "Oxygène : logique à nous"),
 "SIE-019": ("poussoir", "", "L:1:TBM960_MASQUE_n_ESSAI", "maison", "Le témoin rouge du tuyau suit cette variable et SUP-035"),
 "SIE-020": ("inter", "", "—", "decor", ""),
 "SIE-022": ("inter", "", "—", "decor", ""),
 "SIE-025": ("anim", "", "L:1:TBM960_O2_PASSAGERS", "maison", "Pas de clic : s'ouvre avec SUP-033"),
 "POR-003": ("zone", "", "INTERACTIVE POINT GOAL:'PorteCabine'", "kit+maison", "L'animation PORTE_CABINE du module extérieur enchaîne déjà poignée, porte, escalier et rampe"),
 "POR-005": ("point", "", "INTERACTIVE POINT GOAL:'PorteCabine'", "fait", "Animation PORTE_CABINE"),
 "POR-008": ("zone", "", "INTERACTIVE POINT GOAL:'PorteCabine'", "fait", "Dans l'animation PORTE_CABINE"),
 "POR-011": ("inter", "ASOBO_Exit_Door_Settings_Config", "L:1:EXIT_AIRCRAFT puis INTERACTIVE POINT GOAL:'PortePilote'", "kit+maison", "Sortie du pilote : voir 5.3"),
 "POR-013": ("point", "", "INTERACTIVE POINT GOAL:'PortePilote'", "fait", "Animation PORTE_PILOTE"),
 "POR-014": ("zone", "", "INTERACTIVE POINT GOAL:'PortePilote'", "fait", "Dans l'animation PORTE_PILOTE"),
 "POR-016": ("zone", "", "INTERACTIVE POINT GOAL:'IssueSecours'", "kit+maison", "Ouvre l'issue du module extérieur ; condition : goupille POR-017 retirée"),
 "POR-017": ("zone", "", "L:1:TBM960_GOUPILLE_ISSUE", "maison", "Visible ou non : ASOBO_GT_Component_Visibility_Template ; point de la visite avant vol"),
 "POR-018": ("point", "", "INTERACTIVE POINT GOAL:'IssueSecours'", "fait", "Animation ISSUE_SECOURS"),
 "EXT-016": ("inter", "ASOBO_ELT_State_Settings_Config", "ELT ACTIVATED", "kit+maison", "Doit suivre SUP-022"),
 "EXT-017": ("zone", "", "INTERACTIVE POINT GOAL:'PorteCabine'", "fait", "Dans l'animation PORTE_CABINE"),
 "EXT-018": ("zone", "", "INTERACTIVE POINT GOAL:'PortePilote'", "fait", "Dans l'animation PORTE_PILOTE ; l'entrée du pilote y ajoute L:1:ENTER_AIRCRAFT"),
 "EXT-019": ("poussoir", "", "INTERACTIVE POINT GOAL:'PorteCabine' à 0", "kit+maison", "Moteur de fermeture"),
 "EXT-021": ("zone", "", "INTERACTIVE POINT GOAL:'IssueSecours'", "fait", "Dans l'animation ISSUE_SECOURS"),
}
DEJA = {"POR-005", "POR-008", "POR-013", "POR-014", "POR-018", "EXT-017", "EXT-018", "EXT-021"}  # ouvrants du module extérieur 0.3.0
for i in (1, 2, 3, 4):
    R["PAL-00%d" % i] = ("palonniers", "", "RUDDER PEDAL POSITION, BRAKE … POSITION", "kit", "USE_BRAKES ; un seul composant pour les quatre pédales")
for i in (6, 7, 8, 9):
    R["PAL-00%d" % i] = ("palonniers", "", "RUDDER PEDAL POSITION, BRAKE … POSITION", "kit", "Même composant")

BARRE = {
 "BUS 1": "AP SERVOS,FLAPS,AIL TRIM,RUD TRIM,AP CTRL,PFD 2,COM 2,GPS/NAV 2,ADC 2,XPDR 2,VDL,AIRFRAME DE ICE,INERT DE ICE,R WS DE ICE,PITOT L,TOUCH CTRL 2,STORM,AHRS 2,STROBE LIGHT,SHAKER,HOME SAFE",
 "BUS 2": "LDG GEAR,ICE DETEC,PROP DE ICE,ICE LIGHT,FLAPS SIG,AIR COND,CPCS PWR2,A/C COMP,NAV/RECOG LIGHT,CABIN DOORS,FADEC CH.B,MFD,CABIN,PANEL LIGHT,TAS,WXR,DATA LINK,LDG CONT,SATCOM,SATCOM HEATER",
 "BUS 3": "OXYGEN PRESS,L WS DE ICE,PITOT R & STALL,AOA,RADIO ALTI,DME,FUEL SEL,AUX BP,ADF,TAXI LIGHT,LH LDG LIGHT,RH LDG LIGHT,PULSE SYST",
 "BUS 4": "GND FAN,CKPT FAN,CAB FAN,COND FAN,CABINET,115 VAC INVERTER,USB,SEATS HEATERS,DATA HUB,DIM WINDOWS,115 VAC PLUG,HEATERS CMD",
 "ESS BUS 1": "ESS BUS 1,PFD 1,COM 1,GPS/NAV 1,ADC 1,ENGINE AIRFRAME 1,ENGINE AIRFRAME 2,FUEL GAGE 1,FUEL GAGE 2,FADEC CH.A",
 "ESS BUS 2": "ESS BUS 2,PASS MASKS,STBY INSTR,AUDIO,TOUCH CTRL 1,XPDR 1,AHRS 1,LDG SIG,CPCS PWR1,CAB BLEED,IGNITION",
 "BATT BUS": "EMER LIGHT,GND CLR,ACCESS,EPS",
}
barre_de = {n: b for b, l in BARRE.items() for n in l.split(",")}
TYPE = {"PFD 1": "CIRCUIT_PFD", "PFD 2": "CIRCUIT_PFD", "MFD": "CIRCUIT_MFD", "COM 1": "CIRCUIT_COM", "COM 2": "CIRCUIT_COM",
 "GPS/NAV 1": "CIRCUIT_NAV", "GPS/NAV 2": "CIRCUIT_NAV", "XPDR 1": "CIRCUIT_XPNDR", "XPDR 2": "CIRCUIT_XPNDR", "AUDIO": "CIRCUIT_AUDIO",
 "ADC 1": "CIRCUIT_ADC_AHRS", "ADC 2": "CIRCUIT_ADC_AHRS", "AHRS 1": "CIRCUIT_ADC_AHRS", "AHRS 2": "CIRCUIT_ADC_AHRS",
 "FLAPS": "CIRCUIT_FLAP_MOTOR", "LDG GEAR": "CIRCUIT_GEAR_MOTOR", "AP SERVOS": "CIRCUIT_AUTOPILOT", "AUX BP": "CIRCUIT_FUEL_PUMP",
 "PITOT L": "CIRCUIT_PITOT_HEAT", "PITOT R & STALL": "CIRCUIT_PITOT_HEAT", "PROP DE ICE": "CIRCUIT_PROP_DEICE",
 "LDG SIG": "CIRCUIT_GEAR_WARNING", "SHAKER": "CIRCUIT_STALL_WARNING", "ADF": "CIRCUIT_ADF_DME", "DME": "CIRCUIT_ADF_DME", "CABIN DOORS": "CIRCUIT_INTERACTIVE_POINT",
 "GND FAN": "CIRCUIT_PNEUMATICS_FAN", "CKPT FAN": "CIRCUIT_PNEUMATICS_FAN", "CAB FAN": "CIRCUIT_PNEUMATICS_FAN",
 "STROBE LIGHT": "CIRCUIT_LIGHT_STROBE", "TAXI LIGHT": "CIRCUIT_LIGHT_TAXI", "LH LDG LIGHT": "CIRCUIT_LIGHT_LANDING", "RH LDG LIGHT": "CIRCUIT_LIGHT_LANDING",
 "ICE LIGHT": "CIRCUIT_LIGHT_WING", "NAV/RECOG LIGHT": "CIRCUIT_LIGHT_NAV et CIRCUIT_LIGHT_RECOGNITION", "PANEL LIGHT": "CIRCUIT_LIGHT_PANEL",
 "CABIN": "CIRCUIT_LIGHT_CABIN", "ACCESS": "CIRCUIT_LIGHT_CABIN", "EMER LIGHT": "CIRCUIT_LIGHT_GLARESHIELD", "CAB BLEED": "CIRCUIT_PNEUMATICS_VALVE", "AIR COND": "CIRCUIT_PNEUMATICS_PACK"}

MODULE = {"SUP": "TBM960_Plafond", "GAU": "TBM960_Planche", "CEN": "TBM960_Planche", "DRO": "TBM960_Planche", "CON": "TBM960_Console",
 "DIS": "TBM960_Disjoncteurs", "VOL": "TBM960_Volants", "PAL": "TBM960_Volants", "SIE": "TBM960_Cabine", "POR": "TBM960_Cabine",
 "VIT": "TBM960_Cabine", "CAB": "TBM960_Cabine", "SOL": "TBM960_Console", "DIV": "TBM960_Cabine", "EXT": "TBM960_Fuselage (hors poste)"}
ECRANS = {"GAU-010", "CEN-030", "CEN-033", "CEN-034", "CEN-035", "CEN-037", "CEN-038", "CEN-039", "DRO-002"}

PARDEFAUT = {"bouton-poussoir": "poussoir", "bouton-poussoir lumineux": "maintien", "touche": "poussoir", "bouton-gâchette": "poussoir",
 "interrupteur à levier, 2 positions": "inter", "interrupteur à levier, 3 positions": "inter", "interrupteur à levier à rappel": "inter",
 "interrupteur plat à bascule, 2 positions": "inter", "interrupteur plat à bascule, 3 positions": "inter", "curseur, 2 positions": "inter",
 "bascule ou curseur à rappel": "inter", "rotacteur à crans": "rota", "bouton rotatif continu": "borne", "bouton rotatif et poussoir": "fin",
 "bouton rotatif double": "fin", "molette": "borne", "volant ou roue": "roue", "manette ou levier": "levier", "poignée ou tirette": "levier",
 "volet de protection": "volet", "bouche d'air": "borne", "pièce mobile": "levier", "lampe": "levier", "équipement fixe": "zone"}

SANS_EFFET = {"CIRCUIT_XML", "CIRCUIT_PFD", "CIRCUIT_MFD", "CIRCUIT_ADC_AHRS", "CIRCUIT_ADF_DME", "CIRCUIT_INTERACTIVE_POINT"}  # page electric-system-setup-information
sortie, disj, options, sans_regle = [], [], [], []
for e in cmd["elements"]:
    vide = e["genre"] == "emplacement de disjoncteur vide" and not e["gravure"].startswith("(")
    if not e["a_animer"] and not vide:
        continue
    c, g = e["code"], e["genre"]
    if c == "EXT-013":  # deux disjoncteurs de tête, cadre C2, PIM p. 799
        for suffixe, b, l in (("droite", "ESS BUS 1 et ESS BUS 2 (alimentation commune)", "Ligne_TETE_ESS_BUS"), ("gauche", "BATT BUS", "Ligne_TETE_BATT_BUS")):
            disj.append({"code": c, "gravure": e["gravure"] + " " + suffixe, "barre": b, "ligne": l, "type_de_circuit_propose": "aucun : la ligne relie deux barres",
                         "effet_natif": "coupe la barre", "gabarit": T["maintien"], "reglage": "ASOBO_Line_Breaker_Settings_Config", "parametre": "LINE_ID = '%s'_n" % l,
                         "positions": "OFF = enfoncé, ON = tiré (LINE BREAKER PULLED)", "option": ""})
        continue
    if g == "disjoncteur" or vide:
        nom = (e["gravure"] or "").strip()
        cle = nom.replace("CH. ", "CH.")
        propre = re.sub(r"[^A-Za-z0-9]+", "_", nom).strip("_").upper()
        ty = TYPE.get(cle, "CIRCUIT_XML")
        (options if vide else disj).append({"code": c, "gravure": nom, "barre": barre_de.get(cle, "à préciser"), "ligne": "Ligne_" + propre,
                     "type_de_circuit_propose": ty, "effet_natif": "aucun : à lire dans nos comportements ou panel.xml" if ty in SANS_EFFET else "oui", "gabarit": T["maintien"],
                     "reglage": "ASOBO_Line_Breaker_Settings_Config", "parametre": "LINE_ID = 'Ligne_%s'_n" % propre,
                     "positions": "OFF = enfoncé, ON = tiré (LINE BREAKER PULLED)", "option": e.get("option", "")})
        continue
    if c in R:
        k, reg, ev, niv, note = R[c]
        origine = "règle écrite"
    else:
        k, reg, ev, niv, note = PARDEFAUT[g], "", "—", "decor", "Règle générale du genre"
        origine = "genre"
        sans_regle.append(c)
    p = c.split("-")[0]
    sortie.append({"code": c, "gravure": e["gravure"], "genre": g, "nombre": e["nombre"], "planche": e["planche"], "option": e["option"],
                   "module": "TBM960_Avionique" if c in ECRANS else "TBM960_Fuselage (déjà fait)" if c in DEJA else MODULE.get(p, "TBM960_Poste"), "gabarit": T[k], "reglage_du_kit": reg,
                   "evenement_ou_variable": ev, "niveau": niv, "note": note, "origine": origine})

# contrôle : tout gabarit et tout réglage cités existent dans le kit
manque = sorted({x["gabarit"] for x in sortie + disj if x["gabarit"] not in kit} |
                {x["reglage_du_kit"] for x in sortie if x["reglage_du_kit"] and x["reglage_du_kit"] not in kit} |
                {x["reglage"] for x in disj if x["reglage"] not in kit})
# contrôle : tout événement K: cité existe dans la documentation officielle ou dans les gabarits du kit
import glob, os
txt = "".join(open(f, encoding="utf-8").read() for f in glob.glob(DOC + "programming-apis__key-events__*.txt"))
kevt = sorted({m for x in sortie for m in re.findall(r"K:(?:\d:)?([A-Z0-9_]+)", x["evenement_ou_variable"])})
kabs = [k for k in kevt if k not in txt]
print("commandes", len(sortie), "disjoncteurs", len(disj), "règle générale", len(sans_regle))
print("absents du kit :", manque)
print("événements K vérifiés :", len(kevt), "absents de la documentation :", kabs)
print("barre à préciser :", [d["gravure"] for d in disj if d["barre"] == "à préciser"])
print("niveaux", collections.Counter(x["niveau"] for x in sortie))
print("gabarits", collections.Counter(x["gabarit"] for x in sortie))
print("disjoncteurs en option (emplacement vide sur la figure) :", [d["gravure"] for d in options])
json.dump({"commandes": sortie, "disjoncteurs": disj, "disjoncteurs_en_option": options}, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
