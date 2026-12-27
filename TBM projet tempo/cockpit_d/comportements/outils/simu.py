# -*- coding: utf-8 -*-
"""Fait tourner TBM960_COCKPIT.xml sans le jeu. Le fichier est développé avec les vrais gabarits du kit (developpe.py), puis le vrai code est exécuté : clics, roulette, glissement, événements B, boucles, animations, voyants, bulles,
contre un avion simplifié (réseau électrique de electricite.json avec ses disjoncteurs, moteur, carburant, train, feux, givre, pilote automatique) et les boucles des autres pièces (hélice et FADEC, train, aile, fuselage).

Repris de poste/outils/simule.py (poste essayé dans le jeu), avec en plus : courant barre par barre, disjoncteurs, valeurs B calculées à la demande, glissement (IMDrag), journal des divisions par zéro, des variables et des événements inconnus.
Les ordres K prennent effet une image plus tard, comme dans le jeu."""
import hashlib, json, math, os, pickle, random, re, sys
import xml.etree.ElementTree as ET
sys.dont_write_bytecode = True; sys.setrecursionlimit(20000)
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; D = T + "cockpit_d/comportements/"; sys.path.insert(0, D + "outils")
import developpe, rpn2
from rpn2 import num, vrai, UN, DE, EG, Fin
ELEC = json.load(open(D + "electricite.json", encoding="utf-8"))
un = lambda t: re.sub(r"\s+", " ", (t or "").strip())


def tous(e, nom): return [x for x in e.enf if x.nom == nom] + [y for x in e.enf for y in tous(x, nom)]
def directs(e, nom): return [x for x in e.enf if x.nom == nom]


class Cmp: pass


def charge(f=D + "TBM960_COCKPIT.xml", cache=True):
    """composants développés ; le résultat est gardé dans essai/cache, au nom de l'empreinte du fichier"""
    h = hashlib.md5(open(f, "rb").read() + open(D + "outils/simu.py", "rb").read()[:0]).hexdigest()[:16]; p = D + "essai/cache/%s.pickle" % h
    if cache and os.path.exists(p): return pickle.load(open(p, "rb"))
    k, d, out = developpe.charge(f); C = {}
    for c in [x for x in tous(out, "Component") if x.att.get("ID")]:
        if c not in directs(directs(out, "CompileBehaviors")[0] if directs(out, "CompileBehaviors") else out, "Component"): continue
        q = Cmp(); q.id = c.att["ID"]; q.presets = {}; q.boucles = []; q.clic = {}; q.drapeaux = {}; q.anims = []; q.emis = []; q.sons = set(); q.pieces = [x.att.get("Node") for x in [c] + tous(c, "Component") if x.att.get("Node")]
        for x in tous(c, "Preset"):
            if not x.att.get("ID"): continue
            P = dict(val="", init="", Set="", Inc="", Dec="", alias={}, bulle="", titre="", unite="")
            P["bulle"] = " ".join(un(y.txt) for y in tous(x, "TTValue") if y.att.get("RPN") == "True"); P["unite"] = "".join(un(y.txt) for v in directs(x, "Value") for y in directs(v, "Units")).lower()
            for v in directs(x, "Value"): P["val"] = "".join(un(y.txt) for y in directs(v, "Code")); P["init"] = "".join(un(y.txt) for y in directs(v, "Init"))
            for n in ("Set", "Inc", "Dec"):
                for v in directs(x, n):
                    P[n] = " ".join(un(y.txt) for y in directs(v, "Code"))
                    for b in tous(v, "Binding"):
                        if b.att.get("Alias"): P["alias"][b.att["Alias"]] = (n, [un(y.txt) for y in tous(b, "Param")])
            q.presets[x.att["ID"]] = P
        for m in tous(c, "MouseRect"):
            for n in ("IMDefault", "IMDrag"):
                for x in tous(m, "IMCodeInstances"): q.clic[n] = " ".join(un(y.txt) for y in directs(x, n))
                for x in tous(m, "IMMouseFlagsInstances"): q.drapeaux[n] = "".join(un(y.txt) for y in directs(x, n)).split("+")
            t = [un(y.txt) for y in tous(m, "TTTitle")]; q.titre = t[0] if t else ""
        for u in tous(c, "Update"): q.boucles.append((dict(u.att), un(u.txt)))
        for a in tous(c, "Animation"):
            g = lambda n: next((un(x.txt) for x in tous(a, n)), "")
            q.anims.append((a.att.get("Name"), g("Code"), float(g("Lag") or 0), float(a.att.get("Length") or 100), g("Wrap") == "True"))
        for e in tous(c, "EmissiveFactor"): q.emis.append(" ".join(un(x.txt) for x in tous(e, "Code")))
        for e in tous(c, "SoundEvent"):
            if e.att.get("WwiseEvent"): q.sons.add(e.att["WwiseEvent"])
        q.vis = [" ".join(un(x.txt) for x in tous(e, "Code")) for e in tous(c, "Visibility")]; q.prive = {}; C[q.id] = q
    r = (C, list(d.notes)); os.makedirs(D + "essai/cache", exist_ok=True)
    for x in sorted((x for x in os.listdir(D + "essai/cache") if x.endswith(".pickle")), key=lambda x: os.path.getmtime(D + "essai/cache/" + x))[:-3]: os.remove(D + "essai/cache/" + x)
    pickle.dump(r, open(p, "wb")); return r


MODELE = {}          # boucle -> fichier : mesuré dans le jeu (relecture_070/verif_moteur/horloge.py), toutes les boucles d'un même modèle battent ensemble, avec un décalage fixe
def autres():
    """boucles des pièces qui tournent avec le poste : hélice et FADEC, train, aile, fuselage"""
    L = []
    for f in ("TBM960_HELICE.xml", "TBM960_TRAIN.xml", "TBM960_AILE_GAUCHE.xml", "TBM960_FUSELAGE.xml"):
        for c in ET.parse(D + "reference/" + f).getroot().iter("Component"):
            for t in c.iter("UseTemplate"):
                u, h = t.find("UPDATE_CODE"), t.find("UPDATE_FREQUENCY")
                if u is not None: MODELE[c.get("ID")] = f; L.append((c.get("ID"), float(h.text) if h is not None else 30., un(u.text)))
    return L


# ------------------------------------------------------------------ machine RPN : code sans étiquette compilé en Python, le reste interprété
class Machine(rpn2.Rpn):
    COMP = {}

    def __init__(s, monde): super().__init__(); s.m = monde; s.v = monde.V; s.zero = []; s.pile_vide = []; s.ou = ""

    def lit(s, genre, port, nom): return s.m.lit(genre, nom)

    def simple(s, mot):
        if mot == "rand": s.P.append(s.m.alea.random()); return True
        if mot in ("/", "%", "pmod") and len(s.P) > 1 and not num(s.P[-1]): s.division()
        return super().simple(mot)

    def division(s): s.zero.append((s.ou, round(s.m.t, 2)))

    def ecrit(s, G, port, nom):
        P, m = s.P, s.m
        if G == "K": n = int(port or 1); a = [P.pop() if P else None for _ in range(n)]; m.ordre(nom.strip(), a)
        elif G == "B": n = int(port) if port else m.arite(nom.strip()); A = [P.pop() for _ in range(min(n, len(P)))]; m.b(nom.strip(), A)
        elif G == "H": m.html(nom.strip())
        elif G == "O": m.O[nom.split(",")[0].strip()] = P.pop()
        elif G == "A": m.ecrit_a(nom.split(",")[0].strip(), P.pop())
        elif G == "F": super().ecrit(G, port, nom)
        else: m.V[G + ":" + nom.split(",")[0].strip()] = P.pop()

    def compile(s, code):
        f = Machine.COMP.get(code)
        if f is not None: return f
        J = s.jetons(code); d = {"vrai": vrai, "num": num}; n = 1; L = ["def f(s, P, R, p):", " m = s.m; V = m.V; O = m.O"]
        # étiquettes : le code est coupé en tranches ; un saut reprend la boucle à la tranche voulue. Une étiquette entre accolades reste à l'interprète
        prof, E = 0, {}
        for j in J:
            if j[0] == "eti":
                if prof: Machine.COMP[code] = False; return False
                E.setdefault(j[2], len(E) + 1)
            prof += {"if{": 1, "els{": 1, "}": -1}.get(j[0], 0)
        if any(j[0] == "saut" and j[2] not in E for j in J): Machine.COMP[code] = False; return False
        if E: L += [" e = 0", " while True:", "  if e <= 0:", "   pass"]; n = 3
        vues = set()
        for j in J:
            k = j[0]; i = " " * n
            if k == "eti":
                if j[2] not in vues: vues.add(j[2]); L += ["  if e <= %d:" % E[j[2]], "   pass"]
                continue
            if k == "saut": L += [i + "e = %d" % E[j[2]], i + "continue"]; continue
            if k == "if{": L += [i + "if vrai(P.pop()):"]; n += 1; L += [" " * n + "pass"]
            elif k == "els{": L += [i + "else:"]; n += 1; L += [" " * n + "pass"]
            elif k == "}": n -= 1
            elif k == "ch": L.append(i + "P.append(%r)" % j[1])
            elif k == "lec":
                g, nom = j[1], j[3]; c = nom.split(",")[0].strip()
                if g == "O": L.append(i + "P.append(O.get(%r, 0.0))" % c)
                elif g in "LMI": L.append(i + "P.append(V.get(%r, 0.0))" % (g + ":" + c))
                elif g in "AE": a = "a%d" % len(d); d[a] = acces(nom); L.append(i + "P.append(%s(m))" % a)
                else: L.append(i + "P.append(s.lit(%r, None, %r))" % (g, nom))
            elif k == "reg": L.append(i + {"l": "P.append(R[%d])", "s": "R[%d] = P[-1]", "sp": "R[%d] = P.pop()"}[j[1]] % j[2])
            elif k == "par": L.append(i + "P.append(p[%d] if len(p) > %d else 0.0)" % (j[2], j[2]))
            elif k == "quit": L.append(i + "return")
            elif k == "ecr":
                g, port, nom = j[1:]; c = nom.split(",")[0].strip()
                if g in "LI": L.append(i + "V[%r] = P.pop()" % (g + ":" + c))
                elif g == "O": L.append(i + "O[%r] = P.pop()" % c)
                else: L.append(i + "s.ecrit(%r, %r, %r)" % (g, port, nom))
            else:
                w = j[1]; b = {"+": "+", "-": "-", "*": "*"}.get(w); c = {"<": "<", ">": ">", "<=": "<=", ">=": ">="}.get(w)
                try: x = float(int(w, 16)) if w.lower().startswith("0x") else float(w)
                except ValueError: x = None
                if x is not None: L.append(i + "P.append(%r)" % x)
                elif b: L.append(i + "b = P.pop(); P[-1] = P[-1] %s b" % b)
                elif c: L.append(i + "b = P.pop(); P[-1] = float(P[-1] %s b)" % c)
                elif w == "/": L += [i + "b = P.pop()", i + "if not b: s.division(); P[-1] = 0.0", i + "else: P[-1] = P[-1] / b"]
                elif w == "!": L.append(i + "P[-1] = float(not vrai(P[-1]))")
                elif w == "and": L.append(i + "b = P.pop(); P[-1] = float(vrai(P[-1]) and vrai(b))")
                elif w == "or": L.append(i + "b = P.pop(); P[-1] = float(vrai(P[-1]) or vrai(b))")
                elif w == "max": L.append(i + "b = P.pop(); P[-1] = max(P[-1], b)")
                elif w == "min": L.append(i + "b = P.pop(); P[-1] = min(P[-1], b)")
                elif w == "?": L.append(i + "c = P.pop(); b = P.pop(); P[-1] = P[-1] if vrai(c) else b")
                elif w == "d": L.append(i + "P.append(P[-1])")
                elif w == "p": L.append(i + "P.pop()")
                elif w == "r": L.append(i + "P[-1], P[-2] = P[-2], P[-1]")
                elif w.lower() in rpn2.UN and w not in "dprbc": a = "u%d" % len(d); d[a] = rpn2.UN[w.lower()]; L.append(i + "P[-1] = %s(P[-1])" % a)
                elif w.lower() in rpn2.DE and w not in ("%", "pmod", "d", "p", "r", "b", "c"): a = "u%d" % len(d); d[a] = rpn2.DE[w.lower()]; L.append(i + "b = P.pop(); P[-1] = %s(P[-1], b)" % a)
                else: L.append(i + "s.mot(%r)" % w)
        if E: L.append("  return")
        exec("\n".join(L), d); Machine.COMP[code] = d["f"]; return d["f"]

    def mot(s, w):
        if not s.simple(w): s.inconnus.add(w)

    def lance(s, code, p=(), ou=""):
        """exécute un code ; rend la pile. Les appels peuvent s'imbriquer (un événement B lance un autre code)."""
        garde = (getattr(s, "P", []), getattr(s, "R", []), s.p, s.ou); f = s.compile(code); s.P, s.R, s.p, s.ou = [], [0.0] * 60, list(p), ou or s.ou; P = s.P
        try:
            if f: f(s, P, s.R, s.p)
            else:
                try: s.bloc(s.jetons(code), 0)
                except Fin: pass
        except IndexError: s.pile_vide.append((s.ou, code[:120]))
        except TypeError as e: s.pile_vide.append((s.ou, str(e) + " : " + code[:120]))
        finally: s.P, s.R, s.p, s.ou = garde
        return P


# ------------------------------------------------------------------ l'avion
LIGNES = ELEC["lignes"]; CIRC = ELEC["circuits"]
FEUX = {n: "f_" + n for n, c in CIRC.items() if c["type"].startswith("CIRCUIT_LIGHT_")}
GENRE_FEU = {n: c["type"][len("CIRCUIT_LIGHT_"):] for n, c in CIRC.items() if c["type"].startswith("CIRCUIT_LIGHT_")}
EVT_FEU = {"RECOGNITION": "RECOGNITION", "LANDING": "LANDING", "TAXI": "TAXI", "NAV": "NAV", "STROBES": "STROBE", "LOGO": "LOGO", "WING": "WING", "CABIN": "CABIN", "PANEL": "PANEL", "PEDESTRAL": "PEDESTAL", "GLARESHIELD": "GLARESHIELD"}
VAR_FEU = {"LIGHT " + ("PEDESTRAL" if g == "PEDESTAL" else g): g for g in set(GENRE_FEU.values())}


ACCES = {}


def acces(nom):
    """fonction qui lit une variable A: ; le nom n'est découpé qu'une fois"""
    f = ACCES.get(nom)
    if f is None: f = ACCES[nom] = lecteur(nom)
    return f


def lecteur(nom):
    n, _, u = nom.partition(","); n = n.strip(); u = u.strip().lower(); m = re.match(r"([A-Z][A-Z ]*[A-Z]):'?([^']+?)'?(?:_n)?$", n)
    def manque(texte):
        def g(s): s.fautes.append(texte); return 0.
        return g
    if m and not m.group(2).isdigit():
        v, c = m.groups()
        if v == "CIRCUIT ON": return lambda s: s.circuit_on(c)
        if v == "CIRCUIT SWITCH ON": return lambda s: float(bool(s.feux.get(c, 1)))
        if v in ("LINE BREAKER PULLED", "LINE CONNECTION ON"):
            if c not in LIGNES: return manque("ligne inconnue : " + c)
            return (lambda s: float(c in s.tires)) if v == "LINE BREAKER PULLED" else (lambda s: float(s.A["tie"])) if c == "Ligne_TIE" else (lambda s: 1.)
        if v == "ELECTRICAL BUS VOLTAGE":
            def barre(s):
                if c not in s.volt: s.fautes.append("barre inconnue : " + c); return 0.
                return s.volt[c]
            return barre
        if v in VAR_FEU:
            if GENRE_FEU.get(c) != VAR_FEU[v]: return manque("%s ne correspond pas au circuit %s" % (v, c))
            return lambda s: float(bool(s.feux[c]))
        if v == "INTERACTIVE POINT OPEN": return lambda s: s.portes.get(c, 0.)
        if v == "INTERACTIVE POINT GOAL": return lambda s: s.buts.get(c, 0.)
    if m and m.group(1) == "LIGHT POTENTIOMETER": k = int(m.group(2)); return (lambda s: s.pot[k] / 100) if "over" in u else (lambda s: s.pot[k])
    def table(s):
        f = TABLE.get(n)                                                    # relu à chaque fois : un banc peut changer la table
        if f is None: s.inconnues[n] = s.inconnues.get(n, 0) + 1; return 0.
        x = f(s, s.A)
        if isinstance(x, str): return x
        return float(x) * 163.84 if u == "position 16k" else float(x) / 100 if u == "position" else float(x)
    return table


class Vol:
    def __init__(s, C, graine=1, autres_pieces=True, seuls=None, **etat):
        """seuls : liste de composants dont les boucles tournent (essais rapides) ; None = tous"""
        s.C = C; s.V = {}; s.O = {}; s.t = 0.; s.n = 0; s.attente = []; s.trace = []; s.journal = []; s.fautes = []; s.inconnues = {}; s.alea = random.Random(graine); s.phase = {}; s.bat = {}
        for q in C.values(): q.prive = {}
        s.r = Machine(s); s.index = {}; s.htm = []
        for q in C.values():
            for i, P in q.presets.items():
                if i in s.index: s.fautes.append("événement B en double : " + i)
                s.index[i] = (q, P, None, None)
                for n in ("Set", "Inc", "Dec"): s.index[i + "_" + n] = (q, P, n, None)
                for a, (n, p) in P["alias"].items(): s.index[a] = (q, P, n, p)
        s.A = dict(bat=0, bat2=1, alt=0, alt2=0, ext=0, prise=0, tie=1, avio=0, vanne=0, racc=1, pompe=0, dem=0, all=0, comb=0, ng=0., gaz=0., plume=0, melange=100., helice=100., force=0, ordre=0., couple=0., np=0., sol=1, train=1, jambes=100., volets=0, vit=0., haut=0., zsol=0., parc=1, prof=0., dirr=0., ail=0.,
                   fg=60., fd=60., bg=0., bd=0., jour=1, lux=3000., decroch=0, givre=0., nuage=0, oat=15., vz=0., elt=0, cellule=0, hdeg=0, vitre=0, antigivre=0, pitot1=0, pitot2=0, pousse=0, beta=0., roulis=0., tangage=0., lacet=0.,
                   pa=0, yd=0, fd_=0, cap=0, nav=0, apr=0, alt_=0, vs=0, flc=0, at=0, bc=0, lvl=0, lvlv=0, pit=0, bank=25., capv=0., altv=5000., vsv=0., vitv=150., machv=.4, mach=0, pitv=0., gnd=0.)
        s.tires = set(); s.feux = {n: 0 for n in FEUX}; s.pot = {k: 100. for k in range(1, 12)}; s.portes = {}; s.buts = {}
        for k, x in etat.items():
            if k in s.feux: s.feux[k] = x
            elif k in s.A: s.A[k] = x
            else: raise KeyError(k)
        s.modele = "IMDefault"; s.reseau(); s.seuls = seuls; s.aut = autres() if autres_pieces else []; s.boucles = []
        for i, hz, c in s.aut: s.boucles.append((("X", i), hz, None, c))
        for q in C.values():
            if seuls is not None and q.id not in seuls: continue
            for j, (att, c) in enumerate(q.boucles):
                m = {"Default": "IMDefault", "Lock": "IMDrag"}.get(att.get("InteractionModel"))          # répétition d'un clic tenu : seulement dans le mode de souris « ancien »
                s.boucles.append(((q.id, j, m), 0. if att.get("Once") else float(att.get("Frequency") or 30), q, c))
            for i, P in q.presets.items():
                if P["init"]: s.boucles.append(((q.id, i), 10., q, P["init"]))

    # ---- réseau électrique
    def reseau(s):
        A = s.A; s.gen1 = 28. if A["alt"] and A["comb"] and A["ng"] > 50 and not A["ext"] else 0.; s.gen2 = 28. if A["alt2"] and A["comb"] and A["ng"] > 50 and not A["ext"] else 0.
        p = max(s.gen1, s.gen2, 28. if A["ext"] else 0., (22. if A["dem"] else 24.6) if A["bat"] else 0.); b = {"BusPrincipal": p}
        l = lambda n: 0. if n in s.tires else 1.
        b["BATT_BUS"] = max(24.6 if A["bat2"] else 0., p); b["ESS_BUS_1"] = p * l("Ligne_ESS_BUS_1"); b["ESS_BUS_2"] = p * l("Ligne_ESS_BUS_2"); b["BusDeleste"] = p * A["tie"]
        for k in range(1, 6): b["BUS_%d" % k] = b["BusDeleste"]
        s.volt = b

    def courant(s, circuit): c = CIRC[circuit]; return s.volt[c["barre"]] > 10 and c["ligne"] not in s.tires

    def circuit_on(s, n):
        """réglage le plus sévère : un circuit de feu, de pitot ou d'hélice chauffante n'est « ON » que si son interrupteur l'est aussi"""
        if n not in CIRC: s.fautes.append("circuit inconnu : " + n); return 0.
        A = s.A; ty = CIRC[n]["type"]; i = 1
        if n in s.feux: i = s.feux[n]
        elif n == "Circuit_PITOT_L": i = A["pitot1"]
        elif n == "Circuit_PITOT_R_STALL": i = A["pitot2"]
        elif ty == "CIRCUIT_PROP_DEICE": i = A["hdeg"]
        elif ty == "CIRCUIT_AUTOPILOT": i = A["pa"]
        elif ty == "CIRCUIT_AVIONICS": i = A["avio"]
        elif ty == "CIRCUIT_FUEL_PUMP": i = A["pompe"]
        elif ty == "CIRCUIT_STARTER": i = A["dem"]
        return float(bool(i and s.courant(n)))

    # ---- variables
    def lit(s, g, nom):
        n, _, u = nom.partition(","); n = n.strip(); u = u.strip().lower()
        if g == "A" or g == "E": return s.lit_a(n, u)
        if g == "O": return s.O.get(n, 0.0)
        if g == "B": return s.lit_b(n, u)
        if g == "F": return s.r.fonction(nom)
        return s.V.get(g + ":" + n, 0.0)

    def lit_b(s, n, u=""):
        e = s.index.get(n)
        if e is None or e[2]: s.fautes.append("valeur B inconnue : " + n); return 0.
        q, P = e[0], e[1]; o = s.O; s.O = q.prive
        try: x = s.r.lance(P["val"], ou=q.id + " (valeur)")
        finally: s.O = o
        x = x[-1] if x else 0.
        if isinstance(x, str): return x
        if u.startswith("percent over"): return x / 16384 if P["unite"] == "position 16k" else x / 100 if P["unite"].startswith("percent") and "over" not in P["unite"] else x
        if u.startswith("percent"): return x / 163.84 if P["unite"] == "position 16k" else x * 100 if P["unite"] in ("bool", "number", "percent over 100") else x
        return x

    def lit_a(s, n, u): return acces(n + "," + u)(s)

    def ecrit_a(s, n, v):
        A = s.A; m = re.match(r"INTERACTIVE POINT GOAL:'(\w+)'_n", n)
        if m: s.buts[m.group(1)] = v; s.trace.append((round(s.t, 2), "A", n, [v])); return
        k = {"TURB ENG COMMANDED N1:1": "ordre", "TURB ENG COMMANDED N1 OVERRIDE ACTIVE:1": "force", "GENERAL ENG THROTTLE LEVER POSITION:1": "gaz", "GENERAL ENG PROPELLER LEVER POSITION:1": "helice", "GENERAL ENG MIXTURE LEVER POSITION:1": "melange", "FLAPS HANDLE INDEX:1": "volets", "FLAPS HANDLE INDEX": "volets"}.get(n)
        if k: A[k] = v if k != "volets" else int(max(0, min(2, round(v))))
        elif n in ("PROP BETA FORCED POSITION:1", "PROP BETA FORCED ACTIVE:1"): pass
        else: s.fautes.append("écriture d'une variable inconnue : " + n)

    # ---- codes
    def code(s, q, c, p=(), ou=""):
        if not c: return []
        o = s.O; s.O = q.prive if q is not None else {}
        try: return s.r.lance(c, p, ou or (q.id if q is not None else "autre pièce"))
        finally: s.O = o

    def arite(s, nom):
        """nombre de valeurs prises sur la pile par un événement B : le chapeau de compensateur en prend deux (p0 côté, p1 avant-arrière)"""
        e = s.index.get(nom)
        if e is None or e[2] is None: return 1
        q, P, n, p = e; return 1 if p is not None else max([int(x) + 1 for x in re.findall(r"\bp(\d)\b", P[n])] or [1])

    def b(s, nom, a):
        e = s.index.get(nom)
        if e is None: s.fautes.append("événement B inconnu : " + nom); return
        q, P, n, p = e
        if n is None: s.fautes.append("événement B sans action : " + nom); return
        s.trace.append((round(s.t, 2), "B", nom, a)); s.code(q, P["val"], ou=q.id + " (valeur)")          # le jeu tient la valeur à jour en permanence : les codes du kit la relisent dans O:
        if p is not None:
            o = s.O; s.O = q.prive
            try: a = [s.r.lance(x)[-1] for x in p]
            finally: s.O = o
        s.code(q, P[n], a)

    def html(s, n): s.htm.append((round(s.t, 2), n)); s.trace.append((round(s.t, 2), "H", n, []))
    def ordre(s, n, a): s.attente.append((n, a, s.r.ou))

    # ---- ordres au simulateur : a[0] est la dernière valeur empilée (paramètre 0)
    def k(s, n, a, ou=""):
        A = s.A; x = [float(y) if not isinstance(y, str) else y for y in a if y is not None]; s.trace.append((round(s.t, 2), "K", n, x, ou)); v = x[0] if x else 0.
        m = re.match(r"(\w+?)_(?:LIGHTS_)?SET$", n)
        if n.endswith("LIGHTS_SET") or n == "STROBES_SET":
            g = EVT_FEU[m.group(1)]; c = x[1]
            if GENRE_FEU.get(c) != g: s.fautes.append("%s sur %s" % (n, c)); return
            s.feux[c] = int(v)
        elif n in ("MASTER_BATTERY_ON", "MASTER_BATTERY_OFF"): A["bat2" if v == 2 else "bat"] = int(n.endswith("ON"))
        elif n in ("ALTERNATOR_ON", "ALTERNATOR_OFF"): A["alt2" if v == 2 else "alt"] = int(n.endswith("ON"))
        elif n == "SET_EXTERNAL_POWER": assert x[0] == "GroupeParc", x; A["ext"] = int(bool(x[1] and A["prise"]))
        elif n == "AVIONICS_MASTER_SET": A["avio"] = int(v)
        elif n == "ELECTRICAL_LINE_BREAKER_TOGGLE":
            if v not in LIGNES: s.fautes.append("disjoncteur inconnu : %s" % v)
            s.tires ^= {v}
        elif n == "ELECTRICAL_LINE_CONNECTION_TOGGLE": assert v == "Ligne_TIE", v; A["tie"] = 1 - A["tie"]
        elif n == "LIGHT_POTENTIOMETER_SET": s.pot[int(x[0])] = max(0., min(100., x[1]))
        elif n == "FUELSYSTEM_VALVE_OPEN": A["vanne"] = 1
        elif n == "FUELSYSTEM_VALVE_CLOSE": A["vanne"] = 0
        elif n == "FUELSYSTEM_PUMP_SET": assert x[0] == 1, x; A["pompe"] = int(x[1])
        elif n == "FUELSYSTEM_JUNCTION_SET": assert x[0] == 1, x; A["racc"] = int(x[1])
        elif n == "TURBINE_IGNITION_SWITCH_SET1": A["all"] = int(v)
        elif n == "STARTER1_SET": A["dem"] = int(v)
        elif n == "TOGGLE_FEATHER_SWITCH_1": A["plume"] = 1 - A["plume"]
        elif n in ("GEAR_SET", "GEAR_UP", "GEAR_DOWN"): A["train"] = 1 if A["sol"] else int(v) if n == "GEAR_SET" else int(n == "GEAR_DOWN")
        elif n == "GEAR_PUMP": A["jambes"] = min(100., A["jambes"] + 1.); s.coups = getattr(s, "coups", 0) + 1
        elif n == "PARKING_BRAKE_SET": A["parc"] = int(v)
        elif n == "ELEVATOR_TRIM_SET": A["prof"] = max(-16383., min(16384., v))
        elif n == "RUDDER_TRIM_SET_EX1": A["dirr"] = v
        elif n == "AILERON_TRIM_SET_EX1": A["ail"] = v
        elif n == "AXIS_LEFT_BRAKE_SET": A["bg"] = (v + 16383) / 32766 * 100
        elif n == "AXIS_RIGHT_BRAKE_SET": A["bd"] = (v + 16383) / 32766 * 100
        elif n in ("THROTTLE1_SET", "THROTTLE1_AXIS_SET_EX1"): A["gaz"] = v / 16384 * 100
        elif n == "PITOT_HEAT_TOGGLE": q = "pitot%d" % int(v); A[q] = 1 - A[q]
        elif n == "TOGGLE_STRUCTURAL_DEICE": A["cellule"] = 1 - A["cellule"]
        elif n == "TOGGLE_PROPELLER_DEICE": A["hdeg"] = 1 - A["hdeg"]
        elif n == "WINDSHIELD_DEICE_SET": A["vitre"] = int(v)
        elif n == "ANTI_ICE_SET_ENG1": A["antigivre"] = int(v)
        elif n == "ELT_SET": A["elt"] = int(v)
        elif n in ("AUTOPILOT_OFF", "AP_MASTER"):
            A["pa"] = 0 if n == "AUTOPILOT_OFF" else 1 - A["pa"]
            if A["pa"]: A["yd"] = A["fd_"] = 1
            else: A["lvl"] = A["lvlv"] = 0
        elif n in ("YAW_DAMPER_OFF", "YAW_DAMPER_ON", "YAW_DAMPER_TOGGLE"): A["yd"] = 0 if n.endswith("OFF") else 1 if n.endswith("ON") else 1 - A["yd"]
        elif n in BASCULE_AP:
            q = BASCULE_AP[n]; A[q] = 1 - A[q]
            if q == "at": s.V["L:1:TBM960_AT_ETAT"] = s.V["L:TBM960_AT_ETAT"] = 2. * A["at"]      # notre automanette (écran central) écrit son état, jamais la variable du jeu
        elif n == "AP_WING_LEVELER_ON": A["lvl"] = 1; A["cap"] = A["nav"] = 0
        elif n == "AP_PITCH_LEVELER_ON": A["lvlv"] = 1; A["vs"] = A["flc"] = A["alt_"] = 0
        elif n == "AP_MAX_BANK_INC": A["bank"] = 15. if A["bank"] > 20 else 25.
        elif n == "AUTO_THROTTLE_DISCONNECT": A["at"] = 0; s.V["L:1:TBM960_AT_ETAT"] = s.V["L:TBM960_AT_ETAT"] = 0.
        elif n == "HEADING_BUG_SET": A["capv"] = x[0]
        elif n in ("AP_ALT_VAR_INC", "AP_ALT_VAR_DEC"): A["altv"] = max(0, A["altv"] + x[0] * (1 if n.endswith("INC") else -1))
        elif n == "AP_ALT_VAR_SET_ENGLISH": A["altv"] = v
        elif n == "AP_SPD_VAR_SET": A["vitv"] = v
        elif n == "AP_MACH_VAR_SET": A["machv"] = v / 100
        elif n == "AP_VS_VAR_SET_ENGLISH": A["vsv"] = v
        elif n == "AP_PITCH_REF_SET": A["pitv"] = -v / 16384 * 25
        elif n == "AP_MANAGED_SPEED_IN_MACH_TOGGLE": A["mach"] = 1 - A["mach"]
        elif n in ("AUTO_THROTTLE_TO_GA", "SYNC_FLIGHT_DIRECTOR_PITCH", "COM1_RADIO_SWAP", "COM2_RADIO_SWAP", "XPNDR_IDENT_ON", "MASTER_WARNING_ACKNOWLEDGE", "MASTER_CAUTION_ACKNOWLEDGE"): pass
        else: s.fautes.append("ordre non prévu : " + n)

    # ---- moteur et mécanique (repris de relecture_070/verif_moteur/monde.py et de poste/outils/simule.py)
    def mecanique(s, dt):
        A = s.A; al = s.volt["BusPrincipal"] > 1
        if A["dem"] and not al: A["dem"] = 0
        a = A["dem"] and al; th = (A["oat"] + 273.15) / 288.15
        if A["comb"]:
            if A["vanne"]: s.sec = 0.
            else:
                s.sec = getattr(s, "sec", 0.) + dt
                if s.sec > (1.9 if A["ng"] < 57 else .03): A["comb"] = 0
        elif A["vanne"] and A["all"] > 0 and A["ng"] > 8 and A["melange"] > 0 and (a or A["ng"] > 20): A["comb"] = 1; s.sec = 0.
        if A["comb"]:
            if A["force"] and A["ng"] >= 50: A["ng"] += (A["ordre"] - A["ng"]) * min(1, dt / .6)
            elif A["ng"] < 58.4 * math.sqrt(th): A["ng"] += 2. * dt
        elif a: A["ng"] += (min(4.2, 16.6 - A["ng"]) if A["ng"] < 16.6 else -4.1 if A["ng"] > 16.7 else 0) * dt
        else: A["ng"] = max(0., A["ng"] - 4.1 * dt)
        if a and A["ng"] > 46.5: A["dem"] = 0
        but = 0. if A["ng"] < 14 else 214 * A["ng"] / 46 if A["ng"] < 46 else 500. if A["plume"] else 1187.; A["np"] += (but - A["np"]) * min(1, dt / 3); A["couple"] = 2442 * max(.12, (A["ng"] - 80) / 18) if A["comb"] else 0.
        c = 100. if A["train"] else 0.
        if s.circuit_on("CircuitTrain") and s.circuit_on("Circuit_LDG_CONT"): A["jambes"] += max(-dt * 12, min(dt * 12, c - A["jambes"]))
        if A["comb"]: q = "fd" if A["racc"] == 3 else "fg"; A[q] = max(0., A[q] - 60 / 3600. * dt)
        for p, but in s.buts.items(): x = s.portes.get(p, 0.); s.portes[p] = x + max(-dt * 25, min(dt * 25, but - x))

    # ---- temps
    def pas(s, dt=1 / 30.):
        F, s.attente = s.attente, []
        for n, a, ou in F: s.k(n, a, ou)
        s.mecanique(dt); s.t += dt; s.n += 1; s.reseau()
        for cle, hz, q, c in s.boucles:
            if len(cle) > 2 and cle[2] and cle[2] != s.modele: continue
            f = s.phase.get(cle)
            if hz == 0.:
                if f is None: s.phase[cle] = 1; s.code(q, c)
                continue
            f = s.bat.setdefault(None if q else MODELE.get(cle[1]), s.alea.random()) if f is None else f + min(hz, 30.) / 30.
            if f >= 1 - 1e-9: f -= 1; s.phase[cle] = f; s.code(q, c, ou=(q.id if q else cle[1]))
            else: s.phase[cle] = f

    def attend(s, sec):
        for _ in range(max(1, int(round(sec * 30)))): s.pas()

    # ---- le joueur
    def souris(s, ident, ev, x=0., y=0., mode="IMDefault", pc=None):
        q = s.C[ident]
        if ev not in q.drapeaux.get(mode, []): return False
        s.modele = mode; s.V["M:Event"] = ev; s.V["M:RelativeX"] = x; s.V["M:RelativeY"] = y; s.V["M:InputType"] = 0. if mode == "IMDefault" else 1.
        if pc is not None: s.V["M:DragPercent"] = pc
        s.trace.append((round(s.t, 2), "souris", ident, [ev])); s.code(q, q.clic[mode], ou=ident + " (souris)"); return True

    def clic(s, ident, tenu=.1, x=0., y=0., mode="IMDefault"):
        """clic gauche complet : appui, durée, relâché. Le jeu envoie LeftSingle puis Lock, selon ce que la commande écoute"""
        s.souris(ident, "LeftSingle", x, y, mode); s.souris(ident, "Lock", x, y, mode); s.attend(tenu); s.souris(ident, "LeftRelease", x, y, mode); s.souris(ident, "Unlock", x, y, mode); s.pas()

    def roue(s, ident, sens=1, n=1, mode="IMDefault", pause=.05):
        for _ in range(n): s.souris(ident, "WheelUp" if sens > 0 else "WheelDown", mode=mode); s.attend(pause)

    def glisse(s, ident, dx=0., dy=0., pas=20, mode="IMDrag"):
        """bouton gauche tenu : la souris parcourt dx, dy (fraction d'écran) en `pas` images"""
        s.souris(ident, "LeftSingle", 0., 0., mode); s.souris(ident, "Lock", 0., 0., mode)
        for k in range(1, pas + 1): s.souris(ident, "LeftDrag", dx * k / pas, dy * k / pas, mode); s.pas()
        s.souris(ident, "LeftRelease", dx, dy, mode); s.souris(ident, "Unlock", dx, dy, mode); s.pas()

    def met(s, preset, pos, laisse=.5): s.b(preset + "_" + pos, []); s.attend(laisse)
    def cmd(s, n): return s.V.get("L:TBM960_" + n, 0.)
    def pose(s, n, v): s.V["L:TBM960_" + n] = float(v)
    def pct(s, ident, anim=None):
        q = s.C[ident]; r = {a[0]: (lambda x: float(x[-1]) if x else None)(s.code(q, a[1], ou=ident + " (animation)")) for a in q.anims}; return r if anim is None else r[anim]
    def lampe(s, ident): x = s.code(s.C[ident], s.C[ident].emis[0], ou=ident + " (lumière)"); return float(x[-1])
    def visible(s, ident): x = s.code(s.C[ident], s.C[ident].vis[0], ou=ident + " (visibilité)"); return bool(vrai(x[-1]))
    def bulle(s, ident, preset=None): P = s.C[ident].presets; P = P[preset] if preset else list(P.values())[0]; x = s.code(s.C[ident], P["bulle"], ou=ident + " (bulle)") if P["bulle"] else [""]; return x[-1] if x else None
    def ordres(s, depuis=0.): return [(x[0], x[2], x[3]) for x in s.trace if x[1] == "K" and x[0] >= depuis]


BASCULE_AP = {"AP_PANEL_HEADING_HOLD": "cap", "AP_NAV1_HOLD": "nav", "AP_APR_HOLD": "apr", "AP_PANEL_ALTITUDE_HOLD": "alt_", "AP_PANEL_VS_HOLD": "vs", "FLIGHT_LEVEL_CHANGE": "flc", "AUTO_THROTTLE_ARM": "at", "AP_BC_HOLD": "bc", "TOGGLE_FLIGHT_DIRECTOR": "fd_"}
TABLE = {
    "SIMULATION TIME": lambda s, A: s.t, "ABSOLUTE TIME": lambda s, A: s.t + 1e6, "TIME OF DAY": lambda s, A: A["jour"], "IS IN VR": lambda s, A: 0, "ANIMATION DELTA TIME": lambda s, A: 1 / 30., "SIM DISABLED": lambda s, A: 0,
    "ELECTRICAL MASTER BATTERY:1": lambda s, A: A["bat"], "ELECTRICAL MASTER BATTERY:2": lambda s, A: A["bat2"], "ELECTRICAL GENERATOR SWITCH:1": lambda s, A: A["alt"], "ELECTRICAL GENERATOR SWITCH:2": lambda s, A: A["alt2"], "ELECTRICAL GENERATOR VOLTAGE:1": lambda s, A: s.gen1, "ELECTRICAL GENERATOR VOLTAGE:2": lambda s, A: s.gen2,
    "ELECTRICAL GENERATOR ACTIVE:1": lambda s, A: s.gen1 > 0, "EXTERNAL POWER AVAILABLE:1": lambda s, A: A["prise"], "EXTERNAL POWER ON:1": lambda s, A: A["ext"], "ELECTRICAL BUS VOLTAGE:1": lambda s, A: s.volt["BusPrincipal"], "AVIONICS MASTER SWITCH:1": lambda s, A: A["avio"],
    "GENERAL ENG COMBUSTION:1": lambda s, A: A["comb"], "GENERAL ENG STARTER:1": lambda s, A: A["dem"], "GENERAL ENG STARTER ACTIVE:1": lambda s, A: A["dem"] and s.volt["BusPrincipal"] > 1, "GENERAL ENG THROTTLE LEVER POSITION:1": lambda s, A: A["gaz"], "GENERAL ENG PROPELLER LEVER POSITION:1": lambda s, A: A["helice"], "GENERAL ENG MIXTURE LEVER POSITION:1": lambda s, A: A["melange"],
    "GENERAL ENG FUEL PRESSURE:1": lambda s, A: 30. if A["pompe"] or A["comb"] else 0., "GENERAL ENG OIL PRESSURE:1": lambda s, A: 105. if A["ng"] > 40 else A["ng"] * 2, "GENERAL ENG OIL TEMPERATURE:1": lambda s, A: 60. if A["comb"] else A["oat"], "GENERAL ENG ELAPSED TIME:1": lambda s, A: 12.,
    "TURB ENG N1:1": lambda s, A: A["ng"], "TURB ENG CORRECTED N1:1": lambda s, A: A["ng"] / math.sqrt((A["oat"] + 273.15) / 288.15), "TURB ENG IGNITION SWITCH EX1:1": lambda s, A: A["all"], "TURB ENG IS IGNITING:1": lambda s, A: A["all"] == 2 or (A["all"] == 1 and A["dem"]), "ENG TORQUE:1": lambda s, A: A["couple"], "PROP RPM:1": lambda s, A: A["np"], "PROP BETA:1": lambda s, A: 86. if A["plume"] else 20., "PROP FEATHER SWITCH:1": lambda s, A: A["plume"],
    "FUELSYSTEM VALVE SWITCH:1": lambda s, A: A["vanne"], "FUELSYSTEM JUNCTION SETTING:1": lambda s, A: A["racc"], "FUELSYSTEM PUMP SWITCH:1": lambda s, A: A["pompe"], "FUELSYSTEM PUMP ACTIVE:1": lambda s, A: A["pompe"] and s.courant("CircuitPompeCarburant"), "FUELSYSTEM TANK QUANTITY:1": lambda s, A: A["fg"], "FUELSYSTEM TANK QUANTITY:2": lambda s, A: A["fd"],
    "GEAR HANDLE POSITION": lambda s, A: A["train"], "GEAR CENTER POSITION": lambda s, A: A["jambes"], "GEAR LEFT POSITION": lambda s, A: A["jambes"], "GEAR RIGHT POSITION": lambda s, A: A["jambes"], "GEAR TOTAL PCT EXTENDED": lambda s, A: A["jambes"], "FLAPS HANDLE INDEX": lambda s, A: A["volets"], "FLAPS HANDLE INDEX:1": lambda s, A: A["volets"], "FLAPS NUM HANDLE POSITIONS": lambda s, A: 2, "FLAPS HANDLE PERCENT": lambda s, A: A["volets"] * 50., "TRAILING EDGE FLAPS LEFT ANGLE": lambda s, A: A["volets"] * 17.,
    "BRAKE PARKING POSITION": lambda s, A: A["parc"], "BRAKE PARKING INDICATOR": lambda s, A: A["parc"], "BRAKE LEFT POSITION EX1": lambda s, A: A["bg"], "BRAKE RIGHT POSITION EX1": lambda s, A: A["bd"], "BRAKE LEFT TEMPERATURE": lambda s, A: 15., "BRAKE RIGHT TEMPERATURE": lambda s, A: 15.,
    "ELEVATOR TRIM PCT": lambda s, A: A["prof"] / 163.84, "ELEVATOR TRIM PCT EX2": lambda s, A: A["prof"] / 163.84, "RUDDER TRIM PCT": lambda s, A: A["dirr"] / 163.84, "AILERON TRIM PCT": lambda s, A: A["ail"] / 163.84, "ELEVATOR TRIM POSITION": lambda s, A: A["prof"] / 16384 * 15,
    "SIM ON GROUND": lambda s, A: A["sol"], "AIRSPEED INDICATED": lambda s, A: A["vit"], "AIRSPEED MACH": lambda s, A: A["vit"] / 600., "GROUND VELOCITY": lambda s, A: A["gnd"] if A["sol"] else A["vit"], "PLANE ALT ABOVE GROUND MINUS CG": lambda s, A: A["haut"], "GROUND ALTITUDE": lambda s, A: A["zsol"], "PRESSURE ALTITUDE": lambda s, A: A["zsol"] + A["haut"], "INDICATED ALTITUDE": lambda s, A: A["zsol"] + A["haut"], "VERTICAL SPEED": lambda s, A: A["vz"],
    "STALL WARNING": lambda s, A: A["decroch"], "INCIDENCE ALPHA": lambda s, A: 3., "STALL ALPHA": lambda s, A: 16., "DYNAMIC PRESSURE": lambda s, A: .00339 * A["vit"] ** 2, "AMBIENT DENSITY": lambda s, A: .0023769, "AMBIENT PRESSURE": lambda s, A: 1013.25 * (1 - 6.8756e-6 * (A["zsol"] + A["haut"])) ** 5.2559, "AMBIENT TEMPERATURE": lambda s, A: A["oat"], "AMBIENT IN CLOUD": lambda s, A: A["nuage"], "AMBIENT LIGHT SENSOR": lambda s, A: A["lux"], "SURFACE TYPE": lambda s, A: 4, "CENTER WHEEL RPM": lambda s, A: 0, "LEFT WHEEL RPM": lambda s, A: 0, "RIGHT WHEEL RPM": lambda s, A: 0, "PLANE TOUCHDOWN NORMAL VELOCITY": lambda s, A: 0,
    "STRUCTURAL ICE PCT": lambda s, A: A["givre"], "STRUCTURAL DEICE SWITCH": lambda s, A: A["cellule"], "PROP DEICE SWITCH:1": lambda s, A: A["hdeg"], "WINDSHIELD DEICE SWITCH": lambda s, A: A["vitre"], "ENG ANTI ICE:1": lambda s, A: A["antigivre"], "PITOT HEAT SWITCH:1": lambda s, A: A["pitot1"], "PITOT HEAT SWITCH:2": lambda s, A: A["pitot2"], "ELT ACTIVATED": lambda s, A: A["elt"],
    "YOKE X POSITION": lambda s, A: A["roulis"], "YOKE Y POSITION": lambda s, A: A["tangage"], "YOKE X POSITION LINEAR": lambda s, A: A["roulis"], "RUDDER PEDAL POSITION": lambda s, A: A["lacet"],
    "AUTOPILOT MASTER": lambda s, A: A["pa"], "AUTOPILOT YAW DAMPER": lambda s, A: A["yd"], "AUTOPILOT FLIGHT DIRECTOR ACTIVE:1": lambda s, A: A["fd_"], "AUTOPILOT HEADING LOCK": lambda s, A: A["cap"], "AUTOPILOT ALTITUDE LOCK": lambda s, A: A["alt_"], "AUTOPILOT VERTICAL HOLD": lambda s, A: A["vs"], "AUTOPILOT VERTICAL HOLD:1": lambda s, A: A["vs"], "AUTOPILOT FLIGHT LEVEL CHANGE": lambda s, A: A["flc"], "AUTOPILOT THROTTLE ARM": lambda s, A: A["at"], "AUTOPILOT BACKCOURSE HOLD": lambda s, A: A["bc"], "AUTOPILOT WING LEVELER": lambda s, A: A["lvl"], "AUTOPILOT MAX BANK": lambda s, A: A["bank"], "AUTOPILOT PITCH HOLD": lambda s, A: A["pit"],
    "AUTOPILOT HEADING LOCK DIR:1": lambda s, A: A["capv"], "AUTOPILOT ALTITUDE LOCK VAR:0": lambda s, A: A["altv"], "AUTOPILOT VERTICAL HOLD VAR:1": lambda s, A: A["vsv"], "AUTOPILOT AIRSPEED HOLD VAR": lambda s, A: A["vitv"], "AUTOPILOT AIRSPEED HOLD VAR:1": lambda s, A: A["vitv"], "AUTOPILOT MACH HOLD VAR": lambda s, A: A["machv"], "AUTOPILOT MACH HOLD VAR:1": lambda s, A: A["machv"], "AUTOPILOT MANAGED SPEED IN MACH": lambda s, A: A["mach"], "AUTOPILOT PITCH HOLD REF": lambda s, A: A["pitv"],
}
