import sys
sys.path.insert(0, "refonte/atelier/commun"); import chemin
import numpy as np, cotes_aile as G
from cotes_aile import PEAU, uv, bord_ligne
for nm, f, face in (("AILERON_H", G.AILERON_H, "h"), ("AILERON_B0", G.AILERON_B0, "b"), ("LEVRE", G.LEVRE, "h")):
    for x0, x1, pas in ((239.0, 230.0, .6), (230.0, 200.6, 4.0)):
        B = bord_ligne(f, face, x0, x1, pas); print(nm, len(B))
        for a, b in zip(B[:-1], B[1:]):
            t = np.linspace(0, 1, 9)[:, None]; P = PEAU.point(a + t * (b - a)); e = P[:, 2] - f(P[:, 0]); print("  x %.2f -> %.2f  ecart max %.4f po  pas %.2f" % (P[0, 0], P[-1, 0], np.abs(e).max(), np.linalg.norm(P[-1] - P[0])), "  <<<" if np.abs(e).max() > .02 else "")
