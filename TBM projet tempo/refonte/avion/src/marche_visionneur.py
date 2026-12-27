# -*- coding: utf-8 -*-
"""Donnees du moteur en marche pour le visionneur 3D : ecrit la ligne « const MARCHE = ...; » du modele de page.
python marche_visionneur.py <faits_helice_moteur.json> <engines.cfg> <visionneur_modele.html> [verifier]

Depart et arret : valeurs relevees image par image sur des films du TBM 960 (faits_helice_moteur.json). Le reste vient des tables du paquet (engines.cfg) :
le visionneur et le simulateur calculent avec les memes nombres. A relancer si l'une des deux sources change ; « verifier » dit seulement si la page est a jour."""
import json, os, re, sys

F = json.load(open(sys.argv[1], encoding="utf-8")); E = open(sys.argv[2], encoding="utf-8").read(); PAGE = sys.argv[3]
val = lambda k: re.search(r"^%s=([^;\n]*)" % re.escape(k), E, re.M).group(1).strip(); paires = lambda k: [[float(y) for y in x.split(":")] for x in val(k).split(",")]


def allege(l, seuils):
    """retire les points que l'interpolation entre leurs voisins redonne"""
    g = [l[0]]
    for i in range(1, len(l) - 1):
        a, b, x = g[-1], l[i + 1], l[i]; f = (x[0] - a[0]) / (b[0] - a[0])
        if any(abs(a[j] + (b[j] - a[j]) * f - x[j]) > seuils[j] for j in range(1, len(x))): g.append(x)
    return g + [l[-1]]


COLONNES = ("ng_pct", "np_retenu", "couple_pct", "itt_c", "huile_psi", "calage_deg")


def serie(points, temps):
    """lignes [t, Ng, regime, couple, ITT, huile, angle] ; une valeur illisible sur le film est interpolee entre ses voisines"""
    P = sorted(((temps(p), k, p) for k, p in enumerate(points)), key=lambda x: x[:2]); T, l = [], []
    for t, _, p in P:
        if not T or t > T[-1]: T.append(t); l.append(p)
    c = {}
    for n in COLONNES:
        k = [(t, float(p[n])) for t, p in zip(T, l) if p[n] is not None]; c[n] = []
        for t in T:
            a = max((x for x in k if x[0] <= t), default=k[0]); b = min((x for x in k if x[0] >= t), default=k[-1]); c[n].append(a[1] if a[0] == b[0] else a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]))
    return [[t] + [c[n][i] for n in COLONNES[:5]] + [86.1 if c["calage_deg"][i] >= 85.9 else c["calage_deg"][i]] for i, t in enumerate(T)]


# ---------------------------------------------------------------- depart a froid, film V1
D = F["demarrage_froid_V1"]; dep = [x for x in serie(D["points"], lambda p: round(p["video_s"] - D["t0_video_s"], 2)) if x[0] <= 60]

# ---------------------------------------------------------------- arret, film V4 jusqu'a 11 s, film V3 pour le regime ensuite ; apres 11 s, Ng, ITT et huile sont prolonges [E]
arr = [x for x in serie(F["arret_V4"]["points"], lambda p: p["t_coupure_s"]) if x[0] >= 0]; arr[0][0] = 0.0
for p in F["arret_drapeau_V3"]:
    t = p["t_coupure_s"]
    if t > 11.4: arr.append([t, max(0, 12.3 * (1 - (t - 11.25) / 17)), min(p["np"], arr[-1][2]), 0, 199 - (t - 11.25) * .5, max(1, 34 - (t - 11.25) * 2.6), 86.1])
arr.append([41.0, 0, 0, 0, 184, 1, 86.1])

# ---------------------------------------------------------------- lois : manette (%) -> Ng corrige, Ng -> part du couple, regime -> facteur, Ng -> ITT et huile
A, V = [[[float(x) for x in b.split(",")] for b in m.split(" : ")] for m in val("corrected_commanded_Ne_table").split(" :: ")]
manette = [[round(100 * a, 2), b] for a, b in zip(A[2], V[0]) if -1 <= a <= 1.03]
itt = [[0, 15], [58, 512], [70, 545], [75.8, 560], [81.8, 575], [83.8, 586], [85.3, 598], [87.7, 616], [91.3, 631], [92.9, 643], [95.5, 690], [97, 712]]      # films V1 : ralenti, reduction, approche, mise en puissance
huile = [[a * 100, round(b * 123.2, 1)] for a, b in paires("N1_to_oil_pressure_table")]
# couple (%) que l'helice absorbe a 1 925 tr/min, selon l'angle : tire du depart V1 de 11 a 86 degres ; de -9,3 a 8, estime
traine = [[-9.3, 30], [-5, 14], [0, 5], [4, 5.6], [8, 7.4], [11, 9.6], [24, 49], [36, 137], [42, 229], [48, 296], [57, 401], [63, 463], [67, 536], [72, 650], [86.1, 717]]
# vitesses de Ng (% par seconde) ajustees sur la mise en puissance V1 et la reduction V1
hausse = [[0, 3], [58.6, 1.1], [60.5, 3], [63, 5], [68, 8], [78, 7.5], [80, 3.2], [83, 4.5], [88, 4], [92, 2.5], [97, 1.6]]; baisse = [[0, 4], [60, 4], [70, 8], [97, 10]]
M = dict(depart=allege([[round(v, 1 if i else 2) for i, v in enumerate(x)] for x in dep], [0, .12, 2, .6, 6, 1, .6]), arret=allege([[round(v, 1 if i else 2) for i, v in enumerate(x)] for x in arr], [0, .2, 2, .8, 3, 1.2, .6]), manette=manette, ng=paires("n1_to_shaft_torque_table"), np=paires("RPM_on_TP_torque_table"), huile=huile, itt=itt, traine=traine, hausse=hausse, baisse=baisse, inertie=float(val("propeller_moi")))
net = lambda v: [net(x) for x in v] if isinstance(v, list) else {k: net(x) for k, x in v.items()} if isinstance(v, dict) else int(v) if float(v).is_integer() else round(v, 4)
ligne = "const MARCHE = " + json.dumps(net(M), separators=(",", ":")) + ";"
s = open(PAGE, "rb").read().decode("utf-8"); m = re.findall(r"^const MARCHE = .*;$", s, re.M); assert len(m) == 1, "ligne const MARCHE absente du modele de page"
if "verifier" in sys.argv[4:]: ok = m[0] == ligne; print("donnees du moteur en marche :", "a jour" if ok else "A REFAIRE"); sys.exit(not ok)
if m[0] != ligne:
    with open(PAGE + ".neuf", "wb") as f: f.write(s.replace(m[0], ligne).encode("utf-8"))
    os.replace(PAGE + ".neuf", PAGE)
print("depart %d points, arret %d points, %d caracteres" % (len(M["depart"]), len(M["arret"]), len(ligne)))
