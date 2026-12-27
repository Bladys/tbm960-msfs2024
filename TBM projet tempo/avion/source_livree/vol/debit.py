"""debit affiche et debit reel (baisse du carburant) par phase, contre le manuel. python debit.py <csv>"""
import os, sys; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "enregistreur")]
import analyse_sol as a, numpy as np
AL, A_, B_ = [0, 5000, 10000, 15000, 20000, 24000, 28000, 31000], [35.3, 30.6, 26.8, 23.3, 18.9, 15.4, 11.9, 9.6], [.532, .508, .488, .492, .5, .517, .54, .56]
for f in sys.argv[1:]:
    av, d = a.lit(f); print(os.path.basename(f))
    for n, i, j in a.morceaux(d):
        t = d["t"][i:j] - d["t"][i]
        if t[-1] < 5: continue
        m = t > .5 * t[-1]; q = d["carburant"][i:j]; c = float(np.nanmedian(d["couple"][i:j][m])) / 24.42; h = float(np.nanmedian(d["alt"][i:j][m])); v = -float(np.polyfit(t[m], q[m], 1)[0]) * 3600; o = (np.interp(h, AL, A_) + np.interp(h, AL, B_) * c) * 6.7
        print("  %-24s couple %5.1f %%  ng %5.1f  alt %6.0f  affiche %5.0f lb/h  reservoirs %5.0f lb/h  manuel %5.0f" % (n, c, float(np.nanmedian(d["ng"][i:j][m])), h, float(np.nanmedian(d["debit"][i:j][m])), v, o))
