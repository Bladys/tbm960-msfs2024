# -*- coding: utf-8 -*-
"""Retrouve la loi de la temperature de turbine du jeu avec deux essais « moteur » identiques, puis cherche (itt_peak_temperature, itt_tuning_constant).
Modele : ITT(Rankine) = constante x ( pointe x g(t) - c(t) ), g et c propres au moteur, tires des deux essais."""
import csv, sys, numpy as np
D = "enregistreur/essais_jeu/moteur_Rays_TBM_960_Complet_%s.csv"; ESS = [("034951", 2300., 1.), ("035604", 11855., .1918)]
FILM = {"manette 0": 525, "manette 10": 550, "manette 20": 595, "manette 40": 620, "manette 60": 631, "manette 80": 655, "manette 100": 700}
def lire(f):
    L = [l for l in open(D % f, encoding="utf-8-sig") if not l.startswith("#")]; R = list(csv.DictReader(L)); P, der = [], None
    for r in R:
        if r["phase"] != der: P.append([r["phase"], []]); der = r["phase"]
        P[-1][1].append((float(r["t"]), float(r["itt"]), float(r["ng"]), float(r["debit"])))
    return [(n, np.array(v)) for n, v in P]
A, B = lire(ESS[0][0]), lire(ESS[1][0]); print([n for n, _ in A] == [n for n, _ in B], len(A))
S = []
for (n, a), (_, b) in zip(A, B):
    d = min(a[-1, 0] - a[0, 0], b[-1, 0] - b[0, 0])
    if d < .2: continue
    T = np.arange(0, d, .05); f = lambda v, k: np.interp(T, v[:, 0] - v[0, 0], v[:, k])
    x1 = (f(a, 1) + 273.15) * 1.8 / ESS[0][2]; x2 = (f(b, 1) + 273.15) * 1.8 / ESS[1][2]; g = (x2 - x1) / (ESS[1][1] - ESS[0][1]); S.append((n, T, g, ESS[0][1] * g - x1, f(a, 2), f(a, 3)))
P = {}
for n, T, g, c, ng, ff in S:
    if n in FILM and n not in P: k = T > T[-1] * .75; P[n] = (g[k].mean(), c[k].mean()); print("%-12s ng %5.1f debit %5.0f  g %.3f  c %5.0f" % (n, ng[k].mean(), ff[k].mean(), *P[n]))
C = lambda r: r / 1.8 - 273.15; N = list(FILM); G = np.array([P[n][0] for n in N]); K = np.array([P[n][1] for n in N]); V = np.array([(FILM[n] + 273.15) * 1.8 for n in N]); W = np.array([2, 1, 1, 1, 1, 1, 2.])
for tc in (1, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.5):
    a = ((W * G) @ (W * (V + tc * K))) / ((W * G) @ (W * G)); r = [C(a * P[n][0] - tc * P[n][1]) for n in N]
    q = [(C(a * g - tc * c)).max() for n, T, g, c, _, _ in S if n.startswith("plein gaz")]; m = max(C(a * g - tc * c).max() for n, T, g, c, _, _ in S)
    print("constante %.1f pointe %5.0f : %s | film %s | plein gaz d'un coup %4.0f, maximum partout %4.0f" % (tc, a / tc, " ".join("%4.0f" % x for x in r), " ".join("%d" % FILM[n] for n in N), q[0], m))
