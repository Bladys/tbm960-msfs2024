# -*- coding: utf-8 -*-
"""Ecrit sortie/model/TBM960_POSTE.xml : commandes du poste, temoins et automatismes, avec les gabarits Asobo_EX1.
Les formules sont ecrites en clair ici (avec < > &) et protegees a l'ecriture. python comportements.py"""
import html, os, re, uuid

ICI = "H:/TBM 980/TBM 960/TBM projet tempo/poste"
SORTIE = ICI + "/sortie/model/TBM960_POSTE.xml"
GUID = "{5d6f1f0e-7c1b-4a52-9b0a-9c6a2f6b9601}"                              # fixe : le meme a chaque execution
RAYONS = 0.808 / 5.584                                                      # demi-diagonale du poste / du fuselage, en m : le seuil d'un niveau est la taille a l'ecran de la sphere englobante
NIVEAUX = [("%.1f" % (m * RAYONS), "TBM960_POSTE_LOD%d.gltf" % i) for i, m in enumerate((155.1, 45.9, 16.2, 0))]      # memes distances que les niveaux 0, 1, 2 du fuselage

# ---------------------------------------------------------------- variables du simulateur
ALIM = "(A:CIRCUIT ON:'CircuitPanneau'_n, Bool)"
ECRANS = ALIM + " (A:ELECTRICAL BUS VOLTAGE:'BusPrincipal'_n, volts) 18 >= or"      # pas CircuitAvionique : il depend de l'interrupteur general d'avionique, absent du TBM ; 18 V = seuil de la page TBM960_Ecran avec alim=bus
COMB, DEM, NG = "(A:GENERAL ENG COMBUSTION:1, Bool)", "(A:GENERAL ENG STARTER ACTIVE:1, Bool)", "(A:TURB ENG N1:1, percent)"
SOL, HEURE = "(A:SIM ON GROUND, Bool)", "(E:SIMULATION TIME, second)"


def L(n): return "(L:1:TBM960_%s, number)" % n
def E(n): return "(>L:1:TBM960_%s, number)" % n


# ---------------------------------------------------------------- ecriture
class Xml:
    def __init__(s): s.l, s.d = [], 1
    def t(s, x): s.l.append("\t" * s.d + x)
    def note(s, x): s.t("<!-- %s -->" % x)
    def ouvre(s, n, **a): s.t("<%s%s>" % (n, "".join(' %s="%s"' % (k, html.escape(str(v), quote=True)) for k, v in a.items()))); s.d += 1
    def ferme(s, n): s.d -= 1; s.t("</%s>" % n)
    def vide(s, n): s.t("<%s/>" % n)

    def p(s, n, v):
        """un parametre ; une formule sur plusieurs lignes garde ses lignes"""
        v = html.escape(str(v), quote=False)
        if "\n" not in v: s.t("<%s>%s</%s>" % (n, v, n)); return
        s.t("<%s>" % n); s.d += 1
        for x in v.strip("\n").split("\n"): s.t(re.sub(r"^\s+", lambda m: "\t" * (len(m.group(0)) // 2), x.rstrip()) if x.strip() else "")
        s.d -= 1; s.t("</%s>" % n)

    def gabarit(s, nom, P):
        s.ouvre("UseTemplate", Name=nom)
        for n, v in P:
            if v is None: s.vide(n)
            elif isinstance(v, list):
                s.ouvre("SaveParameters", ID=n)
                for a, b in v: s.p(a, b)
                s.ferme("SaveParameters")
            else: s.p(n, v)
        s.ferme("UseTemplate")

    def composant(s, ident, *G, note=None):
        if note: s.note(note)
        s.ouvre("Component", ID=ident)
        for nom, P in G: s.gabarit(nom, P)
        s.ferme("Component")


X = Xml()


def bulle(titre, valeur=None):
    """titre en clair : TOOLTIPS_TITLE est une formule, donc un texte entre apostrophes simples ; valeur : False pour aucune, sinon une formule.
    Meme ecriture que les autres pieces de l'avion. L'autre (TOOLTIPS_TITLE et TOOLTIPS_TITLE_ID vide) se developpe exactement pareil : travail/essai/bulles_deux_formes.py"""
    assert "'" not in titre, titre
    P = [("Interaction_Parameters", [("TOOLTIPS_TITLE", "'%s'" % titre), ("TOOLTIPS_TITLE_IS_DYNAMIC", "True")])]
    if valeur is False: P.append(("NO_TOOLTIP_VALUE", None))
    elif valeur: P += [("IE_TOOLTIP_VALUE", valeur), ("IE_TOOLTIP_VALUE_ID", None)]
    return P


def son(groupe, n=1): return [("SOUND_EVENT_GROUP", groupe), ("SOUND_EVENT_TYPE_ID", str(n))]


# ---------------------------------------------------------------- jeux de positions, du bas vers le haut ou de la gauche vers la droite
JEUX = {}


def jeu(nom, *P): JEUX[nom] = P; return "TBM960_Positions_" + nom


def positions():
    X.note("Jeux de positions : de bas en haut, ou de gauche à droite. Le texte entre apostrophes est celui de l'infobulle")
    for nom, P in JEUX.items():
        X.ouvre("ParametersFn", Name="TBM960_Positions_" + nom); X.ouvre("ReturnParameters"); X.ouvre("UseParametersFn", Name="ASOBO_Auto_Define_Positions_And_Tooltips_Helper")
        for i, (n, t) in enumerate(P): X.p("POS_%d" % i, n)
        for i, (n, t) in enumerate(P): assert "'" not in t; X.p("POS_%s_TOOLTIP_CODE" % n, "'%s'" % t)
        X.ferme("UseParametersFn"); X.ferme("ReturnParameters"); X.ferme("ParametersFn")


COMMANDES = []                                                              # pour LISEZMOI et pour les essais : (composant, noeud, titre, type)


def etats(ident, gabarit, noeud, typ, nom, titre, positions, var, codes, groupe, anim=None, plus=(), note=None, sn=1):
    """commande a positions dont l'etat est garde dans une variable L:1 (configuration par defaut du kit)"""
    P = [("IN_BASE_NAME", noeud), ("IE_TYPE", typ), ("IE_NAME", nom)] + bulle(titre) + [("GET_SETTINGS", "TBM960_Positions_" + positions), ("VAR_TYPE", "L:1"), ("VAR_NAME", "TBM960_" + var)]
    for (n, t), c in zip(JEUX[positions], codes if isinstance(codes, (list, tuple)) else [codes] * len(JEUX[positions])):
        if c: P.append(("POS_%s_CODE" % n, c))
    if anim:
        for (n, t), a in zip(JEUX[positions], anim): P.append(("POS_%s_ANIM_PERCENT" % n, str(a)))
    COMMANDES.append((ident, noeud, titre, gabarit)); X.composant(ident, (gabarit, P + list(plus) + son(groupe, sn)), note=note)


def bouton(ident, noeud, typ, nom, titre, appui, relache="", valeur=False, groupe="OVERHEAD", note=None, sn=1):
    P = [("IN_BASE_NAME", noeud), ("IE_TYPE", typ), ("IE_NAME", nom), ("BUTTON_TYPE", "Push")] + bulle(titre, valeur) + [("ON_EVENT", appui)]
    if relache: P.append(("ON_RELEASE", relache))
    COMMANDES.append((ident, noeud, titre, "ASOBO_CT_Button_Template")); X.composant(ident, ("ASOBO_CT_Button_Template", P + son(groupe, sn)), note=note)


def clapet(ident, noeud, typ, nom, titre, var, groupe, note=None, vitesse="2"):
    P = [("IN_BASE_NAME", noeud), ("IE_TYPE", typ), ("IE_NAME", nom), ("ANIM_NAME", noeud), ("VAR_NAME", "TBM960_" + var), ("VAR_SCOPE", "L:1"), ("LERP_MANUALLY", "True"), ("PROGRESS_VAR_NAME", "TBM960_%s_POSITION" % var), ("PROGRESS_PER_SECOND", vitesse)] + bulle(titre, False)
    COMMANDES.append((ident, noeud, titre, "ASOBO_CT_Toggle_Interaction_Template")); X.composant(ident, ("ASOBO_CT_Toggle_Interaction_Template", P + son(groupe)), note=note)


BOUCLES = {}                                                                # nom : (frequence, formule), pour les essais


def boucle(ident, hz, code, note=None):
    BOUCLES[ident] = (hz, code); X.composant(ident, ("ASOBO_Update_Template", [("UPDATE_FREQUENCY", str(hz)), ("UPDATE_CODE", code)]), note=note)


TEMOINS = {}


def temoin(ident, noeud, code, cache=False, note=None):
    """temoin : la formule multiplie l'emissif du materiau ; cache : le noeud disparait quand elle vaut 0"""
    TEMOINS[ident] = (noeud, code); X.composant(ident, ("ASOBO_GT_Component_Visibility_And_Emissive_Template" if cache else "ASOBO_GT_Component_Emissive_Template", [("NODE_ID", noeud), ("COMPONENT_ID", "LUEUR_" + noeud), ("EMISSIVE_CODE", code)]), note=note)


# ================================================================ positions
jeu("Marche", ("OFF", "Arrêt"), ("ON", "Marche"))
jeu("Barre", ("ISOLE", "Baissée : tout est isolé"), ("NORMAL", "Relevée : normal"))
jeu("Source", ("OFF", "Coupée"), ("BATT", "Batterie"), ("GPU", "Groupe de parc"))
jeu("Generatrice", ("OFF", "Coupée"), ("MAIN", "Principale"), ("STBY", "Secours"))
jeu("Mode_Moteur", ("OFF", "Arrêt"), ("RUN", "Marche"))
jeu("Pompe", ("OFF", "Arrêt"), ("ON", "Marche"), ("AUTO", "Automatique"))
jeu("AP_Trims", ("OFF", "Tout coupé"), ("AP_OFF", "Compensateurs seuls"), ("ON", "Marche"))
jeu("Demarreur", ("OFF", "Repos"), ("ON", "Démarrer, ou abandonner"))
jeu("Phares", ("OFF", "Éteints"), ("TAXI", "Roulage"), ("LDG", "Atterrissage"))
jeu("Selecteur", ("LEFT", "Réservoir gauche"), ("RIGHT", "Réservoir droit"), ("OFF", "Fermé"))
jeu("Frein_Parc", ("RELEASED", "Desserré"), ("ON", "Serré"))
jeu("Train", ("DOWN", "Sorti"), ("UP", "Rentré"))
jeu("Volets", ("UP", "Rentrés (UP)"), ("TO", "Décollage (TO, 10°)"), ("LDG", "Atterrissage (LDG, 34°)"))
jeu("Comp_Ailerons", ("LEFT", "Vers la gauche"), ("NEUTRAL", "Repos"), ("RIGHT", "Vers la droite"))


# ================================================================ formules des automatismes
# ELEC_CMD, FEUX_CMD, SELECTEUR_CMD, MOTEUR_CMD : comptes a rebours, en dixiemes de seconde. Tant qu'ils courent, la commande du poste s'impose au simulateur ; ensuite elle le suit.
ELECTRICITE = f"""
{L('POSTE_PRET')} ! if{{ 1 {E('BARRE')} 1 {E('TRIM_AILERONS')} }}
{L('POSTE_PRET')} 100 < if{{ {L('POSTE_PRET')} 1 + {E('POSTE_PRET')} }}
{L('BARRE')} ! {L('SOURCE')} {L('GENERATRICE')} or and if{{ 0 {E('SOURCE')} 0 {E('GENERATRICE')} 10 {E('ELEC_CMD')} }}
(A:ELECTRICAL MASTER BATTERY:1, Bool) sp1 (A:ELECTRICAL GENERATOR SWITCH:1, Bool) sp2 {L('SOURCE')} sp3 {L('GENERATRICE')} sp4
l4 1 == l3 2 != and sp5
{L('ELEC_CMD')} 0 > if{{
  {L('ELEC_CMD')} 1 - {E('ELEC_CMD')}
  l3 0 > l1 != if{{ l3 0 > if{{ 1 (>K:MASTER_BATTERY_ON) }} els{{ 1 (>K:MASTER_BATTERY_OFF) }} }}
  l3 0 > (A:AVIONICS MASTER SWITCH:1, Bool) ! and if{{ 1 (>K:AVIONICS_MASTER_SET) }}
  l5 l2 != if{{ l5 if{{ 1 (>K:ALTERNATOR_ON) }} els{{ 1 (>K:ALTERNATOR_OFF) }} }}
}} els{{
  l1 l3 ! and if{{ 1 {E('BARRE')} 1 {E('SOURCE')} }}
  l1 ! l3 0 > and if{{ 0 {E('SOURCE')} }}
  l3 2 != if{{
    l2 l4 1 != and if{{ 1 {E('BARRE')} 1 {E('GENERATRICE')} }}
    l2 ! l4 1 == and if{{ 0 {E('GENERATRICE')} }}
  }}
}}
{L('SOURCE')} 2 == (A:EXTERNAL POWER AVAILABLE:1, Bool) and {L('GPU_CABLE')} 1 < {L('GPU_SORTIE')} or and sp6
(A:EXTERNAL POWER ON:1, Bool) l6 != if{{ l6 'GroupeParc'_n (>K:2:SET_EXTERNAL_POWER) }}
"""

MOTEUR = f"""
{COMB} sp1 {DEM} sp2 (A:FUELSYSTEM VALVE SWITCH:1, Bool) sp3 {NG} sp4
l2 if{{ 0 {E('ARRET_POSTE')} }}
{L('MOTEUR_CMD')} 0 > if{{
  {L('MOTEUR_CMD')} 1 - {E('MOTEUR_CMD')}
  l2 if{{ 0 (>K:STARTER1_SET) }}
  l3 if{{ 1 (>K:FUELSYSTEM_VALVE_CLOSE) }}
}} els{{
  {L('ENGINE_MODE')} if{{
    {L('COMBUSTION_AVANT')} l1 ! and l2 ! and l3 ! and {L('ARRET_POSTE')} ! and if{{ 0 {E('ENGINE_MODE')} }}
  }} els{{
    l3 {L('POSTE_PRET')} 50 < or l1 and l2 or if{{
      1 {E('ENGINE_MODE')}
      {L('AUX_BP')} ! if{{ 2 {E('AUX_BP')} }}
      {L('AP_TRIMS')} ! if{{ 2 {E('AP_TRIMS')} }}
    }}
  }}
  {L('SELECTEUR')} 2 == if{{ l2 if{{ 0 {E('SELECTEUR')} }} els{{ l3 if{{ 1 (>K:FUELSYSTEM_VALVE_CLOSE) }} }} }}
}}
l1 {E('COMBUSTION_AVANT')}
{L('AUX_BP')} 1 == {L('AUX_BP')} 2 == l4 52 < l1 and l2 or and or sp5
(A:FUELSYSTEM PUMP SWITCH:1, Bool) l5 != if{{ l5 1 (>K:2:FUELSYSTEM_PUMP_SET) }}
"""

CARBURANT = f"""
(A:FUELSYSTEM JUNCTION SETTING:1, number) sp1 {L('SELECTEUR')} sp2 (A:FUELSYSTEM TANK QUANTITY:1, gallons) sp3 (A:FUELSYSTEM TANK QUANTITY:2, gallons) sp4
{L('POSTE_PRET')} 50 >= {L('POSTE_PRET')} 60 < and l1 1 == and l2 2 < and if{{ 5 {E('SELECTEUR_CMD')} }}
{L('SELECTEUR_CMD')} 0 > if{{
  {L('SELECTEUR_CMD')} 1 - {E('SELECTEUR_CMD')}
  l2 2 < l1 l2 2 + != and if{{ l2 2 + 1 (>K:2:FUELSYSTEM_JUNCTION_SET) }}
}} els{{
  l1 2 == l2 1 == and if{{ 0 {E('SELECTEUR')} }}
  l1 3 == l2 0 == and if{{ 1 {E('SELECTEUR')} }}
}}
{L('FUEL_MAN')} ! l2 2 < and {COMB} and {ALIM} and if{{
  {L('FUEL_T')} 0.1 + {E('FUEL_T')}
  {L('FUEL_T')} {SOL} if{{ 75 }} els{{ 300 }} >= l2 if{{ l4 }} els{{ l3 }} 0.5 < or l2 if{{ l3 }} els{{ l4 }} 1 > and if{{
    l2 ! {E('SELECTEUR')} 5 {E('SELECTEUR_CMD')} 0 {E('FUEL_T')}
  }}
}}
"""

FEUX = f"""
{ALIM} sp7 (A:LIGHT TAXI:'CircuitPhareTrain'_n, Bool) sp2 (A:LIGHT LANDING:'CircuitAtterrissage'_n, Bool) sp3 (A:LIGHT NAV:'CircuitNavigation'_n, Bool) sp4 (A:LIGHT STROBE:'CircuitEclats'_n, Bool) sp5
{L('PHARES')} sp1
l7 {L('ALIM_AVANT')} ! and {L('POSTE_PRET')} 50 >= and if{{ 10 {E('FEUX_CMD')} }}
l7 {E('ALIM_AVANT')}
{L('FEUX_CMD')} 0 > if{{
  {L('FEUX_CMD')} 1 - {E('FEUX_CMD')}
  l1 2 == l3 != if{{ l1 2 == (>L:1:TBM960_PHARE_ATTERRISSAGE) 'CircuitAtterrissage'_n l1 2 == (>K:2:LANDING_LIGHTS_SET) }}
  l1 0 > l2 != if{{ 'CircuitPhareTrain'_n l1 0 > (>K:2:TAXI_LIGHTS_SET) }}
  {L('NAV')} l4 != if{{ 'CircuitNavigation'_n {L('NAV')} (>K:2:NAV_LIGHTS_SET) }}
  {L('ECLATS')} l5 != if{{ 'CircuitEclats'_n {L('ECLATS')} (>K:2:STROBES_SET) }}
}} els{{
  l7 if{{
    l3 if{{ 2 }} els{{ l2 if{{ 1 }} els{{ 0 }} }} s6 l1 != if{{ l6 {E('PHARES')} }}
    l4 {L('NAV')} != if{{ l4 {E('NAV')} }}
    l5 {L('ECLATS')} != if{{ l5 {E('ECLATS')} }}
  }}
}}
l7 {L('LUM_CABINE')} and (A:LIGHT RECOGNITION:'CircuitCabine'_n, Bool) ! and if{{ 'CircuitCabine'_n 1 (>K:2:RECOGNITION_LIGHTS_SET) }}
l7 {L('LUM_ACCES')} and (A:LIGHT LOGO:'CircuitCoffre'_n, Bool) ! and if{{ 'CircuitCoffre'_n 1 (>K:2:LOGO_LIGHTS_SET) }}
"""

LENT = f"""
{ALIM} (A:TURB ENG IGNITION SWITCH EX1:1, Enum) ! and if{{ 1 (>K:TURBINE_IGNITION_SWITCH_SET1) }}
(A:AMBIENT LIGHT SENSOR, Number) s0 1 < (E:TIME OF DAY, enum) 1 == and if{{ 5000 sp0 }}
l0 0.000075 * 0.0032 max 1 min {L('LUM_ECRANS')} - 0.4 * {L('LUM_ECRANS')} + {E('LUM_ECRANS')}
l0 0.000085 * 0.0154 max {L('LUM_PANNEAU')} 50 / 1 + * 1 min {E('LUM_VOYANTS')}
"""

TRAIN = f"""
(A:GEAR CENTER POSITION, percent) sp1 (A:GEAR LEFT POSITION, percent) sp2 (A:GEAR RIGHT POSITION, percent) sp3
l1 99 > l2 99 > and l3 99 > and sp5 l1 1 < l2 1 < and l3 1 < and sp6
(A:GEAR HANDLE POSITION, Bool) if{{ l5 }} els{{ l6 }} if{{ 0 {E('TRAIN_T')} }} els{{ {L('TRAIN_T')} 0.1 + 99 min {E('TRAIN_T')} }}
l5 l6 or ! {E('TRAIN_MOUVEMENT')}
"""

TRIMS = f"""
{L('POSTE_PRET')} 0 > {L('AP_TRIMS')} 0 > and {ALIM} and {L('TRIM_BLOQUE')} ! and if{{
  {L('TRIM_PROFONDEUR')} if{{ (A:ELEVATOR TRIM PCT, position 16k) {L('TRIM_PROFONDEUR')} 82 * + -16383 max 16383 min (>K:ELEVATOR_TRIM_SET) }}
  {L('TRIM_DIRECTION')} if{{ (A:RUDDER TRIM PCT, position 16k) {L('TRIM_DIRECTION')} 121 * + -16383 max 16383 min (>K:RUDDER_TRIM_SET_EX1) }}
  {L('TRIM_AILERONS')} 1 - s0 if{{ (A:AILERON TRIM PCT, position 16k) l0 123 * + -16383 max 16383 min (>K:AILERON_TRIM_SET_EX1) }}
}}
"""

FREINS = f"""
{L('FREIN_SOURIS')} {L('FREIN_SOURIS_POS')} 0 > or if{{
  {L('FREIN_SOURIS')} if{{ {L('FREIN_SOURIS_POS')} 0.1 + 1 min }} els{{ 0 }} s0 {E('FREIN_SOURIS_POS')}
  l0 32766 * 16383 - sp1 l1 (>K:AXIS_LEFT_BRAKE_SET) l1 (>K:AXIS_RIGHT_BRAKE_SET)
}}
"""


def masque(L_): return "\n".join("%s if{ l0 %d + sp0 }" % (c, 1 << i) for i, c in enumerate(L_))


COUPLE, IAS, HAUT, MAN, VOL, PORTE = "(A:ENG TORQUE:1, foot pounds) 24.42 /", "(A:AIRSPEED INDICATED, knots)", "(A:PLANE ALT ABOVE GROUND MINUS CG, feet)", "(A:GENERAL ENG THROTTLE LEVER POSITION:1, percent)", "(A:FLAPS HANDLE INDEX, number)", "(A:INTERACTIVE POINT OPEN:'%s'_n, Percent) 1 >"
# l5 au sol, l6 train manquant, l7 couple
ROUGES = [
    "(A:STALL WARNING, Bool) l5 ! and",
    f"{IAS} 268 >",
    f"l6 {HAUT} 800 < and",
    "l5 (A:BRAKE PARKING POSITION, Bool) and l7 30 > and",
    "l5 l7 50 > and (A:GROUND VELOCITY, knots) 25 > and (A:BRAKE LEFT POSITION EX1, percent) (A:BRAKE RIGHT POSITION EX1, percent) max 15 > and",
    f"l5 ! {COMB} ! and",
    "l7 118 >",
    f"(A:TURB ENG ITT:1, celsius) {DEM} if{{ 1000 }} els{{ 900 }} >",
    "(A:PROP RPM:1, rpm) 2100 >=",
    f"{COMB} {NG} 58 > and (A:GENERAL ENG OIL PRESSURE:1, psi) 40 < and",
    f"{L('TRAIN_T')} 15 >",
    " ".join(PORTE % p for p in ("PorteCabine", "PortePilote", "IssueSecours")) + " or or",
    "(A:FUELSYSTEM VALVE SWITCH:1, Bool) !",
    "(A:BRAKE PARKING POSITION, Bool)",
]
AMBRES = [
    f"l6 {HAUT} 800 >= and",
    f"{VOL} 1.5 > {IAS} 124 > and {VOL} 0.5 > {IAS} 180 > and or",
    f"l5 l7 50 > and (A:GROUND VELOCITY, knots) 110 < and {VOL} 1 - abs 0.3 > and",
    "(A:FUELSYSTEM TANK QUANTITY:1, gallons) (A:FUELSYSTEM TANK QUANTITY:2, gallons) min 9 <=",
    "(A:ELECTRICAL GENERATOR VOLTAGE:1, volts) 20 < (A:ELECTRICAL GENERATOR SWITCH:1, Bool) ! or",      # ACTIVE reste a 1 interrupteur coupe et moteur arrete [mesure dans le jeu]
    "(A:ELECTRICAL MASTER BATTERY:1, Bool) !",
    PORTE % "CoffreAvant",
    "(A:FUELSYSTEM PUMP ACTIVE:1, Bool)",
    "(A:TURB ENG IS IGNITING:1, Bool)",
]
ALARMES = f"""
0 sp0 {SOL} sp5 {COUPLE} sp7
l5 ! (A:GEAR CENTER POSITION, percent) (A:GEAR LEFT POSITION, percent) min (A:GEAR RIGHT POSITION, percent) min 99 < and {VOL} 1.5 > {MAN} 15 < l7 12 < or (A:VERTICAL SPEED, feet per minute) 200 < and or and sp6
{masque(ROUGES)}
l0 {E('ROUGES')}
l0 {L('ROUGES_VUS')} & {E('ROUGES_VUS')}
0 sp0
{masque(AMBRES)}
l0 {E('AMBRES')}
l0 {L('AMBRES_VUS')} & {E('AMBRES_VUS')}
"""


# ================================================================ fichier
def fichier():
    X.l.clear(); X.d = 0
    X.t('<?xml version="1.0" encoding="utf-8"?>'); X.ouvre("ModelInfo", guid=GUID, version="1.1")
    X.ouvre("LODS")
    for m, f in NIVEAUX: X.t('<LOD minSize="%s" ModelFile="%s"/>' % (m if float(m) else "0", f))
    X.ferme("LODS")
    X.ouvre("CompileBehaviors", version="2")
    for i in ("Asobo_EX1\\Index.xml", "Asobo_EX1\\DefaultConfig.xml", "ASOBO_EX1\\InteriorDefs.xml"): X.t('<Include ModelBehaviorFile="%s"/>' % i)
    X.note("TBM 960 : commandes du poste de pilotage. Position de chaque commande dans une variable L:1:TBM960_..., ordres au simulateur dans les automatismes de la fin du fichier")
    positions()
    X.note("Réglages communs des interactions, à charger avant les gabarits de clic")
    X.ouvre("Component", ID="CONFIG"); X.ouvre("Parameters", Type="Override"); X.t('<UseParametersFn Name="ASOBO_Configure_Global_Parameters"/>'); X.ferme("Parameters"); X.ferme("Component")

    SW, LV, KN = "ASOBO_CT_Switch_Template", "ASOBO_CT_Lever_Template", "ASOBO_CT_Knob_Template"
    # ------------------------------------------------ pilotage
    X.note("================ Commandes de vol ================")
    X.composant("VOLANTS", ("ASOBO_IT_HANDLING_Single_Yoke_Template", [("NODE_ID", "POSTE_COLONNE_VOLANT_G"), ("PART_ID", "HANDLING_YOKE"), ("ANIM_NAME_YOKE_X", "POSTE_VOLANT_ROULIS"), ("ANIM_NAME_YOKE_Y", "POSTE_VOLANT_TANGAGE")]),
                note="Volants : les deux ensemble, 0 = à gauche ou poussé, 100 = à droite ou tiré. Ils suivent le manche du joueur")
    for c, qui in (("G", "du pilote"), ("D", "de la place droite")):
        v, m = "VOLANT_%s_MASQUE" % c, "POSTE_MASQUE_VOLANT_" + c; titre = "Volant %s : masquer ou montrer" % qui; COMMANDES.append(("MASQUE_VOLANT_" + c, m, titre, "ASOBO_CT_Simple_Interaction_Template"))
        X.composant("MASQUE_VOLANT_" + c, ("ASOBO_CT_Simple_Interaction_Template", [("IN_BASE_NAME", m), ("IE_TYPE", "HANDLING"), ("IE_NAME", "MASQUE_VOLANT_" + c)] + bulle(titre, False) + [("ON_EVENT", f"{L(v)} ! {E(v)}")]), note="Clic sur le collier du volant, à la planche : le volant disparaît ou revient. Il cache la poignée du frein de parc" if c == "G" else None)
        X.composant("VOLANT_%s_VISIBLE" % c, ("ASOBO_GT_Component_Visibility_Template", [("NODE_ID", "POSTE_COLONNE_VOLANT_" + c), ("COMPONENT_ID", "VISIBLE_POSTE_COLONNE_VOLANT_" + c), ("VISIBILITY_CODE", f"{L(v)} !")]))
    X.composant("PALONNIERS", ("ASOBO_IT_HANDLING_Rudder_Pedals_Template", [("NODE_ID_LEFT", "POSTE_PALONNIER_GG"), ("NODE_ID_RIGHT", "POSTE_PALONNIER_GD"), ("PART_ID", "HANDLING_RUDDER_PEDALS"), ("ANIM_NAME", "POSTE_PALONNIER"), ("USE_BRAKES", "True"), ("DIFFERENTIATE_BRAKE_ANIM_L_R", "True"),
                ("DONT_BRAKE_ON_PARKINGBRAKE", "True"), ("BRAKE_ANIM_NAME_L", "POSTE_FREIN_G"), ("BRAKE_ANIM_NAME_R", "POSTE_FREIN_D")]), note="Palonniers des deux places et bascule des pédales au freinage ; le frein de parc ne les fait pas bouger")
    for n, t in (("GG", "gauche"), ("GD", "droite"), ("DG", "gauche"), ("DD", "droite")):
        ident = "FREIN_SOURIS_" + n; COMMANDES.append((ident, "POSTE_PEDALE_" + n, "Freins : maintenir le clic", "ASOBO_CT_Simple_Interaction_Template"))
        X.composant(ident, ("ASOBO_CT_Simple_Interaction_Template", [("IN_BASE_NAME", "POSTE_PEDALE_" + n), ("IE_TYPE", "HANDLING"), ("IE_NAME", "FREINS_" + n)] + bulle("Freins : maintenir le clic", False) + [("ON_EVENT", "1 " + E("FREIN_SOURIS")), ("ON_RELEASE", "0 " + E("FREIN_SOURIS"))]),
                    note="Freins à la souris : clic maintenu sur une pédale, les deux roues freinent ensemble" if n == "GG" else None)
    boucle("FREINS_SOURIS", 15, FREINS, "Montée en 0,7 s, relâchés dès que le clic cesse ; rien n'est envoyé quand la souris ne freine pas")
    for c, t in (("G", "pilote"), ("D", "place droite")):
        n = "POSTE_TRIM_VOLANT_" + c; ident = "COMPENSATEURS_VOLANT_" + c; COMMANDES.append((ident, n, "Compensateurs", "ASOBO_CT_Joystick_Template"))
        X.composant(ident, ("ASOBO_CT_Joystick_Template", [("IN_BASE_NAME", n), ("NODE_ID", n), ("PART_ID", n), ("IE_TYPE", "HANDLING"), ("IE_NAME", "COMPENSATEURS_" + c), ("ANIM_NAME_L_R", n + "_X"), ("ANIM_NAME_DN_UP", n + "_Y")] + bulle("Compensateurs profondeur et direction", False)
                    + [("POS_NEUTRAL_CODE", f"0 {E('TRIM_PROFONDEUR')} 0 {E('TRIM_DIRECTION')}"), ("POS_UP_CODE", f"-1 {E('TRIM_PROFONDEUR')} 0 {E('TRIM_DIRECTION')}"), ("POS_DN_CODE", f"1 {E('TRIM_PROFONDEUR')} 0 {E('TRIM_DIRECTION')}"),
                       ("POS_L_CODE", f"-1 {E('TRIM_DIRECTION')} 0 {E('TRIM_PROFONDEUR')}"), ("POS_R_CODE", f"1 {E('TRIM_DIRECTION')} 0 {E('TRIM_PROFONDEUR')}")]),
                    note="Manipulateur du volant : vers l'avant pique, vers l'arrière cabre, à gauche et à droite la direction" if c == "G" else None)
        bouton("DISC_VOLANT_" + c, "POSTE_DISC_VOLANT_" + c, "AUTOPILOT", "AP_TRIM_DISC_" + c, "AP/TRIM DISC", f"1 {E('TRIM_BLOQUE')} (>K:AUTOPILOT_OFF)", f"0 {E('TRIM_BLOQUE')}", groupe="CONTROLS", note="Bouton rouge : débranche le pilote automatique et arrête les compensateurs tant qu'il est tenu" if c == "G" else None)
    X.composant("COMPENSATEUR_PROFONDEUR", ("ASOBO_CT_Wheel_Template", [("IN_BASE_NAME", "POSTE_COMP_PROFONDEUR"), ("IE_TYPE", "HANDLING"), ("IE_NAME", "ELEVATOR_TRIM")] + bulle("Compensateur de profondeur") + [("GET_SETTINGS_CONFIG", "ASOBO_Elevator_Trim_Settings_Config"), ("GET_TRIM_DEGREES_MIN", "-15"), ("GET_TRIM_DEGREES_MAX", "15"),
                ("DEGREE_INCREMENT_PER_INC_DEC_EVENT", "0.2"), ("INTERACTION_REPEAT_TIME", "0.1"), ("AXIS", "Y"), ("INVERT_DRAG_SCALAR", "True"), ("MR_INVERT_MOUSE_DRAG_INTERACTION", "True")] + son("PEDESTAL")),
                note="Molette de profondeur : la rouler vers l'avant (glisser vers le haut, ou roulette de la souris vers l'avant) fait piquer. Sans INVERT_DRAG_SCALAR ni MR_INVERT_MOUSE_DRAG_INTERACTION, ce serait le contraire")
    COMMANDES.append(("COMPENSATEUR_PROFONDEUR", "POSTE_COMP_PROFONDEUR", "Compensateur de profondeur", "ASOBO_CT_Wheel_Template"))
    etats("COMPENSATEUR_AILERONS", SW, "POSTE_COMP_AILERONS", "HANDLING", "AILERON_TRIM_SWITCH", "Compensateur des ailerons", "Comp_Ailerons", "TRIM_AILERONS", None, "PEDESTAL",
          plus=[("AXIS", "X"), ("POS_LEFT_MOMENTARY_RELEASE_TARGET", "NEUTRAL"), ("POS_RIGHT_MOMENTARY_RELEASE_TARGET", "NEUTRAL")], note="Basculeur des ailerons, à rappel au centre")
    boucle("COMPENSATEURS", 20, TRIMS, "Compensateurs électriques : 1,5° par seconde en profondeur et aux ailerons, 2° à la direction. Il faut du courant et AP/TRIMS sur ON ou AP OFF")

    # ------------------------------------------------ pylone et planche
    X.note("================ Pylône ================")
    P = [("IN_BASE_NAME", "POSTE_GAZ"), ("IE_TYPE", "ENGINE"), ("IE_NAME", "THROTTLE_1")] + bulle("Manette des gaz") + [("GET_SETTINGS_CONFIG", "ASOBO_Throttle_With_Reverser_Settings_Config_Parameters"), ("THROTTLE_MIN_VALUE_16K", "-4096"), ("HAS_IDLE_GATE", "True"), ("IDLE_ANIM_PERCENT", "64.1"), ("IDLE_GATE_DIRECTION", "Both"),
         ("FORWARD_INC_DEC_TO_IE", "False"), ("ON_INCREASE", CRAN % ("<", "+", "min", ">", "Inc")), ("ON_DECREASE", CRAN % (">", "-", "max", "<", "Dec"))]
    COMMANDES.append(("MANETTE", "POSTE_GAZ", "Manette des gaz", LV)); X.composant("MANETTE", (LV, P + son("PEDESTAL")), note="Manette : cran au ralenti (20 % de la course), pour la souris et la roulette ; relâcher puis reprendre une demi-seconde après pour passer en inversion. Elle suit l'axe du joueur et ne lui renvoie rien")
    X.composant("GACHETTE", ("ASOBO_GT_Anim_Template", [("ANIM_NAME", "POSTE_GACHETTE"), ("ANIM_CODE", f"{MAN} -1 < 100 *"), ("ANIM_LAG", "400")]), note="La gâchette de la manette se lève en dessous du ralenti")
    P = [("IN_BASE_NAME", "POSTE_VOLETS"), ("IE_TYPE", "HANDLING"), ("IE_NAME", "FLAPS")] + bulle("Volets") + [("GET_SETTINGS", "TBM960_Positions_Volets"), ("GET_SETTINGS_CONFIG", "ASOBO_Flaps_States_Settings_Config"), ("INVERT_DRAG_SCALAR", "True")]
    COMMANDES.append(("VOLETS", "POSTE_VOLETS", "Volets", LV)); X.composant("VOLETS", (LV, P + son("PEDESTAL")), note="Volets : trois crans. Roulette de la souris vers l'avant, levier vers l'avant : rentrés")
    etats("SELECTEUR_CARBURANT", KN, "POSTE_SELECTEUR", "FUEL", "SELECTOR", "Sélecteur de carburant", "Selecteur", "SELECTEUR", [f"5 {E('SELECTEUR_CMD')} 0 {E('FUEL_T')} {HEURE} {E('SELECTEUR_HEURE')} {ROUVRE}"] * 2 + [f"{HEURE} {L('SELECTEUR_HEURE')} - abs 1.5 < if{{ 1 {E('SELECTEUR')} }} els{{ 1 {E('ARRET_POSTE')} }}"], "PEDESTAL",
          note="Sélecteur : gauche, droite, fermé. Sur FUEL SEL AUTO il change tout seul de réservoir. OFF n'est accepté qu'une seconde et demie après le dernier changement : un cran de roulette de trop ne coupe pas le moteur")
    clapet("GND_FEATHER_GARDE", "POSTE_GND_FEATHER_GARDE", "ENGINE", "GND_FEATHER_GARDE", "Cache de GND FEATHER", "GND_FEATHER_GARDE", "PEDESTAL")
    bouton("GND_FEATHER", "POSTE_GND_FEATHER", "ENGINE", "GND_FEATHER", "Drapeau au sol (GND FEATHER)", f"{L('GND_FEATHER_DEMANDE')} ! {E('GND_FEATHER_DEMANDE')}", valeur=f"{L('GND_FEATHER_DEMANDE')} if{{ 'Demandé' }} els{{ 'Non' }}", groupe="PEDESTAL",
           note="Drapeau au sol : demande lue par la pièce TBM960_Helice, avion au sol et ralenti depuis 5 s")

    X.note("================ Train, frein de parc ================")
    P = [("IN_BASE_NAME", "POSTE_TRAIN"), ("IE_TYPE", "LANDING"), ("IE_NAME", "GEAR")] + bulle("Train d’atterrissage") + [("GET_SETTINGS", "TBM960_Positions_Train"), ("GET_SETTINGS_CONFIG", "ASOBO_Gears_Settings_Config"), ("USE_SIMPLE_TOGGLE_INTERACTION", "True")]
    COMMANDES.append(("TRAIN", "POSTE_TRAIN", "Train", LV)); X.composant("TRAIN", (LV, P + son("PANEL")), note="Levier de train : un clic. Avion au sol, le simulateur garde le train sorti (gear_locked_on_ground)")
    P = [("IN_BASE_NAME", "POSTE_FREIN_PARC"), ("IE_TYPE", "LANDING"), ("IE_NAME", "PARKING_BRAKE")] + bulle("Frein de parc") + [("GET_SETTINGS", "TBM960_Positions_Frein_Parc"), ("GET_SETTINGS_CONFIG", "ASOBO_Parking_Brake_Settings_Config")]
    COMMANDES.append(("FREIN_PARC", "POSTE_FREIN_PARC", "Frein de parc", KN)); X.composant("FREIN_PARC", (KN, P + son("PANEL")), note="Frein de parc : un clic")
    bouton("CHECK_DOWN", "POSTE_CHECK_DOWN", "LANDING", "CHECK_DOWN", "Contrôle du train sorti (CHECK DOWN)", "1 " + E("CHECK_DOWN"), "0 " + E("CHECK_DOWN"), groupe="PANEL", note="Tenus : les vertes des jambes verrouillées scintillent (CHECK DOWN), tous les voyants du train clignotent (LIGHT TEST)")
    bouton("LIGHT_TEST", "POSTE_LIGHT_TEST", "LANDING", "LIGHT_TEST", "Essai des voyants du train (LIGHT TEST)", "1 " + E("LIGHT_TEST"), "0 " + E("LIGHT_TEST"), groupe="PANEL")
    boucle("TRAIN_SURVEILLANCE", 10, TRAIN, "Durée du désaccord entre le levier et les jambes, en secondes")
    base = f"{ALIM} {L('LUM_VOYANTS')} *"; clig = f"{HEURE} 1 % 0.5 <"
    for n, v in (("N", "CENTER"), ("L", "LEFT"), ("R", "RIGHT")):
        temoin("VERTE_" + n, "POSTE_VERT_" + n, f"{L('LIGHT_TEST')} if{{ {clig} }} els{{ (A:GEAR {v} POSITION, percent) 99 > {L('CHECK_DOWN')} ! {HEURE} 0.125 % 0.0625 < or and {L('TEST_VOYANTS')} or }} {base} *", note="Trois vertes : une par jambe sortie et verrouillée" if n == "N" else None)
    temoin("GEAR_UNSAFE", "POSTE_GEAR_UNSAFE", f"{L('LIGHT_TEST')} if{{ {clig} }} els{{ {L('TRAIN_T')} 15 >= {L('TEST_VOYANTS')} or }} {base} *", note="GEAR UNSAFE : le train ne suit pas le levier depuis 15 s")
    temoin("LEVIER_TRAIN", "POSTE_TRAIN", f"{L('LIGHT_TEST')} {L('TRAIN_MOUVEMENT')} or if{{ {clig} }} els{{ {L('TEST_VOYANTS')} }} {base} *", note="Bague du levier : clignote pendant la manoeuvre")

    # ------------------------------------------------ plafond
    X.note("================ Plafond : électricité ================")
    etats("BARRE_SECOURS", LV, "POSTE_BARRE_SECOURS", "SAFETY", "CRASH_LEVER", "Barre de coupure (crash lever)", "Barre", "BARRE", ["10 " + E("ELEC_CMD"), None], "OVERHEAD", note="Barre jaune : baissée, elle ramène SOURCE et GENERATOR sur OFF")
    etats("SOURCE", SW, "POSTE_SOURCE", "ELECTRICAL", "SOURCE", "SOURCE : batterie, groupe de parc", "Source", "SOURCE", "10 " + E("ELEC_CMD"), "OVERHEAD", note="SOURCE : sur GPU, batterie et groupe de parc ensemble, génératrice débranchée")
    etats("GENERATRICE", SW, "POSTE_GENERATRICE", "ELECTRICAL", "GENERATOR", "GENERATOR : génératrice", "Generatrice", "GENERATRICE", "10 " + E("ELEC_CMD"), "OVERHEAD", note="GENERATOR : la génératrice de secours n'est pas simulée, ST-BY débranche la principale sans la remplacer")
    bouton("RESET_MAIN", "POSTE_RESET_MAIN", "ELECTRICAL", "RESET_MAIN", "Réarmement de la génératrice principale", "10 " + E("ELEC_CMD"))
    bouton("RESET_STBY", "POSTE_RESET_STBY", "ELECTRICAL", "RESET_STBY", "Réarmement de la génératrice de secours", "")

    X.note("================ Plafond : moteur et carburant ================")
    clapet("CAPOT_MOTEUR", "POSTE_CAPOT_MOTEUR", "ENGINE", "CAPOT_ENGINE_MODE", "Cache de ENGINE MODE", "CAPOT_MOTEUR", "OVERHEAD", note="Cache rouge, à lever avant de toucher à ENGINE MODE")
    etats("ENGINE_MODE", SW, "POSTE_MODE_MOTEUR", "ENGINE", "MODE", "ENGINE MODE", "Mode_Moteur", "ENGINE_MODE", [f"20 {E('MOTEUR_CMD')} 1 {E('ARRET_POSTE')}", f"0 {E('MOTEUR_CMD')}"], "OVERHEAD", note="ENGINE MODE : OFF ferme le carburant et arrête le moteur, RUN autorise le démarrage")
    etats("DEMARREUR", SW, "POSTE_DEMARREUR", "ENGINE", "STARTER", "STARTER : démarrer, ou abandonner", "Demarreur", "STARTER", [None, DEPART], "OVERHEAD", plus=[("POS_ON_MOMENTARY_RELEASE_TARGET", "OFF")], note="STARTER, à rappel : lance le démarreur ; un second appui abandonne. Le carburant est dosé par la pièce TBM960_Helice")
    bouton("ALLUMAGE", "POSTE_ALLUMAGE", "ENGINE", "IGNITION", "IGNITION", "(A:TURB ENG IGNITION SWITCH EX1:1, Enum) 2 == if{ 1 } els{ 2 } (>K:TURBINE_IGNITION_SWITCH_SET1)", valeur="(A:TURB ENG IGNITION SWITCH EX1:1, Enum) 2 == if{ 'Continu (ON)' } els{ 'Automatique (AUTO)' }")
    etats("AUX_BP", SW, "POSTE_AUX_BP", "FUEL", "AUX_BP", "AUX BP : pompe auxiliaire", "Pompe", "AUX_BP", None, "OVERHEAD", note="Pompe auxiliaire : sur AUTO, elle tourne pendant le démarrage")
    bouton("FUEL_SEL", "POSTE_FUEL_SEL", "FUEL", "FUEL_SEL", "FUEL SEL : changement de réservoir", f"{L('FUEL_MAN')} ! {E('FUEL_MAN')} 0 {E('FUEL_T')}", valeur=f"{L('FUEL_MAN')} if{{ 'Manuel (MAN)' }} els{{ 'Automatique (AUTO)' }}", note="Changement automatique : toutes les 75 s au sol, toutes les 5 min en vol")
    bouton("SHIFT", "POSTE_SHIFT", "FUEL", "SHIFT", "SHIFT : passer à l’autre réservoir", f"{ALIM} {L('SELECTEUR')} 2 < and if{{ {L('SELECTEUR')} ! {E('SELECTEUR')} 5 {E('SELECTEUR_CMD')} 0 {E('FUEL_T')} }}")
    etats("AP_TRIMS", SW, "POSTE_AP_TRIMS", "AUTOPILOT", "AP_TRIMS", "AP/TRIMS", "AP_Trims", "AP_TRIMS", ["(>K:AUTOPILOT_OFF)", "(>K:AUTOPILOT_OFF)", None], "OVERHEAD", note="AP/TRIMS : OFF coupe les compensateurs électriques, la molette marche toujours")

    X.note("================ Plafond : éclairage ================")
    etats("FEUX_EXT", KN, "POSTE_FEUX_EXT", "LIGHTING", "EXT_LIGHTS", "Phares", "Phares", "PHARES", "10 " + E("FEUX_CMD"), "OVERHEAD", anim=(0, 45, 100), note="Phares : OFF, TAXI, LDG")
    etats("FEUX_NAV", SW, "POSTE_NAV", "LIGHTING", "NAV", "Feux de navigation", "Marche", "NAV", "10 " + E("FEUX_CMD"), "OVERHEAD")
    etats("FEUX_ECLATS", SW, "POSTE_ECLATS", "LIGHTING", "STROBE", "Feux à éclats", "Marche", "ECLATS", "10 " + E("FEUX_CMD"), "OVERHEAD")
    etats("FEUX_PULSE", SW, "POSTE_PULSE", "LIGHTING", "PULSE", "PULSE", "Marche", "PULSE", None, "OVERHEAD", note="PULSE : l'interrupteur bouge, les phares ne battent pas (les deux ailes ont un seul circuit)")
    etats("LUM_CABINE", SW, "POSTE_LUM_CABINE", "LIGHTING", "CABIN", "Éclairage de cabine", "Marche", "LUM_CABINE", [f"'CircuitCabine'_n (L:1:TBM960_ECLAIRAGE_CABINE, Bool) (>K:2:RECOGNITION_LIGHTS_SET)", None], "OVERHEAD", note="CABIN et ACCESS : sur ON, lampes allumées ; sur OFF, elles suivent les portes comme avant")
    etats("LUM_ACCES", SW, "POSTE_LUM_ACCES", "LIGHTING", "ACCESS", "Éclairage du coffre avant (ACCESS)", "Marche", "LUM_ACCES", [f"'CircuitCoffre'_n (L:1:TBM960_ECLAIRAGE_COFFRE, Bool) (>K:2:LOGO_LIGHTS_SET)", None], "OVERHEAD")
    P = [("IN_BASE_NAME", "POSTE_LUM_PANNEAU"), ("IE_TYPE", "LIGHTING"), ("IE_NAME", "PANEL")] + bulle("Éclairage de la planche") + [("VAR_TYPE", "L:1"), ("VAR_NAME", "TBM960_LUM_PANNEAU"), ("IE_INCREMENT", "5")]
    COMMANDES.append(("LUM_PANNEAU", "POSTE_LUM_PANNEAU", "Éclairage de la planche", "ASOBO_CT_Knob_Finite_Template")); X.composant("LUM_PANNEAU", ("ASOBO_CT_Knob_Finite_Template", P + son("OVERHEAD")), note="PANEL : règle les voyants de nuit ; l'éclairage des inscriptions n'est pas modélisé")
    bouton("TEST", "POSTE_TEST", "SAFETY", "TEST", "Essai des voyants (TEST)", "1 " + E("TEST_VOYANTS"), "0 " + E("TEST_VOYANTS"))

    # ------------------------------------------------ temoins du plafond et alarmes
    X.note("================ Voyants ================")
    temoin("LEGENDE_ALLUMAGE_AUTO", "POSTE_ALLUMAGE_AUTO", f"(A:TURB ENG IGNITION SWITCH EX1:1, Enum) 1 == {L('TEST_VOYANTS')} or {base} *", cache=True, note="Légendes lumineuses des boutons : invisibles éteintes")
    temoin("LEGENDE_ALLUMAGE_ON", "POSTE_ALLUMAGE_ON", f"(A:TURB ENG IGNITION SWITCH EX1:1, Enum) 2 == {L('TEST_VOYANTS')} or {base} *", cache=True)
    temoin("LEGENDE_FUEL_AUTO", "POSTE_FUEL_SEL_AUTO", f"{L('FUEL_MAN')} ! {L('TEST_VOYANTS')} or {base} *", cache=True)
    temoin("LEGENDE_FUEL_MAN", "POSTE_FUEL_SEL_MAN", f"{L('FUEL_MAN')} {L('TEST_VOYANTS')} or {base} *", cache=True)
    temoin("LEGENDE_GND_FEATHER", "POSTE_GND_FEATHER_ON", f"{L('GND_FEATHER_DEMANDE')} (A:PROP FEATHER SWITCH:1, Bool) or {L('TEST_VOYANTS')} or {base} *", cache=True)
    bouton("MASTER_WARNING", "POSTE_ALARME", "SAFETY", "MASTER_WARNING", "WARNING : alarme rouge", f"{L('ROUGES')} {E('ROUGES_VUS')}", groupe="PANEL", note="WARNING clignote et CAUTION s'allume à chaque alarme nouvelle ; un appui les éteint")
    bouton("MASTER_CAUTION", "POSTE_PRUDENCE", "SAFETY", "MASTER_CAUTION", "CAUTION : alerte ambre", f"{L('AMBRES')} {E('AMBRES_VUS')}", groupe="PANEL")
    boucle("ALARMES", 5, ALARMES, "Alarmes en cours, une par bit : même choix que les écrans TBM960_Ecran, sans leurs délais")
    temoin("LUEUR_WARNING", "POSTE_ALARME", f"{L('ROUGES')} {L('ROUGES_VUS')} != {HEURE} 0.5 % 0.25 < and {L('TEST_VOYANTS')} or {base} *")
    temoin("LUEUR_CAUTION", "POSTE_PRUDENCE", f"{L('AMBRES')} {L('AMBRES_VUS')} != {L('TEST_VOYANTS')} or {base} *")

    X.note("================ Écrans et pare-soleil ================")
    for c in "GCD": temoin("ECRAN_" + c, "TBM960_ECRAN_" + c, f"{ECRANS} {L('LUM_ECRANS')} *", note="Écrans : noirs hors tension, moins lumineux la nuit. L'image vient de panel/panel.cfg" if c == "G" else None)
    for c in "GD": clapet("PARE_SOLEIL_" + c, "POSTE_PARE_SOLEIL_" + c, "AIRFRAME", "PARE_SOLEIL_" + c, "Pare-soleil", "PARE_SOLEIL_" + c, "CONTROLS", vitesse="1", note="Pare-soleil : relevés au départ, un clic les abaisse" if c == "G" else None)

    X.note("""================ Automatismes ================
		     Une commande déplacée impose sa position au simulateur pendant une seconde ; ensuite c'est elle qui suit le simulateur (clavier, Ctrl+E, manette de jeu)""")
    boucle("AUTO_ELECTRICITE", 10, ELECTRICITE, "Batterie, génératrice, groupe de parc, barre de coupure. SOURCE allume aussi l'avionique : le TBM n'a pas d'interrupteur pour elle")
    boucle("AUTO_MOTEUR", 10, MOTEUR, "ENGINE MODE, coupure du carburant, pompe auxiliaire. Un démarrage par Ctrl+E met ENGINE MODE sur RUN, AUX BP sur AUTO et AP/TRIMS sur ON")
    boucle("AUTO_CARBURANT", 10, CARBURANT, "Sélecteur : positions 0 gauche, 1 droite, 2 fermé ; options 2 et 3 du raccord Selecteur de flight_model.cfg. Cinq secondes après le chargement, le raccord quitte l'option 1 (les deux) pour suivre la poignée")
    boucle("AUTO_FEUX", 10, FEUX, "Phares, navigation, éclats, cabine, coffre")
    boucle("AUTO_LENT", 2, LENT, "Allumage remis sur AUTO dès qu'il y a du courant ; luminosité des écrans et des voyants selon le jour")
    X.ferme("CompileBehaviors"); X.ferme("ModelInfo")
    return "\n".join(X.l) + "\n"


# cran de la roulette au ralenti : on s'y arrete, il faut une demi-seconde sans roulette pour le franchir
CRAN = HEURE + " (O:TBM960_CRAN_HEURE) - abs sp1 " + HEURE + " (>O:TBM960_CRAN_HEURE) (B:ENGINE_THROTTLE_1, percent over 100) sp0 l0 0.2 %s l0 0.2 - abs 0.0005 > and if{ l0 0.04 %s 0.2 %s (>B:ENGINE_THROTTLE_1_Set) } els{ l0 0.2 %s l0 0.2 - abs 0.0005 > and l1 0.5 > or if{ 1 (>B:ENGINE_THROTTLE_1_%s) } }"
ROUVRE = f"{L('ENGINE_MODE')} {COMB} {NG} 50 > or and (A:FUELSYSTEM VALVE SWITCH:1, Bool) ! and {DEM} ! and if{{ 1 (>K:FUELSYSTEM_VALVE_OPEN) }}"
DEPART = f"""
{L('ENGINE_MODE')} {L('SELECTEUR')} 2 != and {ALIM} and if{{
  {DEM} if{{ 20 {E('MOTEUR_CMD')} 1 {E('ARRET_POSTE')} }}
  els{{ {COMB} ! if{{ (A:TURB ENG IGNITION SWITCH EX1:1, Enum) ! if{{ 1 (>K:TURBINE_IGNITION_SWITCH_SET1) }} 1 (>K:STARTER1_SET) }} }}
}}
"""

if __name__ == "__main__":
    t = fichier(); os.makedirs(os.path.dirname(SORTIE), exist_ok=True); open(SORTIE, "w", encoding="utf-8", newline="\n").write(t); print(SORTIE, len(t), "caracteres", len(COMMANDES), "commandes", len(TEMOINS), "temoins", len(BOUCLES), "boucles")
