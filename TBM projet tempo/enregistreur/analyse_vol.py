# -*- coding: utf-8 -*-
"""Lit les vols ecrits par EnregistreurVol.exe et en tire les chiffres comparables au manuel du TBM 960.
python analyse_vol.py <vol.csv> [autre.csv ...] [json=<sortie>] [table=<table_officielle.json>]
Chaque ligne donne la valeur mesuree dans le jeu, la valeur du manuel la plus proche (memes configuration, altitude, masse et vitesse, interpolees), et l'ecart."""
import csv, json, os, sys
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__)); TABLE = os.path.join(ICI, "..", "vol", "formules", "table_officielle.json"); FT_KT = 1.68781; COUPLE100 = 2442.0; USG = 6.7


def lit(f):
    L = open(f, encoding="utf-8").read().splitlines(); avion = L[0].split(":", 1)[1].strip() if L and L[0].startswith("#") else os.path.basename(f)
    R = list(csv.reader(x for x in L if x and not x.startswith("#"))); T = R[0]; R = [r for r in R[1:] if len(r) == len(T)]; D = {n: np.array([float(r[i]) if r[i] else np.nan for r in R]) for i, n in enumerate(T)}
    if not R: return avion, None
    # une seule ligne par instant, dans l'ordre ; pauses et retours en arriere retires
    t = D["t"]; ok = np.r_[True, np.diff(t) > 1e-3]; D = {k: v[ok] for k, v in D.items()}; D["t"] = D["t"] - D["t"][0]; return avion, D


def plages(z, mini=1):
    """[(debut, fin exclue)] des suites de vrai"""
    d = np.diff(np.r_[0, np.asarray(z, int), 0]); return [(a, b) for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]) if b - a >= mini]


def moy(D, k, a, b): x = D[k][a:b]; x = x[np.isfinite(x)]; return float(x.mean()) if len(x) else float("nan")


def config(D, a, b):
    v = moy(D, "volets_deg", a, b); return "lisse" if v < 3 else "TO" if v < 20 else "LDG"


def distance(D, a, b): return float(np.sum(D["vsol_kt"][a:b] * FT_KT * np.gradient(D["t"][a:b]))) if b - a > 2 else float("nan")


def interpole(L, cle, **q):
    """valeur officielle ponderee par la proximite ; rend (valeur, eloignement) ; eloignement > 1 : hors du tableau"""
    ech = {"masse": 800., "altitude": 4000., "kias": 20., "couple": 8.}; P = []
    for l in L:
        if any(isinstance(v, str) and l.get(k) not in (None, v) for k, v in q.items()): continue
        d = np.sqrt(sum(((v - l[k]) / ech[k]) ** 2 for k, v in q.items() if not isinstance(v, str) and k in l and np.isfinite(v)));
        if l.get(cle) is not None: P.append((d, l[cle]))
    if not P: return float("nan"), float("inf")
    P.sort(key=lambda x: x[0]); P = P[:4]
    if P[0][0] < .05: return float(P[0][1]), P[0][0]
    w = np.array([1 / d ** 2 for d, v in P]); return float((w * [v for d, v in P]).sum() / w.sum()), P[0][0]


def analyse(D, O):
    R = []; n = len(D["t"]); t = D["t"]; dt = float(np.median(np.diff(t))) if n > 2 else .1; s = lambda x: max(1, int(round(x / dt)))

    def note(theme, quoi, mesure, officiel=float("nan"), loin=0., unite="", d=""):
        e = (mesure - officiel) / officiel * 100 if np.isfinite(officiel) and officiel else float("nan"); R.append({"theme": theme, "quoi": quoi, "mesure": mesure, "manuel": officiel, "ecart_pct": e, "unite": unite, "hors_tableau": bool(loin > 1.5), "detail": d})
    sol = D["au_sol"] > .5; ias, vs, alt, m = D["ias_kt"], D["vario_fpm"], D["alt_pression_ft"], D["masse_lb"]; couple = D["couple_ftlb"] / COUPLE100 * 100
    note("avion", "masse au depart", moy(D, "masse_lb", 0, s(2)), unite="lb"); note("avion", "centrage", moy(D, "centrage_pct", 0, s(2)), unite="% de corde")
    for k, x in (("moi_roulis", "inertie en roulis"), ("moi_tangage", "inertie en tangage"), ("moi_lacet", "inertie en lacet")): note("avion", x, moy(D, k, 0, s(2)), unite="slug.ft2")
    # repos au sol : enfoncement des trois roues
    for a, b in [p for p in plages(sol & (np.abs(D["vsol_kt"]) < .5), s(5))][:1]:
        for k, x in (("enfoncement_av", "roue avant"), ("enfoncement_g", "roue gauche"), ("enfoncement_d", "roue droite")): note("sol", "enfoncement au repos, " + x, moy(D, k, a, b) * 100, unite="%", d="modele : avant 50 % de detente restante, principaux 80 %")
        note("sol", "assiette au repos", -moy(D, "tangage_deg", a, b), unite="deg")
    # virage au sol, roulage lent
    z = sol & (D["vsol_kt"] > 2) & (D["vsol_kt"] < 15) & (np.abs(D["roue_av_deg"]) > 15)
    for a, b in plages(z, s(3))[:6]:
        w = abs(np.radians(moy(D, "r_dps", a, b)));
        if w > .02: note("sol", "rayon de virage du centre, roue a %.0f deg" % abs(moy(D, "roue_av_deg", a, b)), moy(D, "vsol_kt", a, b) * FT_KT / w * .3048, unite="m", d="manuel, palonnier seul (19 deg) : 5,9 m au milieu des roues ; avec frein (28 deg) : 4,3 m")
    # decollages
    for a, b in plages(sol, s(3)):
        if b >= n - s(5) or ias[b - 1] < 55 or not (~sol[b:b + s(4)]).mean() > .8: continue
        g = b - 1
        while g > a and D["vsol_kt"][g] > 1.5: g -= 1
        f = b
        while f < n - 1 and D["hauteur_ft"][f] - D["hauteur_ft"][b - 1] < 50: f += 1
        c, M, H = config(D, g, b), moy(D, "masse_lb", g, b), moy(D, "alt_pression_ft", g, b); q = dict(masse=M, altitude=H, config=c); r, l = interpole(O["decollage"], "roulage", **q); d50, _ = interpole(O["decollage"], "d50", **q); vr, _ = interpole(O["decollage"], "vr", **q); v50, _ = interpole(O["decollage"], "v50", **q)
        x = "%.0f lb, %.0f ft, volets %s, couple %.0f %%" % (M, H, c, np.nanmax(couple[g:b])); note("decollage", "vitesse au decollage", float(ias[b]), vr, l, "KIAS", x); note("decollage", "distance de roulage", distance(D, g, b), r, l, "ft", x); note("decollage", "distance jusqu'a 50 ft", distance(D, g, f), d50, l, "ft", x); note("decollage", "vitesse a 50 ft", float(ias[f]), v50, l, "KIAS", x)
    # atterrissages
    for a, b in plages(sol, s(4)):
        if a < s(5) or ias[a] < 40: continue
        g = a
        while g > 0 and D["hauteur_ft"][g] - D["hauteur_ft"][a] < 50: g -= 1
        f = a
        while f < b - 1 and D["vsol_kt"][f] > 2: f += 1
        if D["vsol_kt"][f] > 5: continue
        M, H = moy(D, "masse_lb", a, f), moy(D, "alt_pression_ft", a, f); q = dict(masse=M, altitude=H, config="LDG"); r, l = interpole(O["atterrissage"], "roulage", **q); d50, _ = interpole(O["atterrissage"], "d50", **q); vt, _ = interpole(O["atterrissage"], "vtd", **q); va, _ = interpole(O["atterrissage"], "vapp", **q); x = "%.0f lb, %.0f ft, volets %s" % (M, H, config(D, g, a))
        note("atterrissage", "vitesse a 50 ft", float(ias[g]), va, l, "KIAS", x); note("atterrissage", "vitesse au toucher", float(ias[a]), vt, l, "KIAS", x); note("atterrissage", "vario au toucher", float(np.nanmin(vs[max(0, a - s(1)):a + 1])), unite="ft/min", d=x); note("atterrissage", "roulage jusqu'a l'arret", distance(D, a, f), r, l, "ft", x + ". Le manuel suppose freinage maximal et inversion")
    # decrochages : plus petite vitesse pendant une alarme de decrochage, moteur reduit
    for a, b in plages((~sol) & (D["decrochage"] > .5), s(.5)):
        i = a + int(np.nanargmin(ias[a:b])); c = config(D, a, b); q = dict(masse=float(m[i]), altitude=0., config=c); v, l = interpole(O["decrochage"], "kias", **q)
        note("decrochage", "vitesse minimale, volets " + c, float(ias[i]), v, l, "KIAS", "%.0f lb, couple %.0f %%, incidence %.1f deg ; alarme a %.0f KIAS. Le manuel est au ralenti, ailes horizontales" % (m[i], couple[i], D["alpha_deg"][i], ias[a]))
    # tranches stabilisees de 12 s
    L = s(12); i = 0
    while i + L < n:
        a, b = i, i + L; i += s(4)
        if sol[a:b].any() or (D["vitesse_sim"][a:b] != 1).any(): continue
        if np.ptp(ias[a:b]) > 3 or np.abs(D["roulis_deg"][a:b]).max() > 6 or np.ptp(D["manette"][a:b]) > 1.5 or np.std(vs[a:b]) > 130 or np.ptp(D["volets_deg"][a:b]) > .5 or np.ptp(D["train"][a:b]) > .02: continue
        c, M, H, V, W, Q = config(D, a, b), moy(D, "masse_lb", a, b), moy(D, "alt_pression_ft", a, b), moy(D, "ias_kt", a, b), moy(D, "vario_fpm", a, b), moy(D, "couple_ftlb", a, b) / COUPLE100 * 100; tr = moy(D, "train", a, b); tas = moy(D, "tas_kt", a, b)
        x = "%.0f lb, %.0f ft, %.0f KIAS, volets %s, train %s, couple %.0f %%, incidence %.1f deg, compensateur %.0f %%, ITT %.0f" % (M, H, V, c, "sorti" if tr > .5 else "rentre", Q, moy(D, "alpha_deg", a, b), moy(D, "trim_prof_pct", a, b) * 100, moy(D, "itt_c", a, b))
        if Q > 90 and W > 500 and c == "lisse" and tr < .1: v, l = interpole(O["montee"], "vario", masse=M, altitude=H, kias=V, config=c); note("montee", "vario", W, v, l, "ft/min", x)
        elif abs(W) < 150 and c == "lisse" and tr < .1:
            T = O["croisiere_max"] if Q > 85 else O["croisiere_eco"]; v, l = interpole(T, "ktas", masse=M, altitude=H, **({} if Q > 85 else {"couple": Q})); note("palier", "vitesse vraie", tas, v, l, "KTAS", x); u, l = interpole(T, "usg_h", masse=M, altitude=H, **({} if Q > 85 else {"couple": Q})); note("palier", "consommation", moy(D, "debit_pph", a, b) / USG, u, l, "USG/h", x)
        elif Q < 8 and W < -300: note("plane", "finesse", tas * FT_KT * 60 / -W, O["plane"][0]["finesse"] if c == "lisse" and tr < .1 else float("nan"), 0, "", x + ". Le manuel : helice en drapeau, 120 KIAS")
        elif c != "lisse" or tr > .5: note("configuration", "couple pour %.0f ft/min" % W, Q, unite="%", d=x)
        i = b
    # taux de roulis a fond de manche
    z = (~sol) & (np.abs(D["manche_x"]) > .9)
    for a, b in plages(z, s(1)): k = a + int(np.nanargmax(np.abs(D["p_dps"][a:b]))); note("roulis", "taux de roulis maximal", float(abs(D["p_dps"][k])), unite="deg/s", d="%.0f KIAS, volets %s" % (ias[k], config(D, a, b)))
    # demarrage du moteur
    for a, b in plages(D["combustion"] > .5, s(20)):
        if a > s(3): note("moteur", "ITT maximale au demarrage", float(np.nanmax(D["itt_c"][a:min(b, a + s(60))])), unite="deg C"); j = a + int(np.argmax(D["ng_pct"][a:b] > 58)); note("moteur", "temps de l'allumage au ralenti (Ng 58 %)", float(t[j] - t[a]), unite="s")
    if (couple > 50).any(): k = int(np.nanargmax(couple)); note("moteur", "couple maximal", float(couple[k]), 100., 0, "%", "%.0f ft, Np %.0f tr/min, debit %.0f lb/h, ITT %.0f, traction %.0f lb" % (alt[k], D["np_tr_min"][k], D["debit_pph"][k], D["itt_c"][k], D["traction_lb"][k]))
    return R


def resume(R):
    """une ligne par chose mesuree ; les tranches repetees au meme endroit sont regroupees"""
    S = []
    for r in R:
        c = (r["theme"], r["quoi"]); q = [x for x in S if (x["theme"], x["quoi"]) == c and np.isfinite(r["manuel"]) and np.isfinite(x["manuel"]) and abs(x["manuel"] - r["manuel"]) < .03 * abs(r["manuel"])]
        if q and r["theme"] in ("montee", "palier", "plane"): x = q[0]; k = x["n"]; [x.__setitem__(z, (x[z] * k + r[z]) / (k + 1)) for z in ("mesure", "manuel", "ecart_pct")]; x["n"] = k + 1
        else: S.append(dict(r, n=1))
    return S


if __name__ == "__main__":
    A = [x for x in sys.argv[1:] if "=" not in x]; O = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x); T = json.load(open(O.get("table", TABLE), encoding="utf-8")); tout = {}
    for f in A:
        avion, D = lit(f); print("\n== %s : %s" % (os.path.basename(f), avion))
        if D is None: print("   vide"); continue
        print("   %.0f min enregistrees, %d lignes" % (D["t"][-1] / 60, len(D["t"]))); vides = [k for k, v in D.items() if not np.isfinite(v).any()]
        if vides: print("   variables sans valeur :", ", ".join(vides))
        S = resume(analyse(D, T)); tout[os.path.basename(f)] = {"avion": avion, "mesures": S}; th = None
        for r in S:
            if r["theme"] != th: th = r["theme"]; print("  " + th.upper())
            print("   %-44s %9.1f %-9s %s%s  %s" % (r["quoi"], r["mesure"], r["unite"], ("manuel %8.1f  ecart %+5.1f %%" % (r["manuel"], r["ecart_pct"])) if np.isfinite(r["manuel"]) else " " * 30, " (hors tableau)" if r["hors_tableau"] else "", r["detail"]))
    if "json" in O: json.dump(tout, open(O["json"], "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
