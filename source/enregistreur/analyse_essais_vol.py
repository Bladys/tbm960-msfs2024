# -*- coding: utf-8 -*-
"""Mesures tirees des essais en vol (Essais.exe vol, decollage, atterrissage) : une colonne par avion.
python analyse_essais_vol.py <csv> [<csv> ...] [json=<sortie>] [surface=193.7]     (plusieurs fichiers d'un meme avion sont reunis)"""
import json, sys, numpy as np
sys.path.insert(0, __file__.replace("\\", "/").rsplit("/", 1)[0]); import analyse_sol as a
G, KT = 32.174, 1.68781; SURF = {"TBM": 193.7, "PC": 277.8}
def med(x): x = np.asarray(x, float); x = x[np.isfinite(x)]; return float(np.median(x)) if len(x) else float("nan")
def lisse(x, n): n = max(1, int(n) | 1); return np.convolve(np.pad(x, n // 2, mode="edge"), np.ones(n) / n, "valid")
def oscille(t, y):
    """periode et amortissement d'une oscillation libre, par les extremes successifs autour de la valeur finale"""
    y = y - med(y[-max(5, len(y) // 5):]); k = [i for i in range(2, len(y) - 2) if (y[i] - y[i - 1]) * (y[i + 1] - y[i]) <= 0 and abs(y[i]) > .04 * np.nanmax(np.abs(y))]; e = []
    for i in k:
        if not e or np.sign(y[i]) != np.sign(y[e[-1]]): e.append(i)
        elif abs(y[i]) > abs(y[e[-1]]): e[-1] = i
    if len(e) < 2: return float("nan"), float("nan")
    T = 2 * float(np.mean(np.diff(t[e[:5]]))); r = [abs(y[e[i + 1]] / y[e[i]]) for i in range(min(3, len(e) - 1))]; r = [q for q in r if 0 < q < 1]
    if not r: return T, 0.
    d = -float(np.mean(np.log(r))); return T, d / np.hypot(np.pi, d)
def mesure(f, R):
    av, d = a.lit(f); S = next((v for k, v in SURF.items() if k in av), 193.7); S = float(OPT.get("surface", S)); P = {}
    def note(th, q, v): R.setdefault(th, {})[q] = v
    for n, i, j in a.morceaux(d):
        s = {k: v[i:j] for k, v in d.items() if k != "phase"}; net = np.concatenate([[True], np.diff(s["t"]) > 1e-4]); s = {k: v[net] for k, v in s.items()}; t = s["t"] - s["t"][0]; fe = len(t) / max(.1, t[-1]); W = med(s["masse"]); rho = .0023769 * (1 - 6.8756e-6 * s["alt"]) ** 4.2559
        if t[-1] < .3: continue
        V = s["tas"] * KT; dV = lisse(np.gradient(lisse(V, fe * .7), t), fe * 1.5); q = .5 * rho * V ** 2; pente = s["vario"] / 60 / np.maximum(V, 30); D = s["traction"] - W * (dV / G + pente); CL = W * s["g"] / (q * S); CD = D / (q * S)
        if n in ("acceleration palier", "ralentissement palier") or n.startswith("ralentissement "):
            P[n] = (s["ias"], CL, CD, s["couple_pct"], s["traction"], dV, t)
            for v in (120, 150, 180, 200, 230):
                m = np.abs(s["ias"] - v) < 3
                if m.sum() > 10: note(n, "trainee a %d kt, lb" % v, med(D[m])); note(n, "CD a %d kt" % v, med(CD[m]))
            if n == "acceleration palier": note(n, "vitesse atteinte kt", float(np.nanmax(s["ias"]))); note(n, "couple %", med(s["couple_pct"][t > 8])); m = np.abs(s["ias"] - 150) < 4; note(n, "acceleration a 150 kt, kt/s", med(dV[m]) / KT)
        elif n.startswith("montee 1") or n.startswith("plane"):
            m = t > .5 * t[-1]; note(n, "vario ft/min", med(s["vario"][m])); note(n, "vitesse kt", med(s["ias"][m])); note(n, "couple %", med(s["couple_pct"][m])); note(n, "masse lb", W); note(n, "assiette deg", -med(s["tangage"][m])); note(n, "traction lb", med(s["traction"][m])); note(n, "altitude ft", med(s["alt"][m]))
            h = np.unwrap(s["cap"], period=360); note(n, "ailerons tenus, %", 100 * med(s["manche_x"][m]))
        elif n.startswith("palier"):
            m = t > .65 * t[-1]; note(n, "couple %", med(s["couple_pct"][m])); note(n, "vitesse kt", med(s["ias"][m])); note(n, "assiette deg", -med(s["tangage"][m])); note(n, "debit lb/h", med(s["debit"][m])); note(n, "vario residuel ft/min", med(s["vario"][m]))
        elif n.startswith("decrochage"):
            i0 = int(np.nanargmin(s["ias"])); ok = np.nonzero(s["decro"] > .5)[0]; note(n, "vitesse mini kt", float(np.nanmin(s["ias"]))); note(n, "avertisseur a kt", float(s["ias"][ok[0]]) if len(ok) else float("nan")); cr = np.nonzero((lisse(s["g"], fe * .5) < .93) & (s["ias"] < 95) & (t > 4))[0]
            note(n, "vitesse quand la portance casse, kt", float(s["ias"][cr[0]]) if len(cr) else float("nan")); note(n, "incidence maxi deg", float(np.nanmax(s["alpha"]))); note(n, "roulis maxi deg (+ gauche)", float(s["roulis"][np.nanargmax(np.abs(s["roulis"]))])); note(n, "assiette maxi deg", float(-np.nanmin(s["tangage"]))); note(n, "chute maxi ft/min", float(np.nanmin(s["vario"]))); note(n, "masse lb", W)
        elif n.startswith("roulis droite"):
            g = -s["roulis"]; x = np.nonzero(g > -30)[0]; y = np.nonzero(g > 30)[0]; note(n, "de 30 a 30 deg, s", float(t[y[0]] - t[x[0]]) if len(x) and len(y) else float("nan")); note(n, "taux maxi deg/s", float(np.nanmax(np.abs(s["p"])))); note(n, "derapage maxi deg", float(np.nanmax(np.abs(s["beta"]))))
        elif n == "reponse tangage": T, z = oscille(t, lisse(s["q"], 5)); note("impulsion tangage 170", "periode s", T); note("impulsion tangage 170", "amortissement", z); note("impulsion tangage 170", "facteur de charge maxi", float(np.nanmax(s["g"])))
        elif n == "impulsion tangage": note("impulsion tangage 170", "facteur de charge en 0,6 s", float(np.nanmax(s["g"])))
        elif n == "reponse lacet": T, z = oscille(t, lisse(s["r"], 5)); note("impulsion lacet 170", "periode s", T); note("impulsion lacet 170", "amortissement", z); note("impulsion lacet 170", "derapage maxi deg", float(np.nanmax(np.abs(s["beta"])))); note("impulsion lacet 170", "roulis apres 12 s deg", float(s["roulis"][-1]))
        elif n == "phugoide": T, z = oscille(t, lisse(s["ias"], fe)); note("phugoide 170", "periode s", T); note("phugoide 170", "amortissement", z); note("phugoide 170", "roulis final deg", float(s["roulis"][-1]))
        elif n.startswith("sortie "): note(n, "variation d'assiette deg", float(-s["tangage"][-1] + s["tangage"][0])); note(n, "ecart d'altitude maxi ft", float(np.nanmax(np.abs(s["alt"] - s["alt"][0]))))
        elif n == "roulage au decollage":
            dist = float(np.trapezoid(s["vsol"] * KT, t)) if hasattr(np, "trapezoid") else float(np.trapz(s["vsol"] * KT, t)); note("decollage", "distance jusqu'a la rotation ft", dist); note("decollage", "temps s", float(t[-1])); note("decollage", "masse lb", W); note("decollage", "acceleration a 40 kt g", med(dV[np.abs(s["vsol"] - 40) < 3]) / G); note("decollage", "ecart de cap maxi deg", float(np.nanmax(np.abs(np.unwrap(s["cap"], period=360) - s["cap"][0])))); note("decollage", "palonnier moyen % (+ droite)", 100 * float(np.nanmean(s["palonnier"]))); R["_d"] = dist
        elif n == "rotation et 50 ft":
            v0 = np.nonzero(s["au_sol"] < .5)[0]; z0 = s["alt"][0]; h = np.nonzero(s["alt"] > z0 + 50)[0]; dist = np.concatenate([[0], np.cumsum(s["vsol"][1:] * KT * np.diff(t))])
            if len(v0): note("decollage", "distance de roulage ft", R.get("_d", 0) + float(dist[v0[0]])); note("decollage", "vitesse au decollage kt", float(s["ias"][v0[0]]))
            if len(h): note("decollage", "distance pour 50 ft, ft", R.get("_d", 0) + float(dist[h[0]])); note("decollage", "vitesse a 50 ft kt", float(s["ias"][h[0]]))
        elif n == "finale 3 degres": m = t > .5 * t[-1]; note("atterrissage", "finale : couple %", med(s["couple_pct"][m])); note("atterrissage", "finale : vitesse kt", med(s["ias"][m])); note("atterrissage", "finale : assiette deg", -med(s["tangage"][m])); note("atterrissage", "finale : chute ft/min", med(s["vario"][m])); note("atterrissage", "masse lb", W)
        elif n == "arrondi": note("atterrissage", "duree de l'arrondi s", float(t[-1])); note("atterrissage", "vitesse au toucher kt", float(s["ias"][-1])); note("atterrissage", "chute au toucher ft/min", float(s["vario"][-3])); note("atterrissage", "assiette au toucher deg", float(-s["tangage"][-1]))
        elif n == "toucher": note("atterrissage", "enfoncement maxi %", 100 * float(max(np.nanmax(s["c1"]), np.nanmax(s["c2"])))); note("atterrissage", "facteur de charge maxi", float(np.nanmax(s["g"]))); note("atterrissage", "temps en l'air apres le toucher s", float(np.sum((s["c1"] <= 0) & (s["c2"] <= 0)) / fe))
        elif n == "roulage apres toucher": note("atterrissage", "freinage moyen g", float((s["vsol"][0] - s["vsol"][-1]) * KT / G / max(.1, t[-1]))); note("atterrissage", "distance de freinage ft", float(np.sum(s["vsol"][1:] * KT * np.diff(t))))
    if "ralentissement palier" in P:
        v, CL, CD, c, T, dV, t = P["ralentissement palier"]; m = (v > 115) & (v < 200) & (t > 3) & np.isfinite(CD)
        if m.sum() > 60: k, c0 = np.polyfit(CL[m] ** 2, CD[m], 1); note("polaire au ralenti", "CD0", float(c0)); note("polaire au ralenti", "k", float(k)); note("polaire au ralenti", "finesse maxi", float(1 / (2 * np.sqrt(max(1e-9, k * c0))))); note("polaire au ralenti", "traction a 150 kt lb", med(T[np.abs(v - 150) < 3]))
    return av
if __name__ == "__main__":
    OPT = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x); T = {}
    for f in [x for x in sys.argv[1:] if "=" not in x]:
        av, _ = a.lit(f); R = T.setdefault(av, {}); mesure(f, R)
    for R in T.values(): R.pop("_d", None)
    themes = []; [themes.append((th, q)) for R in T.values() for th in R for q in R[th] if (th, q) not in themes]; themes.sort(key=lambda x: [y for R in T.values() for y in R].index(x[0])); A = list(T); print("%-46s" % "" + "".join("%-24s" % x[:23] for x in A)); der = None
    for th, q in themes:
        if th != der: print("\n" + th.upper()); der = th
        print("  %-44s" % q + "".join("%-24s" % ("%.4g" % T[x][th][q] if th in T[x] and q in T[x][th] else "-") for x in A))
    if "json" in OPT: json.dump(T, open(OPT["json"], "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("\necrit", OPT["json"])
