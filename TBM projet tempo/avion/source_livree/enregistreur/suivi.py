# -*- coding: utf-8 -*-
"""suivi.py [numero de la premiere phase] [csv] : resume en une ligne par phase du dernier vol d'essai de notre avion, meme en cours"""
import sys, glob, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import analyse_sol as a
ICI = os.path.dirname(os.path.abspath(__file__)); f = sys.argv[2] if len(sys.argv) > 2 else max((x for x in glob.glob(os.path.join(ICI, "essais_jeu", "*Rays*.csv"))), key=os.path.getmtime); k0 = int(sys.argv[1]) if len(sys.argv) > 1 else 0
av, d = a.lit(f); print(os.path.basename(f))
for n, i, j in a.morceaux(d)[k0:]:
    s = {k: v[i:j] for k, v in d.items() if k != "phase"}; t = s["t"] - s["t"][0]; m = t > t[-1] - 6
    if len(t) < 5: continue
    p = np.polyfit(t[m], s["ias"][m], 1)[0] if m.sum() > 9 else 0
    print("%-34s %5.1f s ias %.1f>%.1f (%+.3f) alt %.0f>%.0f prof %.2f sd %.2f g %.2f..%.2f ass %.1f cpl %.1f alpha %.1f..%.1f roul %.0f..%.0f vsol %.0f" % (n, t[-1], s["ias"][0], s["ias"][-1], p, s["alt"][0], s["alt"][-1], s["prof"][m].mean(), s["prof"][m].std(), s["g"].min(), s["g"].max(), -s["tangage"][-1], s["couple"][m].mean() / 24.42, s["alpha"].min(), s["alpha"].max(), s["roulis"].min(), s["roulis"].max(), s["vsol"][-1]))
