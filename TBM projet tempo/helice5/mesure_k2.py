# -*- coding: utf-8 -*-
"""Poussee mesuree en jeu contre la cible, vitesse par vitesse, a couple proche de 100 %. usage : mesure_k2.py fichier.csv ... (enregistreur/essais_jeu)"""
import sys, os, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/enregistreur"); import analyse_sol as a
CV = np.array([0, 30, 50, 70, 92, 106, 138, 165, 200, 228.]); CT = np.array([2830, 2610, 2440, 2265, 2045, 1900, 1600, 1435, 1240, 1110.])
CQ = np.array([0, 15, 37, 69, 100.]); CS = np.array([0, 760, 1590, 2330, 2830.])
for f in sys.argv[1:]:
    p = f if os.path.exists(f) else "H:/TBM 980/TBM 960/TBM projet tempo/enregistreur/essais_jeu/" + f
    av, d = a.lit(p); print(os.path.basename(p), av, "colonnes", len(d))
    if "vtas" in d: v = d["vtas"]
    else: v = d[[k for k in d if k in ("tas", "vv", "vi", "vsol")][0]]
    q = d["couple_pct"]; T = d["traction"]; n = d["np"]; b = d["pas"]
    dq = np.gradient(q, d["t"]); dn = np.gradient(n, d["t"]); ok = (abs(dq) < 3) & (abs(dn) < 25)
    for V in (0, 10, 20, 30, 40, 50, 60, 70, 80, 92, 106, 115, 124, 138, 150, 165, 180, 200, 215, 228):
        k = ok & (abs(v - V) < 2.5) & (q > 95) & (q < 104)
        if k.sum() < 4: continue
        c = np.interp(V, CV, CT); qm = np.median(q[k]); tm = np.median(T[k]) * (100 / qm) ** (.75 if V < 60 else .95); print("  %3d kt  couple %5.1f %%  %4.0f tr  pas %5.1f  poussee %5.0f lb (a 100 %% : %5.0f)  cible %5.0f  ecart %+5.1f %%   n %d" % (V, qm, np.median(n[k]), np.median(b[k]), np.median(T[k]), tm, c, 100 * tm / c - 100, k.sum()))
    k0 = ok & (v < 3)
    for Q in (15, 20, 37, 45, 60, 69, 80, 90):
        k = k0 & (abs(q - Q) < 3) & (T > 0)
        if k.sum() < 3: continue
        qm = np.median(q[k]); c = np.interp(qm, CQ, CS); print("  point fixe %5.1f %%  %4.0f tr  poussee %5.0f lb  cible %5.0f  ecart %+5.1f %%  n %d" % (qm, np.median(n[k]), np.median(T[k]), c, 100 * np.median(T[k]) / c - 100, k.sum()))
