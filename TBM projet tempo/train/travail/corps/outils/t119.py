# -*- coding: utf-8 -*-
"""Profil de gris en travers du bord du gousset droit : sur A en reculant sur le plan du dessous (Z depuis le bord avant), sur R en rentrant perpendiculairement au bord dans le plan XY."""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/outils")
import numpy as np, sept as S
from t71 import VueF
S.CAMS = S.charge("sym")
XG = lambda y: np.interp(y, (24.28, 24.47, 24.65, 24.85, 25.22, 25.67, 25.90, 26.16, 26.35), (2.00, 2.09, 2.24, 2.46, 2.93, 3.50, 3.80, 4.20, 4.72))
reel = lambda y: 21.79 + (y - 21.95) / .94
def bil(G, p):
    x, y = p; i, j = int(np.floor(x)), int(np.floor(y)); a, b = x - i, y - j; return (G[j, i] * (1 - a) + G[j, i + 1] * a) * (1 - b) + (G[j + 1, i] * (1 - a) + G[j + 1, i + 1] * a) * b
for k, s in (("A", -1), ("R", -1), ("R", 1)):
    G = np.asarray(VueF(k, 1.0).im.convert("L")).astype(float); print(k, "droit" if s < 0 else "gauche")
    for yk in (24.9, 25.2, 25.5, 25.8):
        x = XG(yk); dx = (XG(yk + .05) - XG(yk - .05)) / .1; t = np.array([dx, 1 / .94]); t = t / np.linalg.norm(t); n = (-t[1], t[0]); FG = np.interp(yk, (25.0, 28.6), (.56, 3.98)); L = []
        for d in np.arange(-.15, 1.5 if k == "A" else .95, .05):
            P = (s * x, reel(yk), FG - d) if k == "A" else (s * (x + n[0] * d), reel(yk) + n[1] * d, .3); L.append("%.2f:%3.0f" % (d, bil(G, S.proj(k, P)[0])))
        print("  y %.1f |X| %.2f  " % (yk, x) + " ".join(L))
