# -*- coding: utf-8 -*-
"""Tous les points des tableaux de couple maximal se rangent-ils sur UNE courbe : couple / (pression totale x racine de la temperature totale) selon la temperature totale ?"""
import json, numpy as np
D = json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/systemes/faits/couple_max.json", encoding="utf-8"))
def atm(fl): h = fl * 100 * .3048; T = 288.15 - .0065 * h if h < 11000 else 216.65; p = (T / 288.15) ** 5.25588 if h < 11000 else .22336 * np.exp(-(h - 11000) / 6341.62); return T, p
def mach(kias, d):                       # vitesse indiquee (= corrigee) vers Mach
    qc = (1 + .2 * (kias / 661.4788) ** 2) ** 3.5 - 1; return np.sqrt(5 * ((qc / d + 1) ** (1 / 3.5) - 1))
def points(n, vit):
    P = []
    for o, L in D[str(n)]["valeurs"].items():
        for f, v in L.items():
            if v >= 100: continue
            T, d = atm(int(f)); m = vit(int(f), d); k = 1 + .2 * m * m; th = (int(o) + 273.15) * k / 288.15; dt = d * k ** 3.5; P.append((int(f), int(o), v, m, th, dt, v / 100 / (dt * np.sqrt(th))))
    return np.array(P)
V = {"124": lambda f, d: mach(124, d), "170": lambda f, d: min(mach(170, d), .40), "mxcr": lambda f, d: min(mach(np.interp(f, [100, 200, 260, 280, 310], [255, 240, 222, 210, 190]), d), .56)}
res = {}
for nom, tabs in (("MXCL 124", (2, 3)), ("MXCL 170", (11, 12)), ("MXCR", (20, 21)), ("MXCL 124 air", (4, 5)), ("MXCR air", (22, 23)), ("MXCL 124 sep", (6, 7)), ("MXCL 170 sep", (15, 16)), ("MXCR sep", (24, 25))):
    P = np.vstack([points(n, V["mxcr" if "MXCR" in nom else nom.split()[1]]) for n in tabs if str(n) in D and len(points(n, V["124"]))]); x, y = P[:, 4], P[:, 6]
    c = np.polyfit(x, y, 2); e = np.polyval(c, x) - y; t = np.polyval(c, x) * P[:, 5] * np.sqrt(x) * 100 - P[:, 2]
    print("%-13s %4d points  F(.80 .85 .90 .95 1.0 1.05 1.1) = %s   ecart type %.2f %% de couple, max %.1f ; niveaux %d-%d" % (nom, len(P), " ".join("%.3f" % v for v in np.polyval(c, [.8, .85, .9, .95, 1., 1.05, 1.1])), t.std(), abs(t).max(), P[:, 0].min(), P[:, 0].max())); res[nom] = (c, P)
print("--- une seule formule : (a + b.th + c.th2) . delta^k . (1 + m.M)")
from scipy.optimize import least_squares
def cale(noms, poids=None):
    P = np.vstack([res[n][1] for n in noms]); f, o, v, m, th, dt, y = P.T
    mod = lambda p: 100 * (p[0] + p[1] * th + p[2] * th * th) * dt ** (1 + p[3]) * np.sqrt(th) * (1 + p[4] * m)
    s = least_squares(lambda p: mod(p) - v, [6, -6, 1.6, 0, 0]); e = mod(s.x) - v
    print("%-34s" % "+".join(noms), len(P), "p =", " ".join("%.4f" % q for q in s.x), " ecart type %.2f, max %.1f" % (e.std(), abs(e).max()), " | par tableau :", " ".join("%s %.2f" % (n, (mod(s.x) - v)[sum(len(res[q][1]) for q in noms[:i]):sum(len(res[q][1]) for q in noms[:i + 1])].std()) for i, n in enumerate(noms))); return s.x
p0 = cale(["MXCL 124", "MXCL 170", "MXCR"]); p1 = cale(["MXCL 124", "MXCL 170"]); p2 = cale(["MXCL 124 sep", "MXCL 170 sep", "MXCR sep"]); p3 = cale(["MXCL 124 air", "MXCR air"])
F = lambda p, th, dt, m: 100 * (p[0] + p[1] * th + p[2] * th * th) * dt ** (1 + p[3]) * np.sqrt(th) * (1 + p[4] * m)
for fl, oat, k in ((0, 15, 0), (0, 45, 0), (50, 35, 90), (100, 25, 124), (200, -5, 124), (260, -22, 124), (280, -40, 124), (310, -46, 124)):
    T, d = atm(fl); m = mach(k, d) if k else 0; q = 1 + .2 * m * m; th = (oat + 273.15) * q / 288.15; dt = d * q ** 3.5; print("FL%3d %4d C %3d kt : dispo %.0f  avec separateur %.0f" % (fl, oat, k, F(p0, th, dt, m), F(p2, th, dt, m)))
