# distance de la plaque interieure et de la lame a la peau de la porte, charniere arriere
import sys, math
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src")
import numpy as np
import pieces_train_trappes as P
import cotes_train as K
from peau_ventre import y_peau
print("CH", P.CH, "A9", P.A9, "PLI", P.PLI, "xch", [round(P.xch(a), 3) for a in (-82, -84, -86)])
for c in (1, -1):
    a0, l = P.CH[2][0], P.CH[2][0] - P.CH[2][1]
    for x in (.21, .5, .78, .935, 1.03, 1.14, 1.22):
        t = []
        for y in (.03, -.09, -1.0, -2.0, .22 - l, -l + .15, -l - .03, -l - .18):
            for z in (.128,):
                h = P.K._pt(P.cadre(c, a0, "UDV"), np.array([x, y, z])) if hasattr(P.K, "_pt") else (P.cadre(c, a0, "UDV") @ np.array([x, y, z, 1.0]))[:3]
                u = P.xch(h[2]) - c * h[0]; v = h[1] - y_peau(h[0], h[2]); t.append("a%.2f u%.3f v%+.3f" % (h[2], u, v))
        print(c, "x", x, " | ".join(t))
    print("l", l)
