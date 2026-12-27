import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(precision=3, suppress=True)
P = lit(A[0], "g", avion=os.path.join(chemin.DOSSIER, "references", "avion.blend")); pose(P); N_ = {p["nom"]: p for p in P}; T, I, L, V, F = reunit(P); N, AR = normales(V, F)
n = 500; k = np.arange(n) + .5; ph = np.arccos(1 - 2 * k / n); th = np.pi * (1 + 5 ** .5) * k; DIR = np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], 1); rng = np.random.default_rng(1)
def vue(nom, boite=None, dens=60, haut=.004):
    p = N_[nom]; nn, a = normales(p["c"], p["tri"]); R = {}
    for i, t in enumerate(p["tri"]):
        c = p["c"][t]; m = max(1, int(a[i] * dens)) if a[i] * dens > 1 else int(rng.random() < a[i] * dens)
        for _ in range(m):
            u = rng.random(2); u = 1 - u if u.sum() > 1 else u; x = c[0] + u[0] * (c[1] - c[0]) + u[1] * (c[2] - c[0])
            if boite and ((x < boite[0]).any() or (x > boite[1]).any()): continue
            o = Vector(x + haut * nn[i]); f = 0; b = None
            for d in DIR:
                if d @ nn[i] < .08: continue
                if T.ray_cast(o, Vector(d), 500)[0] is None: f += 1; b = d if b is None else b
            if f: R.setdefault(p["fin"][p["mat"][i]], []).append((max(a[i] / m, 1 / dens) if a[i] * dens > 1 else 1 / dens, f / n, x, b))
    return R
W = ((38, -30, -168), (92, -8, -140))
for nom, b in (("AILE_LONGERON_AR", W), ("AILE_LONGERON_SEMELLES", W), ("AILE_BORD_TRAIN", W), ("COMMANDE_EQUERRES", None), ("COMMANDE_POULIES", None)):
    if nom not in N_: print(nom, "absent"); continue
    R = vue(nom, b, 60 if nom.startswith("AILE") else 200); print(nom, "finitions", N_[nom]["fin"])
    for f, L_ in R.items():
        X = np.array([l[2] for l in L_]); w = max(L_, key=lambda l: l[1]); print("   %-18s aire vue du dehors %.2f in2 (%d points), boite %s .. %s ; le plus vu %.0f %% en %s depuis %s" % (f, sum(l[0] for l in L_), len(L_), X.min(0).round(2), X.max(0).round(2), 100 * w[1], w[2].round(2), w[3].round(2)))
    if not R: print("   jamais vu du dehors")
print("=== longeron et tranchee autour de (63.4,-21.2,-166.4) : rayon depuis l'avant")
for x in (60.5, 61.5, 62.5, 63.5, 64.5, 65.5):
    Lg = []; prec = None
    for y in np.arange(-22.2, -19.5, .02):
        h, _, i, d = T.ray_cast(Vector((x, y, -164.6)), Vector((0, 0, -1)), 4); q = "rien" if h is None else P[I[i]]["nom"] + ":" + P[I[i]]["fin"][P[I[i]]["mat"][L[i]]] + " %.2f" % h[2]
        k = q.split(" ")[0]
        if k != prec: Lg.append("%.2f %s" % (y, q)); prec = k
    print("  x %.1f :" % x, " | ".join(Lg))
