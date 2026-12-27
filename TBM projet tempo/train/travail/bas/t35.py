import sys; sys.argv = ["x"]; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas")
from t31 import *
V = Vue("a08_f"); print("compas bas, pied : colonne -> X pour (s,w) = (-.3,.35), (0,.44), (.6,.35)")
def X(g, L, s, w, u):
    a, b = V.proj(g, [(-2, s, w), (2, s, w)], L); return -2 + 4 * (u - a[0]) / (b[0] - a[0])
for n, u in (("dehors droit haut", 273.8), ("dehors droit bas", 276.5), ("dedans droit", 387.3), ("dedans droit bas", 390.7), ("nez droit", 410.0), ("nez gauche", 748.2), ("dedans gauche", 771.7), ("dehors gauche bas", 879.6), ("dehors gauche haut", 885.2), ("mastic gauche", 889.0)):
    print("%-20s" % n, ["%.3f" % X("COMPAS_BAS", MB, s, w, u) for s, w in ((-.3, .35), (0, .44), (.6, .35))])
# hauteurs : lignes de l'image du pied droit (x = -1.55) et gauche -> v
for nom, x, L in (("pied droit", -1.55, [290, 374, 458, 487]), ("pied gauche", 1.55, [965, 1050, 1132, 1163])):
    for y in L:
        yy = (y - (0 if x < 0 else 665)) * 1.2624 / 2.948 + .55 * 938; p0 = V.proj("COMPAS_BAS", [(x, 0, 0)], MB)[0]; q = V.rayon("COMPAS_BAS", p0[0], yy, x, MB); d = V.rayon("COMPAS_BAS", p0[0] + 0, yy, x + .001, MB); r = (d - q) / .001; r = r[1:] / np.linalg.norm(r[1:]); print(nom, y, "ligne %.1f" % yy, "s a w=.42 : %.3f ; s a w=.445 : %.3f ; s a w=.30 : %.3f" % tuple(q[1] + r[0] / r[1] * (w - q[2]) for w in (.42, .445, .30)), "direction du regard (s,w)", r)
V = Vue("6prd11_f"); print("compas haut, 6prd11")
k = 760 / (.23 * 1172)
for n, u, v in (("haut du pied", 240, 1458), ("lentille bas", 240, 1482), ("dedans", 100, 1540), ("dehors", 383, 1600)):
    fx, fy = .62 * 1172 + u * 1.2624 / k, .30 * 938 + (v - 1330) * 1.2624 / k; print(n, "%.1f %.1f" % (fx, fy), "X=1.555 : s, w' sur le plan s = 0 :", end=" ")
    q = V.rayon("COMPAS_HAUT", fx, fy, 1.555, MH); d = V.rayon("COMPAS_HAUT", fx, fy, 1.556, MH); r = (d - q)[1:]; r /= np.linalg.norm(r); t = -q[1] / r[0]; print("w' %.3f (s=0) %.3f (s=-.3) %.3f (s=.3)" % tuple(-(q[2] + (t + a / r[0]) * r[1]) for a in (0, -.3, .3)), "X %.3f" % (lambda a, b: -2 + 4 * (fx - a[0]) / (b[0] - a[0]))(*V.proj("COMPAS_HAUT", [(-2, 0, -.5), (2, 0, -.5)], MH)))
