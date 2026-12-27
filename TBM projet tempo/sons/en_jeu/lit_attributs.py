# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mesures"))
from bandes import lire
import numpy as np
N = [(3000, "repere"), (3200, "Panning -10000"), (3400, "Panning 10000"), (3600, "Panning -3000"), (3800, "PositionX -4"), (4000, "PositionX 4"), (4200, "cone avant, dehors 9400"), (4400, "cone avant, dehors 5000"),
     (4600, "noeud ROUE_GAUCHE"), (4800, "PositionY -4"), (5000, "volume 10"), (5200, "volume 1"), (5400, "volume 0.1"), (5600, "volume 0.01")]
for fic in sys.argv[1:]:
    fe, x = lire(fic); n = len(x); X = np.abs(np.fft.rfft(x * np.hanning(n)[:, None], axis=0)) * 4 / n; f = np.fft.rfftfreq(n, 1 / fe); print(os.path.basename(fic))
    r = None
    for h, t in N:
        k = (f > h * .9985 - 8) & (f < h * .9985 + 8); g = 20 * np.log10(X[k].max(axis=0) + 1e-9); r = g if r is None else r
        print("  %5d  %-26s gauche %6.1f  droite %6.1f   (au repere : %+5.1f %+5.1f)" % (h, t, g[0], g[1], g[0] - r[0], g[1] - r[1]))
