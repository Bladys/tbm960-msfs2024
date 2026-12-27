import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import mesure as M
    from mes17 import coupe
import numpy as np
np.set_printoptions(precision=2, suppress=True, linewidth=160)
P = {"lien 1, dessus du tube": {"874": (683, 183), "906": (747, 72.5), "865g": (674, 93)}, "lien 2, dessus": {"874": (820, 191), "906": (911, 81), "865g": (828, 116)},
     "lien 3, milieu": {"874": (503, 378), "906": (549, 316), "865g": (432, 318)}, "lien 3, bord interieur": {"874": (527, 385), "906": (589, 325), "865g": (469, 332)}}
for n, L in P.items():
    X, e = M.point(L); print("%-24s" % n, X, e)
    for a, b in (("874", "865g"), ("906", "865g"), ("874", "906")): print("      ", a, b, M.point({a: L[a], b: L[b]})[0])
# contour du bras superieur : point de depart, a la fourche avec l'arceau ; extremites avant du bras superieur
print("diametre au lien 1 (865g)", M.diametre("865g", (672, 93), (676, 168), M.point(P["lien 1, dessus du tube"])[0]))
