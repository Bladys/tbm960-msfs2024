f = "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils/comportements.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:80]); t = t.replace(a, b)
# 1 molette de profondeur
r('''("GET_TRIM_DEGREES_MIN", "-15"), ("GET_TRIM_DEGREES_MAX", "15")] + son("PEDESTAL")),
                note="Molette de profondeur : la rouler vers l'avant fait piquer")''', '''("GET_TRIM_DEGREES_MIN", "-15"), ("GET_TRIM_DEGREES_MAX", "15"),
                ("AXIS", "Y"), ("INVERT_DRAG_SCALAR", "True"), ("MR_INVERT_MOUSE_DRAG_INTERACTION", "True")] + son("PEDESTAL")),
                note="Molette de profondeur : la rouler vers l'avant (glisser vers le haut, ou roulette de la souris vers l'avant) fait piquer. Sans INVERT_DRAG_SCALAR ni MR_INVERT_MOUSE_DRAG_INTERACTION, ce serait le contraire")''')
# 2 basculeur des ailerons au repos des le premier passage
r("{L('POSTE_PRET')} ! if{{ 1 {E('BARRE')} }}", "{L('POSTE_PRET')} ! if{{ 1 {E('BARRE')} 1 {E('TRIM_AILERONS')} }}")
r("{L('AP_TRIMS')} 0 > {ALIM} and {L('TRIM_BLOQUE')} ! and if{{", "{L('POSTE_PRET')} 0 > {L('AP_TRIMS')} 0 > and {ALIM} and {L('TRIM_BLOQUE')} ! and if{{")
# 3 volets : roulette vers l'avant = levier vers l'avant = rentres
r('''("GET_SETTINGS_CONFIG", "ASOBO_Flaps_States_Settings_Config")]''', '''("GET_SETTINGS_CONFIG", "ASOBO_Flaps_States_Settings_Config"), ("INVERT_DRAG_SCALAR", "True")]''')
r('note="Volets : trois crans")', 'note="Volets : trois crans. Roulette de la souris vers l\'avant, levier vers l\'avant : rentrés")')
# 5 en-tete
r('''X.note("""TBM 960 : commandes du poste de pilotage. Position de chaque commande dans une variable L:1:TBM960_..., ordres au simulateur dans les automatismes de la fin du fichier.
		     Les noms IE_NAME restent en capitales : le kit cherche GET_&lt;nom en capitales&gt;_SETTINGS""".replace("&lt;", "[").replace("&gt;", "]"))''',
  '''X.note("TBM 960 : commandes du poste de pilotage. Position de chaque commande dans une variable L:1:TBM960_..., ordres au simulateur dans les automatismes de la fin du fichier")''')
# 6 luminosite
r("{L('LUM_PANNEAU')} 50 / 1 + l1 * 1 min {E('LUM_VOYANTS')}", "l1 0.6 pow {L('LUM_PANNEAU')} 50 / 1 + * 1 min {E('LUM_VOYANTS')}")
# 7 les caches ont un type
r('P = [("IN_BASE_NAME", noeud), ("IE_NAME", nom), ("ANIM_NAME", noeud), ("VAR_NAME", "TBM960_" + var)', 'P = [("IN_BASE_NAME", noeud), ("IE_TYPE", typ), ("IE_NAME", nom), ("ANIM_NAME", noeud), ("VAR_NAME", "TBM960_" + var)')
r('def clapet(ident, noeud, nom, titre, var, groupe, note=None, vitesse="2"):', 'def clapet(ident, noeud, typ, nom, titre, var, groupe, note=None, vitesse="2"):')
r('clapet("GND_FEATHER_GARDE", "POSTE_GND_FEATHER_GARDE", "GND_FEATHER_GARDE",', 'clapet("GND_FEATHER_GARDE", "POSTE_GND_FEATHER_GARDE", "ENGINE", "GND_FEATHER_GARDE",')
r('clapet("CAPOT_MOTEUR", "POSTE_CAPOT_MOTEUR", "CAPOT_ENGINE_MODE",', 'clapet("CAPOT_MOTEUR", "POSTE_CAPOT_MOTEUR", "ENGINE", "CAPOT_ENGINE_MODE",')
r('clapet("PARE_SOLEIL_" + c, "POSTE_PARE_SOLEIL_" + c, "PARE_SOLEIL_" + c,', 'clapet("PARE_SOLEIL_" + c, "POSTE_PARE_SOLEIL_" + c, "MISC", "PARE_SOLEIL_" + c,')
open(f, "w", encoding="utf-8", newline="\n").write(t)
g = "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils/commandes.py"; t = open(g, encoding="utf-8").read()
r('rot("Z", -3.6 * p))) for p in np.arange(0, 100.1, 12.5)', 'rot("Z", 3.6 * p))) for p in np.arange(0, 100.1, 12.5)')
open(g, "w", encoding="utf-8", newline="\n").write(t)
