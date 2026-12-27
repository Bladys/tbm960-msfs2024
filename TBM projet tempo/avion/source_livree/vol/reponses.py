# -*- coding: utf-8 -*-
"""Mode rapide de tangage et roulis hollandais, apres une impulsion de 0,6 et 0,8 s : periode et amortissement par ajustement d'une sinusoide amortie sur l'incidence et le derapage.
python reponses.py <csv>      Vrai TBM 960 (calcul) : tangage 1,5 a 2,2 s bien amorti ; lacet 2 a 4 s, amorti en 2 a 3 cycles"""
import os, sys, numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "enregistreur")); import analyse_sol as a
av, d = a.lit(sys.argv[1]); P = {}
for n, i, j in a.morceaux(d): P[n] = {k: v[i:j] for k, v in d.items() if k != "phase"}


def ajuste(t, y, T0):
    f = lambda p, t: p[0] * np.exp(-p[1] * t) * np.cos(p[2] * t + p[3]) + p[4] + p[5] * t
    best = None
    for T in (T0 * .6, T0, T0 * 1.6):
        for ph in (0, 1.5, 3, -1.5):
            r = least_squares(lambda p: f(p, t) - y, [np.ptp(y) / 2, 1.0, 2 * np.pi / T, ph, y[-1], 0], bounds=([-60, 0, .4, -7, -60, -5], [60, 12, 25, 7, 60, 5]))
            if best is None or r.cost < best.cost: best = r
    p = best.x; w = np.hypot(p[1], p[2]); return 2 * np.pi / p[2], p[1] / w, 2 * np.pi / w, np.sqrt(np.mean(best.fun ** 2))


for nom, imp, rep, cle, T0, duree in (("tangage", "impulsion tangage", "reponse tangage", "alpha", 1.4, 3.0), ("lacet", "impulsion lacet", "reponse lacet", "beta", 2.5, 6.0)):
    if rep not in P: continue
    s, e = P[rep], P[imp]; t = s["t"] - s["t"][0]; m = (t > .12) & (t < duree); T, z, T00, err = ajuste(t[m], s[cle][m], T0)
    print("%s a %.0f kt : periode %.2f s, amortissement %.2f (sans amortissement %.2f s), residu %.2f deg ; pointe %s %.1f deg, g maxi %.2f, manche %.2f, palonnier %.2f" % (nom, s["ias"][0], T, z, T00, err, cle, s[cle][np.argmax(abs(s[cle][:40] - e[cle][0]))] - e[cle][0], max(e["g"].max(), s["g"][:60].max()), np.ptp(e["manche_y"]), np.ptp(e["palonnier"])))
if "stable 170" in P:
    s = P["stable 170"]; m = s["t"] > s["t"][-1] - 3; print("equilibre a %.0f kt, couple %.0f %% : incidence %.2f, profondeur %.2f deg, compensateur %.2f" % (s["ias"][m].mean(), s["couple"][m].mean() / 24.42, s["alpha"][m].mean(), s["prof"][m].mean(), s["trim_p"][m].mean()))
