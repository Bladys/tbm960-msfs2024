# -*- coding: utf-8 -*-
"""Polaire mesuree dans le jeu : trainee = traction - masse x (acceleration/g + pente), par tranches de vitesse, puis CD0 et k ; en face, la cible tiree du manuel.
python polaire.py <csv de l'essai vol> [cd0=.024] [k=.048]"""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "enregistreur")); import analyse_sol as a
O = dict(x.split("=") for x in sys.argv[2:]); C0, K = float(O.get("cd0", .024)), float(O.get("k", .048)); G, KT, S = 32.174, 1.68781, 193.7
av, d = a.lit(sys.argv[1]); print(av)


def fen(s, m):
    t = s["t"][m]; V = s["tas"][m] * KT; dV = np.polyfit(t, V, 1)[0]; vz = np.polyfit(t, s["alt"][m], 1)[0]; Vm = V.mean(); W = s["masse"][m].mean(); T = s["traction"][m].mean(); h = s["alt"][m].mean(); D = T - W * (dV / G + vz / Vm)
    q = .5 * .0023769 * (1 - 6.8756e-6 * h) ** 4.2559 * Vm ** 2; CL = (W * s["g"][m].mean()) / (q * S); return dict(ias=s["ias"][m].mean(), CL=CL, CD=D / (q * S), D=D, T=T, W=W, h=h, V=Vm, dV=dV, vz=vz, ps=(vz + Vm * dV / G) * 60, q=q)


for n, i, j in a.morceaux(d):
    s = {k: v[i:j] for k, v in d.items() if k != "phase"}; net = np.concatenate([[True], np.diff(s["t"]) > 1e-4]); s = {k: v[net] for k, v in s.items()}; L = []
    if len(s["t"]) < 50: continue
    t = s["t"] - s["t"][0]
    if n in ("acceleration palier", "ralentissement palier") or n.startswith("ralentissement "):
        for v in np.arange(80, 240, 10):
            m = (np.abs(s["ias"] - v) < 5) & (t > 5)
            if m.sum() > 60 and np.ptp(s["ias"][m]) > 4: L.append(fen(s, m))
    elif n.startswith("montee 1") or n.startswith("plane") or n.startswith("palier "):
        for u in np.arange(.4 * t[-1], t[-1] - 5, 6):
            m = (t >= u) & (t < u + 6)
            if m.sum() > 60: L.append(fen(s, m))
    if not L: continue
    print("\n" + n)
    for r in L: print("  %5.0f kt  CL %.3f  CD %.4f  (cible %.4f, ecart %+4.0f lb)  traction %5.0f  trainee %5.0f lb  finesse %4.1f  excedent %+5.0f ft/min (a vitesse indiquee tenue : %+5.0f)" % (r["ias"], r["CL"], r["CD"], C0 + K * r["CL"] ** 2, (r["CD"] - C0 - K * r["CL"] ** 2) * r["q"] * S, r["T"], r["D"], r["CL"] / r["CD"], r["ps"], r["ps"] / (1 + r["V"] ** 2 / G * 1.5e-5)))
    if len(L) >= 5: k, c0 = np.polyfit([r["CL"] ** 2 for r in L], [r["CD"] for r in L], 1); print("  -> CD0 %.4f, k %.4f" % (c0, k))
