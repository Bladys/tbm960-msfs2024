# -*- coding: utf-8 -*-
"""Essai hors simulateur de l'automatisme HELICE_REGIME et des tables du moteur, contre les mesures prises sur les films du TBM 960.
python essai_regime.py <TBM960_HELICE.xml> <engines.cfg> <releves_films.json> <dossier de rpn.py>
Le code RPN est lu dans TBM960_HELICE.xml, les tables dans engines.cfg : c'est ce qui part dans le paquet qui est essaye, pas une copie."""
import html, json, math, os, re, sys
if len(sys.argv) > 2: MODELE, MOTEUR, FILMS, COMMUN = sys.argv[1:5]
else: T = sys.argv[1]; MODELE, MOTEUR, FILMS, COMMUN = (os.path.join(T, *x.split("/")) for x in ("avion/projet/model/TBM960_HELICE.xml", "avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common/config/engines.cfg", "cockpit/faits/faits_helice_moteur.json", "atelier/commun"))
sys.path.insert(0, COMMUN)
from rpn import Rpn
X = open(MODELE, encoding="utf-8").read(); CODE = re.search(r'<Component ID="HELICE_REGIME">.*?<UPDATE_CODE>(.*?)</UPDATE_CODE>', X, re.S).group(1)
IMAGE = re.search(r"<ANIM_CODE>(.*?)</ANIM_CODE>", X, re.S).group(1); IPS = int(re.search(r"<UPDATE_FREQUENCY>(\d+)<", X).group(1))
E = open(MOTEUR, encoding="utf-8").read()
F = json.load(open(FILMS, encoding="utf-8")); fautes = []
val = lambda k: re.search(r"^%s=([^;\n]*)" % re.escape(k), E, re.M).group(1).strip()
table = lambda k: [tuple(float(y) for y in x.split(":")) for x in val(k).split(",")]


def inter(t, x):
    if x <= t[0][0]: return t[0][1]
    for a, b in zip(t, t[1:]):
        if x <= b[0]: return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
    return t[-1][1]


def dit(ok, texte):
    print("%-6s %s" % ("ok" if ok else "ECHEC", texte)); fautes.append(texte) if not ok else None


NG, NP = table("n1_to_shaft_torque_table"), table("RPM_on_TP_torque_table"); couple = lambda ng, np: 100 * inter(NG, ng) * inter(NP, np)
print("== Tables du moteur")
P = F["loi_couple_ajustee"]["points"]; c = list(P[0].keys()) if isinstance(P[0], dict) else P[0]; print("       un releve :", json.dumps(P[0], ensure_ascii=False)[:200])
g = lambda p, *n: next(p[k] for k in n if k in p)
if isinstance(P[0], dict): Q = [(float(g(p, "ng_corrige", "ng_corrige_7C", "ng")), float(g(p, "np", "np_retenu")), float(g(p, "couple_pct", "couple", "couple_reel"))) for p in P]
else: Q = [tuple(map(float, p[:3])) for p in P]
d = [couple(a, b) - c_ for a, b, c_ in Q]; dit(math.sqrt(sum(x * x for x in d) / len(d)) < 1.6 and max(map(abs, d)) < 5, "couple : %d releves, ecart moyen %.1f point, le pire %.1f" % (len(d), math.sqrt(sum(x * x for x in d) / len(d)), max(d, key=abs)))
A, V = [[[float(x) for x in b.split(",")] for b in m.split(" : ")] for m in val("corrected_commanded_Ne_table").split(" :: ")]; loi = lambda m: inter(list(zip(A[2], V[0])), m)
S = [(m, round(couple(loi(m / 100), 1925 if m > 5 else 1117), 1)) for m in (0, 10, 20, 30, 45, 61, 80, 87, 100)]; print("       manette %, couple %, l'axe du jeu va de 0 a 1 (mesure le 24/12/2026) :", S)
dit(all(abs(a - m) < 2.5 for m, a in S if m >= 5), "le couple suit la manette, a 2 points pres")
dit(all(b[1] > a[1] for a, b in zip(S, S[1:])), "le couple monte toujours avec la manette"); dit(all(abs(a - m) <= 8 for m, a in S if m >= 20), "couple = position de la manette, a 8 points pres, de 20 a 100 % (film : 45 -> 45, 61 -> 67, 100 -> 100)")
dit(abs(loi(0) - 58.6) < .01 and abs(loi(1) - 96.7) < .15 and loi(-.25) > 80, "ralenti %.1f, plein gaz %.1f, inversion pleine %.1f de Ng corrige" % (loi(0), loi(1), loi(-.25)))


# ================================================================== automatisme
class Avion:
    """le minimum du simulateur : horloge, vanne de carburant (0,5 s), allumage, et les variables que l'automatisme lit et ecrit"""
    def __init__(s, **v):
        s.r = Rpn({"E:SIMULATION TIME": 50.0, "A:SIM ON GROUND": 1.0, "A:GENERAL ENG COMBUSTION:1": 0.0, "A:TURB ENG N1:1": 0.0, "A:GENERAL ENG STARTER ACTIVE:1": 0.0, "A:FUELSYSTEM VALVE SWITCH:1": 0.0, "A:PROP BETA:1": 86.1, "A:GENERAL ENG THROTTLE LEVER POSITION:1": 0.0, "A:PROP FEATHER SWITCH:1": 0.0}); s.noms = {}; s.j = []; s.t = 0.0
        s.r.v.update(s.cle(v))

    def cle(s, v): return {("L:" + k[2:] if k.startswith("L_") else "A:SIM ON GROUND" if k == "SIM_ON_GROUND" else "A:" + k.replace("_", " ") + ":1"): float(x) for k, x in v.items()}
    def met(s, **v): s.r.v.update(s.cle(v)); return s

    def pas(s, dt=1 / IPS):
        r = s.r; r.v["E:SIMULATION TIME"] += dt; s.t += dt; r.k.clear(); reste = r.execute(CODE); assert not reste, reste
        for n, a in r.k:
            o = {"FUELSYSTEM_VALVE_OPEN": 1.0, "FUELSYSTEM_VALVE_CLOSE": 0.0}[n.split(",")[0].strip()]; assert a == [1.0]; r.v["A:FUELSYSTEM VALVE SWITCH:1"] = o; s.j.append((round(s.t, 2), n))
        if r.v["A:PROP BETA FORCED ACTIVE:1"]: r.v["A:PROP BETA:1"] = r.v["A:PROP BETA FORCED POSITION:1"]                          # beta_forced_prop_pitch_rate=0 : pris tout de suite
        elif r.v["A:PROP BETA:1"] > 25: r.v["A:PROP BETA:1"] = max(8, r.v["A:PROP BETA:1"] - 15 * dt)
        return s

    def attend(s, d):
        for _ in range(int(round(d * IPS))): s.pas()
        return s
    beta = property(lambda s: s.r.v["L:TBM960_BETA"]); vanne = property(lambda s: s.r.v["A:FUELSYSTEM VALVE SWITCH:1"]); image = property(lambda s: s.r.execute(IMAGE)[-1])


serie = lambda n, t0, x="ng_pct": sorted((p["video_s"] - t0, float(p[x])) for p in F[n]["points"] if p.get(x) is not None)
print("\n== Demarrages")
for n, vanne in (("demarrage_froid_V1", 0), ("demarrage_froid_V1", 1), ("demarrage_chaud_V4", 0)):
    D = F[n]; t0 = D["t0_video_s"]; N = serie(n, t0); a = Avion(FUELSYSTEM_VALVE_SWITCH=vanne).attend(3); dit(abs(a.beta - 86.1) < .01 and abs(a.image - 3.9) < .01, "%s, moteur arrete : pales en drapeau" % n)
    a.met(GENERAL_ENG_STARTER_ACTIVE=1); a.t = 0; ouv = allume = sortie = bas = None
    while a.t < N[-1][0]:
        ng = inter(N, a.t); ng = ng if ouv else min(ng, 15.4); a.met(TURB_ENG_N1=ng)          # au demarreur seul, starter_N1_max_pct=16 : le simulateur n'atteint pas 15,5 % avant 9,5 s
        if ng > 46.5: a.met(GENERAL_ENG_STARTER_ACTIVE=0)
        a.pas()
        if a.vanne and a.t > .2 and ouv is None: ouv = a.t; ngo = ng
        if ouv and a.t > ouv + .5 and ng > 8 and allume is None: allume = a.t; a.met(GENERAL_ENG_COMBUSTION=1)
        if sortie is None and a.beta < 86: sortie = a.t
        if bas is None and a.beta <= 11.01: bas = a.t
    dit(allume and 9 <= allume <= 10.6, "%s, vanne %s au depart : carburant a %.1f s (Ng %.1f %%), flamme a %.1f s ; film : 9,5 a 10,5 s" % (n, "ouverte" if vanne else "fermee", ouv, ngo, allume))
    dit(sortie and (bas is None and N[-1][0] < 40 or 15 <= bas - sortie <= 18), "%s : les pales quittent le drapeau a %.1f s%s" % (n, sortie, ", petit pas a %.1f s, soit %.1f s (17 s mesurees sur V3 ; sur V1, moteur froid, le regime laisse penser a 22 s)" % (bas, bas - sortie) if bas else " (le film s'arrete avant la fin)"))
    print("       ordres envoyes a la vanne :", a.j)
C = F["calage_sortie_drapeau_V3"]; a = Avion(TURB_ENG_N1=46, GENERAL_ENG_COMBUSTION=0).attend(6); a.met(GENERAL_ENG_COMBUSTION=1, TURB_ENG_N1=47).attend(.1); q = C[0]["t_depuis_coupure_demarreur_s"]; e = []; t = 0
for x in C:
    while t < x["t_depuis_coupure_demarreur_s"] - .9: a.pas(); t += 1 / IPS          # le film V3 montre un premier degre perdu 0,9 s apres la coupure du demarreur
    e.append((x["t_depuis_coupure_demarreur_s"], x["calage_deg"], round(a.beta, 1)))
dit(max(abs(x[1] - x[2]) for x in e) <= 9, "sortie du drapeau, angle releve puis obtenu : " + "  ".join("%g s %g/%g" % x for x in e[::2]))

print("\n== Arrets")
N = sorted((p["t_coupure_s"], p["ng_pct"]) for p in F["arret_V4"]["points"] if p.get("ng_pct") is not None); a = Avion(TURB_ENG_N1=59, GENERAL_ENG_COMBUSTION=1, PROP_BETA=11, FUELSYSTEM_VALVE_SWITCH=1).attend(8); dit(a.beta == 11 and not a.j, "moteur trouve en marche : petit pas tout de suite, angle laisse au simulateur"); a.met(PROP_BETA=8).attend(1)
dit(a.r.v["A:PROP BETA FORCED ACTIVE:1"] == 0 and a.r.v["A:PROP BETA:1"] == 8, "au ralenti, le regulateur du simulateur garde la main"); a.t = 0; a.met(GENERAL_ENG_COMBUSTION=0); fin = deb = None
while a.t < 12:
    a.met(TURB_ENG_N1=inter(N, a.t)); a.pas(); deb = a.t if deb is None and a.beta > 11.5 else deb; fin = a.t if fin is None and a.beta > 86 else fin
dit(fin and fin < 5 and a.beta == 86.1, "coupure du carburant : drapeau de %.1f a %.1f s ; film : 0,6 a 3,4 s" % (deb, fin))
a = Avion(SIM_ON_GROUND=0, TURB_ENG_N1=90, GENERAL_ENG_COMBUSTION=1, PROP_BETA=45, GENERAL_ENG_THROTTLE_LEVER_POSITION=70).attend(1 / IPS); dit(a.beta == 11 and a.r.v["A:PROP BETA FORCED ACTIVE:1"] == 0, "vol commence en l'air, moteur en marche : aucune sortie de drapeau a attendre")
a.attend(20).met(GENERAL_ENG_COMBUSTION=0).attend(.2); dit(a.r.v["A:PROP BETA FORCED ACTIVE:1"] == 0, "coupure passagere de la flamme en vol, Ng encore haut : les pales ne bougent pas"); a.met(TURB_ENG_N1=40).attend(2.5); dit(a.beta == 86.1, "panne en vol : drapeau en moins de 2,5 s apres le passage sous 52 %")
a.met(GENERAL_ENG_COMBUSTION=1, TURB_ENG_N1=60).attend(18); dit(a.beta == 11, "rallumage en vol : les pales reviennent au petit pas")

print("\n== Drapeau au sol (GND FEATHER)")
a = Avion(TURB_ENG_N1=58, GENERAL_ENG_COMBUSTION=1, PROP_BETA=8).attend(3).met(L_TBM960_GND_FEATHER_DEMANDE=1).attend(1); dit(a.beta == 11, "demande trop tot (moins de 5 s au ralenti) : rien"); a.attend(6); dit(a.beta == 86.1 and abs(a.image - 3.9) < .01, "moteur au ralenti depuis 5 s : drapeau")
a.met(GENERAL_ENG_THROTTLE_LEVER_POSITION=12).attend(.5); dit(a.beta < 86, "la manette quitte le ralenti : les pales repartent"); a.attend(18); dit(a.beta == 11, "petit pas retrouve")
a = Avion(SIM_ON_GROUND=0, TURB_ENG_N1=70, GENERAL_ENG_COMBUSTION=1, PROP_BETA=30, L_TBM960_GND_FEATHER_DEMANDE=1).attend(20); dit(a.beta == 11, "en vol, la demande est sans effet")

print("\n== Cas de secours")
a = Avion(FUELSYSTEM_VALVE_SWITCH=0).attend(3).met(GENERAL_ENG_STARTER_ACTIVE=1, TURB_ENG_N1=16).attend(1); dit(a.vanne == 1, "Ng deja au-dessus de 15,5 % : carburant tout de suite, le demarrage ne peut pas rester bloque")
a = Avion(FUELSYSTEM_VALVE_SWITCH=0).attend(3).met(GENERAL_ENG_STARTER_ACTIVE=1, TURB_ENG_N1=12).attend(11); dit(a.vanne == 1, "demarreur plus lent que prevu (Ng 12 % a 10 s) : carburant quand meme"); a.met(GENERAL_ENG_STARTER_ACTIVE=0).attend(1); a.met(FUELSYSTEM_VALVE_SWITCH=0).attend(30); dit(a.vanne == 0, "demarreur arrete : la vanne n'est plus touchee")
a = Avion(TURB_ENG_N1=58, GENERAL_ENG_COMBUSTION=1, FUELSYSTEM_VALVE_SWITCH=1, PROP_BETA=8).attend(30); dit(not a.j, "moteur en marche : aucun ordre a la vanne"); a.met(GENERAL_ENG_COMBUSTION=0, TURB_ENG_N1=0).attend(30); a.r.v["E:SIMULATION TIME"] = 2.0; a.met(GENERAL_ENG_COMBUSTION=1, TURB_ENG_N1=60).attend(.1); dit(a.beta == 11, "vol recommence moteur en marche : petit pas tout de suite")
a.r.v["E:SIMULATION TIME"] = 1.0; a.met(GENERAL_ENG_COMBUSTION=0, TURB_ENG_N1=0).attend(.1); dit(a.beta == 86.1, "vol recommence moteur arrete : drapeau tout de suite")
for ips in (5, 15, 60):
    a = Avion(TURB_ENG_N1=30).attend(6).met(GENERAL_ENG_COMBUSTION=1, TURB_ENG_N1=50); t = 0
    while a.beta > 11.01: a.pas(1 / ips); t += 1 / ips
    dit(15 < t < 18, "a %d images par seconde : sortie du drapeau en %.1f s" % (ips, t))

print("\n== Regime de l'helice, calcul simplifie (couple des tables, inertie du fichier, resistance de l'helice tiree des memes films)")
I = float(val("propeller_moi")); K = {}
for p in F["demarrage_froid_V1"]["points"]:
    if p["np_retenu"] and p["np_retenu"] > 300 and p["couple_pct"]: K.setdefault(float(p["calage_deg"]), []).append(p["couple_pct"] / (p["np_retenu"] / 1925) ** 2)
K = sorted((b, sum(v) / len(v)) for b, v in K.items()); print("       couple absorbe a 1 925 tr/min selon l'angle (en %) :", [(b, round(v)) for b, v in K])


def regime(N, t1, np, angle, flamme=lambda t: True, traine=0.0):
    t, S = 0.0, []
    while t < t1:
        c = couple(inter(N, t), np) if flamme(t) else 0; w = (c - inter(K, angle(t)) * (np / 1925) ** 2 - traine) / 100 * 2442 / I; np = max(0, np + w * .02 * 30 / math.pi); t += .02; S.append((t, np))
    return S


D = F["demarrage_froid_V1"]; t0 = D["t0_video_s"]; N = serie("demarrage_froid_V1", t0); M = [(p["video_s"] - t0, p["np_retenu"]) for p in D["points"] if p["np_retenu"] is not None]; a = Avion().attend(3).met(GENERAL_ENG_STARTER_ACTIVE=1); a.t = 0; H = []
while a.t < N[-1][0]:
    ng = inter(N, a.t); a.met(TURB_ENG_N1=ng, GENERAL_ENG_COMBUSTION=a.t > 10); a.met(GENERAL_ENG_STARTER_ACTIVE=0) if ng > 46.5 else None; a.pas(); H.append((a.t, a.beta))
S = regime(N, N[-1][0], 0, lambda t: inter(H, t)); print("       demarrage : t, calcul, film :", [(round(t), round(inter(S, t)), round(inter(M, t))) for t in (5, 10, 15, 20, 25, 32, 40, 45, 50, 55, 60, 72)])
fin = S[-1][1]; dit(950 < fin < 1300, "regime de ralenti : %.0f tr/min (film : 1 105)" % fin)
for f in (.3, 3):
    K0 = K; K = [(b, v * f) for b, v in K0]; fin = regime(N, N[-1][0], 0, lambda t: inter(H, t))[-1][1]; K = K0; dit(800 < fin < 1500, "si l'helice du simulateur absorbe %g fois ce couple, le ralenti se tient quand meme : %.0f tr/min" % (f, fin))
print("\nRESULTAT :", "tout est conforme" if not fautes else "%d echec(s) : %s" % (len(fautes), fautes)); sys.exit(bool(fautes))
