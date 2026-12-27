import sys; sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, file_attente
import numpy as np, pieces_aile_equipement as E
from cotes_aile import PEAU
C = E.contour_mastic(); k = np.interp(C[:, 1], [-4, -1, 17, 21], [.6, 1, 1, .55]); H = .17 * k; e = np.linalg.norm(E.contour_mastic(H) - C, axis=1); H = H * np.minimum(1, .10 / np.maximum(e, 1e-6)); C1 = E.contour_mastic(H); X = PEAU.point(C); j = int(np.argmin(X[:, 2] + 100 * (C[:, 1] < 2)))
print("rang du bout", j, "sur", len(C))
for i in range(j - 14, j + 15): print(i, "x %.3f a %.3f" % (X[i, 0], X[i, 2]), "uv", np.round(C[i], 3), "H %.3f" % H[i], "e(H plein) %.3f" % e[i], "C1-C", np.round(C1[i] - C[i], 3))
