exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/cabine/outils/patch3.py", encoding="utf-8").read().split('patch("pieces_fus_vitrage.py"')[0])
patch("dessins_fus_cabine.py", [
("""

def dessine(dossier):
""",
"""
#   noms des disjoncteurs equipes, figure 7.9.3 du manuel (page 7.9.12) : une bande par rang ; cle : ordonnee du rang dans le releve de disjoncteurs() ; (abscisse du releve, nom, | entre les lignes)
DISJ = {240: [(195, "ESS. BUS TIE"), (343, "AP SERVOS"), (424, "FLAPS"), (506, "AIL TRIM"), (589, "RUD TRIM"), (671, "LDG GEAR")],
        398: [(209, "ESS|BUS 1"), (280, "PFD 1"), (347, "COM 1"), (412, "GPS/|NAV 1"), (479, "ADC 1"), (581.5, "ENGINE AIRFRAME|"), (548, "1"), (615, "2"), (715.5, "FUEL GAGE|"), (682, "1"), (749, "2"), (806, "FADEC|CH.A")],
        500: [(209, "ESS|BUS 2"), (280, "PASS|MASKS"), (347, "STBY|INSTR"), (412, "AUDIO"), (479, "TOUCH|CTRL 1"), (548, "XPDR 1"), (615, "AHRS 1"), (682, "LDG|SIG"), (749, "CPCS|PWR1"), (806, "CAB|BLEED")],
        624: [(210, "AP CTRL"), (281, "PFD 2"), (348, "COM 2"), (413, "GPS/|NAV 2"), (480, "ADC 2"), (548, "XPDR 2"), (807, "IGNITION")],
        717: [(210, "AIRFRAME|DE ICE"), (281, "INERT|DE ICE"), (348, "R WS|DE ICE"), (413, "PITOT L"), (480, "TOUCH|CTRL 2"), (615, "AHRS 2"), (680, "STROBE|LIGHT")],
        835: [(280, "PROP|DE ICE"), (347, "ICE|LIGHT"), (412, "FLAPS|SIG"), (479, "AIR|COND"), (548, "CPCS|PWR2"), (615, "A/C|COMP"), (682, "NAV/RECOG|LIGHT"), (749, "CABIN|DOORS"), (807, "FADEC|CH.B")],
        931: [(281, "MFD"), (348, "CABIN"), (413, "PANEL|LIGHT"), (480, "TAS"), (548, "WXR"), (683, "LDG|CONT")],
        1053: [(281, "OXYGEN|PRESS"), (348, "L WS|DE ICE"), (413, "PITOT R|& STALL"), (548, "RADIO|ALTI"), (683, "FUEL|SEL"), (749, "AUX|BP")],
        1159: [(281, "EMER|LIGHT"), (348, "GND|CLR"), (413, "ACCESS"), (480, "EPS"), (617, "TAXI|LIGHT"), (683, "LH LDG|LIGHT"), (749, "RH LDG|LIGHT")]}
BUS = [(374, "ESS BUS 1"), (482, "ESS BUS 2"), (621, "BUS 1"), (900, "BUS 2"), (1024, "BUS 3"), (1142, "BATT BUS")]          # le long du bord oblique, lus de haut en bas : ordonnee du releve, nom
S_DISJ = .00836                                      # pouces par point du releve
bande_disj = lambda y: (.5 * (DISJ[y][0][0] + max(x for x, _ in DISJ[y])), y + .4065 / S_DISJ if y == 240 else y - .342 / S_DISJ)          # milieu de la bande d'un rang : noms au-dessus des poussoirs, au-dessous pour le premier rang
TAILLES.update({"disj_%d" % y: (round((max(x for x, _ in L) - L[0][0]) * S_DISJ + (.80 if y == 240 else .64), 3), .14 if y == 240 else .30) for y, L in DISJ.items()}, disj_bus=(7.30, .15))


def dessine(dossier):
"""),
("""    t = Toile("lumieres"); [t.courbe(""",
"""    for y, L in DISJ.items():
        t = Toile("disj_%d" % y, 200); m = bande_disj(y)[0]
        for x, s_ in L:
            for i, u in enumerate(s_.split("|")): t.texte((x - m) * S_DISJ, 0 if y == 240 else (.0568 if i == 0 and "|" in s_ else -.0568), u.replace("/", "//"), .080, lmax=.50 if x not in (581.5, 195) else .85)
        t.garde()
    t = Toile("disj_bus", 200); [t.texte((y - 760) / 880 * 7.40, 0, s_, .095) for y, s_ in BUS]; t.garde()
    t = Toile("lumieres"); [t.courbe("""),
])
patch("pieces_fus_cabine.py", [
("""    # ---- coffret de plafond""", """    # ---- coffret de plafond""") if False else
("""    e("cb_light", "PLANCHE", m_pan(20.48, 11.42, -113.5),""",
"""    DC = importlib.import_module("dessins_fus_cabine"); M = h_lam(-122.43, -.51, -.42); q = lambda x, y: ((x - 838) * DC.S_DISJ, -(y - 320) * DC.S_DISJ, .05)          # repere de disjoncteurs()
    for y in DC.DISJ: e("disj_%d" % y, "DISJONCTEURS", M @ tra(*q(*DC.bande_disj(y))), "Noms des disjoncteurs", "mediane")
    u = np.array([96.0, -880.0]) / math.hypot(96, 880); R = np.eye(4); R[:2, 0], R[:2, 1] = u, (-u[1], u[0]); R[:3, 3] = np.array(q(152, 760)) + [-u[1] * .150, u[0] * .150, 0]; e("disj_bus", "DISJONCTEURS", M @ R, "Noms des barres d'alimentation", "mediane")
    e("cb_light", "PLANCHE", m_pan(20.48, 11.42, -113.5),"""),
])
