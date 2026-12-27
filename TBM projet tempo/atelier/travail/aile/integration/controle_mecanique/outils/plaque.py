import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]
for cote in ("g", "d"):
    P = lit(A[0], cote); N_ = {p["nom"]: p for p in P}
    for al in (0, -20, 4.5):
        pose(P, aileron=al); R = []
        for x in np.arange(150, 196, 5.0):
            pl = N_["SPOILER_PLAQUE"]["c"]; jn = N_["SPOILER_JOINT_NOIR"]["c"]
            def haut(nom, a, x=x):
                h = arbre(N_[nom]).ray_cast(Vector((x, 40, a)), Vector((0, -1, 0)), 80)[0]; return None if h is None else h.y - float(np.ravel(G.y_haut(x, np.array([a])))[0])
            G_ = [(a, haut("SPOILER_PLAQUE", a), haut("SPOILER_JOINT_NOIR", a)) for a in np.arange(-164, -171, -.01)]; p = [g for g in G_ if g[1] is not None]; j = [g for g in G_ if g[2] is not None]
            hors = [g for g in j if g[1] is None]; R.append((x, round(p[-1][0], 2), round(p[-1][1], 3), round(j[-1][0], 2) if j else None, round(max(g[2] for g in j), 3) if j else None, round(len(hors) * .01, 2), round(max([g[2] for g in hors] or [0]), 3)))
        print("%s aileron %5.1f : x, bord arriere de la plaque a, sa hauteur sur la peau, bord arriere du joint a, hauteur max du joint, largeur de joint qui depasse derriere la plaque, sa hauteur" % (cote, al)); print("   ", R[::2])
