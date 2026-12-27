# -*- coding: utf-8 -*-
"""Scenarios de vol joues sur TBM960_POSTE.xml developpe (voir simule.py). python scenarios.py [nom ...]"""
import sys, simule as S
C0, K0 = S.charge(); ECHEC = []; N = [0]


def neuf(**e):
    for q in C0.values(): q.o = {}
    return S.Vol(C0, **e)


def dit(ok, texte):
    N[0] += 1
    if not ok: ECHEC.append(texte)
    print("   ", "ok   " if ok else "ECHEC", texte)


def etat(v): return "SOURCE %d GENERATOR %d BARRE %d MODE %d BP %d SEL %d AP/TRIMS %d | bat %d alt %d ext %d vanne %d racc %d pompe %d dem %d comb %d Ng %.1f" % tuple([v.cmd(n) for n in ("SOURCE", "GENERATRICE", "BARRE", "ENGINE_MODE", "AUX_BP", "SELECTEUR", "AP_TRIMS")] + [v.A[n] for n in ("bat", "alt", "ext", "vanne", "racc", "pompe", "dem", "comb", "ng")])


def froid():
    v = neuf(); v.attend(30); print("   ", etat(v)); o = v.ordres(); dit(all(n in ("RECOGNITION_LIGHTS_SET", "LOGO_LIGHTS_SET", "FUELSYSTEM_JUNCTION_SET") for _, n, _ in o), "avion froid, 30 s : aucun ordre en dehors des lampes de porte et du raccord de carburant (%s)" % sorted({n for _, n, _ in o}))
    dit([v.cmd(n) for n in ("SOURCE", "GENERATRICE", "BARRE", "ENGINE_MODE", "TRIM_AILERONS")] == [0, 0, 1, 0, 1], "positions de depart"); dit(v.A["comb"] == 0 and v.alim == 0 and not any(v.lampe("ECRAN_" + c) for c in "GCD") and v.A["avio"] == 0, "tout est eteint, ecrans noirs"); return v


def a_la_main():
    v = froid(); t0 = v.t
    v.clic("CAPOT_MOTEUR", "Lock"); v.attend(1); dit(v.pct("CAPOT_MOTEUR")["POSTE_CAPOT_MOTEUR"] == 100, "le cache de ENGINE MODE s'ouvre d'un clic")
    v.clic("SOURCE", "WheelUp"); v.attend(1.5); dit(v.A["bat"] == 1 and v.cmd("SOURCE") == 1, "SOURCE sur BATT : batterie branchee"); dit(all(v.lampe("ECRAN_" + c) > .5 for c in "GCD") and v.A["avio"] == 1, "ecrans allumes (%.2f), avionique branchee" % v.lampe("ECRAN_G")); dit(v.pct("SOURCE")["POSTE_SOURCE"] == 50, "SOURCE au milieu")
    v.clic("GENERATRICE", "LeftSingle", y=.5); v.attend(1.5); dit(v.A["alt"] == 1 and v.cmd("GENERATRICE") == 1, "GENERATOR sur MAIN")
    dit(v.A["all"] == 1, "allumage sur AUTO des qu'il y a du courant")
    v.clic("ENGINE_MODE", "Lock"); v.attend(.5); dit(v.cmd("ENGINE_MODE") == 1, "ENGINE MODE sur RUN d'un clic")
    v.clic("AUX_BP", "WheelUp"); v.clic("AUX_BP", "WheelUp"); v.attend(1); dit(v.cmd("AUX_BP") == 2 and v.A["pompe"] == 0, "AUX BP sur AUTO, pompe arretee avant le demarrage")
    v.clic("FEUX_ECLATS", "Lock"); v.attend(1.5); dit(v.A["ecl"] == 1, "feux a eclats")
    dit(v.A["racc"] == 2, "poignee a gauche : raccord sur le reservoir gauche (option %d)" % v.A["racc"])
    n = len(v.trace); v.clic("DEMARREUR", "Lock"); v.attend(3); print("   ", etat(v)); dit(v.A["dem"] == 1 and v.A["pompe"] == 1, "STARTER : demarreur en route, pompe en route"); dit(v.cmd("STARTER") == 0, "STARTER revient tout seul au repos")
    v.attend(12); print("   ", etat(v)); dit(v.A["comb"] == 1, "allumage"); v.attend(40); print("   ", etat(v)); dit(v.A["dem"] == 0 and v.A["comb"] == 1 and v.A["ng"] > 52, "demarreur coupe, ralenti etabli"); dit(v.A["pompe"] == 0, "pompe auxiliaire arretee apres 52 % de Ng")
    d = [(round(t - t0, 1), n, a) for t, n, a in v.ordres(t0)]; print("    ordres :", d); return v


def arret():
    v = a_la_main(); v.clic("ENGINE_MODE", "Lock"); v.attend(30); print("   ", etat(v)); dit(v.A["vanne"] == 0 and v.A["comb"] == 0 and v.cmd("ENGINE_MODE") == 0, "ENGINE MODE OFF arrete le moteur"); t = v.t; v.attend(20); dit(not [x for x in v.ordres(t) if x[1] not in ()], "plus aucun ordre ensuite (%s)" % v.ordres(t)[:3])
    v.clic("SOURCE", "WheelDown"); v.attend(1.5); v.clic("GENERATRICE", "WheelDown"); v.attend(2); print("   ", etat(v)); dit(v.A["bat"] == 0 and v.A["alt"] == 0, "avion eteint")


def abandon():
    v = froid(); v.met("ELECTRICAL_SOURCE", "BATT", 1.5); v.met("ELECTRICAL_GENERATOR", "MAIN", 1.5); v.met("ENGINE_MODE", "RUN", 1); v.clic("DEMARREUR", "Lock"); v.attend(14); print("   ", etat(v)); dit(v.A["dem"] == 1, "demarrage en cours")
    v.clic("DEMARREUR", "Lock"); v.attend(4); print("   ", etat(v)); dit(v.A["dem"] == 0 and v.A["vanne"] == 0, "second appui : abandon, demarreur coupe et vanne fermee"); v.attend(20); dit(v.A["comb"] == 0, "pas de reprise"); print("   ", etat(v))
    v.clic("DEMARREUR", "Lock"); v.attend(60); print("   ", etat(v)); dit(v.A["comb"] == 1, "nouvel essai reussi")


def ctrl_e():
    v = froid(); v.A.update(bat=1, alt=1, all=1); v.attente.append(("STARTER1_SET", [1.])); v.attend(2); print("   ", etat(v)); dit(v.cmd("SOURCE") == 1 and v.cmd("GENERATRICE") == 1 and v.cmd("ENGINE_MODE") == 1 and v.cmd("AUX_BP") == 2 and v.cmd("AP_TRIMS") == 2, "Ctrl+E : les interrupteurs suivent"); dit(v.lampe("ECRAN_G") > .5, "Ctrl+E : ecrans allumes meme sans l'avionique"); v.attend(60); print("   ", etat(v)); dit(v.A["comb"] == 1 and v.A["dem"] == 0, "Ctrl+E : le moteur demarre, rien ne le contrarie")
    v.A["vanne"] = 0; v.attend(3); print("   ", etat(v)); dit(v.cmd("ENGINE_MODE") == 0, "arret par le clavier : ENGINE MODE revient sur OFF")
    v.A.update(bat=0, alt=0); v.attend(3); dit(v.cmd("SOURCE") == 0 and v.cmd("GENERATRICE") == 0, "batterie et generatrice coupees au clavier : les interrupteurs suivent")


def piste():
    v = neuf(bat=1, alt=1, vanne=1, comb=1, ng=54., all=1, nav=1, ecl=1, att=1, taxi=1, parc=0); v.attend(10); print("   ", etat(v)); o = v.ordres(); print("    ordres :", o); dit(v.A["comb"] == 1 and not [n for _, n, _ in o if "VALVE" in n or "BATTERY" in n or "ALTERN" in n or "STARTER" in n], "depart en piste : le moteur tourne, rien ne le coupe")
    dit([v.cmd(n) for n in ("SOURCE", "GENERATRICE", "ENGINE_MODE", "AUX_BP", "AP_TRIMS", "PHARES", "NAV", "ECLATS")] == [1, 1, 1, 2, 2, 2, 1, 1], "depart en piste : les commandes sont deja bien placees"); dit(v.A["prof"] == 0 and v.A["ail"] == 0, "compensateurs intacts"); return v


def vol():
    v = neuf(bat=1, alt=1, vanne=1, comb=1, ng=90., all=1, nav=1, ecl=1, sol=0, vit=180., haut=3000., gaz=60., parc=0, train=0, jambes=0.); v.attend(8); print("   ", etat(v)); dit(v.A["comb"] == 1, "depart en vol : le moteur tourne"); dit(v.lampe("VERTE_N") == 0 and v.lampe("GEAR_UNSAFE") == 0 and v.lampe("LEVIER_TRAIN") == 0, "train rentre : aucun voyant")
    v.met("LANDING_GEAR", "DOWN", 2); dit(v.A["train"] == 1, "levier de train : train commande sorti"); L = []
    for _ in range(30): v.attend(1 / 30.); L.append(v.lampe("LEVIER_TRAIN") > 0)
    dit(any(L) and not all(L), "bague du levier clignotante pendant la manoeuvre"); v.attend(12); dit(all(v.lampe("VERTE_" + n) > .3 for n in "NLR") and v.lampe("LEVIER_TRAIN") == 0, "trois vertes, bague eteinte (%.2f)" % v.lampe("VERTE_N")); return v


def groupe():
    v = froid(); v.A["prise"] = 1; v.v["L:TBM960_GPU_CABLE"] = 1.; v.v["L:TBM960_GPU_SORTIE"] = 1.; v.met("ELECTRICAL_SOURCE", "GPU", 2); print("   ", etat(v)); dit(v.A["ext"] == 1, "SOURCE sur GPU : groupe de parc en service"); v.met("ELECTRICAL_GENERATOR", "MAIN", 2); dit(v.A["alt"] == 0, "sur GPU la generatrice reste debranchee"); v.met("ENGINE_MODE", "RUN", 1); v.met("FUEL_AUX_BP", "AUTO", 1); v.clic("DEMARREUR", "Lock"); v.attend(60); print("   ", etat(v)); dit(v.A["comb"] == 1, "demarrage sur groupe")
    v.met("ELECTRICAL_SOURCE", "BATT", 2); print("   ", etat(v)); dit(v.A["ext"] == 0 and v.A["bat"] == 1 and v.A["alt"] == 1, "retour sur BATT : groupe coupe, generatrice branchee")
    v = froid(); v.met("ELECTRICAL_SOURCE", "GPU", 2); print("   ", etat(v)); dit(v.A["ext"] == 0 and v.alim == 1, "SOURCE sur GPU sans groupe : la batterie alimente, pas d'ordre en boucle (%d ordres)" % len(v.ordres()))


def selecteur():
    v = a_la_main(); v.met("FUEL_SELECTOR", "RIGHT", 2); dit(v.A["racc"] == 3 and v.A["comb"] == 1, "selecteur a droite : raccord 3"); v.met("FUEL_SELECTOR", "OFF", 4); print("   ", etat(v)); dit(v.A["vanne"] == 0 and v.A["comb"] == 0, "selecteur ferme : le moteur s'arrete"); v.attend(20); t = v.t; v.clic("DEMARREUR", "Lock"); v.attend(4); dit(v.A["dem"] == 0, "pas de demarrage selecteur ferme"); v.met("FUEL_SELECTOR", "LEFT", 2); dit(v.A["vanne"] == 0 and v.A["racc"] == 2, "selecteur rouvert moteur arrete : la vanne reste fermee jusqu'au demarreur"); v.clic("DEMARREUR", "Lock"); v.attend(60); print("   ", etat(v)); dit(v.A["comb"] == 1, "redemarrage")


def barre():
    v = a_la_main(); v.clic("BARRE_SECOURS", "Lock"); v.attend(3); print("   ", etat(v)); dit(v.A["bat"] == 0 and v.A["alt"] == 0 and v.cmd("SOURCE") == 0 and v.cmd("GENERATRICE") == 0 and v.cmd("BARRE") == 0, "barre baissee : SOURCE et GENERATOR sur OFF, tout est coupe"); dit(v.A["comb"] == 1, "le moteur continue (regulation mecanique)")
    v.met("ELECTRICAL_SOURCE", "BATT", 2); print("   ", etat(v)); dit(v.A["bat"] == 0, "barre baissee : SOURCE ne prend pas"); v.clic("BARRE_SECOURS", "Lock"); v.attend(2); dit(v.cmd("BARRE") == 1 and v.A["bat"] == 0, "barre relevee : rien ne se rebranche seul"); v.met("ELECTRICAL_SOURCE", "BATT", 2); dit(v.A["bat"] == 1, "SOURCE rebranche la batterie")


def sequence():
    v = a_la_main(); v.attend(3); L = []; r = v.A["racc"]
    for _ in range(int(200 * 30)):
        v.pas()
        if v.A["racc"] != r: r = v.A["racc"]; L.append(round(v.t, 1))
    print("    changements au sol a", L); dit(len(L) >= 2 and abs(L[1] - L[0] - 75) < 2, "changement de reservoir toutes les 75 s au sol"); v.clic("SHIFT", "Lock"); v.attend(1.5); dit(v.A["racc"] != r, "SHIFT change de reservoir"); r = v.A["racc"]; v.clic("FUEL_SEL", "Lock"); v.attend(100); dit(v.A["racc"] == r and v.cmd("FUEL_MAN") == 1, "FUEL SEL MAN : plus de changement seul"); dit(v.lampe("LEGENDE_FUEL_MAN") > 0 and v.lampe("LEGENDE_FUEL_AUTO") == 0, "legende MAN allumee")


def feux():
    v = piste(); v.met("LIGHTING_EXT_LIGHTS", "TAXI", 2); print("    taxi %d atterrissage %d" % (v.A["taxi"], v.A["att"])); dit((v.A["taxi"], v.A["att"]) == (1, 0), "phares sur TAXI"); v.met("LIGHTING_EXT_LIGHTS", "LDG", 2); dit((v.A["taxi"], v.A["att"]) == (1, 1), "phares sur LDG"); v.met("LIGHTING_EXT_LIGHTS", "OFF", 2); dit((v.A["taxi"], v.A["att"]) == (0, 0), "phares eteints")
    v.A["att"] = 1; v.attend(3); print("    taxi %d atterrissage %d PHARES %d" % (v.A["taxi"], v.A["att"], v.cmd("PHARES"))); dit(v.cmd("PHARES") == 2 and v.A["taxi"] == 1, "touche du clavier (phares d'atterrissage) : le bouton suit, le phare de train aussi"); v.A["att"] = 0; v.attend(3); dit(v.cmd("PHARES") == 0 and v.A["taxi"] == 0, "touche du clavier : eteints, le bouton suit"); v.A["taxi"] = 1; v.attend(3); dit(v.cmd("PHARES") == 1 and v.A["att"] == 0, "touche roulage : le bouton va sur TAXI")
    v.clic("FEUX_NAV", "Lock"); v.attend(2); dit(v.A["nav"] == 0 and v.cmd("NAV") == 0, "navigation coupee d'un clic"); v.A["nav"] = 1; v.attend(2); dit(v.cmd("NAV") == 1, "navigation rallumee au clavier : l'interrupteur suit"); v.clic("LUM_CABINE", "Lock"); v.attend(2); dit(v.A["cab"] == 1, "CABIN allume la cabine"); v.clic("LUM_CABINE", "Lock"); v.attend(2); dit(v.A["cab"] == 0, "CABIN eteint, portes fermees")
    t = v.t; v.attend(20); dit(not v.ordres(t), "aucun ordre en boucle ensuite (%s)" % v.ordres(t)[:4])


def compensateurs():
    v = piste(); q = v.C["COMPENSATEURS_VOLANT_G"]; v.met("HANDLING_AILERON_TRIM_SWITCH", "RIGHT", .5); v.attend(1.5); x = v.A["ail"]; dit(x > 100, "ailerons vers la droite : +%d sur 16383" % x); v.attend(2); dit(v.A["ail"] == x and v.cmd("TRIM_AILERONS") == 1, "le basculeur revient au centre et le compensateur s'arrete")
    v.v["L:TBM960_TRIM_PROFONDEUR"] = 1.; v.attend(2); a = v.A["prof"]; v.v["L:TBM960_TRIM_PROFONDEUR"] = 0.; dit(abs(a / 16384 * 15 - 3) < .2, "volant vers l'arriere, 2 s : %.2f degres a cabrer" % (a / 16384 * 15)); v.met("AUTOPILOT_AP_TRIMS", "OFF", 1); v.v["L:TBM960_TRIM_PROFONDEUR"] = 1.; v.attend(2); dit(v.A["prof"] == a, "AP/TRIMS sur OFF : compensateurs electriques coupes"); v.v["L:TBM960_TRIM_PROFONDEUR"] = 0.
    v.clic("COMPENSATEUR_PROFONDEUR", "WheelUp"); v.attend(.5); dit(v.A["prof"] < a, "molette, roulette vers l'avant : a piquer (%.2f -> %.2f degres), meme sans courant" % (a / 16384 * 15, v.A["prof"] / 16384 * 15))


def freins():
    v = piste(); v.v["M:Event"] = "Lock"; v.code(v.C["FREIN_SOURIS_GG"], v.C["FREIN_SOURIS_GG"].clic["IMDefault"]); v.attend(1.); g = v.A["bg"], v.A["bd"]; dit(min(g) > 99, "clic tenu sur une pedale : freins a %.0f et %.0f %%" % g); v.v["M:Event"] = "Unlock"; v.code(v.C["FREIN_SOURIS_GG"], v.C["FREIN_SOURIS_GG"].clic["IMDefault"]); v.attend(.5); dit(max(v.A["bg"], v.A["bd"]) == 0, "relache : freins a 0"); t = v.t; v.attend(5); dit(not v.ordres(t), "puis plus rien n'est envoye"); v.met("LANDING_PARKING_BRAKE", "ON", 1); dit(v.A["parc"] == 1, "frein de parc serre"); v.clic("FREIN_PARC", "Lock"); v.attend(1); dit(v.A["parc"] == 0, "un clic le desserre")


def masque():
    v = piste(); vu = lambda: (v.visible("VOLANT_G_VISIBLE"), v.visible("VOLANT_D_VISIBLE")); dit(vu() == (True, True), "les deux volants sont la au depart"); t = v.t
    v.clic("MASQUE_VOLANT_G", "Lock"); v.attend(.2); v.clic("MASQUE_VOLANT_G", "Unlock"); v.attend(.5); dit(vu() == (False, True), "un clic sur le collier de gauche masque le volant du pilote, lui seul")
    v.clic("FREIN_PARC", "Lock"); v.attend(1); a = v.A["parc"]; v.clic("FREIN_PARC", "Lock"); v.attend(1); dit((a, v.A["parc"]) == (1, 0), "frein de parc serre puis desserre, volant masque")
    v.clic("MASQUE_VOLANT_D", "Lock"); v.attend(.2); v.clic("MASQUE_VOLANT_G", "Lock"); v.attend(.5); dit(vu() == (True, False), "un second clic le ramene ; la place droite a son propre collier"); dit(not [o for o in v.ordres(t) if "BRAKE" not in o[1]], "masquer un volant n'envoie aucun ordre a l'avion")


def alarmes():
    v = a_la_main(); v.attend(3); L = [v.lampe("LUEUR_WARNING") > 0 for _ in range(60) if not v.pas()]; r = int(v.cmd("ROUGES")), int(v.cmd("AMBRES")); print("    masques rouges %s ambres %s" % (bin(r[0]), bin(r[1]))); dit(any(L) and not all(L), "WARNING clignote (frein de parc serre)"); v.clic("MASTER_WARNING", "Lock"); v.attend(1); dit(all(v.lampe("LUEUR_WARNING") == 0 for _ in range(30) if not v.pas()), "un appui l'eteint"); v.clic("MASTER_CAUTION", "Lock"); v.attend(1); dit(v.lampe("LUEUR_CAUTION") == 0, "CAUTION s'eteint d'un appui"); v.A["fg"] = 5.; v.attend(1); dit(v.lampe("LUEUR_CAUTION") > 0, "nouvelle alerte (bas niveau) : CAUTION se rallume"); v.met("LANDING_PARKING_BRAKE", "RELEASED", 1); v.met("LANDING_PARKING_BRAKE", "ON", 1); L = [v.lampe("LUEUR_WARNING") > 0 for _ in range(60) if not v.pas()]; dit(any(L), "alarme disparue puis revenue : WARNING reprend")


def lumieres():
    for jour, lux, nom in ((1, 3000., "plein jour"), (1, 0., "jour, capteur muet"), (0, 50., "aube"), (3, 0., "nuit"), (3, 1., "nuit, capteur a 1")):
        v = neuf(bat=1, alt=1, vanne=1, comb=1, ng=54., all=1, jour=jour, lux=lux); v.attend(3); a = v.lampe("ECRAN_G"), v.lampe("VERTE_N"); v.v["L:TBM960_LUM_PANNEAU"] = 100.; v.attend(2); b = v.lampe("VERTE_N"); print("    %-20s ecrans x %.3f (%.0f cd/m2) ; voyants x %.3f, PANEL a fond x %.3f" % (nom, a[0], a[0] * 3500, a[1], b)); dit(.005 < a[0] <= 1 and .03 < a[1] <= 1 and b >= a[1], nom)
    v = neuf(); v.attend(3); dit(v.lampe("ECRAN_G") == 0 and v.lampe("VERTE_N") == 0, "hors tension : ecrans et voyants noirs")


def positions():
    """chaque commande mise a chaque position par son nom, puis par la souris : valeur B, animation, infobulle"""
    M = set()
    for ident, q in C0.items():
        if not q.clic: continue
        v = neuf(bat=1, alt=1, vanne=1, comb=1, ng=54., all=1, sol=0, vit=140., haut=2500., parc=0); v.attend(8); q = v.C[ident]
        for i, P in q.presets.items():
            L = []
            for a, (n, p) in P["alias"].items():
                if a.endswith("_Toggle") or not p or not p[0].replace(".", "").replace("-", "").isdigit(): continue
                v.b(a, []); v.attend(.1); b = v.v.get("B:" + i); an = v.pct(ident); L.append("%s=%s %s %s" % (a[len(i) + 1:], b, "/".join("%g" % x for x in an.values()), str(v.vaut2(q, P["bulle"])) if P["bulle"] else "")); v.attend(1.2)
            r0 = v.v.get("B:" + i); S_ = []
            for ev in ("WheelUp", "WheelUp", "WheelUp", "WheelDown", "WheelDown", "WheelDown", "Lock"):
                if ident == "MANETTE" and ev == "Lock": continue
                v.clic(ident, ev); v.attend(.2); x = v.v.get("B:" + i); S_.append("%g" % x if isinstance(x, float) else str(x)); v.attend(1.)
            print("    %-24s %-30s %s | roulette haut x3, bas x3, clic : %s" % (ident, i, " ; ".join(L), " ".join(S_)))
        M |= {x for x in v.r.inconnus}; [dit(False, ident + " : " + j) for j in v.journal]
    dit(not M - {"F:InputAction"}, "aucun mot RPN inconnu (%s)" % M)


def manette():
    v = piste(); L = []
    def tourne(ev, n, pause=.1): return [round(v.A["gaz"], 1) for _ in range(n) if not (v.clic("MANETTE", ev), v.attend(pause))[1]]
    a = tourne("WheelUp", 4); print("    ralenti, roulette vers l'avant x4 :", a, v.pct("MANETTE")); dit(a == [5, 10, 15, 20], "chaque cran de roulette vaut 5 % de gaz"); b = tourne("WheelDown", 8); print("    roulette vers l'arriere x8 :", b); dit(b[3:] == [0] * 5, "la roulette s'arrete au ralenti"); v.attend(1); dit(abs(v.pct("MANETTE")["POSTE_GAZ"] - 64.1) < .1 and v.pct("GACHETTE")["POSTE_GACHETTE"] == 0, "ralenti : manette a 64,1 % de sa course")
    c = tourne("WheelDown", 7); print("    apres une pause, vers l'arriere x7 :", c, v.pct("MANETTE")); dit(c[-1] == -25 and v.pct("MANETTE")["POSTE_GAZ"] == 0 and v.pct("GACHETTE")["POSTE_GACHETTE"] == 100, "inversion jusqu'a -25 %, gachette levee"); d = tourne("WheelUp", 8); print("    vers l'avant x8 :", d); dit(d[-1] == 0, "retour bloque au ralenti"); v.A["gaz"] = 73.; v.attend(1); dit(abs(v.pct("MANETTE")["POSTE_GAZ"] - (64.1 + 35.9 * .73)) < .2, "axe du joueur a 73 %% : la manette suit (%s)" % v.pct("MANETTE")); t = v.t; v.attend(5); dit(not [x for x in v.ordres(t) if "THROTTLE" in x[1]], "rien n'est renvoye a l'axe")


def molette_selecteur():
    v = a_la_main(); v.attend(3); a = []
    for _ in range(4): v.clic("SELECTEUR_CARBURANT", "WheelUp"); v.attend(.1); a.append(v.cmd("SELECTEUR"))
    print("    quatre crans vite :", a); dit(a == [1, 1, 1, 1] and v.A["comb"] == 1, "roulette trop rapide : le selecteur s'arrete a droite, le moteur tourne"); v.attend(2); v.clic("SELECTEUR_CARBURANT", "WheelUp"); v.attend(1); dit(v.cmd("SELECTEUR") == 2 and v.A["vanne"] == 0, "un cran de plus apres une pause : ferme"); v.attend(1); v.clic("SELECTEUR_CARBURANT", "WheelDown"); v.attend(1); print("   ", etat(v)); dit(v.cmd("SELECTEUR") == 1 and v.A["vanne"] == 1, "rouvert aussitot : la vanne se rouvre tant que Ng depasse 50 %") if v.A["ng"] > 40 else print("    Ng trop bas pour rouvrir")


TOUT = dict(positions=positions, manette=manette, molette_selecteur=molette_selecteur, arret=arret, abandon=abandon, ctrl_e=ctrl_e, piste=piste, vol=vol, groupe=groupe, selecteur=selecteur, barre=barre, sequence=sequence, feux=feux, compensateurs=compensateurs, freins=freins, masque=masque, alarmes=alarmes, lumieres=lumieres)
if __name__ == "__main__":
    for n in sys.argv[1:] or TOUT: print("=====", n); TOUT[n]()
    print("\n%d controles, %d echecs" % (N[0], len(ECHEC))); [print("  -", e) for e in ECHEC]
