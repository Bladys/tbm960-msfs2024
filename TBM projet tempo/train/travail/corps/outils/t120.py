# -*- coding: utf-8 -*-
"""Eclairement le long de sections horizontales de la poche droite (A, R) et gauche (R, B) : d'abord sur le cylindre du fut (angle connu), puis sur la peau du gousset supposee a Z = .72."""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/outils")
import numpy as np, sept as S
from PIL import Image, ImageFilter
from t71 import VueF
S.CAMS = S.charge("sym")
def bil(G, p):
    x, y = p; i, j = int(np.floor(x)), int(np.floor(y)); a, b = x - i, y - j; return (G[j, i] * (1 - a) + G[j, i + 1] * a) * (1 - b) + (G[j + 1, i] * (1 - a) + G[j + 1, i + 1] * a) * b
for k, s in (("A", -1), ("R", -1), ("B", 1), ("R", 1)):
    G = np.asarray(VueF(k, 1.0).im.convert("L").filter(ImageFilter.GaussianBlur(1.0))).astype(float); print(k, "droit" if s < 0 else "gauche")
    for Y in (28.0, 27.5, 27.0, 26.5, 26.0, 25.6):
        a = " ".join("%3.0f" % bil(G, S.proj(k, (s * 1.84 * np.sin(np.radians(t)), Y, -1.84 * np.cos(np.radians(t))))[0]) for t in range(0, 121, 10))
        b = " ".join("%3.0f" % bil(G, S.proj(k, (s * x, Y, .72))[0]) for x in np.arange(1.9, 4.01, .1))
        print("  Y %.1f  phi 0..120 : %s   | |X| 1.9..4.0 : %s" % (Y, a, b))
