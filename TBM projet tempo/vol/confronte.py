# -*- coding: utf-8 -*-
"""Confronte les vols d'essai de notre avion dans le jeu aux chiffres du vrai TBM 960 (manuel PIM edition 0).
python confronte.py <csv de Essais.exe> [...]     vol, decollage, atterrissage, sol, frein ; la masse et l'altitude de chaque mesure sont celles du releve
Les chiffres officiels viennent de formules\\table_officielle.json ; ils sont interpoles a la masse et a l'altitude mesurees."""
import json, os, sys, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ICI, "..", "enregistreur")]
import analyse_sol as a
O = json.load(open(os.path.join(ICI, "formules", "table_officielle.json"), encoding="utf-8")); KT, G = 1.68781, 32.174
med = lambda x: float(np.nanmedian(x)) if len(x) else float("nan")
L = []


def dit(quoi, mesure, vrai, tol=5., unite=""):
    e = 100 * (mesure - vrai) / vrai if vrai else float("nan"); L.append((quoi, mesure, vrai, e, unite)); s = "juste" if abs(e) <= tol else "proche" if abs(e) <= 2 * tol else "A CORRIGER"
    print("  %-52s %8.1f   %8.1f %-7s %+6.1f %%   %s" % (quoi, mesure, vrai, unite, e, s))


def interp(T, m, cle, z=None):
    """interpole en masse, puis en altitude"""
    if z is not None:
        Z = sorted({x["altitude"] for x in T}); return float(np.interp(z, Z, [interp([x for x in T if x["altitude"] == q], m, cle) for q in Z]))
    T = sorted(T, key=lambda x: x["masse"]); M = [x["masse"] for x in T]; V = [x[cle] for x in T]
    if m < M[0] or m > M[-1]: p = np.polyfit(M, V, 1); return float(np.polyval(p, m))
    return float(np.interp(m, M, V))


def fichier(f):
    av, d = a.lit(f); print("\n%s   (%s)" % (os.path.basename(f), av)); dist = 0.
    for n, i, j in a.morceaux(d):
        s = {k: v[i:j] for k, v in d.items() if k != "phase"}; net = np.concatenate([[True], np.diff(s["t"]) > 1e-4]); s = {k: v[net] for k, v in s.items()}; t = s["t"] - s["t"][0]
        if "960" in av: s["couple_pct"] = s["couple"] / 24.42      # TURB ENG MAX TORQUE PERCENT est ralenti par le jeu : on prend le vrai couple, 2442 livres-pied pour 100 %
        if len(t) < 10 or t[-1] < .3: continue
        W, z = med(s["masse"]), med(s["alt"]); fin = t > .5 * t[-1]
        if n.startswith("montee 1"):
            v = med(s["ias"][fin]); VT = s["tas"] * KT; V0 = med(VT[fin]); vz = float(np.polyfit(t[fin], (s["alt"] + VT ** 2 / (2 * G))[fin], 1)[0]) * 60 / (1 + V0 * V0 / G * 1.51e-5)      # energie totale : la vitesse n'est pas toujours stabilisee ; puis montee a vitesse indiquee tenue
            dit("montee a %.0f kt, %.0f lb, %.0f ft (couple %.0f %%)" % (v, W, z, med(s["couple_pct"][fin])), vz, interp([x for x in O["montee"] if x["kias"] == 124], W, "vario", z), 5, "ft/min")
        elif n.startswith("plane"):
            m = fin; vz = float(np.polyfit(t[m], s["alt"][m], 1)[0]) * 60; vt = med(s["tas"][m]) * 101.27; print("  %-52s %8.0f   ft/min, finesse %.1f, traction %.0f lb (manuel : 13,7 helice en drapeau)" % ("plane a %.0f kt au ralenti, %.0f lb" % (med(s["ias"][m]), W), vz, -vt / vz, med(s["traction"][m])))
        elif n.startswith("palier"):
            m = t > .65 * t[-1]; v = med(s["ias"][m]); x = [120, 150, 175, 200, 231]; r = lambda h: (1 - 6.8756e-6 * h) ** 4.2559; k = (r(1000) / r(z)) ** .5; y = [25 * k, 33.5 * k, 42.5 * k, 63 * k, 100]; dit("palier a %.0f kt, %.0f lb, %.0f ft : couple" % (v, W, z), med(s["couple_pct"][m]), float(np.exp(np.interp(np.log(v), np.log(x), np.log(y)))), 8, "%")
        elif n == "acceleration palier": dit("vitesse maxi en palier, %.0f ft, couple %.0f %%" % (z, med(s["couple_pct"][t > 8])), float(np.nanmax(s["ias"])), interp([x for x in O["croisiere_max"] if x["altitude"] <= 10000 or 1], W, "kias", z), 2.5, "kt")
        elif n.startswith("decrochage"):
            c = "LDG" if "LDG" in n or "atterrissage" in n else "TO" if "TO" in n or "decollage" in n else "lisse"; g = np.convolve(s["g"], np.ones(25) / 25, "same"); iv = int(np.nanargmax(s["alpha"] > np.nanmax(s["alpha"]) - .5)); vrai = interp([x for x in O["decrochage"] if x["config"] == c], W, "kias")
            cr = np.nonzero((g < .93) & (s["ias"] < vrai * 1.35) & (t > 3) & (s["alpha"] > 10))[0]; vb = float(s["ias"][cr[0]]) if len(cr) else float("nan"); dit("decrochage %s, %.0f lb : la portance casse" % (c, W), vb, vrai, 4, "kt"); ok = np.nonzero(s["decro"] > .5)[0]
            print("  %-52s %8.1f   vitesse mini %.1f kt, avertisseur a %.1f kt, incidence maxi %.1f deg, roulis maxi %.0f deg" % ("", float("nan"), np.nanmin(s["ias"]), s["ias"][ok[0]] if len(ok) else np.nan, np.nanmax(s["alpha"]), s["roulis"][np.nanargmax(np.abs(s["roulis"]))]))
        elif n == "roulage au decollage": dist = float(np.trapezoid(s["vsol"] * KT, t)); m0 = W; print("  roulage : %.0f lb, acceleration a 40 kt %.3f g, palonnier moyen %+.1f %%, ecart de cap maxi %.1f deg, couple a 40 kt %.0f %%" % (W, med(s["az"][np.abs(s["vsol"] - 40) < 4]) / G, 100 * med(s["palonnier"]), np.nanmax(np.abs(a_cap(s["cap"]))), med(s["couple_pct"][np.abs(s["vsol"] - 40) < 4])))
        elif n == "rotation et 50 ft":
            v0 = np.nonzero(s["au_sol"] < .5)[0]; h = np.nonzero(s["alt"] > s["alt"][0] + 50)[0]; D = np.concatenate([[0], np.cumsum(s["vsol"][1:] * KT * np.diff(t))]); T = [x for x in O["decollage"] if x["altitude"] == 0]
            if len(v0): dit("decollage %.0f lb : distance de roulage" % W, dist + D[v0[0]], interp(T, W, "roulage"), 7, "ft"); print("  %-52s %8.1f   kt" % ("vitesse a l'envol", s["ias"][v0[0]]))
            if len(h): dit("decollage %.0f lb : distance pour passer 50 ft" % W, dist + D[h[0]], interp(T, W, "d50"), 7, "ft"); dit("vitesse a 50 ft", float(s["ias"][h[0]]), interp(T, W, "v50"), 4, "kt")
        elif n == "finale 3 degres": print("  finale : %.0f lb, %.1f kt, couple %.1f %% (attendu environ 24 a 6579 lb), assiette %+.1f deg, vario %.0f" % (W, med(s["ias"][fin]), med(s["couple_pct"][fin]), -med(s["tangage"][fin]), med(s["vario"][fin])))
        elif n == "arrondi": vt = float(s["ias"][-1]); print("  toucher : %.1f kt, %.0f ft/min, assiette %+.1f deg" % (vt, s["vario"][-3], -s["tangage"][-1]))
        elif n == "toucher":
            air = np.nonzero((s["sol1"] < .5) & (s["sol2"] < .5) & (t > .15))[0]; dist = float(np.trapezoid(s["vsol"] * KT, t)); print("  amortisseurs : enfoncement maxi %.0f %%, facteur de charge maxi %.2f, retour en l'air %.2f s" % (100 * max(np.nanmax(s["c1"]), np.nanmax(s["c2"])), np.nanmax(s["g"]), len(air) * t[-1] / len(t)))
        elif n == "roulage apres toucher": D = float(np.trapezoid(s["vsol"] * KT, t)); print("  freinage moyen %.3f g ; roulement total depuis le toucher %.0f ft (manuel : 1840 a 7110 lb, 1215 a 6250 lb)" % ((s["vsol"][0] - s["vsol"][-1]) * KT / G / t[-1], dist + D))


def a_cap(c): c = np.unwrap(c, period=360); return c - c[0]


if __name__ == "__main__":
    print("  %-52s %8s   %8s %-7s %8s" % ("", "jeu", "vrai", "", "ecart"))
    for f in sys.argv[1:]: fichier(f)
    if L: print("\n%d points compares, ecart moyen %.1f %%, le pire : %s (%+.1f %%)" % (len(L), np.mean([abs(x[3]) for x in L]), *max(((x[0], x[3]) for x in L), key=lambda q: abs(q[1]))))
