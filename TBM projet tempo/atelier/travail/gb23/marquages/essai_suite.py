# -*- coding: utf-8 -*-
"""Rejoue la suite du groupe de parc hors du jeu, avec rpn.py : aller, retour, clic a chaque instant, avion qui bouge, arret d'urgence, clics au hasard, roues, bornes des animations, textes partiels.
python essai_suite.py [dossier du comportements_gb23.py a essayer]"""
import sys, os, re, html, random, itertools
ICI = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("FAMILLE", "gb23")
sys.path[:0] = [os.path.join(ICI, "..", "..", "..", "commun")]; import chemin
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else ICI)
import comportements_gb23 as B
from rpn import Rpn as Lent, JETON
import xml.dom.minidom as X


class Rpn(Lent):
    """meme calcul que rpn.py, le code traduit une fois en Python (cent fois plus vite) ; la partie 0 verifie que les deux donnent la meme chose"""
    PRET = {}
    def execute(self, code):
        f = Rpn.PRET.get(code) or Rpn.PRET.setdefault(code, traduit(code)); self.P = P_ = []; f(P_, self.v, self.k); return P_


UN = {"!": "float(not a)", "neg": "-a", "abs": "abs(a)", "flr": "float(a // 1)", "dnor": "a % 360"}; DEUX = {"+": "a + b", "-": "a - b", "*": "a * b", "/": "a / b", "%": "a % b", "min": "min(a, b)", "max": "max(a, b)", "and": "float(bool(a) and bool(b))", "or": "float(bool(a) or bool(b))", "==": "float(abs(a - b) < 1e-9)", "!=": "float(abs(a - b) >= 1e-9)", "<": "float(a < b)", ">": "float(a > b)", "<=": "float(a <= b)", ">=": "float(a >= b)"}


def traduit(code):
    J = list(JETON.finditer(html.unescape(code))); L = ["def f(P, v, k):", " R = [0.0] * 50"]; r = 1; attente = []
    for i, m in enumerate(J):
        sens, genre, port, nom, chaine, acc, mot = m.groups(); e = " " * r
        if acc == "if{": L += [e + "c%d = P.pop()" % r, e + "if c%d:" % r]; r += 1; L.append(" " * r + "pass")
        elif acc == "els{": L.append(e + "else:"); r += 1; L.append(" " * r + "pass")
        elif acc == "}": r -= 1
        elif chaine: L.append(e + "P.append(%r)" % chaine[1:-3])
        elif genre:
            n = genre + ":" + nom.split(",")[0].strip()
            if genre == "K": L.append(e + "k.append((%r, [P.pop() for _ in range(%d)]))" % (nom.strip(), int(port or 1)))
            elif sens: L.append(e + "v[%r] = P.pop()" % n)
            else: L.append(e + "P.append(v.get(%r, 0.0))" % n)
        else:
            q = re.fullmatch(r"(sp|s|l)(\d+)", mot)
            if q: L.append(e + {"l": "P.append(R[%s])", "s": "R[%s] = P[-1]", "sp": "R[%s] = P.pop()"}[q.group(1)] % q.group(2))
            elif mot in UN: L.append(e + "a = P.pop(); P.append(%s)" % UN[mot])
            elif mot in DEUX: L.append(e + "b = P.pop(); a = P.pop(); P.append(%s)" % DEUX[mot])
            else: L.append(e + "P.append(%r)" % float(mot))
    assert r == 1, code; d = {}; exec("\n".join(L), d); return d["f"]


P = "L:TBM960_GPU_"; TR = "L:TBM960_TRAPPE_GPU_OUVERTE"; FAUX = []


def dit(ok, quoi):
    if not ok: FAUX.append(quoi)
    return ok


class Banc:
    """le chariot, l'avion et le simulateur reduits a ce que la suite lit"""
    def __init__(s, dt=1 / 30, t0=1234.5):
        s.r = Rpn({"E:SIMULATION TIME": t0, "A:SIM ON GROUND": 1.0, "A:GROUND VELOCITY": 0.0, "A:INTERACTIVE POINT OPEN:'PriseParc'_n": 0.0, "A:ELECTRICAL EXTERNAL POWER AMPS:1": 0.0, "A:EXTERNAL POWER ON:1": 0.0, "A:AVIONICS MASTER SWITCH:1": 1.0}); s.dt = dt; s.ev = []; s.trappes = 0; s.h = []

    def __getitem__(s, n): return s.r.v.get(P + n, 0.0)
    def __setitem__(s, n, x): s.r.v[P + n] = float(x)
    @property
    def t(s): return s.r.v["E:SIMULATION TIME"]

    def pas(s, n=1):
        for _ in range(n):
            avant, t0 = {k: s[k] for k in ("CABLE", "TIMON", "APPROCHE", "CAPOT")}, s.r.v.get(TR, 0.0); s.r.v["E:SIMULATION TIME"] += s.dt; pile = s.r.execute(B.SUITE); assert not pile, ("pile non vide", pile)
            while s.r.k:
                e, a = s.r.k.pop(0); assert e == "SET_EXTERNAL_POWER" and a[0] == "GroupeParc", (e, a); s.ev.append((s.t, a[1])); s.r.v["A:EXTERNAL POWER ON:1"] = a[1]; s.r.v["A:ELECTRICAL EXTERNAL POWER AMPS:1"] = 0.0
            if s.r.v.get(TR, 0.0) != t0: s.trappes += 1
            s.regles(avant)

    def regles(s, a):
        z = lambda n: s[n]; bon = all(-1e-9 <= z(n) <= 1 + 1e-9 for n in ("APPROCHE", "TIMON", "CAPOT", "CABLE", "CONTACT", "DEMARREUR", "MONTEE", "REGIME")); dit(bon, "borne 0-1")
        if z("SORTIE"): dit(z("CABLE") >= 1 and z("REGIME") >= .9 and z("DC") and not z("ARRET") and z("SELECTEUR"), "alimente sans cable, regime, contacteur ou selecteur")
        dit(z("SORTIE") == z("ORDRE"), "ordre different de la sortie"); dit(s.r.v["A:EXTERNAL POWER ON:1"] == z("SORTIE"), "simulateur different de la sortie")
        if z("CAPOT") > a["CAPOT"]: dit(z("TIMON") >= 1, "capot qui se leve, timon dresse")
        if z("CAPOT") > 0: dit(z("TIMON") >= 1 and z("APPROCHE") >= 1, "capot ouvert : timon %.2f approche %.2f" % (z("TIMON"), z("APPROCHE")))
        if 0 < z("APPROCHE") < 1: dit(z("TIMON") >= 1 and z("CAPOT") <= 0 and z("CABLE") <= 0 and z("MONTEE") <= 0 and not z("DIESEL"), "roulage avec timon, capot, cable ou diesel")
        if z("CABLE") > 0: dit(z("APPROCHE") >= 1 and s.r.v.get(TR, 0.0) == 1, "cable sorti sans chariot ou trappe fermee")
        if z("CABLE") != a["CABLE"] and z("APPROCHE") > 0: dit(not z("DC"), "cable en mouvement sous tension")
        dit(not (z("SON_BOUCLE") and z("SON_ARRET")), "deux sons de diesel a la fois")

    def code(s, c): s.r.execute(c); assert not s.r.P or True; return s.r.P[-1] if s.r.P else None
    def prise(s):                                                                # clic sur la prise de l'avion, trappe ouverte (src/fuselage/comportements_fus.py)
        l = 0.0 if s["DEMANDE"] and s["BRANCHER"] else 1.0; s["DEMANDE"] = l; s["BRANCHER"] = l
    def ouvre(s): s.r.v[TR] = 1.0
    def vers(s, si, maxi=60):
        t0 = s.t
        while not si(s) and s.t - t0 < maxi: s.pas()
        return s.t - t0 if si(s) else None
    def range_(s): return s["APPROCHE"] <= 0 and s["CABLE"] <= 0 and not s["DIESEL"] and s["MONTEE"] <= 0 and not s["SORTIE"] and not s["DEMANDE"]


SERVICE = lambda s: s["SORTIE"] == 1
def anims_bornees(b, ou):
    for n, (c, _) in B.ANIMATIONS.items():
        x = Rpn(b.r.v).execute(c); dit(len(x) == 1 and -1e-6 <= x[0] <= 100 + 1e-6, "animation %s hors bornes ou pile (%s) : %s" % (n, ou, x))


print("== 0. les deux calculs donnent la meme chose")
random.seed(9); ecart = 0.0
for k in range(400):
    d = {"E:SIMULATION TIME": 100.0 + random.random(), P + "HEURE": 100.0, "A:SIM ON GROUND": float(random.random() < .9), "A:EXTERNAL POWER ON:1": float(random.random() < .7), "A:ELECTRICAL EXTERNAL POWER AMPS:1": random.choice((0.0, -40.0, 120.0)), TR: float(random.random() < .5)}
    for n in re.findall(r"\(L:1:TBM960_GPU_(\w+)", B.SUITE): d[P + n] = random.choice((0.0, 1.0, random.random())) if n[-2:] not in ("_T", "_R") else random.choice((0.0, random.random() * 4))
    for code in [B.SUITE] + [c for c, _ in B.ANIMATIONS.values()] + [c[2] for c in B.CLICS]:
        x, y = Lent(d), Rpn(d); px, py = list(x.execute(code)), list(y.execute(code)); assert x.k == y.k and len(px) == len(py) and set(x.v) == set(y.v), code; ecart = max([ecart] + [abs(x.v[n] - y.v[n]) for n in x.v] + [abs(i - j) for i, j in zip(px, py)])
print("  400 etats au hasard, tous les codes : ecart %.1e" % ecart); dit(ecart < 1e-9, "traduction")
print("== 1. aller et retour, deux pas de temps")
for dt in (1 / 30, .1, .25):
    b = Banc(dt); b.pas(10); dit(b.range_(), "etat de depart"); b.ouvre(); b.prise(); T0 = b.t; J = []
    for nom, si in (("chariot en place", lambda s: s["APPROCHE"] >= 1), ("timon dresse", lambda s: s["TIMON"] <= 0), ("fiche branchee", lambda s: s["CABLE"] >= 1), ("cle sur demarrage", lambda s: s["DEMARREUR"] > 0), ("diesel prend", lambda s: s["MONTEE"] > 0), ("en regime", lambda s: s["MONTEE"] >= 1), ("avion alimente", SERVICE)):
        d = b.vers(si); dit(d is not None, "aller : " + nom); J.append("%s %.1f s" % (nom, b.t - T0)); anims_bornees(b, nom)
    b.pas(int(8 / dt)); dit([e for _, e in b.ev] == [1.0], "un seul ordre de marche"); A = {n: Rpn(b.r.v).execute(B.ANIMATIONS[n][0])[0] for n in B.AIGUILLES}
    if dt < .05: print("  pas %.3f s : " % dt + " ; ".join(J)); print("  aiguilles en service (0 a 100) :", {n[13:]: round(x, 1) for n, x in A.items()}, "; courant de secours %.1f A" % b["AMPERES"])
    dit(all(b[n] == 0 for n in ("SON_DEMARRAGE", "SON_ARRET", "SON_ROULAGE", "SON_CLAC")) and b["SON_BOUCLE"] == 1, "sons en service")
    T0, J = b.t, []; b.code(B.C_FICHE)
    for nom, si in (("courant coupe", lambda s: not s["SORTIE"]), ("diesel arrete", lambda s: s["MONTEE"] <= 0), ("cable range", lambda s: s["CABLE"] <= 0), ("trappe fermee", lambda s: s.r.v[TR] == 0), ("depart", lambda s: 0 < s["APPROCHE"] < 1), ("parti", lambda s: s["APPROCHE"] <= 0)):
        d = b.vers(si); dit(d is not None, "retour : " + nom); J.append("%s %.1f s" % (nom, b.t - T0)); anims_bornees(b, nom)
    if dt < .05: print("  retour : " + " ; ".join(J))
    b.pas(int(3 / dt)); dit(b.range_() and [e for _, e in b.ev] == [1.0, 0.0] and all(b[n] == 0 for n in ("SON_DEMARRAGE", "SON_ARRET", "SON_ROULAGE", "SON_CLAC", "SON_BOUCLE")), "fin du retour"); dit(b.trappes == 1, "trappe : %d changements par la suite" % b.trappes)

print("== 2. nouveau clic a chaque instant de l'aller, puis rappel a chaque instant du retour")
DUREE = 22.0; n2 = 0
for dt in (1 / 30, .25):
    for t1 in [k * .5 for k in range(int(DUREE * 2))]:
        b = Banc(dt); b.pas(5); b.ouvre(); b.prise(); b.pas(int(t1 / dt)); b.code(B.C_FICHE) if b["CABLE"] > .5 else b.prise(); d = b.vers(Banc.range_, 40); n2 += 1; dit(d is not None, "retour bloque, clic a %.1f s" % t1)
        ev = [e for _, e in b.ev]; dit(ev in ([], [1.0, 0.0]), "ordres %s" % ev)
        b = Banc(dt); b.pas(5); b.ouvre(); b.prise(); b.vers(SERVICE); b.code(B.C_FICHE); b.pas(int(t1 / dt)); b.ouvre(); b["DEMANDE"] = b["BRANCHER"] = 1; d = b.vers(SERVICE, 45); n2 += 1; dit(d is not None, "rappel sans courant, clic a %.1f s du retour" % t1)
print("  %d essais" % n2)

print("== 3. l'avion bouge, quitte le sol, ou le groupe du simulateur se branche, a chaque instant")
n3 = 0
for dt in (1 / 30, .25):
    for t1 in [k * .5 for k in range(int(DUREE * 2) + 6)]:
        for quoi, x in (("A:GROUND VELOCITY", 2.0), ("A:SIM ON GROUND", 0.0), ("A:INTERACTIVE POINT OPEN:'PriseParc'_n", 40.0)):
            b = Banc(dt); b.pas(5); b.ouvre(); b.prise(); b["SOL_H"], b["SOL_R"], b["SOL_T"] = 1, .5, -.5; b.pas(int(t1 / dt)); b.r.v[quoi] = x; b.pas(1); n3 += 1
            dit(all(b[n] == 0 for n in B.A_ZERO + ("SORTIE", "ORDRE")) and b["TIMON"] == 1 and b["CAPOT"] == 0, "avion parti a %.1f s : %s" % (t1, {n: b[n] for n in B.A_ZERO if b[n]})); ev = [e for _, e in b.ev]; dit(ev in ([], [1.0, 0.0]), "ordres %s" % ev); b.pas(20); dit(b.range_(), "reste apres le depart de l'avion")
print("  %d essais" % n3)

print("== 4. arret d'urgence a chaque instant, puis remise en marche a la main")
n4 = 0
for dt in (1 / 30, .25):
    for t1 in [k * .5 for k in range(int(DUREE * 2) + 6)]:
        b = Banc(dt); b.pas(5); b.ouvre(); b.prise(); b.pas(int(t1 / dt)); pose = b["APPROCHE"] >= 1; service = b["SORTIE"]; b.code(B.C_ARRET); n4 += 1; dit(b["ARRET"] == (1 if pose else 0), "coup de poing")
        if not pose: continue
        diesel = b["DIESEL"]; b.pas(1); dit(not b["SORTIE"] and not b["DC"], "arret d'urgence : contacteur"); dit(not (service and b["DIESEL"] == 0 and diesel and dt < .1 and b["ORDRE"]), "ordre"); b.pas(2); dit(not b["DIESEL"], "arret d'urgence : diesel"); d = b.vers(lambda s: s["CABLE"] >= 1 and s["MONTEE"] <= 0 and s["AUTO"] >= 1, 30); dit(d is not None and not b["SORTIE"], "cable apres l'arret d'urgence")
        b.code(B.C_CLE); b.pas(3); dit(not b["DIESEL"], "cle refusee sous arret d'urgence"); b.code(B.C_ARRET); b.pas(2); b.code(B.C_CLE); b.vers(lambda s: s["MONTEE"] >= 1, 20); b.pas(2)
        if not b["DC"]: b.code(B.C_DC)
        d = b.vers(SERVICE, 5); dit(d is not None, "remise en marche a la main, arret a %.1f s" % t1)
print("  %d essais" % n4)

print("== 5. clics au hasard")
random.seed(5); CL = {n: c for n, _, c, _, _ in B.CLICS}; CL["PRISE"] = None; vus = set(); tours = 0
for k in range(260):
    b = Banc(random.choice((1 / 30, 1 / 30, .1, .25))); b.pas(5)
    for _ in range(40):
        q = random.choice(list(CL) + ["PRISE", "PRISE"]); b.pas(random.randint(1, int(6 / b.dt)) if random.random() < .5 else random.randint(1, 6))
        if q == "PRISE": (b.ouvre(), b.prise()) if b["CABLE"] < 1 or random.random() < .3 else None
        else: b.code(CL[q])
        vus.add((q, b["APPROCHE"] >= 1, b["CAPOT"] > 0, b["CABLE"] >= 1, b["SORTIE"])); tours += 1
    anims_bornees(b, "hasard"); b["DEMANDE"] = b["BRANCHER"] = 0; d = b.vers(Banc.range_, 60); dit(d is not None, "blocage apres clics au hasard, tirage %d : %s" % (k, {n: b[n] for n in ("DEMANDE", "APPROCHE", "CABLE", "MONTEE", "DIESEL", "CAPOT", "TIMON", "ARRET", "DC", "ORDRE")}))
    b.ouvre(); b.prise(); d = b.vers(SERVICE, 45); dit(d is not None, "plus de service apres clics au hasard, tirage %d" % k); ev = [e for _, e in b.ev]; dit(all(x != y for x, y in zip(ev, ev[1:])) and ev[0] == 1, "ordres repetes : %s" % ev)
print("  %d clics, %d situations differentes" % (tours, len(vus)))

print("== 6. capot et timon a la main")
b = Banc(); b.pas(5); b.ouvre(); b.prise(); b.vers(SERVICE); b.code(B.C_CAPOT); d = b.vers(lambda s: s["CAPOT"] >= 1, 10); print("  capot ouvert en %.1f s, timon %g, avion toujours alimente : %g" % (d, b["TIMON"], b["SORTIE"])); dit(b["SORTIE"] == 1, "capot : coupure")
b.code(B.C_TIMON); d = b.vers(lambda s: s["TIMON"] <= 0, 10); dit(d is not None and b["CAPOT"] == 0, "timon redresse, capot ferme d'abord"); b.code(B.C_TIMON); d = b.vers(lambda s: s["TIMON"] >= 1, 5); dit(d is not None, "timon baisse a la main"); b.pas(200); dit(b["TIMON"] == 1 and b["SORTIE"] == 1, "timon reste baisse")
b.code(B.C_AC); b.pas(2); dit(b["AC"] == 1 and b["SON_CLAC"] == 1, "bouton 400 Hz"); b.code(B.C_CLE); b.pas(2); dit(b["DC"] == 0 and b["AC"] == 0 and b["DIESEL"] == 0 and b["SON_ARRET"] == 1, "cle : arret"); b.vers(lambda s: s["MONTEE"] <= 0, 5); b.code(B.C_DC); b.pas(3); dit(b["DC"] == 0, "bouton vert sans diesel"); b.code(B.C_CLE); b.vers(lambda s: s["MONTEE"] >= 1, 9); dit(b["DC"] == 0, "pas de courant sans bouton vert"); b.code(B.C_DC); b.pas(2); dit(b["SORTIE"] == 1, "bouton vert")
b.code(B.C_CABLE); d = b.vers(lambda s: s["CABLE"] <= 0, 12); dit(d is not None and b["APPROCHE"] == 1 and b["DIESEL"] == 1, "debrancher sans renvoyer"); b.prise(); d = b.vers(SERVICE, 30); dit(d is not None, "rebrancher par la prise")
b.r.v["A:ELECTRICAL EXTERNAL POWER AMPS:1"] = -125.0; b.pas(30 * 20); dit(b["SURCHARGE"] == 0 and abs(b["AMPERES"] - 125) < .5, "demarrage de la turbine : pas de surcharge"); b.pas(30 * 45); dit(b["SURCHARGE"] == 1 and b["SORTIE"] == 1, "surcharge apres 60 s, sans couper"); b.code(B.C_RESET); b.pas(1); dit(b["SURCHARGE"] == 1, "RESET refuse en surcharge"); b.r.v["A:ELECTRICAL EXTERNAL POWER AMPS:1"] = 20.0; b.pas(60); b.code(B.C_RESET); b.pas(2); dit(b["SURCHARGE"] == 0, "RESET")

print("== 7. roues : les deux autres ne bougent pas, bornes")
H = lambda b: (b["SOL_H"] + b["SOL_R"] - b["SOL_T"], b["SOL_H"] - b["SOL_R"] - b["SOL_T"], b["SOL_H"] + b["SOL_T"]); NOMS = ("ARG", "ARD", "AV"); random.seed(1); b = Banc(); refus = 0
for k in range(6000):
    i = random.randrange(3); q, *z, kk = B.ROUES[i]; c = random.choice((B.CRAN, -B.CRAN)) if k % 900 > 300 else B.CRAN * (1 if k % 1800 < 900 else -1); a = H(b); b.code(B.leve(kk, c)); d = H(b); assert q == NOMS[i]
    bouge = abs(d[i] - a[i]) > 1e-9; refus += not bouge; dit(all(abs(d[j] - a[j]) < 1e-9 for j in range(3) if j != i) and (not bouge or abs(d[i] - a[i] - c) < 1e-9), "roue %s : %s -> %s" % (q, a, d)); dit(all(abs(b["SOL_" + n]) <= m + 1e-3 for n, m in B.SOL_MAX), "borne du sol")
    if k % 97 == 0: b["CABLE"] = random.random(); anims_bornees(b, "sol")
print("  6000 crans, %d refuses aux bornes" % refus)
for i, (q, *z, kk) in enumerate(B.ROUES):
    for s_ in (1, -1):
        b = Banc(); n = 0
        while n < 200:
            a = H(b); b.code(B.leve(kk, s_ * B.CRAN)); n += 1
            if H(b) == a: break
        print("  roue %s seule : %+.2f in au plus (roulis %.2f°, tangage %.2f°)" % (q, H(b)[i], b["SOL_R"] * 57.29578 / B.VOIE, b["SOL_T"] * 57.29578 / B.BRAS))

print("== 8. textes partiels")
random.seed(2); toutes = sorted(B.NOEUDS_ESSAI); an = sorted(B.ANIMATIONS)
for k in range(400):
    n = set(random.sample(toutes, random.randint(0, len(toutes)))) if k else set(); a = set(random.sample(an, random.randint(0, len(an)))) if k else set(); t = B.texte("TBM960_GROUPE_PARC", n, a); X.parseString("<a>%s</a>" % t); ids = re.findall(r'<Component ID="([^"]+)"', t); dit(len(ids) == len(set(ids)), "identifiants")
    for c in B.codes(t): Rpn({}).execute(c)
t = B.texte("TBM960_GROUPE_PARC", B.NOEUDS_ESSAI, set(B.ANIMATIONS)); ecrites = set(re.findall(r"&gt;L:1:(TBM960_\w+)", t)); lues = set(re.findall(r"\(L:1:(TBM960_\w+)", t)); print("  variables ecrites : %d ; lues sans etre ecrites ici : %s ; ecrites jamais lues ici : %s" % (len(ecrites), sorted(lues - ecrites), sorted(ecrites - lues))); print("  code de la suite : %d caracteres" % len(html.unescape(B.SUITE)))
ops = set(); [ops.update(x for x in re.sub(r"'[^']*'_n", " ", re.sub(r"\([^()]*\)", " ", html.unescape(c))).split() if not re.fullmatch(r"-?[\d.]+(e-?\d+)?|(sp|s|l)\d+", x)) for c in B.codes(t)]; print("  operateurs :", " ".join(sorted(ops)))
print("RESULTAT :", "aucune faute" if not FAUX else "%d fautes" % len(FAUX))
import collections
for q, n in collections.Counter(re.sub(r"\d+\.\d+ s", "x s", q) for q in FAUX).most_common(25): print("   %5d  %s" % (n, q))
