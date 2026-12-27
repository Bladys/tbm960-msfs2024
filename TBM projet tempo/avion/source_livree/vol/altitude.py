"""suit une acceleration en palier : vitesse, couple, debit, trainee ; estime la vitesse finale. python altitude.py <csv>"""
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "enregistreur")]
import analyse_sol as a, numpy as np
KT, G, S = 1.68781, 32.174, 193.7
for f in sys.argv[1:]:
    av, d = a.lit(f); print(os.path.basename(f))
    for n, i, j in a.morceaux(d):
        if n != "acceleration palier": continue
        t = d["t"][i:j] - d["t"][i]; V, X = [], []
        for q in np.arange(10, t[-1], 10):
            s = slice(i + int(np.searchsorted(t, q - 5)), i + int(np.searchsorted(t, q + 5))); m = lambda c: float(np.nanmedian(d[c][s])); v = m("tas") * KT; h = d["alt"][s] + (d["tas"][s] * KT) ** 2 / (2 * G); ex = float(np.polyfit(d["t"][s], h, 1)[0]) * m("masse") / v
            rho = m("pression") * 2.08854 / (1716.49 * (m("temp") + 273.15) * 1.8); Q = .5 * rho * v * v * S; V.append(m("tas")); X.append(ex)
            print("  t %4.0f  ias %5.1f  tas %5.1f  alt %6.0f  couple %5.1f %%  np %5.0f  pas %4.1f  traction %5.0f  exces %+5.0f lb  trainee %5.0f  CL %.3f CD %.4f (cible %.4f)  debit %5.1f lb/h  itt %4.0f  rho %.6f  temp %.1f" % (q, m("ias"), m("tas"), m("alt"), m("couple") / 24.42, m("np"), m("pas"), m("traction"), ex, m("traction") - ex, m("masse") / Q, (m("traction") - ex) / Q, .0261 + .0506 * (m("masse") / Q) ** 2, m("debit"), m("itt"), rho, m("temp")))
        p = np.polyfit(V[1:], X[1:], 1); print("  vitesse propre d'equilibre estimee : %.0f kt" % (-p[1] / p[0]))
