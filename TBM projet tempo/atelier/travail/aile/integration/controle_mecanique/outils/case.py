import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; P = lit(A[0], "g"); pose(P); N_ = {p["nom"]: p for p in P}; T, I, L_, V, F = reunit(P)
print("=== case x 196.2-200 : ce qu'on voit du dessous de la peau d'extrados, depart 0.7 in sous elle (D doublure, X dos de la peau, . autre)")
for a in np.arange(-160.0, -170.6, -.5):
    l = ""
    for x in np.arange(196.0, 200.6, .1):
        y = float(np.ravel(G.y_haut(x, np.array([a])))[0]) - .7; h, n, i, d = T.ray_cast(Vector((x, y, a)), Vector((0, 1, 0)), 3); l += "-" if h is None else {"AILE_DOUBLURE_HAUTE": "D", "AILE_EXTRADOS": "X" if n.y > 0 else "x"}.get(P[I[i]]["nom"], ".")
    print("  a %.1f %s" % (a, l))
print("=== logement du spoiler, meme regard de l'avant a 20 deg sous la plaque levee de 15 : a et y du dos de AILE_LOGEMENT"); pose(P, aileron=15); T, I, L_, V, F = reunit(P); N, _ = normales(V, F); d = Vector((-.1, -.33, -.94)).normalized()
for x in (152, 156, 162, 168, 174, 180, 186, 192, 195):
    R = []
    for s in np.arange(-.2, 1.6, .02):
        yh = float(np.ravel(G.y_haut(x, np.array([-165.5])))[0]); o = Vector((x, yh + s, -165.5)) - d * 60; h, n, i, t = T.ray_cast(o, d, 200)
        if h is not None and P[I[i]]["nom"] == "AILE_LOGEMENT" and n.dot(d) > 0: R.append((h.y, h.z))
    print("  x %d : %s" % (x, "non vu" if not R else "%.2f in de haut, y %.2f a %.2f, a %.2f a %.2f" % (.02 * len(R), min(r[0] for r in R), max(r[0] for r in R), min(r[1] for r in R), max(r[1] for r in R))))
