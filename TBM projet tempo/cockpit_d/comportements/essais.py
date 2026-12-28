# -*- coding: utf-8 -*-
"""Bancs d'essai du poste, hors du jeu. Tout passe par le vrai fichier TBM960_COCKPIT.xml, développé avec les gabarits du kit, puis exécuté (outils/simu.py).

Usage : python essais.py [banc …]        sans argument : tous les bancs
Chaque banc laisse son résultat dans essai/bancs/, avec l'empreinte de ce qu'il a essayé ; essai/resultats.txt les rassemble et dit lesquels sont à refaire.
Code de sortie : 0 si tout est bon, 1 sinon."""
import collections, hashlib, json, os, re, sys, time
sys.dont_write_bytecode = True
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/comportements/"; T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, D + "outils")
import genere, simu as S
TOUT = genere.principal(tout=True, sortie=D + "essai/TOUT.xml", muet=True)[0].rapport          # version complète, pièces pas encore livrées comprises : c'est elle qu'on essaie
RAP = genere.principal(muet=True)[0].rapport                                                   # version de l'export du jour
C, NOTES = S.charge(D + "essai/TOUT.xml")
CMD = json.load(open(D + "commandes.json", encoding="utf-8")); PAR = {x["composant"]: x for x in CMD["commandes"] if x.get("composant")}; RAP["positions"] = TOUT["positions"]
EMPREINTE = hashlib.sha1(b"".join(open(D + f, "rb").read() for f in ("essai/TOUT.xml", "outils/simu.py", "outils/rpn2.py"))).hexdigest()[:12]
SORTIE, BILAN = [], collections.OrderedDict(); COUVERT = set(); VOLS = []
BANC = ["", 0, 0]


def dit(ok, texte, detail=""):
    BANC[1 if ok else 2] += 1
    if not ok or detail is None: SORTIE.append("  FAUTE  %s%s" % (texte, "" if not detail else " : " + str(detail))) if not ok else None
    return ok


def note(texte): SORTIE.append("  " + texte)
def vol(seuls=None, autres_pieces=None, memoire=None, **e):
    """memoire : None = avion range, barre de coupure levee, sans reprise (les bancs d'avant) ; un dictionnaire de variables gardees = vrai debut de vol (banc « memoire »)"""
    v = S.Vol(C, seuls=seuls, autres_pieces=(seuls is None) if autres_pieces is None else autres_pieces, **e); v.banc = BANC[0]; VOLS.append(v)
    if memoire is not None: v.V.update({"L:TBM960_" + k: float(x) for k, x in memoire.items()})
    else:
        v.pose("MEM_T", 1000)
        if v.A["sol"] and not v.A["comb"]: v.pose("POSTE_PRET", 1); v.pose("BARRE", 1); v.pose("TRIM_AILERONS", 1)
    for i in seuls or (): v.V.update({"L:" + PAR[i]["cache"].split(":")[-1]: 1.0} if PAR.get(i, {}).get("cache") else {})      # une commande essayée seule : son cache est levé
    return v


SOUS_TENSION = dict(bat=1, prise=1, avio=1, fg=80., fd=80.)


def positions(q):
    """[(préréglage, [noms de position dans l'ordre])] sans les poussoirs"""
    r = []
    for p, P in q.presets.items():
        n = sorted(((int(float(a[0])), k[len(p) + 1:]) for k, (g, a) in P["alias"].items() if g == "Set" and len(a) == 1 and re.fullmatch(r"\d+(\.\d+)?", a[0])), key=lambda x: x[0])
        noms = [x[1] for x in n]
        if noms and noms != ["Neutral", "Push"]: r.append((p, noms))
    return r


def rappels(i):
    """positions qui reviennent d'elles-mêmes : {position: retour}"""
    e = PAR.get(i, {}); r = {}
    for d in (e.get("parametres", {}), e.get("codes", {})):
        for k, v in d.items():
            m = re.fullmatch(r"POS_(\w+)_MOMENTARY_RELEASE_TARGET", k)
            if m: r[m.group(1)] = v
    return r


INVERSE = {"VOLETS"}                       # roulette vers le haut = manette vers l'avant = volets rentrés, comme sur le poste que la personne connaît
LENTS = {"SELECTEUR_CARBURANT": 2.}       # OFF n'est pris qu'une seconde et demie après le dernier cran, pour ne pas couper le moteur d'un coup de roulette
A_PART = {"MANETTE"}                       # manette continue : banc à part


def attendu(i): return {k: v[1] for k, v in RAP["positions"].get(i, {}).items()}


# ------------------------------------------------------------------ chaque position, par son nom, à la roulette, au clic, en glissant
def banc_positions():
    n = collections.Counter()
    for i, q in C.items():
        if not q.clic: continue
        for p, noms in positions(q):
            if i in A_PART: continue
            A = attendu(i); e = dict(SOUS_TENSION); R = rappels(i); att = LENTS.get(i, 0)
            if i in ("TRAIN",): e.update(sol=0, haut=500., vit=120.)
            v = vol({i}, **e); an = q.anims[0][0] if q.anims else None; rappel = {k: x for k, x in q.presets[p]["alias"].items()}
            val = lambda: int(round(float(v.lit_b(p)))); pc = lambda: v.pct(i)[an] if an else None
            v.attend(.3)
            # par son nom
            for k, nom in enumerate(noms):
                v.attend(att); v.met(p, nom, .2) if nom not in R else (v.b(p + "_" + nom, []), v.pas()); n["nom"] += 1
                dit(val() == k, "%s : position %s atteinte par son nom" % (i, nom), val())
                if A and an: dit(A.get(nom) is not None and abs(pc() - A[nom]) < .6, "%s : la pièce va au bon cran pour %s" % (i, nom), "%s au lieu de %s" % (pc(), A.get(nom)))
            # roulette, d'un bout à l'autre et retour, une fois de trop à chaque bout
            m = len(noms) - 1; s1 = -1 if i in INVERSE else 1; v.met(p, noms[0], .5)
            if R:
                repos = noms.index(R[list(R)[0]]); v.met(p, noms[repos], .5)
                for sens, but in ((1, m), (-1, 0)):
                    if noms[but] not in R: continue
                    v.roue(i, sens * s1, pause=.04); a1 = val(); v.attend(1.); dit(a1 == but and val() == repos, "%s : un cran de roulette donne %s puis la commande revient" % (i, noms[but]), (a1, val())); n["roulette"] += 1
            elif "WheelUp" in q.drapeaux["IMDefault"]:
                suite = [val()]
                for _ in range(len(noms)): v.attend(att); v.roue(i, s1); suite.append(val())
                for _ in range(len(noms)): v.attend(att); v.roue(i, -s1); suite.append(val())
                bon = list(range(m + 1)) + [m] + list(range(m - 1, -1, -1)) + [0]; n["roulette"] += 1; dit(suite == bon, "%s : la roulette passe par toutes les positions, dans l'ordre, et s'arrête aux bouts" % i, "%s au lieu de %s" % (suite, bon))
            # clic
            axe = "x" if "(M:RelativeX)" in q.clic["IMDefault"] and "(M:RelativeY)" not in q.clic["IMDefault"] else "y"; v.met(p, noms[0], .5); n["clic"] += 1
            if R:
                v.met(p, noms[repos], .5)
                for sens, but in ((1, m), (-1, 0)):
                    if noms[but] not in R: continue
                    v.V["M:RelativeX"] = v.V["M:RelativeY"] = 0.
                    for ev in ("LeftSingle", "Lock"): v.souris(i, ev, **{axe: sens * .02})
                    v.attend(1.5); a1 = val(); v.souris(i, "Unlock", **{axe: sens * .02}); v.attend(1.); dit(a1 == but and val() == repos, "%s : %s tant que le bouton de la souris est tenu, puis retour" % (i, noms[but]), (a1, val()))
            elif i in INVERSE:
                for x, but in ((0., 0), (.5, 1), (1., 2), (.5, 1), (0., 0)): v.souris(i, "Lock"); v.souris(i, "LeftDrag", pc=x); v.pas(); v.souris(i, "Unlock"); v.attend(.3); dit(val() == but, "%s : tirée à %d %% de sa course" % (i, 100 * x), val())
            elif "LeftSingle" in q.drapeaux["IMDefault"]:
                suite = [val()]
                for _ in range(m): v.attend(att); v.clic(i, **{axe: .02}); v.attend(.3); suite.append(val())
                for _ in range(m): v.attend(att); v.clic(i, **{axe: -.02}); v.attend(.3); suite.append(val())
                bon = list(range(m + 1)) + list(range(m - 1, -1, -1)); dit(suite == bon, "%s : le clic d'un côté ou de l'autre passe par toutes les positions" % i, "%s au lieu de %s" % (suite, bon))
            else:
                suite = [val()]
                for _ in range(2 * len(noms)): v.clic(i); v.attend(.4); suite.append(val())
                dit(set(suite) == set(range(m + 1)), "%s : les clics successifs passent par toutes les positions" % i, suite)
            # glissement
            if "LeftDrag" in q.drapeaux["IMDrag"] and i not in INVERSE:
                n["glissement"] += 1; ax = "x" if "(M:RelativeX) (O:_LastX)" in q.clic["IMDrag"] and "(M:RelativeY) (O:_LastY)" not in q.clic["IMDrag"] else "y"; v.met(p, noms[0], .5); vus = {val()}
                if R: v.met(p, noms[repos], .5); vus = {val()}
                v.souris(i, "Lock", 0, 0, "IMDrag"); k0 = .0
                for sens in (1, -1):
                    for k in range(1, 8 * m + 1): k0 += sens * .012; v.souris(i, "LeftDrag", **{ax: k0, "mode": "IMDrag"}); v.attend(max(.2, att)); vus.add(val())
                    dit(val() == (m if sens > 0 else 0), "%s : le glissement va jusqu'au bout (%s)" % (i, "haut" if sens > 0 else "bas"), val())
                v.souris(i, "Unlock", 0, 0, "IMDrag"); v.attend(.3); dit(vus == set(range(m + 1)), "%s : le glissement passe par toutes les positions" % i, vus)
    note("%d positions atteintes par leur nom ; %d commandes à la roulette, %d au clic, %d en glissant" % (n["nom"], n["roulette"], n["clic"], n["glissement"]))


# ------------------------------------------------------------------ écriture du code : mots séparés, tout le courant nommé comme dans l'avion
def codes(q):
    for p, P in q.presets.items():
        for k in ("val", "init", "Set", "Inc", "Dec", "bulle"):
            if P[k]: yield p + "." + k, P[k]
    for k, x in q.clic.items(): yield k, x
    for k, (a, x) in enumerate(q.boucles): yield "boucle %d" % k, x
    for a in q.anims: yield "animation " + a[0], a[1]
    for x in q.emis: yield "lumière", x
    for x in q.vis: yield "visibilité", x


def pages(motif):
    """texte des pages officielles gardées hors ligne"""
    import glob
    return "\n".join(open(f, encoding="utf-8", errors="replace").read() for f in glob.glob(T + "cockpit/recherche/msfs_technique/doc/" + motif))


HORS_PAGES = {"AMBIENT IN CLOUD", "GROUND ALTITUDE"}            # pages non gardées ici : à regarder dans le jeu
DU_KIT = {"YOKE X POSITION LINEAR"}                             # lue par un gabarit du kit, pas par nous
def banc_noms():
    X = genere.export_du_jour() + "/"; J = json.load(open(X + "noeuds.json", encoding="utf-8")); J = J.get("noeuds", J); A = json.load(open(X + "animations.json", encoding="utf-8")); A = A.get("animations", A)
    noeuds = {x if isinstance(x, str) else x.get("nom") or x.get("noeud") for x in J}; anims = {x if isinstance(x, str) else x.get("nom") or x.get("animation") for x in A}
    e = S.ELEC; circ, lig, bar = set(e["circuits"]), set(e["lignes"]), set(e["barres"]) | set(e["petites_barres"]); cfg = open(T + "cockpit_d/g3000/config/systems_extrait.cfg", encoding="utf-8").read(); noms = set(re.findall(r"Name:([\w]+)", cfg))
    k = pages("programming-apis__key-events__*.txt"); K = set(re.findall(r"KEY_(\w+?)(?=KEY_|\W)", k)) | set(re.findall(r"^(\w+) \| KEY_", k, re.M)); V = pages("*.txt"); kv, av, vus = set(), set(), collections.Counter()
    REEL, reste = S.charge(D + "TBM960_COCKPIT.xml"); dit(not reste, "fichier de l'export développé sans reste", reste[:5]); note("%d composants dans l'export du jour, %d en attente de leur pièce : %s" % (len(REEL), len(RAP["laisses_de_cote"]), ", ".join(sorted({x[1] for x in RAP["laisses_de_cote"]}))))
    dit(not RAP["fautes"], "générateur sans faute", RAP["fautes"]); dit(not RAP["voyants_sans_condition"], "chaque voyant livré a sa condition", RAP["voyants_sans_condition"])
    for q in REEL.values():
        for n in q.pieces: dit(n in noeuds, "%s : nœud %s présent dans l'export" % (q.id, n)); vus["noeuds"] += 1
        for a in q.anims: dit(a[0] in anims, "%s : animation %s présente dans l'export" % (q.id, a[0])); vus["animations"] += 1
    for q in C.values():
        for ou, c in codes(q):
            for j in re.findall(r"\S+", re.sub(r"'[^']*'|\([^()]*\)|\(\*.*?\*\)", " x ", c)): dit(not re.search(r"[{}]", j) or j in ("if{", "els{", "}"), "%s (%s) : mots séparés" % (q.id, ou), j)
            dit(c.count("{") == c.count("}"), "%s (%s) : accolades fermées" % (q.id, ou))
            for v, n in re.findall(r"\((?:>?[AE]):([A-Z][A-Z ]+):'(\w+)'_n", c):
                B = lig if v.startswith("LINE") else bar if v.startswith("ELECTRICAL BUS") else circ if v.startswith(("CIRCUIT", "LIGHT ")) else None
                if B is not None: dit(n in B, "%s : %s connu du réseau" % (q.id, n)); dit(n in noms, "%s : %s présent dans le systems.cfg de g3000" % (q.id, n)); vus["électricité"] += 1
            for n in re.findall(r"'(\w+)'_n", c):
                if n.startswith(("Circuit", "Ligne", "Bus", "ESS_BUS", "BATT_BUS")): dit(n in circ | lig | bar, "%s : nom électrique %s" % (q.id, n))
            kv |= set(re.findall(r"\(>K:(?:\d:)?(\w+)", c)); av |= {x.split(":")[0].split(",")[0].strip() for x in re.findall(r"\(>?[AE]:([^()]+)\)", c)}
    for i, e in PAR.items():                        # la liste des événements de commandes.json est bien celle du code
        if i not in C: continue
        t = " ".join(c for o, c in codes(C[i])); vrais = {"%s:%s" % (a, n) for a, n in re.findall(r"\(>([KH]):(?:\d:)?(\w+)", t)}; dits = {x.replace("2:", "") for x in e["evenements"] if x[0] in "KH"}
        dit(vrais == dits, "%s : événements annoncés dans commandes.json" % i, "code %s, liste %s" % (sorted(vrais - dits), sorted(dits - vrais)))
        for au, L in e.get("evenements_par", {}).items():
            for x in L: dit(re.search(r"\(>%s\b" % x.replace(":", r":(?:\d:)?"), " ".join(c for o, c in codes(C[au]))), "%s : %s envoyé par %s" % (i, x, au))
    for k in sorted(kv): dit(k in K, "ordre K:%s dans les pages officielles" % k)
    for a in sorted(av): dit(a in HORS_PAGES | DU_KIT or re.search(r"(?<![A-Z] )\b%s\b" % a, V), "variable A:%s dans les pages officielles" % a)
    note("%d nœuds, %d animations, %d noms électriques, %d ordres K et %d variables du jeu contrôlés" % (vus["noeuds"], vus["animations"], vus["électricité"], len(kv), len(av)))
    dit(not NOTES, "fichier développé sans reste avec les gabarits du kit", NOTES[:5])


# ------------------------------------------------------------------ poussoirs : une action par appui, retour au repos
def banc_poussoirs():
    n = 0
    for i, q in C.items():
        if not q.clic: continue
        for p, P in q.presets.items():
            if p + "_Push" not in P["alias"] or p + "_Neutral" not in P["alias"]: continue
            n += 1; principal_ = p == list(q.presets)[0]; long_ = "if{ 1 (>O:TBM960_Appui_Long)" in P["init"]
            v = vol({i}, **SOUS_TENSION); v.attend(.3); val = lambda: int(float(v.lit_b(p)))      # noqa
            dit(val() == 0, "%s : relâché au départ" % p, val())
            # au clic (bouton principal) ou au clic du milieu pour l'enfoncement d'une molette
            if principal_ and "Unlock" in q.drapeaux["IMDefault"]:
                k0 = len(v.trace); v.souris(i, "LeftSingle"); v.souris(i, "Lock"); a1 = val(); v.attend(.3); a2 = val(); v.souris(i, "Unlock"); v.attend(.6)
                ev = [x for x in v.trace[k0:] if x[1] == "B" and x[2] in (p + "_Push", p + "_Toggle")]; dit(a1 == 1 and a2 == 1, "%s : enfoncé tant qu'on appuie" % p, (a1, a2)); dit(val() == 0, "%s : revient quand on relâche" % p, val())
                dit(len(ev) == 1, "%s : un seul enfoncement par clic" % p, len(ev))
                # très bref : le retour attend 0,15 s
                v.souris(i, "Lock"); v.souris(i, "Unlock"); v.attend(1.); dit(val() == 0, "%s : revient aussi après un clic très bref" % p)
            # par son événement (manette, clavier)
            v.b(p + "_Push", []); v.pas(); a1 = val(); v.attend(.8); dit(a1 == 1 and val() == 0, "%s : l'événement appuie puis relâche" % p, (a1, val()))
            if long_:
                fin = PAR.get(i, {}).get("gabarit") == "ASOBO_CT_Knob_Infinite_Template"          # l'enfoncement d'une molette sans fin : LeftSingle puis LeftRelease
                v.trace.clear(); v.htm.clear(); v.V["M:RelativeX"] = 0.; v.souris(i, "LeftSingle" if fin else "Lock", 0, 0, "IMDrag" if fin else "IMDefault"); v.attend(4.); H = [x[1] for x in v.htm]; k = [x for x in v.trace if x[1] == "K"]; dit(len(H) <= 1 and len(k) <= 2, "%s : l'appui long n'agit qu'une fois" % p, (H, k)); dit(H or k or p == "INSTRUMENT_MD302_PUSH", "%s : l'appui long agit" % p, (H, k))          # l'instrument de secours : essayé dans le banc « divers », son appui long n'agit que sur la pile
                v.souris(i, "LeftRelease" if fin else "Unlock", 0, 0, "IMDrag" if fin else "IMDefault"); v.attend(.6); dit(val() == 0, "%s : relâché après l'appui long" % p, val())
    note("%d poussoirs" % n)


# ------------------------------------------------------------------ molettes sans fin, rhéostats, volant de compensation, manette
def suite(v, k): return [(x[2], x[3]) for x in v.trace[k:] if x[1] in "KH"]
def etat(v): return ({k: x for k, x in v.A.items() if k not in ("jambes",)}, {k: x for k, x in v.V.items() if k.startswith("L:")})


def banc_molettes():
    n = 0
    for i, q in C.items():
        if PAR.get(i, {}).get("gabarit") != "ASOBO_CT_Knob_Infinite_Template": continue
        n += 1; v = vol({i}, pa=1, vs=1, **SOUS_TENSION); v.pose("AP_TRIMS", 2); v.pose("MD302_CALAGE", 1013); v.V["L:XMLVAR_SpeedIsManuallySet"] = 1.; v.attend(.3); an = q.anims[0][0]; deg = lambda: v.pct(i)[an]
        a0 = deg(); e0 = etat(v); k = len(v.trace); v.roue(i, 1); s1, a1, e1 = suite(v, k), deg(), etat(v); k = len(v.trace); v.roue(i, -1); v.pas(); s2, a2, e2 = suite(v, k), deg(), etat(v)
        dit((s1 and s2 and s1 != s2) or e1 != e0, "%s : un cran agit" % i, (s1, s2)); dit(len(s1) <= 1 and len(s2) <= 1, "%s : un seul ordre par cran" % i, (s1, s2)); dit(e2 == e0, "%s : un cran de plus puis un de moins rend la valeur de départ" % i, [(x, e0[j].get(x), y) for j in (0, 1) for x, y in e2[j].items() if e0[j].get(x) != y])
        dit(a1 % 360 == (a0 + 10) % 360 and a2 % 360 == a0 % 360, "%s : le bouton tourne d'un cran et revient" % i, (a0, a1, a2))
        k = len(v.trace); v.souris(i, "Lock", 0, 0, "IMDrag"); x = 0
        for j in range(1, 6): v.souris(i, "LeftDrag", j * .0026, 0, "IMDrag"); v.pas()
        v.souris(i, "Unlock", 0, 0, "IMDrag"); v.attend(.2); g = suite(v, k); dit((len(g) >= 4 or etat(v) != e2) and abs(deg() - a0 - 50) < .1, "%s : cinq crans en glissant" % i, (g, deg()))
        # tour complet dans les deux sens, sans saut
        for s_ in (1, -1):
            for _ in range(40): v.roue(i, s_, pause=.03)
        dit(abs((deg() - a0 - 50 + 180) % 360 - 180) < .1, "%s : quarante crans aller et retour" % i, deg())
        P = [p for p in q.presets if p.endswith("_PUSH")]
        if P:
            for mode, ev, xt in (("IMDrag", "Left", 1.), ("IMDefault", "Left", 0.)):
                k = len(v.trace); v.V["M:RelativeX"] = 0.; v.souris(i, ev + "Single", 0, 0, mode); v.attend(.3); h = v.pct(i)[an + "_TRANSLATION"]; v.souris(i, ev + "Release", 0, 0, mode); v.attend(.5); g = suite(v, k); w = etat(v)
                dit(h == 100 and v.pct(i)[an + "_TRANSLATION"] == 0, "%s : l'appui enfonce le bouton puis le rend (%s)" % (i, mode), h); dit(len(g) == 1 or w != e2, "%s : l'appui agit une fois (%s)" % (i, mode), g)
        # sans courant : la molette tourne, rien ne part
        v = vol({i}, bat=0, bat2=0); v.pose("MD302_CALAGE", 1013); v.attend(.3); k = len(v.trace); a0 = v.pct(i)[an]; v.roue(i, 1); dit(not suite(v, k) and v.pct(i)[an] != a0, "%s : sans courant elle tourne sans rien envoyer" % i, suite(v, k))
    note("%d molettes sans fin" % n)


def banc_rheostats():
    n = 0
    for i, q in C.items():
        g = PAR.get(i, {}).get("gabarit")
        if g not in ("ASOBO_CT_Knob_Finite_Template", "ASOBO_CT_Wheel_Template"): continue
        n += 1; p = list(q.presets)[0]; roue = g.endswith("Wheel_Template"); v = vol({i}, **SOUS_TENSION); v.attend(.3); val = lambda: v.lit_b(p, "percent over 100") if roue else float(v.lit_b(p)); an = q.anims[0][0]
        if roue:
            x0 = val(); a0 = v.pct(i)[an]; v.roue(i, 1); x1 = val(); a1 = v.pct(i)[an]; v.roue(i, -1); x2 = val(); dit(x1 != x0 and abs(x2 - x0) < 1e-3, "%s : un cran déplace le compensateur, l'inverse le ramène" % i, (x0, x1, x2)); note("%s : un cran = %.3f %% de la course, la roue tourne de %.2f %%" % (i, 100 * (x1 - x0), (a1 or 0) - (a0 or 0)))
            for s_, b in ((1, None), (-1, None)):
                for _ in range(900): v.souris(i, "WheelUp" if s_ > 0 else "WheelDown"); v.pas()
                dit(abs(abs(val()) - 1) < .02, "%s : butée atteinte" % i, val())
            continue
        lo, hi = 0., 100.
        for s_, b in ((1, hi), (-1, lo)):
            for _ in range(60): v.souris(i, "WheelUp" if s_ > 0 else "WheelDown"); v.pas()
            dit(abs(val() - b) < .01 and abs(v.pct(i)[an] - b) < .6, "%s : la roulette va jusqu'à %d %% et s'y arrête" % (i, b), (val(), v.pct(i)[an]))
        x0 = val(); v.roue(i, 1); dit(0 < val() - x0 <= 10, "%s : un cran de roulette" % i, val() - x0); v.roue(i, -1)
        v.souris(i, "Lock", 0, 0, "IMDrag"); x = 0.
        for s_, b in ((1, hi), (-1, lo)):
            for _ in range(110): x += s_ * .003; v.souris(i, "LeftDrag", x, 0, "IMDrag"); v.pas()
            dit(abs(val() - b) < .01, "%s : le glissement va jusqu'à %d %%" % (i, b), val())
        v.souris(i, "Unlock", 0, 0, "IMDrag")
        # clic tenu, mode ancien : la valeur défile puis s'arrête au relâché
        v.modele = "IMDefault"; v.souris(i, "LeftSingle", .02, 0); v.souris(i, "Lock", .02, 0); v.attend(1.5); x1 = val(); v.souris(i, "Unlock", .02, 0); v.attend(.5); dit(x1 > 20 and val() == x1, "%s : clic tenu, elle défile puis s'arrête au relâché" % i, (x1, val()))
    note("%d rhéostats et volants" % n)


BANCS = collections.OrderedDict([("molettes", banc_molettes), ("rheostats", banc_rheostats), ("noms", banc_noms), ("positions", banc_positions), ("poussoirs", banc_poussoirs)])
import essais_systemes as Y
Y.lie(globals()); BANCS.update(Y.BANCS)


def releve(vols):
    """fautes relevées par la machine pendant ces vols : (lignes, nombre)"""
    f = collections.Counter(x for v in vols for x in v.fautes); z = collections.Counter(x[0] for v in vols for x in v.r.zero); w = {x for v in vols for x in v.r.inconnus}; ic = collections.Counter(k for v in vols for k in v.inconnues); pi = collections.Counter(x for v in vols for x in v.r.pile_vide); L, n = [], 0
    for t, X in (("faute de nom ou d'ordre", f), ("division par zéro", z), ("mot de code inconnu", {x: 1 for x in w}), ("variable du jeu sans valeur dans l'avion simplifié", ic), ("pile vide", pi)):
        L.append("  %s : %s" % (t, len(X) or "aucune")); n += len(X); L += ["     %s ×%d" % (k, X[k]) for k in list(X)[:25]]
    return L, n


def range_banc(n, lignes, vols, duree):
    """garde le résultat d'un banc, avec l'empreinte du fichier et de l'avion simplifié qu'il a essayés"""
    L, m = releve(vols); os.makedirs(D + "essai/bancs", exist_ok=True); f = D + "essai/bancs/%s.json" % n
    open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(json.dumps(dict(banc=n, verifications=BANC[1] + BANC[2], fautes=BANC[2], machine=m, secondes=round(duree, 1), heure=time.strftime("%d/%m %H:%M"), empreinte=EMPREINTE, lignes=lignes, releve=L), ensure_ascii=False, indent=1) + "\n"); os.replace(f + ".neuf", f)


def rassemble():
    """essai/resultats.txt : dernier résultat de chaque banc"""
    t = ["Bancs du poste, hors du jeu. Écrit par essais.py le %s ; empreinte du jour : %s" % (time.strftime("%d/%m/%Y à %H:%M"), EMPREINTE)]; tot = [0, 0, 0]; vieux = []
    for n in BANCS:
        f = D + "essai/bancs/%s.json" % n
        if not os.path.exists(f): vieux.append(n); t += ["", "== %s" % n, "  pas encore essayé"]; continue
        r = json.load(open(f, encoding="utf-8")); bon = r["empreinte"] == EMPREINTE; vieux += [] if bon else [n]; tot = [tot[0] + r["verifications"], tot[1] + r["fautes"], tot[2] + r["machine"]]
        t += ["", "== %s" % n] + r["lignes"] + ["  %d vérifications, %d faute(s) ; %.1f s ; %s%s" % (r["verifications"], r["fautes"], r["secondes"], r["heure"], "" if bon else " ; À REFAIRE, le fichier a changé depuis")] + (r["releve"] if r["machine"] else ["  relevé de la machine : rien"])
    t += ["", "TOTAL : %d vérifications, %d faute(s), %d ligne(s) au relevé de la machine ; %s" % (*tot, "tous les bancs sont à jour" if not vieux else "à refaire : " + ", ".join(vieux))]
    open(D + "essai/resultats.txt.neuf", "w", encoding="utf-8", newline="\n").write("\n".join(t) + "\n"); os.replace(D + "essai/resultats.txt.neuf", D + "essai/resultats.txt")


def principal(noms):
    t0 = time.time(); faux = 0
    for n in noms or BANCS:
        BANC[:] = [n, 0, 0]; SORTIE.append("\n== %s" % n); t = time.time(); d0, v0 = len(SORTIE), len(VOLS)
        try: BANCS[n]()
        except Exception as e:
            import traceback; BANC[2] += 1; SORTIE.append("  ARRÊT  " + "".join(traceback.format_exception(e)[-4:]))
        SORTIE.append("  %d vérifications, %d faute(s) ; %.1f s" % (BANC[1] + BANC[2], BANC[2], time.time() - t)); BILAN[n] = (BANC[1] + BANC[2], BANC[2]); faux += BANC[2]; range_banc(n, SORTIE[d0:-1], VOLS[v0:], time.time() - t); rassemble()
    # fautes relevées par la machine pendant tous les bancs
    L, m = releve(VOLS); SORTIE.append("\n== relevé de la machine"); SORTIE.extend(L); faux += m
    SORTIE.append("\n%d vérifications, %d faute(s), %.0f s" % (sum(x[0] for x in BILAN.values()), faux, time.time() - t0)); return faux


if __name__ == "__main__":
    f = principal(sys.argv[1:]); print("\n".join(SORTIE)[:14000])
    sys.exit(1 if f else 0)
