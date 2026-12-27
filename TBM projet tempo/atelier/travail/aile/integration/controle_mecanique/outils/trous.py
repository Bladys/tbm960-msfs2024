import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]
P = lit(A[0], "g"); pose(P); N_ = {p["nom"]: p for p in P}
for nom, xr in (("AILE_NERVURE_E", (195.0, 197.2)), ("AILE_PAROI_E", (199.0, 201.2))):
    r = arbre(N_[nom]); g = N_["COMMANDE_PASSE_CABLES"]; sh = coques(g["tri"], len(g["c"]))
    for s in sorted(set(sh)):
        c = g["c"][np.unique(g["tri"][sh == s])]
        if c[:, 0].max() < xr[0] or c[:, 0].min() > xr[1]: continue
        lo, hi = c.min(0), c.max(0); m = (lo + hi) / 2; print(nom, "passe-fil", s, "boite", lo.round(3), hi.round(3)); W, H = 31, 21
        for j in range(H):
            y = hi[1] + .12 - (hi[1] - lo[1] + .24) * j / (H - 1); l = ""
            for i in range(W):
                a = lo[2] - .12 + (hi[2] - lo[2] + .24) * i / (W - 1); h = r.ray_cast(Vector((xr[0], y, a)), Vector((1, 0, 0)), xr[1] - xr[0])[0]; b = BVHTree.FromPolygons(g["c"].tolist(), g["tri"][sh == s].tolist()).ray_cast(Vector((xr[0], y, a)), Vector((1, 0, 0)), xr[1] - xr[0])[0]; l += ("#" if h is not None else ".") if b is None else ("@" if h is not None else "o")
            print("   ", l)
print("# tole de la nervure ; . trou ; o passe-fil seul ; @ les deux")
