# -*- coding: utf-8 -*-
"""Essais au sol dans MSFS 2024 : chiffres tires des fichiers de Essais.exe, un tableau par comportement, une colonne par avion.
python analyse_sol.py <fichier.csv> [...] [json=sortie.json]
Un meme avion peut avoir plusieurs fichiers (programmes sol, frein, manoeuvre) : ils sont reunis par leur titre."""
import csv, json, math, os, sys
import numpy as np

KT = 1.687810; G = 32.174; LAT = 364567.2


def lit(f):
    with open(f, encoding="utf-8") as h:
        avion = h.readline().split(":", 1)[1].strip(); L = list(csv.reader(h))
    n = L[0]; L = [l for l in L[1:] if len(l) == len(n)]
    d = {k: np.array([float(l[i]) if l[i] else np.nan for l in L]) for i, k in enumerate(n) if i}; d["phase"] = np.array([l[0] for l in L]); return avion, d


def morceaux(d):
    """suites d'images de meme phase : [(nom, debut, fin)]"""
    p = d["phase"]; c = [0] + [i for i in range(1, len(p)) if p[i] != p[i - 1]] + [len(p)]; return [(p[a], a, b) for a, b in zip(c, c[1:]) if b - a > 3]


def tranche(d, a, b): return {k: v[a:b] for k, v in d.items()}


def med(v): v = v[np.isfinite(v)]; return float(np.median(v)) if len(v) else float("nan")


def pente(t, v):
    m = np.isfinite(t) & np.isfinite(v); return float(np.polyfit(t[m] - t[m][0], v[m], 1)[0]) if m.sum() > 3 else float("nan")


def oscille(t, v):
    """frequence (Hz) et amortissement d'une oscillation libre, par decroissance des cretes ; (nan, nan) si rien de net"""
    m = np.isfinite(v); t, v = t[m], v[m]
    if len(v) < 20: return float("nan"), float("nan")
    fin = float(np.median(v[-len(v) // 5:])); y = v - fin; e = [i for i in range(1, len(y) - 1) if (y[i] - y[i - 1]) * (y[i + 1] - y[i]) <= 0 and y[i] != y[i - 1]]; e = [i for k, i in enumerate(e) if k == 0 or abs(y[i] - y[e[k - 1]]) > .02 * np.nanmax(np.abs(y))]
    if len(e) < 2: return float("nan"), float("nan")
    a, b = e[0], e[1]
    if y[a] * y[b] >= 0 or abs(y[a]) < 1e-6: return .5 / max(t[b] - t[a], 1e-3), float("nan")
    r = math.log(abs(y[a]) / max(abs(y[b]), 1e-9)); z = r / math.hypot(math.pi, r); f = .5 / max(t[b] - t[a], 1e-3); return f, z


def mesures(D):
    """D : liste de tableaux d'un meme avion ; rend {rubrique: {grandeur: valeur}}"""
    R = {}
    def note(r, k, v): R.setdefault(r, {})[k] = v
    for d in D:
        P = morceaux(d)
        for i, (nom, a, b) in enumerate(P):
            s = tranche(d, a, b); t = s["t"] - s["t"][0]; v = s["vsol"]; r = s["r"]
            if nom == "repos freine":
                n = len(t) // 3; z = {k: x[-n:] for k, x in s.items()}
                for k, q in (("masse lb", "masse"), ("centrage %", "cg"), ("tangage deg (+ = nez haut)", "tangage"), ("roulis deg", "roulis"), ("enfoncement avant %", "c0"), ("enfoncement gauche %", "c1"), ("enfoncement droit %", "c2"), ("MOI tangage slug.ft2", "moi_p"), ("MOI roulis", "moi_r"), ("MOI lacet", "moi_y")):
                    x = med(z[q]); note("au repos", k, -x if q == "tangage" else 100 * x if q in ("c0", "c1", "c2") else x)
                note("au repos", "traction ralenti lb", med(z["traction"])); note("au repos", "tremblement tangage deg", float(np.nanstd(z["tangage"]))); note("au repos", "tremblement cap deg", float(np.nanstd(np.unwrap(z["cap"], period=360))))
            elif nom == "ralenti freins laches":
                k = np.argmax(v > .5) if (v > .5).any() else None; note("ralenti, freins laches", "se met a rouler", "oui apres %.1f s" % t[k] if k is not None else "non"); note("ralenti, freins laches", "vitesse apres 20 s kt", float(v[-1])); note("ralenti, freins laches", "acceleration debut g", pente(t[:len(t) // 4], v[:len(t) // 4]) * KT / G); note("ralenti, freins laches", "derive laterale ft", float(np.nanmax(np.abs(s["vx"]))))
            elif nom.startswith("virage fond") or nom.startswith("virage serre"):
                m = t > .6 * t[-1]; q = nom.replace("virage fond", "palonnier a fond, kt :").replace("virage serre", "palonnier et frein, 5 kt,"); vv = med(v[m]) * KT; w = abs(med(r[m])); ray = vv / math.radians(w) if w > .3 else float("nan")
                note(q, "vitesse kt", vv / KT); note(q, "taux de virage deg/s", w); note(q, "rayon au centre de gravite m", ray * .3048); note(q, "angle roue avant deg", abs(med(s["roue_av"][m]))); note(q, "acceleration laterale g", vv * math.radians(w) / G)
                note(q, "roulis deg (+ = vers l'exterieur)", med(s["roulis"][m]) * (1 if med(r[m]) > 0 else -1)); note(q, "glisse laterale ft/s (+ = vers l'interieur)", med(s["vx"][m]) * (1 if med(r[m]) > 0 else -1)); note(q, "roue avant braquee en s", float(t[np.argmax(np.abs(s["roue_av"]) > .9 * np.nanmax(np.abs(s["roue_av"])))])); ref = med(r[m]); k = np.argmax(np.abs(r) > .63 * abs(ref)); note(q, "retard du virage s (63 %)", float(t[k])); note(q, "depassement %", 100 * (float(np.nanmax(np.abs(r))) / max(abs(ref), 1e-6) - 1))
            elif nom.startswith("sortie de virage"):
                k = np.argmax(np.abs(r) < .37 * abs(r[0])) if (np.abs(r) < .37 * abs(r[0])).any() else -1; note(nom, "retour au droit s", float(t[k])); f, z = oscille(t, s["roulis"]); note(nom, "balancement roulis Hz", f); note(nom, "amortissement", z)
            elif nom.startswith("contre virage bis"): pass
            elif nom.startswith("contre virage"):
                note(nom, "taux de virage maxi deg/s", float(np.nanmax(np.abs(r)))); note(nom, "roulis maxi deg", float(np.nanmax(np.abs(s["roulis"])))); note(nom, "glisse laterale maxi ft/s", float(np.nanmax(np.abs(s["vx"])))); note(nom, "acceleration laterale maxi g", float(np.nanmax(np.abs(v * KT * np.radians(r)))) / G)
            elif nom.startswith("ailerons a droite"):
                c = np.unwrap(s["cap"], period=360); note(nom, "vitesse kt", med(v)); note(nom, "cap change de deg (+ = droite)", float(c[-1] - c[0])); note(nom, "glisse laterale maxi ft/s", float(np.nanmax(np.abs(s["vx"])))); note(nom, "roulis deg (+ = gauche)", float(s["roulis"][-1] - s["roulis"][0]))
            elif nom.startswith("demi palonnier") or nom == "relache 20":
                m = t > .5 * t[-1]; note(nom, "vitesse kt", med(v)); note(nom, "angle roue avant deg", med(s["roue_av"][m])); note(nom, "taux de virage maxi deg/s", float(np.nanmax(np.abs(r)))); note(nom, "roulis maxi deg", float(np.nanmax(np.abs(s["roulis"])))); note(nom, "glisse laterale maxi ft/s", float(np.nanmax(np.abs(s["vx"]))))
            elif nom.startswith("roue libre"):
                note(nom, "deceleration g", -pente(t[len(t) // 3:], v[len(t) // 3:]) * KT / G); note(nom, "vitesse kt", med(v)); note(nom, "traction lb", med(s["traction"][len(t) // 3:]))
            elif nom.startswith("freinage"):
                m = (v < .9 * v[0]) & (v > .25 * v[0]); note(nom, "deceleration g", -pente(t[m], v[m]) * KT / G); note(nom, "distance m", float(np.trapezoid(v * KT, t)) * .3048); note(nom, "piquage deg", float(np.nanmax(s["tangage"]) - s["tangage"][0])); note(nom, "enfoncement avant maxi %", 100 * float(np.nanmax(s["c0"]))); note(nom, "derapage des roues (0-1)", float(np.nanmax(s["s1"]))); note(nom, "ecart de cap deg", float(np.nanmax(np.abs((s["cap"] - s["cap"][0] + 180) % 360 - 180))))
            elif nom.startswith("balance apres"):
                f, z = oscille(t, s["tangage"]); q = nom.replace("balance apres ", ""); note(q, "balancement tangage Hz", f); note(q, "amortissement", z); note(q, "retour en arriere ft/s", float(-np.nanmin(s["vz"])))
            elif nom == "point fixe":
                note(nom, "puissance maxi %", float(np.nanmax(s["couple_pct"]))); note(nom, "traction maxi lb", float(np.nanmax(s["traction"]))); k = np.argmax(v > .5) if (v > .5).any() else None; note(nom, "les freins lachent", "non" if k is None else "a %.0f %% de couple, %.0f lb" % (s["couple_pct"][k], s["traction"][k])); note(nom, "piquage deg", float(s["tangage"][-1] - s["tangage"][0]))
            elif nom == "acceleration tenue":
                note(nom, "acceleration maxi g", float(np.nanmax(np.convolve(np.gradient(v, t), np.ones(15) / 15, "same"))) * KT / G); note(nom, "palonnier moyen (+ = droite)", float(np.nanmean(s["palonnier"]))); note(nom, "traction maxi lb", float(np.nanmax(s["traction"])))
                k = np.argmax(v > 50) if (v > 50).any() else -1; note(nom, "temps pour 50 kt s", float(t[k]))
            elif nom == "acceleration libre":
                c = np.unwrap(s["cap"], period=360); note(nom, "embardee deg (+ = droite)", float(c[-1] - c[0])); note(nom, "vitesse finale kt", float(v[-1])); note(nom, "duree s", float(t[-1]))
            elif nom == "impulsion palonnier": note(nom, "vitesse kt", med(v)); note(nom, "taux de lacet maxi deg/s", float(np.nanmax(np.abs(r))))
            elif nom == "retour au neutre": f, z = oscille(t, r); note(nom, "oscillation lacet Hz", f); note(nom, "amortissement", z)
    return R


def ecrit(x): return "-" if x is None or (isinstance(x, float) and not math.isfinite(x)) else x if isinstance(x, str) else ("%.0f" % x if abs(x) >= 1000 else "%.1f" % x if abs(x) >= 20 else "%.3g" % x)


if __name__ == "__main__":
    F = [a for a in sys.argv[1:] if not a.startswith("json=")]; O = dict(a.split("=", 1) for a in sys.argv[1:] if a.startswith("json=")); A = {}
    for f in F: a, d = lit(f); A.setdefault(a, []).append(d)
    T = {a: mesures(D) for a, D in A.items()}; n = list(T); print("%-46s" % "" + "".join("%-24s" % x[:22] for x in n)); vus = []
    for a in n:
        for r in T[a]:
            if r not in vus: vus.append(r)
    for r in vus:
        print("\n" + r.upper()); cles = []
        for a in n: cles += [k for k in T[a].get(r, {}) if k not in cles]
        for k in cles: print("  %-44s" % k + "".join("%-24s" % ecrit(T[a].get(r, {}).get(k)) for a in n))
    if "json" in O: json.dump(T, open(O["json"], "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("\necrit", os.path.abspath(O["json"]))
