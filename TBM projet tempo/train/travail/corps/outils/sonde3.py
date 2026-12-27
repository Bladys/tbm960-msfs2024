# -*- coding: utf-8 -*-
"""Rayon de la surface moulee en fonction de l'angle, a quelques hauteurs."""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, pieces_train_corps as C
f = C.champ_corps(perce=False); S = np.arange(1.70, 2.6, .002)
for y in (19.6, 20.4, 21.0, 21.95, 22.9, 23.4):
    L = []
    for a in np.arange(-16, 1, 1.0):
        t = np.radians(a); P = np.stack([np.sin(t) * S, np.full(len(S), y), np.cos(t) * S], 1); d = f(P); k = np.argmax(d > 0); L.append("%.0f:%.3f" % (a, S[k]))
    print("SONDE", y, " ".join(L))
    print("SONDE    champ a r 1.82", " ".join("%.4f" % v for v in f(np.array([(np.sin(np.radians(a)) * 1.82, y, np.cos(np.radians(a)) * 1.82) for a in np.arange(-16, 1, 1.0)]))))
