# -*- coding: utf-8 -*-
"""Bancs des systèmes, lancés par essais.py : l'avion entier, les vrais codes, et des gestes à la souris seulement.
Les gestes et les valeurs attendues viennent des listes du manuel (cockpit/faits/faits_systemes.md, ch. 2 à 4)."""
import collections, re
ELEC = dit = note = vol = positions = codes = C = PAR = RAP = S = None          # donnés par essais.py (lie)


def lie(ns): globals().update({k: ns[k] for k in ("dit", "note", "vol", "positions", "codes", "C", "PAR", "RAP", "S", "TOUT")}); globals()["ELEC"] = ns["S"].ELEC


PISTE = dict(bat=1, alt=1, vanne=1, comb=1, ng=60., all=1, avio=1, fg=90., fd=90., parc=0, CircuitNavigation=1, CircuitEclats=1)
CROISIERE = dict(bat=1, alt=1, vanne=1, comb=1, ng=95., all=1, avio=1, fg=100., fd=100., sol=0, parc=0, train=0, jambes=0., vit=200., haut=28000., gaz=80., oat=-40., pa=1, yd=1, fd_=1, alt_=1, nav=1, at=1, CircuitNavigation=1, CircuitEclats=1)


# ------------------------------------------------------------------ gestes
def val(v, i, p=None): return int(round(float(v.lit_b(p or positions(v.C[i])[0][0]))))
def cache_de(i):
    """(composant du cache, variable) d'une commande protégée"""
    c = PAR.get(i, {}).get("cache")
    if not c: return None, None
    return next((k for k, e in PAR.items() if e.get("variable") == c and e.get("gabarit") == "ASOBO_CT_Toggle_Interaction_Template"), None), c.split("TBM960_")[-1]


def decouvre(v, i):
    """lève d'abord le cache, comme on le fait à la main"""
    c, n = cache_de(i)
    if c and not v.cmd(n): v.clic(c); v.attend(2.2 if n == "TRAPPE_POMPE" else .6)


def vers(v, i, nom, laisse=.6):
    """amène une commande à une position avec la souris seulement, un cran par clic"""
    decouvre(v, i); q = v.C[i]; p, noms = positions(q)[0]; but = noms.index(nom); axe = "x" if "(M:RelativeX)" in q.clic["IMDefault"] and "(M:RelativeY)" not in q.clic["IMDefault"] else "y"
    for _ in range(3 * len(noms)):
        k = val(v, i)
        if k == but: break
        if i == "VOLETS": v.roue(i, 1 if but < k else -1)
        elif i == "SELECTEUR_CARBURANT" and but == 2: v.attend(2.); v.clic(i, **{axe: .02})
        else: v.clic(i, **{axe: .02 if but > k else -.02})
        v.attend(.25)
    v.attend(laisse); return dit(val(v, i) == but, "%s amené sur %s à la souris" % (i, nom), val(v, i))


def appui(v, i, tenu=.2, laisse=.6): decouvre(v, i); v.clic(i, tenu); v.attend(laisse)
def cas(v): return {k[13:]: int(x) for k, x in sorted(v.V.items()) if k.startswith("L:TBM960_CAS_") and x and not k.endswith(("_PRET", "_PRET_AV", "_MUET"))}
def lampe(v, i): return v.lampe(i) if not v.C[i].vis or v.visible(i) else 0.
def allumees(v, sauf=("ECRAN_", "GRAVURES_")): return sorted(i for i, q in v.C.items() if q.emis and not i.startswith(sauf) and lampe(v, i) > .001)
def suivi(v, i, duree=2.): return [lampe(v, i) for _ in range(int(duree * 30)) if not v.pas()]
def clignote(v, i, duree=2.): L = [x > .001 for x in suivi(v, i, duree)]; return any(L) and not all(L)
def battements(v, i, duree=4.): L = [x > .001 for x in suivi(v, i, duree)]; return sum(a != b for a, b in zip(L, L[1:])) / 2. / duree
def depuis(v, k, genres="KH"): return [(x[0], x[2], x[3]) for x in v.trace[k:] if x[1] in genres]
def noms(L): return sorted({x[1] for x in L})
ECRANS = ("ECRAN_G", "ECRAN_C", "ECRAN_D", "ECRAN_TAC_G", "ECRAN_TAC_D")
def ecrans(v): return [round(v.lampe(i), 3) > .01 for i in ECRANS]
def vivants(v): return {c for c in ELEC["circuits"] if v.courant(c)}


# ------------------------------------------------------------------ au repos, rien ne part en boucle
def nuit_tout_allume(v):
    vers(v, "FEUX_EXT", "LDG"); vers(v, "LUM_CABINE", "ON"); vers(v, "LUM_ACCES", "ON"); v.roue("LUM_PANNEAU", 1, 20); v.roue("MOLETTE_SECOURS", 1, 20); appui(v, "LUM_DISJONCTEURS"); appui(v, "PHARE_GIVRE"); appui(v, "PLAFONNIER_G"); appui(v, "PLAFONNIER_D")
def avion_regle(v): vers(v, "AIR_MOTEUR", "AUTO"); vers(v, "VENTILATION", "AUTO"); vers(v, "OXYGENE", "ON"); appui(v, "PITOTS") if not v.cmd("PITOT") else None
def tout_coupe_en_vol(v): vers(v, "GENERATRICE", "OFF"); vers(v, "SOURCE", "OFF")
REPOS = [("avion froid", {}, None, 0), ("batterie branchée", {}, lambda v: vers(v, "SOURCE", "BATT"), 0), ("groupe de parc", dict(prise=1), lambda v: vers(v, "SOURCE", "GPU"), 0), ("SOURCE sur GPU sans groupe", {}, lambda v: vers(v, "SOURCE", "GPU"), 0),
         ("barre de coupure baissée", {}, lambda v: vers(v, "BARRE_SECOURS", "ISOLE"), 0), ("en piste, moteur en marche", PISTE, None, 1), ("en piste la nuit, tout allumé", dict(PISTE, jour=3, lux=1.), nuit_tout_allume, 1), ("croisière, pilote automatique", CROISIERE, avion_regle, 1),
         ("croisière dans le givre", dict(CROISIERE, oat=-12., nuage=1, givre=.05, haut=15000.), avion_regle, 1), ("en vol, SOURCE et GENERATOR sur OFF", CROISIERE, tout_coupe_en_vol, 1), ("moteur arrêté en vol", dict(CROISIERE, comb=0, vanne=0, ng=0.), None, 1),
         ("ESS BUS TIE sur EMER, sur batterie", {}, lambda v: (vers(v, "SOURCE", "BATT"), appui(v, "CAPOT_LIAISON"), vers(v, "BARRE_LIAISON", "EMER")), 0)]


def banc_repos():
    for nom, e, geste, moteur in REPOS:
        v = vol(**dict(dict(fg=100., fd=100.), **e)); v.attend(6)
        if geste: geste(v)
        v.attend(45); k = len(v.trace); v.attend(60); L = depuis(v, k, "KHB"); libre = [x for x in L if x[1] == "FUELSYSTEM_JUNCTION_SET"]
        dit(len(L) == len(libre) and len(libre) <= moteur, "%s : aucun ordre pendant une minute de repos" % nom, dict(collections.Counter(x[1] for x in L)))
    v = vol(**PISTE); v.attend(8); vers(v, "FEUX_PULSE", "ON"); v.attend(5); k = len(v.trace); v.attend(20); L = [x for x in depuis(v, k) if x[1] != "FUELSYSTEM_JUNCTION_SET"]
    dit(noms(L) == ["LANDING_LIGHTS_SET"] and 56 <= len(L) <= 64, "PULSE : les deux phares changent trois fois toutes les deux secondes, rien d'autre", dict(collections.Counter(x[1] for x in L)))
    note("%d situations de repos d'une minute" % len(REPOS))


def banc_repos_disjoncteurs():
    """chaque disjoncteur tiré, en vol dans le givre : les automatismes ne se battent pas avec un circuit mort"""
    v = vol(**dict(CROISIERE, oat=-12., nuage=1, givre=.05, haut=15000.)); v.attend(8); avion_regle(v); v.attend(20); n = 0
    for d in ELEC["disjoncteurs"]:
        i = "DISJ_" + d[4:]; v.clic(i); v.attend(17); k = len(v.trace); v.attend(6); L = [x for x in depuis(v, k) if x[1] != "FUELSYSTEM_JUNCTION_SET"]; n += 1; dit(not L, "%s tiré en vol dans le givre : aucun ordre en boucle" % i, noms(L)); v.clic(i); v.attend(6); dit(not v.tires, "%s repoussé" % i, v.tires)
        if v.A["pa"] == 0: appui(v, "AP_AP")
        v.A.update(fg=100., fd=100.)
    note("%d disjoncteurs tirés puis repoussés dans le même vol" % n); dit(v.A["pa"] == 1 and v.A["comb"] == 1, "à la fin, le moteur tourne et le pilote automatique tient", (v.A["pa"], v.A["comb"])); dit(not [k for k in cas(v) if k not in ("GIVRE", "SEPARATEUR")], "à la fin, plus aucun message de panne", cas(v))


# ------------------------------------------------------------------ disjoncteurs : chacun coupe ses circuits, et eux seuls
def banc_disjoncteurs():
    n = 0
    for d, x in ELEC["disjoncteurs"].items():
        i = "DISJ_" + d[4:]; v = vol(set(), bat=1); v.attend(.2); avant = vivants(v); b0 = v.bulle(i); v.clic(i); v.attend(.3); coupes = avant - vivants(v)
        voulu = set(x["circuits"]) or {c for c, y in ELEC["circuits"].items() if y["barre"] == x["ligne"].replace("Ligne_", "")}; n += len(voulu)
        dit(coupes == voulu and voulu, "%s : tiré, il coupe ses circuits et eux seuls" % i, "coupés %s, voulus %s" % (sorted(coupes), sorted(voulu))); b1 = v.bulle(i); dit(b0 != b1 and isinstance(b1, str), "%s : la bulle dit s'il est tiré" % i, (b0, b1)); an = v.C[i].anims[0][0]; dit(v.pct(i)[an] > 99, "%s : le bouton sort" % i, v.pct(i))
        v.clic(i); v.attend(.3); dit(vivants(v) == avant and v.pct(i)[an] < 1, "%s : repoussé, tout revient" % i, sorted(avant - vivants(v)))
    v = vol(set(), bat=1); dit(not (set(ELEC["circuits"]) - vivants(v)), "batterie branchée, tous disjoncteurs poussés : chaque circuit a du courant", sorted(set(ELEC["circuits"]) - vivants(v))); note("%d disjoncteurs, %d circuits coupés un à un" % (len(ELEC["disjoncteurs"]), n))


# ------------------------------------------------------------------ réseau : barre de coupure, groupe de parc, génératrices, ESS BUS TIE
def banc_reseau():
    direct = {c for c, y in ELEC["circuits"].items() if y["barre"] == "BATT_BUS"}; ess = {c for c, y in ELEC["circuits"].items() if y["barre"].startswith("ESS")}; tous = set(ELEC["circuits"]); principal_ = {c for c, y in ELEC["circuits"].items() if y["barre"] == "BusPrincipal"}
    v = vol(); v.attend(8); dit(vivants(v) == direct, "avion froid, barre levée : seule la barre directe de la batterie vit", sorted(vivants(v) ^ direct)); dit(not any(ecrans(v)), "écrans noirs", ecrans(v))
    vers(v, "SOURCE", "BATT"); v.attend(1.); dit(vivants(v) == tous and v.A["avio"] == 1 and all(ecrans(v)), "SOURCE sur BATT : tout le réseau vit, les cinq écrans s'allument", (sorted(tous - vivants(v)), ecrans(v)))
    vers(v, "BARRE_SECOURS", "ISOLE"); v.attend(1.5); dit(not vivants(v) and val(v, "SOURCE") == 0 and not allumees(v) and not any(ecrans(v)), "barre baissée : SOURCE revient sur OFF, plus rien ne vit", (sorted(vivants(v))[:5], val(v, "SOURCE"), allumees(v)))
    v.clic("SOURCE", y=.02); v.attend(2.); dit(val(v, "SOURCE") == 0 and v.A["bat"] == 0, "barre baissée : SOURCE ne prend pas", (val(v, "SOURCE"), v.A["bat"])); vers(v, "BARRE_SECOURS", "NORMAL"); v.attend(1.5); dit(vivants(v) == direct, "barre relevée : la barre directe seule revient", sorted(vivants(v))[:5]); vers(v, "SOURCE", "BATT"); v.attend(1.); dit(vivants(v) == tous, "puis SOURCE reprend")
    # groupe de parc
    v = vol(prise=1); v.attend(6); vers(v, "SOURCE", "GPU"); v.attend(1.5); dit(v.A["ext"] == 1 and vivants(v) == tous, "SOURCE sur GPU, groupe branché : il alimente tout", (v.A["ext"],)); vers(v, "GENERATRICE", "MAIN"); v.attend(1.5); dit(v.A["alt"] == 0 and v.A["alt2"] == 0, "sur GPU, aucune génératrice ne se branche"); vers(v, "SOURCE", "BATT"); v.attend(1.5); dit((v.A["ext"], v.A["bat"], v.A["alt"]) == (0, 1, 1), "retour sur BATT : groupe coupé, batterie et génératrice en place", (v.A["ext"], v.A["bat"], v.A["alt"]))
    v = vol(); v.attend(6); vers(v, "SOURCE", "GPU"); v.attend(1.5); dit(v.A["ext"] == 0 and vivants(v) == tous, "SOURCE sur GPU sans groupe : la batterie alimente")
    # moteur en marche : la génératrice seule suffit ; principale puis secours
    v = vol(**PISTE); v.attend(8); vers(v, "SOURCE", "OFF"); v.attend(1.5); dit(v.A["bat"] == 0 and v.A["alt"] == 1 and vivants(v) == tous, "moteur en marche, SOURCE sur OFF : la génératrice alimente tout", (v.A["bat"], v.A["alt"], len(vivants(v)))); vers(v, "SOURCE", "BATT")
    vers(v, "GENERATRICE", "STBY"); v.attend(2.); dit((v.A["alt"], v.A["alt2"]) == (0, 1) and v.gen2 > 27, "GENERATOR sur ST-BY : génératrice de secours seule, plus de 27 V", (v.A["alt"], v.A["alt2"], v.gen2)); vers(v, "GENERATRICE", "MAIN"); v.attend(2.); dit((v.A["alt"], v.A["alt2"]) == (1, 0), "retour sur MAIN", (v.A["alt"], v.A["alt2"]))
    v.A["alt"] = 0; appui(v, "RESET_MAIN"); v.attend(1.5); dit(v.A["alt"] == 1, "RESET MAIN remet la génératrice principale en ligne"); vers(v, "GENERATRICE", "STBY"); v.attend(1.5); v.A["alt2"] = 0; appui(v, "RESET_STBY"); v.attend(1.5); dit(v.A["alt2"] == 1, "RESET ST-BY remet la génératrice de secours en ligne", (v.A["alt2"], val(v, "GENERATRICE")))
    # ESS BUS TIE
    v = vol(bat=1, avio=1); v.attend(8); vers(v, "BARRE_LIAISON", "EMER"); v.attend(1.); vu = vivants(v); dit(vu == ess | direct | principal_, "ESS BUS TIE sur EMER, sur batterie : barres essentielles et barre directe seules", sorted(vu ^ (ess | direct | principal_))); dit(ecrans(v)[0] and not ecrans(v)[1] and not ecrans(v)[2], "il reste le PFD gauche ; MFD et PFD droit s'éteignent", ecrans(v))
    v.A.update(comb=1, vanne=1, ng=60., all=1); vers(v, "GENERATRICE", "MAIN"); v.attend(2.); dit(vivants(v) == tous, "une génératrice débite : les barres normales reviennent, même sur EMER", sorted(tous - vivants(v))[:6]); vers(v, "GENERATRICE", "OFF"); v.attend(2.); dit(vivants(v) == vu, "génératrice coupée : de nouveau les barres essentielles seules")
    appui(v, "CAPOT_LIAISON"); appui(v, "CAPOT_LIAISON"); v.attend(1.5); dit(val(v, "BARRE_LIAISON") == 0 and vivants(v) == tous, "cache rabattu : ESS BUS TIE revient sur NORM", (val(v, "BARRE_LIAISON"), len(vivants(v))))
    note("barre directe %d circuits, barres essentielles %d, réseau entier %d" % (len(direct), len(ess), len(tous)))


# ------------------------------------------------------------------ démarrage complet, d'après les listes du manuel
def prepare(v):
    """« installation à bord » puis « avant démarrage » (p. 326 à 332)"""
    vers(v, "OXYGENE_PASSAGERS", "STBY"); vers(v, "OXYGENE", "ON"); vers(v, "FREIN_PARC", "ON"); vers(v, "BARRE_LIAISON", "NORM"); vers(v, "BARRE_SECOURS", "NORMAL"); vers(v, "SELECTEUR_CARBURANT", "RIGHT" if v.A["fd"] > v.A["fg"] else "LEFT"); vers(v, "SOURCE", "BATT"); vers(v, "GENERATRICE", "MAIN"); v.attend(1.)


def demarre(v, details=True):
    """« démarrage » (p. 334 à 336) ; rend les instants relevés"""
    vers(v, "FEUX_ECLATS", "ON"); vers(v, "AFFICHAGE_SECOURS_1", "SECOURS")
    if not v.cmd("CAPOT_MOTEUR"): appui(v, "CAPOT_MOTEUR")
    vers(v, "ENGINE_MODE", "RUN"); vers(v, "AUX_BP", "AUTO"); t0 = v.t; k = len(v.trace); r = {}
    v.souris("DEMARREUR", "LeftSingle"); v.souris("DEMARREUR", "Lock")
    for k_ in range(30 * 70):
        if k_ == 60: v.souris("DEMARREUR", "LeftRelease"); v.souris("DEMARREUR", "Unlock")          # tenu deux secondes, comme dans la liste
        v.pas(); A = v.A
        for nom, ok in (("pompe", A["pompe"]), ("demarreur", A["dem"]), ("feu", A["comb"]), ("demarreur coupé", "demarreur" in r and not A["dem"]), ("pompe coupée", "pompe" in r and not A["pompe"]), ("ralenti", A["ng"] > 57)):
            if ok and nom not in r: r[nom] = (round(v.t - t0, 1), round(A["ng"], 1))
        if "ralenti" in r and v.t - t0 > r["ralenti"][0] + 4: break
    r["ordres"] = depuis(v, k); return r


def apres(v):
    """« après démarrage » (p. 341 à 343) et sondes chauffées"""
    if v.cmd("FUEL_MAN"): appui(v, "FUEL_SEL")
    vers(v, "AP_TRIMS", "ON"); vers(v, "AFFICHAGE_SECOURS_1", "NORMAL"); vers(v, "VENTILATION", "AUTO"); vers(v, "AIR_MOTEUR", "AUTO"); appui(v, "PITOTS") if not v.cmd("PITOT") else None; v.attend(2.)


def arrete(v):
    """« arrêt » (p. 375 à 377)"""
    vers(v, "FREIN_PARC", "ON"); vers(v, "FEUX_EXT", "OFF"); vers(v, "FEUX_PULSE", "OFF"); vers(v, "FEUX_NAV", "OFF"); vers(v, "OXYGENE", "OFF")
    if not v.cmd("FUEL_MAN"): appui(v, "FUEL_SEL")
    vers(v, "AP_TRIMS", "OFF"); vers(v, "VENTILATION", "OFF"); vers(v, "AIR_MOTEUR", "OFF"); appui(v, "PITOTS") if v.cmd("PITOT") else None; appui(v, "SIEGES_MASTER") if v.cmd("SIEGES") else None
    vers(v, "ENGINE_MODE", "OFF"); v.attend(3.); a = v.A["vanne"], v.A["comb"]; vers(v, "SELECTEUR_CARBURANT", "OFF"); vers(v, "AUX_BP", "OFF"); vers(v, "GENERATRICE", "OFF"); vers(v, "FEUX_ECLATS", "OFF"); v.attend(40.); vers(v, "SOURCE", "OFF"); v.attend(1.5); return a


ORDINAIRES = {"VIDE", "PRESSU_OFF"}
def banc_demarrage():
    v = vol(fg=70., fd=90.); v.attend(10); L = v.ordres(); dit({x[1] for x in L} <= {"FUELSYSTEM_JUNCTION_SET", "LIGHT_POTENTIOMETER_SET", "RECOGNITION_LIGHTS_SET", "CABIN_LIGHTS_SET", "LOGO_LIGHTS_SET"}, "avion froid : aucun ordre en dehors des réglages de lampes et du raccord de carburant", noms(L))
    dit(not allumees(v) and not any(ecrans(v)), "avion froid : aucun voyant, écrans noirs", allumees(v)); dep = {i: val(v, i) for i in ("SOURCE", "GENERATRICE", "BARRE_SECOURS", "ENGINE_MODE", "AUX_BP", "AP_TRIMS", "AIR_MOTEUR", "VENTILATION", "OXYGENE", "OXYGENE_PASSAGERS", "BALISE", "TRAIN", "FREIN_PARC", "VOLETS", "BARRE_LIAISON", "FEUX_EXT", "FEUX_NAV", "FEUX_ECLATS")}
    dit(dep == dict(SOURCE=0, GENERATRICE=0, BARRE_SECOURS=1, ENGINE_MODE=0, AUX_BP=0, AP_TRIMS=0, AIR_MOTEUR=0, VENTILATION=0, OXYGENE=1, OXYGENE_PASSAGERS=1, BALISE=0, TRAIN=0, FREIN_PARC=1, VOLETS=0, BARRE_LIAISON=0, FEUX_EXT=0, FEUX_NAV=0, FEUX_ECLATS=0), "positions de départ de la liste « installation à bord »", dep)
    prepare(v); dit(v.volt["BusPrincipal"] > 24.5 and all(ecrans(v)), "SOURCE sur BATT : plus de 24,5 V, écrans allumés", (v.volt["BusPrincipal"], ecrans(v))); dit(set(cas(v)) == ORDINAIRES, "courant mis, moteur arrêté : dépression basse et PRESSU OFF seulement", cas(v))
    dit(clignote(v, "LUEUR_WARNING") and lampe(v, "LUEUR_CAUTION") > 0, "MASTER WARNING clignote, MASTER CAUTION est allumé"); appui(v, "MASTER_WARNING"); appui(v, "MASTER_CAUTION"); dit(not any(suivi(v, "LUEUR_WARNING")) and not any(suivi(v, "LUEUR_CAUTION", 1.)), "un appui sur chacun les éteint")
    v.souris("TEST", "LeftSingle"); v.souris("TEST", "Lock"); v.attend(1.); a = allumees(v); v.souris("TEST", "Unlock"); v.attend(.6); dit(len(a) > 40, "TEST tenu : les voyants s'allument", len(a)); note("TEST allume %d voyants" % len(a)); dit(len(allumees(v)) < len(a), "TEST relâché : ils s'éteignent")
    dit(lampe(v, "VERTE_N") > 0 and lampe(v, "VERTE_L") > 0 and lampe(v, "VERTE_R") > 0 and not any(suivi(v, "GEAR_UNSAFE", 1.)), "trois vertes, pas de GEAR UNSAFE")
    dit(lampe(v, "LEGENDE_ALLUMAGE_AUTO") > 0 and lampe(v, "LEGENDE_FUEL_AUTO") > 0 and lampe(v, "LUEUR_GAU_019_LUM_AUTO") > 0, "IGNITION, FUEL SEL et DE ICE sur AUTO, en bleu"); appui(v, "FUEL_SEL"); dit(lampe(v, "LEGENDE_FUEL_MAN") > 0 and lampe(v, "LEGENDE_FUEL_AUTO") == 0, "FUEL SEL sur MAN, en vert"); dit(v.A["racc"] == 3, "réservoir droit choisi, le plus plein", v.A["racc"])
    r = demarre(v); note("démarrage : " + ", ".join("%s à %s s (Ng %s %%)" % ((k,) + x) for k, x in r.items() if k != "ordres")); dit(r.get("demarreur", (99,))[0] < 1.5 and r.get("pompe", (99,))[0] < 1.5, "STARTER : démarreur et pompe en route en moins d'une seconde et demie", r.get("demarreur")); dit("feu" in r and 8 <= r["feu"][1] <= 20, "allumage après Ng 8 %", r.get("feu")); dit("demarreur coupé" in r and 43 <= r["demarreur coupé"][1] <= 50, "démarreur coupé vers Ng 45 %", r.get("demarreur coupé")); dit("pompe coupée" in r and 43 <= r["pompe coupée"][1] <= 56, "pompe auxiliaire arrêtée seule", r.get("pompe coupée"))
    dit("ralenti" in r and v.A["comb"] == 1 and v.A["ng"] > 57, "ralenti établi", (v.A["ng"],)); dit(val(v, "DEMARREUR") == 0, "STARTER revenu au repos"); dit(v.gen1 > 27, "la génératrice principale débite", v.gen1); n = collections.Counter(x[1] for x in r["ordres"]); dit(all(x <= 3 for x in n.values()), "chaque ordre n'est envoyé qu'une fois ou deux", dict(n)); note("ordres du démarrage : " + ", ".join("%s ×%d" % x for x in n.items()))
    dit(set(cas(v)) == {"PRESSU_OFF", "PITOT_FROID", "PALETTE_FROIDE"}, "après démarrage : restent PRESSU OFF, PITOT NO HT, STALL NO HEAT", cas(v)); r0 = v.A["racc"]; appui(v, "SHIFT"); v.attend(1.); dit(v.A["racc"] != r0, "SHIFT change de réservoir", (r0, v.A["racc"])); vers(v, "GENERATRICE", "STBY"); v.attend(2.); dit(v.A["alt2"] == 1 and v.volt["BusPrincipal"] > 27, "essai de la génératrice de secours : plus de 27 V", v.volt["BusPrincipal"]); vers(v, "GENERATRICE", "MAIN"); apres(v); v.attend(3.)
    dit(not cas(v), "liste « après démarrage » faite : plus aucun message", cas(v)); marche = {i: val(v, i) for i in dep}
    a = arrete(v); dit(a == (0, 0), "ENGINE MODE sur OFF : vanne fermée, moteur éteint", a); dit(not (vivants(v) - {c for c, y in ELEC["circuits"].items() if y["barre"] == "BATT_BUS"}) and not any(ecrans(v)) and not allumees(v), "avion arrêté : écrans noirs, aucun voyant", allumees(v)); vers(v, "BARRE_SECOURS", "ISOLE"); dit(not vivants(v), "barre baissée : plus aucun circuit"); k = len(v.trace); v.attend(60); dit(not depuis(v, k, "KHB"), "avion arrêté : plus aucun ordre pendant une minute", noms(depuis(v, k)))
    # tout rallumer : même état qu'au premier démarrage
    v.A.update(fg=70., fd=90.); vers(v, "BARRE_SECOURS", "NORMAL"); prepare(v); r2 = demarre(v); dit("ralenti" in r2 and abs(r2["ralenti"][0] - r["ralenti"][0]) < 4, "second démarrage, comme le premier", r2.get("ralenti")); apres(v); vers(v, "FEUX_ECLATS", "ON"); v.attend(3.)
    m2 = {i: val(v, i) for i in dep}; dit({k: x for k, x in m2.items() if k != "SOURCE"} == {k: x for k, x in marche.items() if k != "SOURCE"} and not cas(v), "tout éteint puis tout rallumé : mêmes positions, aucun message", ({k: (marche[k], m2[k]) for k in dep if marche[k] != m2[k]}, cas(v)))


def banc_moteur():
    """abandon, ventilation, démarrage automatique, départ moteur en marche"""
    v = vol(); v.attend(6); prepare(v); appui(v, "CAPOT_MOTEUR"); vers(v, "ENGINE_MODE", "RUN"); vers(v, "AUX_BP", "AUTO"); v.clic("DEMARREUR"); v.attend(12.); dit(v.A["dem"] == 1, "démarrage en cours", v.A["dem"]); v.clic("DEMARREUR"); v.attend(4.); dit((v.A["vanne"], v.A["comb"], v.A["dem"]) == (0, 0, 1), "second appui sur STARTER, moteur allumé : abandon, vanne fermée, puis la régulation ventile", (v.A["vanne"], v.A["comb"], v.A["dem"])); v.attend(35.); dit((v.A["comb"], v.A["dem"]) == (0, 0), "la ventilation finit seule après 30 s, pas de reprise", (v.A["comb"], v.A["dem"])); dit(val(v, "ENGINE_MODE") == 1, "après un abandon, ENGINE MODE reste sur RUN"); v.clic("DEMARREUR"); v.attend(60.); dit(v.A["comb"] == 1 and v.A["ng"] > 55, "nouvel essai réussi", (v.A["comb"], v.A["ng"]))
    v = vol(); v.attend(6); prepare(v); v.clic("DEMARREUR"); v.attend(10.); dit(v.A["dem"] == 1 and v.A["vanne"] == 0, "ENGINE MODE sur OFF : STARTER ventile le moteur, vanne fermée", (v.A["dem"], v.A["vanne"])); v.attend(35.); dit(v.A["dem"] == 0 and v.A["comb"] == 0, "la ventilation s'arrête seule", v.A["dem"])
    v = vol(); v.attend(8); v.A.update(bat=1, alt=1, all=1); v.attend(.3); v.attente.append(("STARTER1_SET", [1.], "clavier")); v.attend(2.5); e = {i: val(v, i) for i in ("SOURCE", "GENERATRICE", "ENGINE_MODE", "AUX_BP", "AP_TRIMS")}; dit(e == dict(SOURCE=1, GENERATRICE=1, ENGINE_MODE=1, AUX_BP=2, AP_TRIMS=2), "Ctrl+E : les interrupteurs suivent", e); v.attend(70.); dit(v.A["comb"] == 1 and v.A["ng"] > 55, "Ctrl+E : le moteur démarre", v.A["ng"]); v.attend(4.)
    dit(v.cmd("BLEED") == 1 and v.cmd("FAN") == 1 and v.cmd("OXYGENE_POS") == 0 and v.cmd("PITOT") == 1 and not cas(v), "Ctrl+E : BLEED, FAN, OXYGEN et PITOT se mettent en marche, aucun message", (v.cmd("BLEED"), v.cmd("FAN"), v.cmd("OXYGENE_POS"), v.cmd("PITOT"), cas(v)))
    v = vol(**PISTE); v.attend(8); e = {i: val(v, i) for i in ("SOURCE", "GENERATRICE", "ENGINE_MODE", "AUX_BP", "AP_TRIMS", "FEUX_NAV", "FEUX_ECLATS", "AIR_MOTEUR", "VENTILATION", "OXYGENE")}; dit(e == dict(SOURCE=1, GENERATRICE=1, ENGINE_MODE=1, AUX_BP=2, AP_TRIMS=2, FEUX_NAV=1, FEUX_ECLATS=1, AIR_MOTEUR=1, VENTILATION=1, OXYGENE=0), "départ en piste, moteur en marche : les commandes sont déjà en place", e); L = noms(v.ordres()); dit(not [x for x in L if re.search("VALVE|BATTERY|ALTERN|STARTER|TRIM", x)], "départ en piste : rien n'est coupé ni relancé", L); dit(not cas(v), "départ en piste : aucun message", cas(v))
    v = vol(**CROISIERE); v.attend(8); dit(v.A["comb"] == 1 and v.A["pa"] == 1 and not cas(v), "départ en croisière : moteur et pilote automatique en marche, aucun message", (v.A["comb"], v.A["pa"], cas(v))); L = noms(v.ordres()); dit(not [x for x in L if re.search("VALVE|BATTERY|ALTERN|STARTER|TRIM|GEAR|AUTOPILOT", x)], "départ en croisière : rien n'est coupé ni relancé", L)
    vers(v, "ENGINE_MODE", "OFF"); v.attend(3.); dit(v.A["comb"] == 0, "ENGINE MODE sur OFF arrête le moteur en vol"); vers(v, "ENGINE_MODE", "RUN"); v.attend(20.); v.clic("DEMARREUR"); v.attend(60.); dit(v.A["comb"] == 1, "rallumage en vol au démarreur, Ng retombé", (v.A["comb"], v.A["ng"]))
    v = vol(**PISTE); v.attend(8); appui(v, "ALLUMAGE"); v.attend(.6); dit(v.A["all"] == 2 and lampe(v, "LEGENDE_ALLUMAGE_ON") > 0, "IGNITION sur ON : bougies en continu, inscription verte", v.A["all"]); appui(v, "ALLUMAGE"); v.attend(1.); dit(v.A["all"] == 1 and lampe(v, "LEGENDE_ALLUMAGE_AUTO") > 0, "IGNITION de retour sur AUTO, en bleu", v.A["all"])


# ------------------------------------------------------------------ carburant
def banc_carburant():
    v = vol(**dict(PISTE, fg=100., fd=100.)); v.attend(8); L = []; r = v.A["racc"]
    for _ in range(170 * 30):
        v.pas()
        if v.A["racc"] != r: r = v.A["racc"]; L.append(round(v.t, 1))
    dit(len(L) >= 2 and abs(L[1] - L[0] - 75) < 1.5, "au sol : changement de réservoir toutes les 75 s", L); appui(v, "FUEL_SEL"); r = v.A["racc"]; v.attend(90.); dit(v.A["racc"] == r and lampe(v, "LEGENDE_FUEL_MAN") > 0, "FUEL SEL sur MAN : plus de changement"); appui(v, "SHIFT"); v.attend(1.); dit(v.A["racc"] != r, "SHIFT change de réservoir en MAN aussi"); appui(v, "FUEL_SEL")
    vers(v, "SELECTEUR_CARBURANT", "RIGHT"); v.attend(1.); a = v.A["racc"]; vers(v, "SELECTEUR_CARBURANT", "LEFT"); v.attend(1.); dit((a, v.A["racc"]) == (3, 2) and v.A["comb"] == 1, "la poignée choisit le réservoir, le moteur tourne", (a, v.A["racc"])); v.clic("DISJ_074"); r = v.A["racc"]; v.attend(90.); dit(v.A["racc"] == r, "disjoncteur FUEL SEL tiré : plus de changement automatique"); v.clic("DISJ_074"); v.attend(80.); dit(v.A["racc"] != r, "repoussé : il reprend")
    vers(v, "SELECTEUR_CARBURANT", "LEFT"); v.attend(3.); v.roue("SELECTEUR_CARBURANT", 1, 3); dit(val(v, "SELECTEUR_CARBURANT") == 1 and v.A["vanne"] == 1, "roulette rapide : la poignée s'arrête à droite"); vers(v, "SELECTEUR_CARBURANT", "OFF"); v.attend(4.); dit(v.A["vanne"] == 0 and v.A["comb"] == 0, "OFF : vanne fermée, moteur arrêté", (v.A["vanne"], v.A["comb"]))
    v = vol(**CROISIERE); L = []; r = v.A["racc"]
    for _ in range(int(640 * 10)):
        v.pas(.1)
        if v.A["racc"] != r: r = v.A["racc"]; L.append(round(v.t, 1))
    dit(len(L) >= 2 and abs(L[-1] - L[-2] - 300) < 8, "en vol : changement toutes les 5 minutes", L)
    v = vol(**dict(CROISIERE, fg=.4, fd=50.)); v.attend(12.); dit(v.A["racc"] == 3, "réservoir gauche vide : passage seul sur le droit", v.A["racc"])


# ------------------------------------------------------------------ mêmes gestes sur l'ancien poste et sur le nouveau, avec le moteur détaillé réglé sur les enregistrements du jeu
def banc_monde():
    import os, sys
    T = "H:/TBM 980/TBM 960/TBM projet tempo/"; B = T + "cockpit_d/comportements/"; sys.path.append(T + "relecture_070/verif_moteur"); import monde; inconnus = set()

    class W(monde.Monde):
        def lit(s, n):
            try: return super().lit(n)
            except KeyError:
                if not ("CIRCUIT ON" in n or "BUS VOLTAGE" in n or "BREAKER PULLED" in n): inconnus.add(n)
                return s.bus() if "BUS VOLTAGE" in n else 0. if "BREAKER PULLED" in n else float(s.bus() > 1)

    def suite(poste, ph, oat):
        w = W(helice=B + "reference/TBM960_HELICE.xml", poste=poste, phase_p=ph); w.oat = oat; r = []; e = lambda nom: r.append((nom, int(w.L["FADEC_ETAT"]), round(w.n1, 1), w.dem, w.vanne, w.feu, int(w.L["ENGINE_MODE"]), w.L["SELECTEUR"] == 2, int(w.L.get("DEM_NB", 0))))
        w.starter(); w.avance(9.); e("allumage"); w.avance(60.); e("ralenti"); w.mode(0); w.avance(40.); e("ENGINE MODE OFF"); w.mode(1); w.avance(1.); w.starter(); w.avance(9.); w.starter(); w.avance(4.); e("abandon"); w.avance(40.); e("après la ventilation"); w.starter(); w.avance(60.); e("nouveau départ"); w.source(0); w.avance(3.); e("SOURCE OFF moteur en marche"); w.source(1); w.selecteur_off(); w.avance(20.); e("sélecteur OFF"); return r
    for ph, oat in ((0., 15.), (.03, 15.), (.07, -20.), (.05, 38.)):
        a, b = suite(B + "reference/TBM960_POSTE.xml", ph, oat), suite(B + "TBM960_COCKPIT.xml", ph, oat); dit(a == b, "décalage %.2f s, %d °C : le moteur répond comme avec l'ancien poste" % (ph, oat), [(x, y) for x, y in zip(a, b) if x != y]); f = {x[0]: x[1:] for x in b}
        dit(f["ralenti"][4] == 1 and f["ENGINE MODE OFF"][4] == 0 and f["abandon"][2:5] == (1, 0, 0) and f["nouveau départ"][4] == 1 and f["SOURCE OFF moteur en marche"][4] == 1 and f["sélecteur OFF"][4] == 0, "départ, arrêt, abandon, nouveau départ, coupure par le sélecteur", b)
    dit(not inconnus, "aucun nom inconnu du moteur détaillé", sorted(inconnus))


# ------------------------------------------------------------------ dégivrage
def touches(v): return {k: next((c for c in ("BLANC", "OFF", "BLEU", "ON_BLEU", "VERT", "ON_VERT", "ROUGE") if "LUEUR_%s_LUM_%s" % (g, c) in v.C and lampe(v, "LUEUR_%s_LUM_%s" % (g, c)) > 0 and not (c == "OFF" and any(lampe(v, "LUEUR_%s_LUM_%s" % (g, x)) > 0 for x in ("ON_BLEU", "ON_VERT")))), "?").replace("ON_", "").replace("OFF", "BLANC") for g, k in (("GAU_020", "SEP"), ("GAU_021", "BOU"), ("GAU_022", "HEL"), ("GAU_023", "VIT"))}
def banc_givre():
    tout = lambda c: dict(SEP=c, BOU=c, HEL=c, VIT=c)
    v = vol(**dict(CROISIERE, haut=12000., oat=-8.)); v.attend(8); avion_regle(v); v.attend(3.); dit(touches(v) == tout("BLANC") and lampe(v, "LUEUR_GAU_019_LUM_AUTO") > 0 and not cas(v), "AUTO, sans givre : tout est arrêté, aucun message", (touches(v), cas(v))); dit((v.A["cellule"], v.A["hdeg"], v.A["vitre"], v.A["antigivre"]) == (0, 0, 0, 0), "aucun dégivrage en route")
    v.A["nuage"] = 1; v.attend(2.); t = touches(v); dit(t == tout("BLEU") and "GIVRE" in cas(v), "givre détecté : tout se met en marche, en bleu, ICE DETECTED", (t, cas(v))); dit((v.A["cellule"], v.A["hdeg"], v.A["vitre"]) == (1, 1, 1), "boudins, hélice et pare-brise en route", (v.A["cellule"], v.A["hdeg"], v.A["vitre"])); v.attend(42.); dit(v.A["antigivre"] == 1 and v.cmd("SEPARATEUR_POS") == 100 and cas(v).get("SEPARATEUR") == 1, "séparateur sorti en 40 s", (v.A["antigivre"], v.cmd("SEPARATEUR_POS"), cas(v)))
    appui(v, "SEPARATEUR"); appui(v, "BOUDINS"); v.attend(1.); dit(v.cmd("SEPARATEUR") == 1 and v.cmd("BOUDINS") == 1, "AUTO avec givre : les touches n'arrêtent rien"); appui(v, "DEGIV_MODE"); v.attend(1.); dit(touches(v) == tout("VERT") and lampe(v, "LUEUR_GAU_019_LUM_MAN") > 0 and "GIVRE" not in cas(v), "touche de mode : MAN, tout en marche, en vert", (touches(v), cas(v)))
    for i, k, a in (("BOUDINS", "BOU", "cellule"), ("HELICE_DEGIV", "HEL", "hdeg"), ("PAREBRISE", "VIT", "vitre")): appui(v, i); v.attend(1.); x = touches(v)[k], v.A[a]; appui(v, i); v.attend(1.); dit(x == ("BLANC", 0) and touches(v)[k] == "VERT" and v.A[a] == 1, "MAN : %s s'arrête et repart seul" % i, (x, touches(v)[k], v.A[a]))
    v.A["nuage"] = 0; v.attend(64.); dit(cas(v).get("GIVRE") == 1, "MAN, une minute sans givre : NO ICE DETECTED", cas(v)); appui(v, "DEGIV_MODE"); v.attend(2.); dit(v.cmd("BOUDINS") == 0 and v.A["cellule"] == 0 and v.cmd("SEPARATEUR") == 0, "retour sur AUTO sans givre : tout s'arrête", touches(v)); v.attend(42.); dit(touches(v) == tout("BLANC") and v.A["antigivre"] == 0 and not cas(v), "séparateur rentré, aucun message", (touches(v), cas(v)))
    appui(v, "SEPARATEUR"); v.attend(41.); dit(cas(v) == {"SEPARATEUR": 1} and lampe(v, "LUEUR_GAU_020_LUM_ON_BLEU") > 0, "AUTO sans givre : INERT SEP sort à la demande, INERT SEP ON", cas(v)); appui(v, "SEPARATEUR"); v.attend(41.); dit(not cas(v), "puis rentre")
    # pannes : un disjoncteur par système
    v.A["nuage"] = 1; v.attend(3.)
    for d, c, m, k in (("DISJ_039", "BOUDINS", "CAS_BOUDINS", "BOU"), ("DISJ_050", "HELICE_DEGIV", "CAS_HELICE_DEGIV", "HEL")): v.clic(d); v.attend(2.); a = cas(v).get(c), touches(v)[k]; v.clic(d); v.attend(2.); dit(a == (2, "ROUGE") and cas(v).get(c) is None and touches(v)[k] == "BLEU", "%s tiré : %s en panne, touche rouge, message ambre ; repoussé : il repart" % (d, c), (a, cas(v), touches(v)[k]))
    v.clic("DISJ_049"); v.attend(1.); dit(cas(v).get("GIVRE_PANNE") == 2, "ICE DETEC tiré : ICE DETECTION FAIL", cas(v)); v.clic("DISJ_049"); v.attend(1.); v.clic("DISJ_069"); v.attend(1.); a = v.A["vitre"]; v.clic("DISJ_041"); v.attend(1.); dit((a, v.A["vitre"]) == (1, 0), "pare-brise : il faut couper les deux vitres pour l'arrêter", (a, v.A["vitre"])); v.clic("DISJ_069"); v.clic("DISJ_041"); v.attend(1.)
    v.A["comb"] = 0; v.A["vanne"] = 0; v.attend(1.); c = cas(v); dit(c.get("VIDE") == 2 and c.get("BOUDINS") == 2 and c.get("HELICE_SOL") == 2, "moteur arrêté : plus d'air pour les boudins, hélice chauffée sans tourner", c)
    # pitots
    v = vol(**PISTE); v.attend(8); appui(v, "PITOTS"); v.attend(1.); c = cas(v); dit(c == {"PITOT_FROID": 3, "PALETTE_FROIDE": 2} and (v.A["pitot1"], v.A["pitot2"]) == (0, 0) and lampe(v, "LUEUR_GAU_024_LUM_OFF") > 0, "PITOT sur OFF, moteur en marche : PITOT NO HT L-R, STALL NO HEAT", (c, v.A["pitot1"])); appui(v, "PITOTS"); v.attend(1.); dit(not cas(v) and (v.A["pitot1"], v.A["pitot2"]) == (1, 1) and lampe(v, "LUEUR_GAU_024_LUM_ON") > 0, "PITOT sur ON : plus de message, inscription verte", cas(v))
    v.clic("DISJ_042"); v.attend(1.); a = cas(v); v.clic("DISJ_042"); v.clic("DISJ_070"); v.attend(1.); b = cas(v); dit(a == {"PITOT_FROID": 1} and b == {"PITOT_FROID": 2, "PALETTE_FROIDE": 2}, "chaque disjoncteur de pitot donne son message", (a, b)); v = vol(bat=1, avio=1); v.attend(8); appui(v, "PITOTS"); v.attend(1.); c = cas(v); dit(c.get("PITOT_CHAUD") == 3 and c.get("PALETTE_CHAUDE") == 2, "visite avant vol, PITOT sur ON, moteur arrêté : PITOT HT ON L-R, STALL HEAT ON", c)


# ------------------------------------------------------------------ pression de cabine
def monte(v, but, vz=2500., pas=.1):
    pire = 0.
    while abs(v.A["haut"] - but) > 1:
        d = max(-abs(vz) * pas / 60, min(abs(vz) * pas / 60, but - v.A["haut"])); v.A["haut"] += d; v.A["vz"] = d / pas * 60; v.A["oat"] = 15 - .00198 * v.A["haut"]; v.pas(pas); pire = max(pire, v.cmd("CAB_DP"))
    v.A["vz"] = 0.; return pire


def tient(v, sec, pas=.1):
    for _ in range(int(sec / pas)): v.pas(pas)


def banc_pression():
    seuls = {"AUTO_LENT", "AUTO_CABINE", "AUTO_DEPART", "AUTO_OXYGENE", "AUTO_TEMPERATURE", "AUTO_DIVERS", "AUTO_ELECTRICITE", "AUTO_ELECTRICITE_2", "ALARMES", "ALARMES_B", "AIR_MOTEUR", "DUMP", "CAPOT_DUMP", "LUEUR_CEN_040_LUM_DUMP", "LUEUR_CEN_040_LUM_NORM", "AIR_SECOURS", "VERROU_AIR_SECOURS", "DISJ_027", "DISJ_054", "DISJ_013", "DISJ_033", "DISJ_028", "DISJ_053"}
    neuf = lambda **e: (lambda v: (v.pose("COCKPIT_PRET", 100), v.pose("OXYGENE_POS", 0), v.pose("OXY_PASSAGERS_POS", 1), v.pose("SOURCE", 1), v.pose("GENERATRICE", 1), v.pose("BARRE", 1), v.pose("POSTE_PRET", 100), v)[-1])(vol(seuls, **dict(dict(CROISIERE, haut=0., vit=150.), **e)))
    v = neuf(); vers(v, "AIR_MOTEUR", "AUTO"); tient(v, 8); pire = 0.; T = []
    for h in (6500, 14500, 20000, 27000, 31000): pire = max(pire, monte(v, h, 1800.)); tient(v, 60); T.append((h, round(v.cmd("CAB_ALT")), round(v.cmd("CAB_DP"), 2)))
    note("cabine en montée (avion ft, cabine ft, écart psi) : %s" % T); attendu = {6500: 1200, 14500: 3800, 27000: 7930, 31000: 9800}; dit(all(abs(c - attendu[h]) <= 150 for h, c, _ in T if h in attendu), "l'altitude de cabine suit le tableau du manuel à 150 ft près", T); dit(pire <= 6.25 and not {"CAB_DP", "CAB_ALT"} & set(cas(v)), "écart de pression au plus 6,2 psi, aucun message", (pire, cas(v)))
    vers(v, "AIR_MOTEUR", "OFF"); t0 = v.t; dit(cas(v).get("PRESSU_OFF") == 3, "BLEED sur OFF : PRESSU OFF", cas(v))
    while "CAB_ALT" not in cas(v) and v.t < t0 + 900: v.pas(.1)
    dit("CAB_ALT" in cas(v) and "USE_OXY" in cas(v) and v.cmd("CAB_ALT") > 10000, "la cabine monte : CABIN ALTITUDE et USE OXYGEN au-dessus de 10 000 ft", (round(v.t - t0), v.cmd("CAB_ALT"), cas(v))); vers(v, "AIR_MOTEUR", "AUTO"); tient(v, 400); dit(v.cmd("CAB_ALT") < 9850 and not cas(v), "BLEED de retour sur AUTO : la cabine redescend, messages éteints", (v.cmd("CAB_ALT"), cas(v)))
    appui(v, "CAPOT_DUMP"); appui(v, "DUMP"); tient(v, 60); dit(abs(v.cmd("CAB_ALT") - 14300) < 60, "DUMP : la cabine monte à 14 300 ft et s'y tient", v.cmd("CAB_ALT")); dit(lampe(v, "LUEUR_CEN_040_LUM_DUMP") > 0 and lampe(v, "LUEUR_CEN_040_LUM_NORM") == 0, "inscription DUMP ambre"); appui(v, "CAPOT_DUMP"); v.attend(1.); dit(v.cmd("DUMP") == 0 and lampe(v, "LUEUR_CEN_040_LUM_NORM") > 0, "cache rabattu : DUMP revient sur NORM"); tient(v, 900); dit(v.cmd("CAB_ALT") < 9850, "la cabine redescend", v.cmd("CAB_ALT"))
    appui(v, "VERROU_AIR_SECOURS"); tient(v, 400); dit(v.cmd("RAM_AIR") == 1 and abs(v.cmd("CAB_ALT") - 31000) < 200 and v.cmd("CAB_DP") < .1, "RAM AIR tirée par son verrou : la cabine rejoint l'altitude de l'avion", (v.cmd("CAB_ALT"), v.cmd("CAB_DP"))); appui(v, "VERROU_AIR_SECOURS")
    # régulateur : une voie suffit ; sans calculateur, secours à 9 800 ft
    v = neuf(haut=20000.); vers(v, "AIR_MOTEUR", "AUTO"); tient(v, 60); a = v.cmd("CAB_ALT"); v.clic("DISJ_027"); tient(v, 60); dit(v.cmd("CPCS") == 1 and abs(v.cmd("CAB_ALT") - a) < 60 and cas(v) == {"ECS": 2}, "CPCS PWR1 tiré : l'autre voie tient la cabine, message ECS", (v.cmd("CPCS"), v.cmd("CAB_ALT") - a, cas(v)))
    v.clic("DISJ_054"); tient(v, 60); dit(v.cmd("CPCS") == 0 and v.cmd("CAB_ALT") > a + 100, "les deux voies tirées : la cabine n'est plus tenue", (v.cmd("CPCS"), v.cmd("CAB_ALT"))); v.clic("DISJ_027"); v.clic("DISJ_054"); v.clic("DISJ_013"); v.clic("DISJ_033"); tient(v, 600); dit(cas(v).get("PRESSU_BACKUP") == 2 and abs(v.cmd("CAB_ALT") - 9800) < 60, "ADC 1 et 2 tirés : régulation de secours à 9 800 ft", (cas(v), v.cmd("CAB_ALT")))
    v.clic("DISJ_013"); v.clic("DISJ_033"); v.clic("DISJ_028"); tient(v, 2); dit(cas(v).get("PRESSU_OFF") == 3, "CAB BLEED tiré : PRESSU OFF", cas(v)); v.clic("DISJ_028")
    # descente et atterrissage : la cabine est au niveau du sol, la porte peut s'ouvrir
    v = neuf(haut=24000.); vers(v, "AIR_MOTEUR", "AUTO"); tient(v, 60); monte(v, 0., 1500.); v.A.update(sol=1, vit=0., gnd=0.); tient(v, 60); dit(v.cmd("CAB_DP") < .05 and v.cmd("CAB_ALT") < 50, "posé : plus d'écart de pression", (v.cmd("CAB_DP"), v.cmd("CAB_ALT")))
    # température : 0 à 100 % = 16 à 30 °C ; FAN haut va plus vite ; DEFOG s'arrête seul
    v = vol(**dict(PISTE, oat=-10.)); v.attend(8); v.pose("POSTE_TEMP", 5.); v.roue("TEMPERATURE", 1, 40); dit(v.cmd("TEMP") == 100, "TEMP au maximum", v.cmd("TEMP")); a = v.cmd("POSTE_TEMP"); tient(v, 60); b = v.cmd("POSTE_TEMP"); vers(v, "VENTILATION", "V4"); tient(v, 60); c = v.cmd("POSTE_TEMP"); vers(v, "VENTILATION", "OFF"); tient(v, 60); d = v.cmd("POSTE_TEMP"); dit(b > a and c > b and d - c < b - a, "le poste se réchauffe, moins vite sans ventilation", (round(a, 2), round(b, 2), round(c, 2), round(d, 2)))
    appui(v, "DESEMBUAGE"); dit(lampe(v, "LUEUR_CEN_046_LUM_VERT") > 0, "DEFOG allumé"); tient(v, 590); a = v.cmd("DESEMBUAGE"); tient(v, 20); dit((a, v.cmd("DESEMBUAGE")) == (1, 0), "DEFOG s'arrête seul après 10 minutes", (a, v.cmd("DESEMBUAGE")))


# ------------------------------------------------------------------ oxygène et masques
def banc_oxygene():
    v = vol(**CROISIERE); v.attend(8); avion_regle(v); v.pose("CAB_ALT", 8000); p0 = v.cmd("OXY_PSI"); dit(p0 == 1850 and v.cmd("OXY_DEBIT") == 0, "bouteille pleine, aucun débit", (p0, v.cmd("OXY_DEBIT")))
    for m, x in (("01", "pilote"), ("02", "place droite")):
        dit(v.visible("MASQUE_%s_VISIBLE" % m), "masque %s dans sa coupelle" % x); a, g = ("AILETTE_01", "AILETTE_03") if m == "01" else ("AILETTE_03", "AILETTE_01"); v.clic(a); v.attend(.2); w = v.pct(a + "_MOUVEMENT"), v.pct(g + "_MOUVEMENT"); v.attend(1.6); dit(v.cmd("MASQUE_" + m) == 1 and not v.visible("MASQUE_%s_VISIBLE" % m), "ailettes pincées : masque %s mis" % x); dit(list(w[0].values())[0] == 100 and list(w[1].values())[0] == 0, "seules les ailettes du masque %s se pincent" % x, w); dit(abs(v.cmd("OXY_DEBIT") - 5.6) < .01, "débit normal, 5,6 l/min", v.cmd("OXY_DEBIT")); t = list(v.pct("TEMOIN_DEBIT_" + m).values())[0]
        vers(v, "MELANGE_" + m, "PUR"); v.attend(1.2); b = v.cmd("OXY_DEBIT"); vers(v, "SURPRESSION_" + m, "EMERGENCY"); v.attend(1.2); c = v.cmd("OXY_DEBIT"); dit((round(b, 1), round(c, 1)) == (12., 20.), "oxygène pur puis EMERGENCY : la bouteille se vide plus vite", (b, c)); vers(v, "MELANGE_" + m, "N"); vers(v, "SURPRESSION_" + m, "NORMAL"); v.clic("COUPELLE_" + m); v.attend(1.6); dit(v.cmd("MASQUE_" + m) == 0 and v.visible("MASQUE_%s_VISIBLE" % m) and v.cmd("OXY_DEBIT") == 0, "clic sur la coupelle : masque rangé, plus de débit", v.cmd("OXY_DEBIT")); dit(t != list(v.pct("TEMOIN_DEBIT_" + m).values())[0], "le témoin de débit a changé")
        t0 = list(v.pct("TEMOIN_DEBIT_" + m).values())[0]; v.clic("ESSAI_MASQUE_" + m); v.attend(.2); t1 = list(v.pct("TEMOIN_DEBIT_" + m).values())[0]; v.attend(2.); dit(t1 != t0 and list(v.pct("TEMOIN_DEBIT_" + m).values())[0] == t0, "PRESS TO TEST : témoin rouge un instant", (t0, t1))
    v.clic("MASQUE_01"); v.attend(1.5); vers(v, "OXYGENE", "OFF"); v.attend(1.5); dit(v.cmd("OXY_DEBIT") == 0, "OXYGEN sur OFF : plus de débit"); vers(v, "OXYGENE", "ON"); v.pose("OXY_CONSO", 1300); v.attend(1.5); dit(v.cmd("OXY_DEBIT") == 0, "bouteille vide : plus de débit"); v.pose("OXY_CONSO", 0); v.clic("MASQUE_01")
    appui(v, "CAPOT_OXYGENE"); vers(v, "OXYGENE_PASSAGERS", "DEPLOY"); v.attend(1.5); dit(v.cmd("MASQUES_SORTIS") == 1 and v.cmd("OXY_DEBIT") > 8, "DEPLOY : masques des passagers sortis, débit", v.cmd("OXY_DEBIT")); appui(v, "CAPOT_OXYGENE"); v.attend(1.); dit(val(v, "OXYGENE_PASSAGERS") == 1, "cache rabattu : retour sur STBY")
    v = vol(**CROISIERE); v.attend(8); avion_regle(v); appui(v, "VERROU_AIR_SECOURS"); v.attend(75.); dit(v.cmd("CAB_ALT") > 13500 and v.cmd("MASQUES_SORTIS") == 1, "cabine au-dessus de 13 500 ft : les masques des passagers sortent seuls", v.cmd("CAB_ALT")); v.pose("OXY_ROBINET_FERME", 1); v.attend(1.5); dit(cas(v).get("O2_CYL") == 3, "robinet de bouteille fermé : O2 CYL CLOSED", cas(v))
    for k in range(400): v.pose("OXY_CONSO", 0) if k == 0 else None; v.pose("OXY_ROBINET_FERME", 0); v.pas(1.)
    dit(v.cmd("OXY_PSI") < 1850, "la pression de la bouteille baisse", v.cmd("OXY_PSI"))


# ------------------------------------------------------------------ éclairage du poste
def banc_eclairage():
    v = vol(bat=1, avio=1, jour=3, lux=0.); [v.pot.__setitem__(k, 100) for k in (4, 5, 6, 8)]; v.attend(3.); a = [v.pot[k] for k in (4, 5, 6, 8)]; vers(v, "LUM_CABINE", "ON"); appui(v, "LUM_DISJONCTEURS"); v.attend(1.); b = [v.pot[k] for k in (4, 5, 6, 8)]; vers(v, "LUM_CABINE", "OFF"); appui(v, "LUM_DISJONCTEURS"); v.attend(1.); c = [v.pot[k] for k in (4, 5, 6, 8)]
    dit(a == [0, 0, 0, 0] and b == [100, 0, 0, 100] and c == [0, 0, 0, 0], "rhéostats cabine, plafonniers et CB LIGHT : à 0 tant que la commande est coupée, même si le jeu les donne à 100 au départ", (a, b, c))
    v = vol(bat=1, avio=1, jour=3, lux=1.); v.attend(8); F = v.feux; dit(not F["Circuit_PANEL_LIGHT"] and not F["Circuit_PEDESTAL"] and v.lampe("GRAVURES_PLAFOND_GRAVURES") == 0, "PANEL à fond à gauche : tout éteint"); v.roue("LUM_PANNEAU", 1, 12); v.attend(1.); a = v.cmd("LUM_PANNEAU"), v.pot[3], v.lampe("GRAVURES_PLAFOND_GRAVURES"), v.lampe("VERTE_N"); v.roue("LUM_PANNEAU", 1, 30); v.attend(1.); b = v.cmd("LUM_PANNEAU"), v.pot[3], v.lampe("GRAVURES_PLAFOND_GRAVURES"), v.lampe("VERTE_N")
    dit(F["Circuit_PANEL_LIGHT"] and F["Circuit_PEDESTAL"] and abs(a[0] - a[1]) < 1.1 and b[1] == 100 and 0 < a[2] < b[2], "PANEL : lampes, potentiomètre 3 et inscriptions suivent le bouton", (a, b)); note("nuit, inscriptions du plafond : %.3f à %d %%, %.3f à fond ; verte du train %.3f puis %.3f" % (a[2], a[0], b[2], a[3], b[3]))
    v.clic("DISJ_061"); v.attend(.5); dit(v.lampe("GRAVURES_PLAFOND_GRAVURES") == 0 and not v.courant("Circuit_PANEL_LIGHT"), "PANEL LIGHT tiré : inscriptions éteintes"); v.clic("DISJ_061"); v.roue("LUM_PANNEAU", -1, 60); v.attend(1.); dit(not F["Circuit_PANEL_LIGHT"] and v.lampe("GRAVURES_PLAFOND_GRAVURES") == 0, "PANEL ramené à gauche : éteint")
    appui(v, "PLAFONNIER_G"); dit(not F["Circuit_PLAFONNIER_G"] and lampe(v, "LUEUR_SUP_028_LUM") == 0, "plafonnier touché, CABIN sur OFF : il reste éteint"); vers(v, "LUM_CABINE", "ON"); v.attend(.6); dit(F["Circuit_PLAFONNIER_G"] and not F["Circuit_PLAFONNIER_D"] and F["CircuitCabine"] and F["Circuit_CABIN"], "CABIN sur ON : le plafonnier choisi et les lampes de cabine s'allument", {k: x for k, x in F.items() if x}); L = [v.pot[5]]
    for _ in range(3): appui(v, "PLAFONNIER_G", laisse=1.); L.append(v.pot[5] if F["Circuit_PLAFONNIER_G"] else 0)
    dit(L == [100, 60, 30, 0], "plafonnier : 100, 60, 30 %, éteint", L); appui(v, "PLAFONNIER_D"); dit(F["Circuit_PLAFONNIER_D"] and lampe(v, "LUEUR_SUP_029_LUM") > 0 and lampe(v, "LUEUR_SUP_028_LUM") == 0, "chaque plafonnier est indépendant"); vers(v, "LUM_CABINE", "OFF"); v.attend(1.); dit(not F["Circuit_PLAFONNIER_D"] and not F["Circuit_CABIN"] and not F["CircuitCabine"], "CABIN sur OFF éteint tout", {k: x for k, x in F.items() if x})
    appui(v, "LUM_DISJONCTEURS"); v.attend(.6); dit(F["Circuit_CB_LIGHT"] and lampe(v, "LUEUR_DRO_010_LUM") > 0 and lampe(v, "LUEUR_GAU_012_LUM_VERT") > 0, "CB LIGHT : réglette allumée, inscription verte"); appui(v, "PHARE_GIVRE"); v.attend(1.); dit(F["CircuitGivre"] and lampe(v, "LUEUR_GAU_018_LUM_VERT") > 0, "ICE LIGHT : phare d'aile allumé"); v.feux["CircuitGivre"] = 0; v.attend(1.); dit(v.cmd("LUM_GIVRE") == 0, "phare d'aile éteint au clavier : la touche suit")
    v.roue("MOLETTE_SECOURS", 1, 10); v.attend(1.); a = v.pot[7]; dit(F["Circuit_EMER_LIGHT"] and 0 < a < 100 and lampe(v, "LUEUR_SUP_024_LUM") > 0 and lampe(v, "LUEUR_SUP_025_LUM") > 0, "molette de secours : les deux projecteurs, réglés", a); vers(v, "SOURCE", "OFF"); v.attend(1.5); dit(v.courant("Circuit_EMER_LIGHT") and lampe(v, "LUEUR_SUP_024_LUM") > 0, "SOURCE sur OFF : les projecteurs de secours restent allumés"); dit(set(allumees(v)) == {"LUEUR_SUP_024_LUM", "LUEUR_SUP_025_LUM"}, "et eux seuls", allumees(v))
    vers(v, "BARRE_SECOURS", "ISOLE"); v.attend(1.); dit(not allumees(v), "barre baissée : éteints", allumees(v)); v = vol(); v.attend(8); vers(v, "LUM_ACCES", "ON"); v.attend(1.); F = v.feux; dit(F["Circuit_ACCESS"] and F["CircuitCoffre"] and v.courant("Circuit_ACCESS"), "ACCESS : entrée et soute allumées, sans SOURCE"); v.pose("BARRE", 0); v.attend(175.); a = F["Circuit_ACCESS"]; v.attend(10.); dit((a, F["Circuit_ACCESS"], F["CircuitCoffre"]) == (1, 0, 0), "barre baissée : ACCESS s'éteint après 3 minutes", (a, F["Circuit_ACCESS"], F["CircuitCoffre"]))
    # luminosité des écrans et des voyants, du plein soleil à la nuit
    for jour, lux, nom in ((1, 3000., "plein jour"), (1, 0., "jour, capteur muet"), (0, 50., "aube"), (3, 0., "nuit"), (3, 1., "nuit, capteur à 1")):
        v = vol(bat=1, avio=1, jour=jour, lux=lux); v.attend(4.); a = v.lampe("ECRAN_G"), v.lampe("VERTE_N"); v.roue("LUM_PANNEAU", 1, 40); v.attend(2.); note("%-20s écran × %.4f ; verte du train × %.3f, PANEL à fond × %.3f ; inscriptions × %.3f" % (nom, a[0], a[1], v.lampe("VERTE_N"), v.lampe("GRAVURES_PLAFOND_GRAVURES"))); dit(a[0] * 20000 > 40 and a[1] > .01, "%s : écran à plus de 40 cd/m², voyants visibles" % nom, a)
    v = vol(bat=1, avio=1, jour=3, lux=0.); v.attend(6.); P9 = lambda: [round(v.pot[k]) for k in (9, 10, 11)]; EC = ("ECRAN_G", "ECRAN_C", "ECRAN_D"); a = P9(), [v.lampe(i) > 0 for i in EC]; v.pose("LUM_PFD1", 50); v.attend(1.); b = v.lampe("ECRAN_G"), P9()[0]; v.pose("LUM_PFD1", 5); v.attend(1.); c = v.lampe("ECRAN_G"); v.pose("LUM_PFD1", 0); v.attend(1.)
    dit(all((x > 25) == y for x, y in zip(*a)) and any(a[1]), "nuit : lueur des écrans allumés dans le poste, et d'eux seuls", a); dit(abs(b[0] - .5 ** 2.2) < 1e-6 and b[1] == 100 and abs(c - .05 ** 2.2) < 1e-6, "luminosité d'un écran réglée à la main : 50 %, puis 5 %", (b, c)); a = P9(); vers(v, "SOURCE", "OFF"); v.attend(1.5); dit(a[0] > 25 and P9() == [0, 0, 0], "écrans coupés : plus de lueur", (a, P9()))
    # lampes du poste (eclairage.cfg)
    import ecrit_eclairage as ECL; L, F_ = ECL.principal(muet=True); dit(not F_, "lampes : circuit, rang, rhéostat, nœud parent et faisceau dégagé", F_); note("%d lampes de poste, %d effets" % (len(L), len(ECL.EFFETS)))
    # phares
    v = vol(**PISTE); v.attend(8); F = v.feux; g = lambda: (F["CircuitPhareTrain"], F["CircuitAtterrissage"], F["CircuitAtterrissageDroit"]); vers(v, "FEUX_EXT", "TAXI"); v.attend(1.); a = g(); vers(v, "FEUX_EXT", "LDG"); v.attend(1.5); b = g(); vers(v, "FEUX_EXT", "OFF"); v.attend(1.5); dit((a, b, g()) == ((1, 0, 0), (1, 1, 1), (0, 0, 0)), "EXT LIGHTS : TAXI, puis LDG avec les deux ailes, puis OFF", (a, b, g()))
    F["CircuitAtterrissage"] = 1; v.attend(2.); dit(val(v, "FEUX_EXT") == 2 and g() == (1, 1, 1), "phare d'atterrissage allumé au clavier : le bouton suit", (val(v, "FEUX_EXT"), g())); F["CircuitNavigation"] = 0; v.attend(1.5); dit(val(v, "FEUX_NAV") == 0, "feux de position coupés au clavier : l'interrupteur suit"); vers(v, "FEUX_EXT", "TAXI"); vers(v, "FEUX_PULSE", "ON"); s = {g() for _ in range(90) if not v.pas()}; dit(s == {(1, 1, 0), (1, 0, 1)}, "PULSE : les phares d'aile alternent, le phare de roulage reste", s); vers(v, "FEUX_EXT", "LDG"); v.attend(1.); s = {g() for _ in range(60) if not v.pas()}; dit(s == {(1, 1, 1)}, "sur LDG, PULSE s'efface", s); vers(v, "FEUX_PULSE", "OFF"); vers(v, "FEUX_EXT", "OFF"); v.attend(1.5); dit(g() == (0, 0, 0), "tout éteint", g())


# ------------------------------------------------------------------ alarmes et essais de voyants
def banc_alarmes():
    v = vol(**PISTE); v.attend(8); avion_regle(v); v.attend(2.); appui(v, "MASTER_WARNING"); appui(v, "MASTER_CAUTION"); v.attend(1.); dit(not any(suivi(v, "LUEUR_WARNING")) and not lampe(v, "LUEUR_CAUTION"), "avion prêt : aucun voyant d'alarme", allumees(v))
    essais = [("PRESSU OFF", lambda: vers(v, "AIR_MOTEUR", "OFF"), lambda: vers(v, "AIR_MOTEUR", "AUTO"), "WARNING"), ("PITOT NO HT", lambda: appui(v, "PITOTS"), lambda: appui(v, "PITOTS"), "CAUTION"), ("ICE DETECTION FAIL", lambda: v.clic("DISJ_049"), lambda: v.clic("DISJ_049"), "CAUTION"), ("génératrice coupée", lambda: vers(v, "GENERATRICE", "OFF"), lambda: vers(v, "GENERATRICE", "MAIN"), "CAUTION|WARNING"), ("frein de parc", lambda: vers(v, "FREIN_PARC", "ON"), lambda: vers(v, "FREIN_PARC", "RELEASED"), "CAUTION|WARNING"), ("O2 CYL CLOSED", lambda: v.pose("OXY_ROBINET_FERME", 1), lambda: v.pose("OXY_ROBINET_FERME", 0), "WARNING")]
    for nom, panne, remet, quoi in essais:
        panne(); v.attend(1.5); w, c = clignote(v, "LUEUR_WARNING", 1.5), lampe(v, "LUEUR_CAUTION") > 0; vu = [x for x, y in (("WARNING", w), ("CAUTION", c)) if y]; dit(any(x in vu for x in quoi.split("|")), "%s : le voyant %s s'allume" % (nom, quoi), vu)
        for x in vu: appui(v, "MASTER_" + x)
        v.attend(.5); dit(not any(suivi(v, "LUEUR_WARNING", 1.)) and not lampe(v, "LUEUR_CAUTION"), "%s : un appui éteint" % nom); remet(); v.attend(1.5); dit(not any(suivi(v, "LUEUR_WARNING", 1.)) and not lampe(v, "LUEUR_CAUTION"), "%s : réparé, rien ne se rallume" % nom); panne(); v.attend(1.5); dit(any(suivi(v, "LUEUR_WARNING", 1.)) or lampe(v, "LUEUR_CAUTION") > 0, "%s : la panne revient, l'alarme aussi" % nom); remet(); v.attend(1.5); [appui(v, "MASTER_" + x) for x in ("WARNING", "CAUTION")]
    # moteur de messages du G3000 présent : les deux voyants le suivent
    v.pose("CAS_PRET", 1)
    for k in range(20): v.pose("CAS_PRET", 2 + k % 2); v.attend(.3)
    dit(not any(suivi(v, "LUEUR_WARNING", .5)), "messages du G3000 vivants : les voyants suivent son moteur"); S.TABLE["MASTER WARNING ACTIVE"] = lambda s, A: 1; S.TABLE["MASTER CAUTION ACTIVE"] = lambda s, A: 1
    # TEST : quels voyants
    v = vol(bat=1, avio=1); v.attend(6); v.souris("TEST", "LeftSingle"); v.souris("TEST", "Lock"); v.attend(.8); L = {i for i, q in v.C.items() if q.emis and not i.startswith(("ECRAN_", "GRAVURES_")) and any(x > .001 for x in suivi(v, i, .6))}; tous = {i for i, q in v.C.items() if q.emis and not i.startswith(("ECRAN_", "GRAVURES_"))}; dit(v.cmd("VIBREUR") == 1, "TEST : le vibreur de manche marche"); v.souris("TEST", "Unlock"); v.attend(1.); dit(v.cmd("VIBREUR") == 0, "TEST relâché : vibreur arrêté"); note("TEST n'allume pas : " + ", ".join(sorted(tous - L)))
    f = lambda i: battements(v, i, 3.)
    v.souris("LIGHT_TEST", "LeftSingle"); v.souris("LIGHT_TEST", "Lock"); a = [f(i) for i in ("VERTE_N", "GEAR_UNSAFE", "LEVIER_TRAIN")]; v.souris("LIGHT_TEST", "Unlock"); v.attend(1.); dit(all(.8 < x < 1.3 for x in a), "LIGHT TEST tenu : les voyants du train battent une fois par seconde", a); v.souris("CHECK_DOWN", "LeftSingle"); v.souris("CHECK_DOWN", "Lock"); a = f("VERTE_N"), f("GEAR_UNSAFE"); v.souris("CHECK_DOWN", "Unlock"); v.attend(1.); dit(a[0] > 5 and a[1] == 0, "CHECK DOWN tenu : les vertes scintillent, le rouge non", a)


# ------------------------------------------------------------------ train, volets, manette, gouvernes
def banc_train():
    v = vol(**dict(CROISIERE, haut=3000., vit=140., oat=9.)); v.attend(8); dit(not any(suivi(v, i, .5)[0] for i in ("VERTE_N", "VERTE_L", "VERTE_R", "GEAR_UNSAFE")), "train rentré : aucun voyant"); vers(v, "TRAIN", "DOWN", .3); dit(v.A["train"] == 1 and clignote(v, "LEVIER_TRAIN", 1.5), "levier sur DN : l'ambre clignote pendant la manœuvre"); v.attend(10.); dit(all(lampe(v, i) > 0 for i in ("VERTE_N", "VERTE_L", "VERTE_R")) and not any(suivi(v, "LEVIER_TRAIN", 1.)) and not any(suivi(v, "GEAR_UNSAFE", 1.)), "trois vertes, plus d'ambre ni de rouge"); vers(v, "TRAIN", "UP", 12.); dit(v.A["jambes"] == 0 and not lampe(v, "VERTE_N"), "train rentré")
    v.clic("DISJ_007"); v.attend(.5); vers(v, "TRAIN", "DOWN"); v.attend(18.); dit(v.A["jambes"] == 0 and any(suivi(v, "GEAR_UNSAFE", 1.5)), "disjoncteur LDG GEAR tiré : le train ne sort pas, GEAR UNSAFE après 15 s", v.A["jambes"])
    v.souris("POMPE_TRAIN", "LeftSingle"); v.souris("POMPE_TRAIN", "Lock"); v.attend(4.); a = v.A["jambes"]; v.souris("POMPE_TRAIN", "Unlock"); v.souris("POMPE_TRAIN", "LeftRelease"); dit(a == 0, "trappe fermée : la pompe ne prend pas"); appui(v, "VERROU_TRAPPE"); v.attend(2.2); dit(v.cmd("TRAPPE_POMPE") == 1 and v.cmd("TRAPPE_POMPE_POSITION") > .95, "verrou tiré : la trappe s'ouvre", v.cmd("TRAPPE_POMPE_POSITION")); v.clic("POMPE_TRAIN", 4.); dit(v.A["jambes"] == 0, "sélecteur de secours poussé : la pompe ne sort rien"); vers(v, "SELECTEUR_POMPE", "SECOURS"); k0 = getattr(v, "coups", 0); v.clic("POMPE_TRAIN", 105.); n = getattr(v, "coups", 0) - k0; dit(95 <= n <= 110 and v.A["jambes"] >= 99, "sélecteur tiré : environ cent coups de pompe sortent le train", (n, v.A["jambes"])); v.attend(1.); dit(all(lampe(v, i) > 0 for i in ("VERTE_N", "VERTE_L", "VERTE_R")), "trois vertes à la pompe"); k0 = v.coups; v.attend(5.); dit(v.coups == k0, "clic relâché : plus de coup")
    v = vol(**PISTE); v.attend(6); v.clic("TRAIN", y=.02); v.clic("TRAIN", y=-.02); v.attend(1.); dit(v.A["train"] == 1 and v.A["jambes"] == 100, "au sol, le levier ne rentre pas le train")
    for i, ex in (("FREIN_SOURIS_GG", 0), ("FREIN_SOURIS_GD", 0), ("FREIN_SOURIS_DG", 0), ("FREIN_SOURIS_DD", 0)): v.souris(i, "LeftSingle"); v.souris(i, "Lock"); v.attend(1.); a = v.A["bg"], v.A["bd"]; v.souris(i, "Unlock"); v.souris(i, "LeftRelease"); v.attend(1.); dit(min(a) > 99 and max(v.A["bg"], v.A["bd"]) < 1, "%s : clic tenu, les freins serrent ; relâché, ils lâchent" % i, (a, v.A["bg"], v.A["bd"]))
    vers(v, "FREIN_PARC", "ON"); a = v.A["parc"]; vers(v, "FREIN_PARC", "RELEASED"); dit((a, v.A["parc"]) == (1, 0), "frein de parc serré puis desserré", (a, v.A["parc"])); L = []
    for n in ("TO", "LDG", "TO", "UP"): vers(v, "VOLETS", n); L.append(v.A["volets"])
    dit(L == [1, 2, 1, 0], "volets : TO, LDG, TO, UP", L)


def banc_gouvernes():
    v = vol(**PISTE); v.attend(8); tr = lambda: (round(v.A["prof"]), round(v.A["dirr"]), round(v.A["ail"])); x0 = tr(); noms_ = {n.rsplit("_", 1)[1]: n for n in v.C["COMPENSATEURS_VOLANT_G"].presets["HANDLING_COMPENSATEURS_G"]["alias"]} if "HANDLING_COMPENSATEURS_G" in v.C["COMPENSATEURS_VOLANT_G"].presets else {}
    for g in "GD":
        for d, k, s in (("DN", 0, -1), ("UP", 0, 1), ("L", 1, -1), ("R", 1, 1)):
            n = {"DN": (0., -.03), "UP": (0., .03), "L": (-.03, 0.), "R": (.03, 0.)}[d]; i = "COMPENSATEURS_VOLANT_" + g; a = tr(); v.souris(i, "Lock"); v.pas(); v.souris(i, "LeftDrag", *n); v.attend(1.); b = tr(); RES["CH" + g + d] = [round(x) for x in v.pct(i).values()]; v.souris(i, "Unlock", *n); v.attend(.6); c = tr(); v.attend(.6); dit(b[k] != a[k] and tr() == c and all(b[j] == a[j] for j in range(3) if j != k), "%s : poussé vers %s, il ne règle que le bon axe et s'arrête au relâché" % (i, d), (a, b, c, tr())); RES.setdefault(i, {})[d] = (b[k] - a[k]) * (1 if d in ("DN", "R") else -1) > 0          # vers le haut du chapeau = vers l'avant = piquer
        dit(all(RES[i].values()), "%s : vers l'avant pique, vers l'arrière cabre, à gauche et à droite la direction" % i, RES[i]); note("chapeau %s, pour cent des deux animations : %s" % (g, {d: RES["CH" + g + d] for d in ("UP", "DN", "L", "R")}))
    a = tr(); v.clic("COMPENSATEUR_AILERONS", 1., x=.02, y=.02); v.attend(.6); b = tr(); dit(b[2] > a[2] and val(v, "COMPENSATEUR_AILERONS") == 1, "basculeur d'ailerons : vers la droite, puis revient au milieu", (a, b)); vers(v, "AP_TRIMS", "AP_OFF"); a = tr(); v.pose("TRIM_PROFONDEUR", 1); v.attend(1.); v.pose("TRIM_PROFONDEUR", 0); v.pose("TRIM_DIRECTION", 1); v.attend(1.); v.pose("TRIM_DIRECTION", 0); b = tr(); dit(b[0] == a[0] and b[1] != a[1], "AP/TRIMS sur AP OFF : plus de trim de profondeur, celui de direction marche", (a, b)); vers(v, "AP_TRIMS", "OFF"); a = tr(); v.pose("TRIM_PROFONDEUR", 1); v.pose("TRIM_DIRECTION", 1); v.attend(1.); v.pose("TRIM_PROFONDEUR", 0); v.pose("TRIM_DIRECTION", 0); dit(tr() == a, "OFF : plus aucun trim électrique", (a, tr())); v.roue("COMPENSATEUR_PROFONDEUR", 1); dit(tr()[0] != a[0], "la roue à main marche toujours"); vers(v, "AP_TRIMS", "ON")
    for d, var, k in (("DISJ_003", "TRIM_PROFONDEUR", 0), ("DISJ_006", "TRIM_DIRECTION", 1)): v.clic(d); a = tr(); v.pose(var, 1); v.attend(1.); v.pose(var, 0); b = tr(); v.clic(d); v.attend(.2); v.pose(var, 1); v.attend(1.); v.pose(var, 0); dit(b[k] == a[k] and tr()[k] != b[k], "%s tiré arrête ce trim, et lui seul" % d, (a, b, tr()))
    v.clic("DISJ_005"); a = tr(); v.clic("COMPENSATEUR_AILERONS", 1., x=.02, y=.02); v.attend(.5); dit(tr() == a, "AIL TRIM tiré arrête le trim d'ailerons", (a, tr())); v.clic("DISJ_005")
    # AP/TRIM DISC tenu
    a = tr(); v.souris("DISC_VOLANT_G", "LeftSingle"); v.souris("DISC_VOLANT_G", "Lock"); v.pose("TRIM_PROFONDEUR", 1); v.attend(1.); v.pose("TRIM_PROFONDEUR", 0); b = tr(); v.souris("DISC_VOLANT_G", "Unlock"); v.attend(.5); dit(b == a, "AP/TRIM DISC tenu : les trims s'arrêtent", (a, b)); v.A.update(pa=1, yd=1, at=1); appui(v, "DISC_VOLANT_D"); v.attend(.5); dit((v.A["pa"], v.A["yd"], v.A["at"]) == (0, 0, 0), "AP/TRIM DISC débranche le pilote automatique, l'amortisseur et la manette automatique", (v.A["pa"], v.A["yd"], v.A["at"]))
    # volants, palonniers, pare-soleil
    for r, t in ((0, 0), (100, 0), (-100, 0), (0, 100), (0, -100)):
        v.A.update(roulis=float(r), tangage=float(t)); v.attend(.1); RES["V%d_%d" % (r, t)] = [round(x or 0, 1) for i in ("VOLANTS", "VOLANT_D") for x in v.pct(i).values()]
    g, d, pi, ca, m = RES["V-100_0"], RES["V100_0"], RES["V0_-100"], RES["V0_100"], RES["V0_0"]; dit(g != m != d and pi != m != ca and all(0 <= x <= 100 for L in (g, d, pi, ca, m) for x in L), "les deux volants suivent le manche, entre 0 et 100 %", (m, g, d, pi, ca)); import genere; ANIMS = genere.Jeu(genere.COCKPIT + "socle/jeu").anims; PC = lambda n: ANIMS[n]["pour_cent"]
    for q, c in ((0, "VOL_001"), (2, "VOL_012")): x = PC(c + "_COLONNE"), PC(c); dit(all(abs(a - b) < .15 for a, b in ((m[q + 1], x[0]["neutre"]), (ca[q + 1], x[0]["tiré"]), (pi[q + 1], x[0]["poussé"]), (m[q], x[1]["neutre"]), (g[q], x[1]["gauche"]), (d[q], x[1]["droite"]))), "%s : neutre, tiré, poussé, gauche et droite aux positions de la zone" % c, (m, g, d, pi, ca, x))
    dit(m[0] == m[2] and g[0] == g[2] and m[1] == m[3], "les deux volants bougent ensemble", (m, g)); note("volants : neutre %s, à gauche %s, à droite %s, tangage -100 %s, +100 %s" % (m, g, d, pi, ca)); v.A.update(roulis=0., tangage=0.)
    for x in (-100., 0., 100.): v.A["lacet"] = x; v.attend(.1); RES["P%d" % x] = [round(v.pct("PALONNIER_" + p)["PAL_%s" % n] or 0, 1) for p, n in (("GG", "001"), ("GD", "003"), ("DG", "006"), ("DD", "008"))]
    dit([RES["P%d" % x] for x in (-100, 0, 100)] == [[PC("PAL_001")["avancée"], PC("PAL_003")["reculée"]] * 2, [50.0] * 4, [PC("PAL_001")["reculée"], PC("PAL_003")["avancée"]] * 2], "palonnier à gauche : les pédales gauches avancent, les droites reculent ; et l'inverse", {k: x for k, x in RES.items() if k[0] == "P"})
    note("palonniers : %s" % {k: x for k, x in RES.items() if k[0] == "P"}); v.A["lacet"] = 0.
    t = lambda: (v.visible("VOLANT_G_VISIBLE"), v.visible("VOLANT_D_VISIBLE")); a = t(); appui(v, "MASQUE_VOLANT_G"); b = t(); appui(v, "MASQUE_VOLANT_D"); c = t(); appui(v, "MASQUE_VOLANT_G"); appui(v, "MASQUE_VOLANT_D"); dit((a, b, c, t()) == ((True, True), (False, True), (False, False), (True, True)), "un clic sur le collier masque ou ramène son volant", (a, b, c, t()))
    v.A.update(sol=0, haut=2000., vit=70., decroch=1); v.attend(.5); a = v.cmd("VIBREUR"); y = {round(list(v.pct("VOLANTS").values())[1], 2) for _ in range(20) if not v.pas()}; v.clic("DISJ_047"); v.attend(.5); dit(a == 1 and len(y) > 3 and v.cmd("VIBREUR") == 0, "décrochage : le volant tremble ; SHAKER tiré : il s'arrête", (a, len(y), v.cmd("VIBREUR")))


RES = {}


def banc_manette():
    v = vol(**PISTE); v.attend(6); p = list(v.C["MANETTE"].presets)[0]; an = [a[0] for a in v.C["MANETTE"].anims]; pc = lambda: v.pct("MANETTE")[an[0]]; gaz = lambda: round(v.A["gaz"], 1)
    def tourne(s, n, pause=.1): return [gaz() for _ in range(n) if not v.roue("MANETTE", s, pause=pause)]
    ral = pc(); a = tourne(1, 4); dit(a == [5, 10, 15, 20], "un cran de roulette = 5 % de gaz", a); a = tourne(-1, 8); dit(a[3:] == [0.] * 5, "la roulette s'arrête au ralenti", a); v.attend(1.); a = tourne(-1, 7); g = v.pct("GACHETTE"); dit(a[-1] < -20 and list(g.values())[0] == 100, "après une pause, elle passe en inversion, gâchette levée", (a, g)); rev = pc(); a = tourne(1, 8); v.attend(1.); dit(0. in a and a[-1] <= 5, "vers l'avant : retour au ralenti", a); g = v.pct("GACHETTE"); dit(list(g.values())[0] == 0, "gâchette rabattue", g); tourne(1, 25); hi = pc(); dit(gaz() == 100 and rev < ral < hi, "pleins gaz ; la manette va de l'inversion au plein avant", (rev, ral, hi)); note("manette : inversion %.1f %%, ralenti %.1f %%, plein gaz %.1f %% de l'animation ; toile %s" % (rev, ral, hi, v.pct("MANETTE_TOILE")))
    for g in (0., 25., 50., 100., -10., -25.): v.A["gaz"] = g; v.attend(.2); x = pc(); RES.setdefault("MAN", []).append((g, round(x, 1), round(list(v.pct("MANETTE_TOILE").values())[0], 1)))
    M = sorted(RES["MAN"]); dit(all(a[1] < b[1] for a, b in zip(M, M[1:])), "l'animation suit la manette de la personne, sans palier", M)
    v.A["gaz"] = 0.; v.attend(.3)
    for i, ordre in (("TOGA", "AUTO_THROTTLE_TO_GA"),): k = len(v.trace); appui(v, i); dit([x[1] for x in depuis(v, k)] == [ordre], "%s : un seul ordre" % i, depuis(v, k))
    v.A["at"] = 1; appui(v, "AT_DISC"); dit(v.A["at"] == 0, "AT DISC coupe la manette automatique"); k = len(v.trace); appui(v, "AT_DISC"); dit([x[1] for x in depuis(v, k)] == ["AUTO_THROTTLE_DISCONNECT"], "déjà coupée : l'ordre part quand même, il acquitte l'annonce", depuis(v, k))
    # drapeau au sol
    v = vol(**PISTE); v.attend(12); appui(v, "GND_FEATHER_GARDE"); appui(v, "GND_FEATHER"); v.attend(8.); a = v.cmd("GND_FEATHER"), lampe(v, "LEGENDE_GND_FEATHER"); appui(v, "GND_FEATHER"); v.attend(8.); dit(a[0] == 1 and a[1] > 0 and v.cmd("GND_FEATHER") == 0, "GND FEATHER : hélice en drapeau au ralenti, puis retour", (a, v.cmd("GND_FEATHER")))


# ------------------------------------------------------------------ pilote automatique
def banc_pilote():
    v = vol(**dict(CROISIERE, pa=0, yd=0, fd_=0, alt_=0, nav=0, at=0)); v.attend(8); A = v.A
    for i, k, l in (("AP_HDG", "cap", "LUEUR_CEN_008_LUM"), ("AP_ALT", "alt_", "LUEUR_CEN_014_LUM"), ("AP_VS", "vs", "LUEUR_CEN_015_LUM"), ("AP_FLC", "flc", "LUEUR_CEN_016_LUM"), ("AP_AT", "at", "LUEUR_CEN_017_LUM"), ("AP_BC", "bc", "LUEUR_CEN_018_LUM"), ("AP_YD", "yd", "LUEUR_CEN_013_LUM"), ("AP_AP", "pa", "LUEUR_CEN_012_LUM"), ("AP_NAV", "nav", None), ("AP_APR", "apr", None), ("AP_FD", "fd_", None)):
        a0 = A[k]; t = len(v.trace); appui(v, i, laisse=.4); a1, n = A[k], len([x for x in depuis(v, t) if x[1] != "FUELSYSTEM_JUNCTION_SET"]); l1 = lampe(v, l) if l else 1; appui(v, i, laisse=.4); dit(a1 != a0 and A[k] == a0 and n == (2 if i == "AP_AP" else 1), "%s : marche puis arrêt, un ordre par appui (deux pour AP, qui engage aussi l'amortisseur de lacet)" % i, (a0, a1, A[k], n)); dit(l1 > 0 and (not l or lampe(v, l) == 0) if a0 == 0 else True, "%s : son voyant suit" % i, l1)
    b = A["bank"]; appui(v, "AP_BANK"); c = A["bank"], lampe(v, "LUEUR_CEN_019_LUM"); appui(v, "AP_BANK"); dit(b == 25 and c[0] == 15 and c[1] > 0 and A["bank"] == 25, "BANK : 15° puis 25°", (b, c, A["bank"])); a = lampe(v, "LUEUR_CEN_020_LUM_GAUCHE"), lampe(v, "LUEUR_CEN_020_LUM_DROITE"); appui(v, "AP_XFR"); b = lampe(v, "LUEUR_CEN_020_LUM_GAUCHE"), lampe(v, "LUEUR_CEN_020_LUM_DROITE"); dit(a[0] > 0 and not a[1] and b[1] > 0 and not b[0], "XFR : la flèche change de côté", (a, b)); appui(v, "AP_XFR"); appui(v, "NIVEAU"); v.attend(.5); dit(A["pa"] == 1 and A["lvl"] == 1 and A["lvlv"] == 1 and lampe(v, "LUEUR_CEN_002_LUM") > 0, "LVL : pilote automatique engagé, ailes à plat, montée arrêtée", (A["pa"], A["lvl"], A["lvlv"])); appui(v, "AP_AP")
    vers(v, "AP_TRIMS", "AP_OFF"); appui(v, "AP_AP"); a = A["pa"]; A["pa"] = 1; v.attend(1.); dit(a == 0 and A["pa"] == 0, "AP/TRIMS sur AP OFF : le pilote automatique est refusé, même au clavier", (a, A["pa"])); vers(v, "AP_TRIMS", "ON"); appui(v, "AP_AP"); a = A["pa"]; v.clic("DISJ_029"); v.attend(1.); k = len(v.trace); appui(v, "AP_HDG"); v.roue("CAP", 1); dit(a == 1 and A["pa"] == 0 and not [x for x in depuis(v, k) if x[1] != "FUELSYSTEM_JUNCTION_SET"], "AP CTRL tiré : il se débranche, le panneau ne répond plus", (a, A["pa"], depuis(v, k))); v.clic("DISJ_029"); v.attend(.3)
    v.souris("HOMESAFE", "LeftSingle"); v.souris("HOMESAFE", "Lock"); v.attend(.3); v.souris("HOMESAFE", "Unlock"); v.attend(1.); a = v.cmd("HOMESAFE"); v.souris("HOMESAFE", "LeftSingle"); v.souris("HOMESAFE", "Lock"); v.attend(1.5); v.souris("HOMESAFE", "Unlock"); v.attend(.5); dit(a == 0 and v.cmd("HOMESAFE") == 1 and A["pa"] == 1 and A["lvl"] == 1 and cas(v).get("HOMESAFE") == 3 and clignote(v, "LUEUR_CEN_001_LUM"), "HOMESAFE : un appui bref ne fait rien ; tenu une seconde, l'avion se met à plat, message", (a, v.cmd("HOMESAFE"), A["pa"], cas(v))); v.attend(16.); dit(v.cmd("HOMESAFE") == 0 and "HOMESAFE" not in cas(v), "le message s'efface après 15 s"); v.clic("HOMESAFE", 1.5); v.attend(.4); appui(v, "DISC_VOLANT_G"); a = v.cmd("HOMESAFE"); appui(v, "DISC_VOLANT_G"); dit((a, v.cmd("HOMESAFE"), A["pa"]) == (1, 0, 0), "deux appuis sur AP/TRIM DISC annulent HOMESAFE", (a, v.cmd("HOMESAFE"), A["pa"]))
    vers(v, "BAGUE_VITESSE", "MAN"); x = A["vitv"]; v.roue("VITESSE", 1, 3); dit(A["vitv"] == x + 3, "bague sur MAN : SPD règle la vitesse nœud par nœud", (x, A["vitv"])); vers(v, "BAGUE_VITESSE", "FMS"); x = A["vitv"]; v.roue("VITESSE", 1, 3); dit(A["vitv"] == x, "bague sur FMS : la molette ne change rien"); x = A["altv"]; v.roue("ALTITUDE", 1, 3); dit(A["altv"] == x + 300, "ALT SEL : cent pieds par cran", (x, A["altv"])); x = A["capv"]; v.roue("CAP", -1, 3); dit(A["capv"] == (x - 3) % 360, "HDG : un degré par cran", (x, A["capv"])); A["vs"] = 1; x = A["vsv"]; v.roue("MOLETTE_VERTICALE", 1, 2); dit(abs(A["vsv"] - x) == 200, "DN/UP en VS : 100 ft/min par cran", (x, A["vsv"]))
    # au sol : le fichier de départ du jeu engage le pilote automatique (vu dans le jeu le 24/12 à 23 h 20) ; la touche, elle, garde son effet
    v = vol(**dict(PISTE, pa=1, yd=0, fd_=0)); v.attend(4.); a = v.A["pa"]; v.A["pa"] = 1; v.attend(.5); b = v.A["pa"]; k = len(v.trace); v.attend(10.); n = len([x for x in depuis(v, k) if x[1] == "AUTOPILOT_OFF"]); dit((a, b, n) == (0, 0, 0), "au sol, pilote automatique engagé par le jeu : coupé aussitôt, deux fois s'il le faut, sans insister ensuite", (a, b, n))
    appui(v, "AP_AP"); v.attend(10.); a = v.A["pa"], v.A["yd"]; appui(v, "AP_AP"); v.attend(1.); dit(a == (1, 1) and v.A["pa"] == 0, "au sol, la touche AP l'engage avec l'amortisseur de lacet (essai avant départ), puis le coupe", (a, v.A["pa"]))
    v = vol(**dict(CROISIERE, pa=1, yd=1)); v.attend(10.); a = v.A["pa"]; v.A["pa"] = 0; v.attend(5.); v.A["pa"] = 1; v.attend(5.); b = v.A["pa"]; v.A.update(sol=1, haut=0., vit=60.); v.attend(5.); dit((a, b, v.A["pa"]) == (1, 1, 1), "vol commencé en croisière, ou engagé au clavier en vol : il reste engagé, même quand les roues touchent", (a, b, v.A["pa"]))


# ------------------------------------------------------------------ portes, sièges, divers
def banc_portes():
    REP = [i for i in ("PORTE_PILOTE_POIGNEE", "PORTE_PILOTE_GARNITURE", "PORTE_PILOTE_REPERE_1") if i in C]; pc = lambda i: list(v.pct(i).values())[0]; v = vol(bat=1, avio=1); v.attend(6); a = v.bulle("PORTE_PILOTE"); v.clic("PORTE_PILOTE"); v.attend(.3); t = pc("PORTE_PILOTE_TIREE"); v.attend(2.); dit(not v.portes.get("PortePilote", 0) and t > 0 and "HOLD TO UNLOCK" in a, "poignée seule : elle vient de trois millimètres, la porte reste fermée", (a, t)); v.clic("PORTE_DEVERROUILLAGE", .5); v.attend(.3); b = v.bulle("PORTE_PILOTE"); f = [pc(i) for i in REP]; v.clic("PORTE_PILOTE"); v.attend(6.); o = [pc(i) for i in REP]
    dit(v.portes.get("PortePilote") == 100 and "Libre" in b and v.bulle("PORTE_PILOTE") == "Ouverte", "HOLD TO UNLOCK puis poignée : la porte s'ouvre", (v.portes, b, v.bulle("PORTE_PILOTE"))); dit(all(abs(x - y) > 50 for x, y in zip(f, o)), "poignée, garniture et repères suivent la porte", (f, o)); v.clic("PORTE_PILOTE"); v.attend(6.); dit(v.portes.get("PortePilote") == 0 and [pc(i) for i in REP] == f, "un clic la referme"); v.clic("PORTE_DEVERROUILLAGE", .3); v.attend(12.); v.clic("PORTE_PILOTE"); v.attend(2.); dit(not v.portes.get("PortePilote", 0), "dix secondes après, la poignée est de nouveau bloquée")
    v = vol(**CROISIERE); v.attend(6); v.clic("PORTE_DEVERROUILLAGE", .5); a = v.bulle("PORTE_PILOTE"); v.clic("PORTE_PILOTE"); v.attend(2.); dit(not v.portes.get("PortePilote", 0) and "vol" in a, "en vol, la porte reste fermée", (v.portes, a))


def banc_sieges():
    import systemes_poste as Y; import json
    v = vol(**PISTE); v.attend(8); AN = {x["nom"] if isinstance(x, dict) and "nom" in x else x: x for x in []}; P = TOUT["positions"]
    for s, x in (("01", "pilote"), ("02", "place droite")):
        for k, n in (("AVANCE", "SIE_005_%s" % s), ("HAUTEUR", "SIE_005_%s_ASSISE" % s), ("DOSSIER", "SIE_005_%s_DOSSIER" % s)):
            i = "SIEGE_%s_%s" % (s, k); a = v.pct(i)[n]; dit(abs(a - Y.SIEGE_REPOS[k]) < .1, "%s : au départ, le siège est à sa position de repos" % i, a); v.roue(i, 1, 3); b = v.pct(i)[n]; h = list(v.pct("POIGNEE_%s_%s" % (s, k)).values())[0]; v.attend(1.5); dit(b > a and h == 100 and list(v.pct("POIGNEE_%s_%s" % (s, k)).values())[0] == 0, "%s : la roulette déplace le siège, la poignée se lève puis retombe" % i, (a, b, h))
        dit(list(v.pct("HARNAIS_" + s).values())[0] == v.pct("SIEGE_%s_DOSSIER" % s)["SIE_005_%s_DOSSIER" % s], "harnais %s : il suit le dossier" % x)
        vers(v, "SIEGE_CHAUFFANT_" + s, "HI"); v.attend(20.); a = v.cmd("SIEGE_CHAUD_" + s); dit(a == 0, "SEATS HTRS MASTER sur OFF : le siège %s ne chauffe pas" % x, a)
    appui(v, "SIEGES_MASTER"); v.attend(60.); a = v.cmd("SIEGE_CHAUD_01"), v.cmd("SIEGE_CHAUD_02"); dit(min(a) > 30 and lampe(v, "LUEUR_GAU_003_LUM_VERT") > 0, "SEATS HTRS MASTER sur ON : les deux sièges chauffent", a); vers(v, "SIEGE_CHAUFFANT_02", "OFF"); v.attend(60.); dit(v.cmd("SIEGE_CHAUD_02") < a[1] < v.cmd("SIEGE_CHAUD_01"), "chacun a son réglage", (v.cmd("SIEGE_CHAUD_01"), v.cmd("SIEGE_CHAUD_02"))); vers(v, "GENERATRICE", "OFF"); b = v.cmd("SIEGE_CHAUD_01"); v.attend(20.); dit(v.cmd("SIEGE_CHAUD_01") < b, "sans génératrice ni groupe, ils refroidissent")


def banc_divers():
    # caches et pièces simples : un clic ouvre, un clic referme, sur toute la course
    n = 0
    for i, q in C.items():
        if PAR.get(i, {}).get("gabarit") != "ASOBO_CT_Toggle_Interaction_Template": continue
        v = vol({i}, **SOUS); v.attend(.5); a = v.pct(i); v.clic(i); v.attend(1.6); b = v.pct(i); v.clic(i); v.attend(1.6); c = v.pct(i); k = q.anims[0][0]; n += 1; dit(a[k] == 0 and b[k] == 100 and c[k] == 0, "%s : un clic ouvre à fond, un clic referme" % i, (a, b, c))
    note("%d caches et pièces qui basculent" % n)
    # balise, instrument de secours, horamètre, chronomètre, statique
    v = vol(bat=1, avio=1); v.attend(8); vers(v, "BALISE", "ON"); v.attend(.6); a = v.A["elt"], clignote(v, "LUEUR_SUP_023_LUM"); vers(v, "BALISE", "ARM"); v.attend(3.); dit(a == (1, True) and v.A["elt"] == 0 and not any(suivi(v, "LUEUR_SUP_023_LUM", 1.5)), "ELT sur ON : la balise émet et son voyant bat ; ARM l'arrête", (a, v.A["elt"]))
    def presse(sec): v.V["M:RelativeX"] = 0.; v.souris("MD302", "LeftSingle", 0, 0, "IMDrag"); v.attend(sec); v.souris("MD302", "LeftRelease", 0, 0, "IMDrag"); v.attend(.6)
    dit(v.cmd("MD302") == 1, "courant mis : l'instrument de secours s'allume seul"); presse(2.6); dit(v.cmd("MD302") == 1, "avec le courant de bord, l'appui de deux secondes ne l'éteint pas (manuel p. 376)"); a = v.cmd("MD302_MENU"); presse(.3); dit(v.cmd("MD302_MENU") != a, "appui court : réglage de la lumière"); presse(.3)
    x = v.cmd("MD302_CALAGE"); v.roue("MD302", 1); a = v.cmd("MD302_CALAGE") - x, v.bulle("MD302"); v.pose("MD302_PAS", .338639); v.pose("MD302_HPA", 1); v.roue("MD302", -1, 2); b = v.cmd("MD302_CALAGE") - x, v.bulle("MD302"); dit(abs(a[0] - 1) < 1e-9 and "inHg" in a[1] and abs(b[0] - 1 + 2 * .338639) < 1e-9 and "hPa" in b[1], "calage : un cran = le pas donné par la page, bulle dans la bonne unité", (x, a, b))
    vers(v, "SOURCE", "OFF"); presse(2.6); a = v.cmd("MD302"); presse(2.6); dit((a, v.cmd("MD302")) == (0, 1), "sur sa pile, l'appui de deux secondes l'éteint puis le rallume", (a, v.cmd("MD302"))); v.attend(1.); v.pose("MD302_PERTE", 0); v.attend(55.); a = v.cmd("MD302"); v.attend(12.); dit((a, v.cmd("MD302")) == (1, 0), "sans courant au sol, il s'éteint après une minute", (a, v.cmd("MD302"))); v.clic("HORAMETRE"); v.attend(1.); a = v.cmd("HORAMETRE_ECRAN"), v.visible("HORAMETRE_VITRE") if "HORAMETRE_VITRE" in C else True; v.attend(11.); dit(a == (1, True) and (v.cmd("HORAMETRE_ECRAN"), v.visible("HORAMETRE_VITRE") if "HORAMETRE_VITRE" in C else False) == (0, False), "HOURMETER : chiffres visibles dix secondes, vitre cachée le reste du temps", a)
    for g in "GD": v.pose("CHRONO", 0); v.clic("CHRONO_" + g); v.attend(5.); a = v.cmd("CHRONO"); v.clic("CHRONO_" + g); v.attend(3.); b = v.cmd("CHRONO"); v.clic("CHRONO_" + g); v.attend(.5); dit(4.5 < a < 5.6 and b - a < .5 and v.cmd("CHRONO") == 0, "TIMER %s : départ, arrêt, remise à zéro" % g, (a, b, v.cmd("CHRONO")))
    v = vol(**PISTE); v.attend(8); vers(v, "STATIQUE", "OPEN"); v.attend(1.); a = v.cmd("STATIQUE_SECOURS"); vers(v, "STATIQUE", "CLOSED"); v.attend(1.); dit((a, v.cmd("STATIQUE_SECOURS")) == (1, 0), "ALTERNATE STATIC : tirée puis poussée")
    for g, com in (("G", "COM1"), ("D", "COM2")):
        for i, o in (("COM_ECHANGE_" + g, "K:%s_RADIO_SWAP" % com), ("IDENT_" + g, "K:XPNDR_IDENT_ON"), ("CWS_" + g, "K:SYNC_FLIGHT_DIRECTOR_PITCH"), ("CHECK_" + g, "H:TBM960_CHECK")): k = len(v.trace); appui(v, i); L = [x[1] + ":" + x[2] for x in v.trace[k:] if x[1] in "KH" and x[2] != "FUELSYSTEM_JUNCTION_SET"]; dit(L == [o], "%s : %s, une fois" % (i, o), L)
        v.souris("PTT_" + g, "LeftSingle"); v.souris("PTT_" + g, "Lock"); v.attend(.5); a = v.cmd("PTT"); v.souris("PTT_" + g, "Unlock"); v.attend(.5); dit((a, v.cmd("PTT")) == (1, 0), "PTT %s : tenu puis relâché" % g)
    a = lampe(v, "LUEUR_GAU_016_LUM_MICRO"), lampe(v, "LUEUR_GAU_016_LUM_MASK"); appui(v, "MICRO"); b = lampe(v, "LUEUR_GAU_016_LUM_MICRO"), lampe(v, "LUEUR_GAU_016_LUM_MASK"); dit(a[0] > 0 and not a[1] and b[1] > 0 and not b[0], "MICRO/MASK : l'inscription change", (a, b))
    # touches d'écran : chacune son événement, avec le bon écran sous tension
    for i in C:
        m = re.fullmatch(r"TOUCHE_(PFD_1|MFD|PFD_2)_(\d\d)", i)
        if m: k = len(v.htm); appui(v, i, laisse=.3); L = [x[1] for x in v.htm[k:]]; dit(L == ["AS3000_%s_SOFTKEYS_%d" % (m.group(1), int(m.group(2)))], "%s : son événement, une fois" % i, L)


# ------------------------------------------------------------------ variables : chacune a un auteur, chacune est lue
def banc_variables():
    import json, os
    E, L = collections.defaultdict(set), collections.defaultdict(set)
    for q in C.values():
        for ou, c in codes(q):
            for a, n in re.findall(r"\((>?)(?:L:1:|L:)(\w+)", c): (E if a else L)[n].add(q.id)
    for i, hz, c in S.autres():
        for a, n in re.findall(r"\((>?)(?:L:1:|L:)(\w+)", c): (E if a else L)[n].add("*" + i)
    T = "H:/TBM 980/TBM 960/TBM projet tempo/"; lus = ""
    for d in ("cockpit_d/g3000/greffons/pret", "cockpit_d/g3000/config", "systemes", "tablette/src", "tablette"):
        for r, _, F in os.walk(T + d):
            if r.replace("\\", "/").count("/") - (T + d).count("/") > 3 or "node_modules" in r: continue
            for f in F:
                if f.endswith((".ts", ".tsx", ".js", ".mjs", ".md", ".xml", ".cfg", ".json")) and os.path.getsize(r + "/" + f) < 3e6: lus += open(r + "/" + f, encoding="utf-8", errors="replace").read()
    dehors = lambda n: n in lus or '"%s"' % n.replace("TBM960_", "") in lus          # les greffons du G3000 écrivent le nom sans son début
    ATTENDUES = {"TBM960_OXY_ROBINET_FERME": "panne « robinet de la bouteille fermé », que la tablette pourra donner"}
    PARTAGEES = {"TBM960_ABANDON_DEMANDE": "demande remise à 0 par le FADEC (contrat)", "TBM960_VENTIL_MANUELLE": "demande remise à 0 par le FADEC (contrat)", "TBM960_GND_FEATHER_DEMANDE": "bascule, aussi commandée au clavier (HELICE_REGIME)", "TBM960_PHARE_ATTERRISSAGE": "état du phare, aussi changé au clavier (TRAIN_AVANT_PHARE)"}
    # les deux alarmes générales « Generic_Master_… » sont écrites par la page d'alarmes du jeu
    seules = sorted(n for n in L if n not in E and not n.startswith(("WTG3000", "WTAP", "XMLVAR"))); nous = [n for n in seules if any(not x.startswith("*") for x in L[n])]; orph = [n for n in nous if not dehors(n) and n not in ATTENDUES and not n.startswith("Generic_Master_")]
    note("lues par le poste, écrites ailleurs (%d) : %s" % (len(nous), ", ".join(nous))); dit(not orph, "chaque variable lue a un auteur, ici ou dans une autre pièce de l'avion", orph); note("entrées que personne n'écrit encore : %s" % ATTENDUES)
    jamais = sorted(n for n in E if n not in L and any(not x.startswith("*") for x in E[n])); note("écrites par le poste, lues par d'autres pièces ou gardées pour elles (%d) : %s" % (len(jamais), ", ".join(jamais)))
    contrat = open(T + "systemes/CONTRAT.md", encoding="utf-8").read(); partage = {n: (sorted(x for x in E[n] if x.startswith("*")), sorted(x for x in E[n] if not x.startswith("*"))) for n in E if any(x.startswith("*") for x in E[n]) and any(not x.startswith("*") for x in E[n])}; dit(set(partage) == set(PARTAGEES), "seules les quatre demandes déjà partagées dans le poste essayé ont deux auteurs", {n: x for n, x in partage.items() if n not in PARTAGEES})


# ------------------------------------------------------------------ caches baissés, trappe de la pompe
def banc_caches():
    """cache baissé : la souris est refusée, sans mouvement ni bruit ; les événements passent. Cache levé : tout marche"""
    paires = [(i, cache_de(i)) for i, e in PAR.items() if e.get("cache")]; dit(len(paires) == 8 and all(c for _, (c, _) in paires), "huit commandes protégées, chacune avec son cache", paires)
    gardes = {i for i, e in PAR.items() if "garde" in (e.get("gravure") or "") or "cache de" in (e.get("nom") or "").lower()}; dit(gardes <= {c for _, (c, _) in paires}, "aucun cache du poste sans commande protégée", gardes - {c for _, (c, _) in paires})
    for i, (c, n) in paires:
        q = C[i]; p = "%s_%s" % tuple(PAR[i]["ie"]); poussoir = PAR[i]["gabarit"] == "ASOBO_CT_Button_Template"; an = [a[0] for a in q.anims]
        gestes = [("clic", m, lambda v, m=m: (v.souris(i, "LeftSingle", mode=m), v.souris(i, "Lock", mode=m), v.attend(.3))) for m in ("IMDefault", "IMDrag")] + [("roulette " + s, m, lambda v, s=s, m=m: v.souris(i, s, mode=m)) for m in ("IMDefault", "IMDrag") for s in ("WheelUp", "WheelDown")] + [("glissement " + str(d), "IMDrag", lambda v, d=d: v.glisse(i, dy=d)) for d in (.2, -.2)]
        dit(set(q.drapeaux["IMDefault"]) | set(q.drapeaux["IMDrag"]) <= {"Lock", "Unlock", "WheelUp", "WheelDown", "LeftSingle", "LeftRelease", "LeftDrag", "Leave"}, "%s : tous les gestes écoutés sont essayés" % i, q.drapeaux)
        for leve in (0, 1):
            agi = 0
            for nom, m, geste in gestes:
                for depart in ((0,) if poussoir else (0, 1)):
                    v = vol({i, c}, **SOUS); v.attend(.3); v.V["L:TBM960_" + n] = float(leve)
                    if n == "TRAPPE_POMPE": v.V["L:TBM960_TRAPPE_POMPE_POSITION"] = float(leve)
                    if not poussoir: v.b(p + "_Set", [float(depart)])
                    v.attend(.5)
                    k = len(v.trace); a = val(v, i, p), [round(v.pct(i, x), 2) for x in an]; geste(v); b = val(v, i, p), [round(v.pct(i, x), 2) for x in an]; B = [x for x in v.trace[k:] if x[1] == "B" and x[2].startswith(p) and not x[2].endswith("_Neutral")]
                    if leve: agi += bool(B) and a != b
                    else: dit(a == b and not B, "%s, cache baissé : %s (%s) refusé, rien ne bouge" % (i, nom, m), (a, b, B))
            if leve: dit(agi >= (4 if poussoir else len(gestes)), "%s, cache levé : la souris agit" % i, agi)
        # sans la souris, cache baissé : l'événement passe
        v = vol({i, c}, **SOUS); v.V["L:TBM960_" + n] = 0.; v.attend(.3); a = val(v, i, p); v.b(p + ("_Push" if poussoir else "_Toggle"), []); v.code(q, q.presets[p]["val"]); b = val(v, i, p); dit(a != b, "%s, cache baissé : l'événement B: agit toujours" % i, (a, b))
    # départ automatique du simulateur et arrêt, cache baissé
    v = vol(**PISTE); v.attend(6.); dit(not v.cmd("CAPOT_MOTEUR"), "au départ, le cache d'ENGINE MODE est baissé"); v.clic("ENGINE_MODE"); v.attend(5.); dit(v.A["comb"] == 1 and v.cmd("ENGINE_MODE") == 1, "clic à travers le cache baissé : le moteur tourne toujours", (v.A["comb"], v.cmd("ENGINE_MODE")))
    v.b("ENGINE_MODE_OFF", []); v.attend(8.); dit(v.cmd("ENGINE_MODE") == 0 and not v.A["comb"], "ENGINE_MODE_OFF par son événement : le moteur s'arrête", (v.cmd("ENGINE_MODE"), v.A["comb"]))
    # trappe : se lève, glisse, se rabat ; jamais deux mouvements ensemble
    v = vol({"TRAPPE_POMPE", "TRAPPE_POMPE_LEVEE", "VERROU_TRAPPE", "SELECTEUR_POMPE"}, **SOUS); v.V["L:TBM960_TRAPPE_POMPE"] = 0.; v.attend(1.)
    def suit(duree=3.):
        L = []
        for _ in range(int(duree * 60)): v.pas(); L.append((v.pct("TRAPPE_POMPE_LEVEE", "SOL_001"), v.pct("TRAPPE_POMPE", "SOL_001_TRANSLATION")))
        return L
    for sens in ("ouverture", "fermeture"):
        v.clic("TRAPPE_POMPE" if sens == "ouverture" else "VERROU_TRAPPE"); L = [(0., 0. if sens == "ouverture" else 100.)] + suit(); g = [x for x in L if 0 < x[1] < 100]; fin = 100. if sens == "ouverture" else 0.
        dit(len(g) > 20 and all(x[0] >= 100 - 1e-6 for x in g), "%s de la trappe : elle ne glisse que levée en entier" % sens, [x for x in g if x[0] < 100][:4]); dit(L[-1] == (0., fin) and max(x[0] for x in L) >= 100 - 1e-6, "%s de la trappe : levée, glissée, rabattue" % sens, L[-1])
        t = [x[1] for x in L]; dit(t == sorted(t, reverse=sens == "fermeture"), "%s de la trappe : elle glisse dans un seul sens" % sens)
    v.clic("TRAPPE_POMPE"); suit(1.); v.clic("TRAPPE_POMPE"); L = suit(); dit(all(x[0] >= 100 - 1e-6 for x in L if 0 < x[1] < 100) and L[-1] == (0., 0.), "trappe rappelée en route : même ordre au retour", L[-1])
    v.clic("TRAPPE_POMPE"); suit(); v.b("LANDING_BYPASS_SECOURS", []); v.pas()
    for i in ("TRAPPE_POMPE", "VERROU_TRAPPE"): v.clic(i); L = suit(); dit(v.cmd("TRAPPE_POMPE") == 1 and L[-1] == (0., 100.), "tirette sortie : %s ne referme pas la trappe" % i, L[-1])
    v.b("LANDING_BYPASS_NORMAL", []); v.pas(); v.clic("TRAPPE_POMPE"); dit(suit()[-1] == (0., 0.), "tirette poussée : la trappe se referme")
    note("%d commandes protégées" % len(paires))


SOUS = dict(bat=1, prise=1, avio=1, fg=80., fd=80.)
def banc_memoire():
    """barre baissee au premier depart a froid, puis le poste revient comme il a ete laisse (28/12/2026)"""
    import json, random, memoire_poste as M
    doc = json.load(open(M.D + "commandes.json", encoding="utf-8")); JEUX = doc["jeux_de_positions"]
    lu = lambda v: {k: v.V.get("L:TBM960_" + k, 0.) for k in list(M.ENUMS) + M.SUITES}; gardees = lambda v: {k: v.V.get("L:TBM960_" + k, 0.) for k, _ in M.GARDEES}; diff = lambda a, b: {k: (a[k], b[k]) for k in a if abs(a[k] - b[k]) > 1e-6}
    v = vol(memoire={}); v.attend(.4); dit(val(v, "BARRE_SECOURS") == 0, "premier depart a froid : barre baissee des le debut"); v.attend(7.); e = lu(v); dit((e["BARRE"], e["SOURCE"], e["GENERATRICE"], v.A["bat"], v.A["bat2"]) == (0, 0, 0, 0, 0) and not vivants(v) and not allumees(v), "premier depart : tout reste coupe", (e["BARRE"], e["SOURCE"], v.A["bat"], v.A["bat2"], sorted(vivants(v))[:4])); dit(v.attend(3.) or v.V.get("L:TBM960_MEM_OK") == M.VERSION + 10, "la memoire est ouverte")
    vers(v, "BARRE_SECOURS", "NORMAL"); prepare(v); r = demarre(v); dit("ralenti" in r, "barre levee a la main : demarrage normal"); v.attend(2.); a = lu(v); g = gardees(v); v2 = vol(memoire=g); v2.attend(8.); b = lu(v2); d = diff(a, b); dit(not d, "vol quitte moteur en marche, puis depart a froid : poste retrouve comme laisse", d); dit(v2.A["comb"] == 0 and v2.A["dem"] == 0 and v2.A["bat"] == 1 and b["BARRE"] == 1, "moteur eteint, demarreur au repos, batterie revenue comme elle etait", (v2.A["comb"], v2.A["dem"], v2.A["bat"]))
    vers(v2, "BARRE_SECOURS", "ISOLE"); v2.attend(2.); v3 = vol(memoire=gardees(v2)); v3.attend(8.); dit(val(v3, "BARRE_SECOURS") == 0 and not vivants(v3), "barre rabaissee avant de quitter : elle revient baissee, tout coupe")
    v = vol(memoire=gardees(v3), **PISTE); v.attend(8.); e = lu(v); dit(e["BARRE"] == 1 and e["SOURCE"] == 1 and v.A["comb"] == 1 and v.A["bat"] == 1 and v.A["alt"] == 1, "depart moteur en marche avec une memoire barre baissee : barre levee, moteur et batterie intacts", (e["BARRE"], e["SOURCE"], e["GENERATRICE"], v.A["comb"], v.A["bat"], v.A["alt"]))
    v = vol(memoire={}, bat=1, avio=1); v.attend(8.); dit(val(v, "BARRE_SECOURS") == 0 and v.A["bat"] == 0, "avion froid livre batterie branchee par le jeu : barre baissee quand meme", (val(v, "BARRE_SECOURS"), v.A["bat"]))
    v = vol(memoire=gardees(v3), sol=0, comb=1, ng=95., vanne=1, bat=1, alt=1, avio=1); v.attend(8.); dit(val(v, "BARRE_SECOURS") == 1 and v.A["comb"] == 1 and v.A["bat"] == 1, "depart en vol : barre levee, moteur en marche")
    vieux = {k: 0. for k in g}; vieux.update(MEM_OK=M.VERSION, MEM_N=4)          # le jeu n'a pas range le dernier vol : l'ecran central repose sa copie, variable par variable
    for quand in (11., 30.):
        w = vol(memoire=vieux); w.attend(quand); w.pose("MEM_PAUSE", 1); w.attend(.3)
        for k, x in g.items():
            if k not in ("MEM_OK", "MEM_N"): w.pose(k, x); w.pas()
        w.attend(.4); w.pose("MEM_OK", M.VERSION); w.attend(6.); d = diff(a, lu(w)); dit(not d and w.V["L:TBM960_MEM_PAUSE"] == 0, "copie de l'ecran central reposee a %d s : poste retrouve" % quand, d); z = vol(memoire=gardees(w)); z.attend(8.); d = diff(a, lu(z)); dit(not d, "... et range de nouveau par le jeu", d)
    h = random.Random(2812); n = {c["variable"][11:]: len(JEUX[c["jeu"]]) for c in doc["commandes"] if (c.get("variable") or "").startswith("L:1:TBM960_") and c.get("jeu") in JEUX}; mal = {}; pris = 0; hors = {}
    for k in range(14):
        v = vol(memoire={"MEM_OK": M.VERSION, "MEM_E1": 1 + 8 * h.randint(0, 1)}); v.attend(3.)
        for x in M.ENUMS:
            if x not in ("BARRE", "SOURCE", "GENERATRICE", "ENGINE_MODE"): v.pose(x, h.randrange(n.get(x, 4 if x.startswith("PLAF") else 2)))
        for x in M.SUITES: v.pose(x, round(h.random() * 100, 3))
        v.tires = set(h.sample(M.LIGNES, h.randint(0, 9))); v.attend(8.); a, t = lu(v), set(v.tires); hors.update({x: a[x] for x in M.ENUMS if a[x] not in range(8)}); w = vol(memoire=gardees(v)); w.attend(8.); d = diff(a, lu(w)); mal.update(d); pris += len(a); mal.update({x: "disjoncteur" for x in t ^ set(w.tires)})
    dit(not hors, "toutes les positions rangees sont des entiers de 0 a 7", hors); dit(not mal, "%d positions au hasard sur 14 vols, disjoncteurs compris : toutes retrouvees" % pris, mal)


BANCS = collections.OrderedDict([("memoire", banc_memoire), ("caches", banc_caches), ("disjoncteurs", banc_disjoncteurs), ("reseau", banc_reseau), ("demarrage", banc_demarrage), ("moteur", banc_moteur), ("monde", banc_monde), ("carburant", banc_carburant), ("givre", banc_givre), ("pression", banc_pression), ("oxygene", banc_oxygene), ("eclairage", banc_eclairage), ("alarmes", banc_alarmes), ("train", banc_train), ("gouvernes", banc_gouvernes),
                                 ("manette", banc_manette), ("pilote", banc_pilote), ("portes", banc_portes), ("sieges", banc_sieges), ("divers", banc_divers), ("variables", banc_variables), ("repos", banc_repos), ("repos_disjoncteurs", banc_repos_disjoncteurs)])
