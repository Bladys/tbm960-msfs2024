# -*- coding: utf-8 -*-
"""Ce que donne chaque position de la manette (essai « moteur ») : python loi_moteur.py <csv>"""
import sys, numpy as np
sys.path.insert(0, __file__.replace("\\", "/").rsplit("/", 1)[0]); import analyse_sol as a
av, d = a.lit(sys.argv[1]); print(av); K = ["ng", "couple", "couple_pct", "np", "pas", "traction", "debit", "itt", "vsol"]; print("%-24s" % "phase" + "".join("%11s" % k for k in K))
for n, i, j in a.morceaux(d):
    m = slice(i + int(.75 * (j - i)), j)
    if j - i > 60: print("%-24s" % n[:24] + "".join("%11.4g" % np.nanmedian(d[k][m]) for k in K))
for n, i, j in a.morceaux(d):
    if "d'un coup" in n:
        t = d["t"][i:j] - d["t"][i]; c = d["couple"][i:j] / 24.42; fin = np.nanmedian(c[-20:]); u = [float(t[np.argmax(c > p)]) if fin > 50 else float(t[np.argmax(c < p)]) for p in ((10, 50, 90, 99) if fin > 50 else (90, 50, 10, 5))]
        print("%-24s couple %s %% atteint en %s s ; tours maxi %.0f, mini %.0f" % (n, "10, 50, 90, 99" if fin > 50 else "90, 50, 10, 5", ", ".join("%.1f" % x for x in u), np.nanmax(d["np"][i:j]), np.nanmin(d["np"][i:j])))
