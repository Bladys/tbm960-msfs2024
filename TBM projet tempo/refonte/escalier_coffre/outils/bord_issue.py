"""bord_issue.py : contour de l'issue et de sa garniture dans la carte (u, a), pour savoir ou la garniture deborde."""
import sys; sys.path[:0] = [sys.argv[sys.argv.index("--") + 1], sys.argv[sys.argv.index("--") + 1] + "/.."]
import numpy as np, pieces_fus_vitrage as V, cotes_fuselage as F, tolerie as T
c = T.serre(F.contour("issue")[1], .2, .2); print("ISSUE u %.2f a %.2f ; a %.2f a %.2f" % (c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max())); yt = V._tablette(); a0, a1 = V.A_GARNI; print("GARNITURE haut", V.HAUT_GARNI, "a", a0, a1, "bas", [round(float(V._u_y(yt + .13, a, -2.67)), 2) for a in (a0, a1)], "A_P", V.A_P)
for u in (-27, -26.5, -26, -25, -23, -20, -15, -10, -6, -5): q = c[np.abs(c[:, 0] - u) < .15]; print(u, "a issue", [round(float(x), 2) for x in (q[:, 1].min(), q[:, 1].max())] if len(q) else None)
