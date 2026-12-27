# -*- coding: utf-8 -*-
"""dernier atterrissage d'un vol enregistre : une ligne toutes les <pas> secondes ; python pose_utilisateur.py <csv> [pas]"""
import sys; sys.path.insert(0, __file__.replace("\\", "/").rsplit("/", 1)[0]); import analyse_vol as a, numpy as np
av, D = a.lit(sys.argv[1]); t = D["t"]; pas = float(sys.argv[2]) if len(sys.argv) > 2 else 2.; K = "ias_kt vsol_kt tangage_deg roulis_deg g couple_ftlb traction_lb ax_fps2 az_fps2 manche_y palonnier roue_av_deg frein_g frein_d cap_deg r_dps enfoncement_g enfoncement_d enfoncement_av".split()
s = D["au_sol"]; v = np.nonzero(s < .5)[0]; j = v[-1] + 1; print("toucher a t = %.1f s, total %.1f s" % (t[j], t[-1])); print("%6s" % "t" + "".join("%9s" % k[:8] for k in K))
for x in np.arange(t[j], t[-1] + pas, pas):
    i = min(int(np.searchsorted(t, x)), len(t) - 1); print("%6.1f" % t[i] + "".join("%9.4g" % D[k][i] for k in K))
