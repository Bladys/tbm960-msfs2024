# -*- coding: utf-8 -*-
"""Reponse du moteur aux mouvements de manette, une ligne par palier : depart, plus haut, plus bas, fin, temps pour 90 et 99 %, oscillation en fin de palier.   python reprise.py <moteur_*.csv> [...]"""
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "enregistreur")]
import analyse_sol as a, numpy as np
for f in sys.argv[1:]:
    av, d = a.lit(f); print(os.path.basename(f))
    for n, i, j in a.morceaux(d):
        if j - i < 20: continue
        t = d["t"][i:j] - d["t"][i]; L = []
        for k, e in (("couple", 24.42), ("ng", 1), ("np", 1), ("debit", 1)):
            x = d[k][i:j] / e; u, v = float(np.nanmedian(x[:3])), float(np.nanmedian(x[t > t[-1] - 1])); s = np.sign(v - u) or 1; m = t > t[-1] - 2
            r = lambda p: next((float(q) for q, y in zip(t, x) if (y - u) * s >= p * abs(v - u)), float("nan")) if abs(v - u) > 1 else float("nan")
            L.append("%s %6.1f>%6.1f max %6.1f min %6.1f  90%% %4.1f s 99%% %4.1f s ond %4.1f" % (k, u, v, float(np.nanmax(x)), float(np.nanmin(x)), r(.9), r(.99), float(np.nanmax(x[m]) - np.nanmin(x[m]))))
        print("  %-24s %5.1f s\n      %s" % (n, t[-1], "\n      ".join(L)))
