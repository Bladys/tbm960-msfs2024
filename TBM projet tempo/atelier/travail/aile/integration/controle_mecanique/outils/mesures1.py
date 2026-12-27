import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(precision=3, suppress=True)
P = lit(A[0], "g", etiquettes=True); pose(P); N_ = {p["nom"]: p for p in P}
def tir(noms, o, d, m=5.0):
    r = []
    for n in noms:
        h, nn, k, s = arbre(N_[n]).ray_cast(Vector(o), Vector(d).normalized(), m)
        if h is not None: r.append((round(s, 3), n, np.round(h, 3).tolist(), "face avant" if Vector(d).dot(nn) < 0 else "dos"))
    return sorted(r)
print("=== pied des cols de cygne : distance a la porte de jambe (vers +x)")
for nom in ("PORTE_COL_AR", "PORTE_COL_AV"):
    p = N_[nom]; c = p["c"]; q = c[c[:, 0] > c[:, 0].max() - .25]; print(nom, "pied : x max", c[:, 0].max(), "y", q[:, 1].min(), q[:, 1].max(), "a", q[:, 2].min(), q[:, 2].max())
    for y in np.linspace(q[:, 1].min() + .05, q[:, 1].max() - .05, 8):
        L = []
        for a in np.linspace(q[:, 2].min() + .06, q[:, 2].max() - .06, 5):
            h, nn, k, s = arbre(p).ray_cast(Vector((90, y, a)), Vector((-1, 0, 0)), 20)
            if h is None: L.append(None); continue
            g = tir(["PORTE_JAMBE_CAISSON", "PORTE_JAMBE_PANNEAU", "PORTE_JAMBE_DOUBLEUR"], (h[0] - .3, y, a), (1, 0, 0), 4); L.append((round(h[0], 3), round(g[0][2][0] - h[0], 3) if g else None))
        print("  y %.2f : (x de la face du pied, jeu jusqu'a la porte)" % y, L)
print("=== ferrure de la porte basse et fourche")
f, j = N_["PORTE_FERRURE"], N_["JAMBE_FOURCHE"]; sh = coques(f["tri"], len(f["c"]))
for s in sorted(set(sh)):
    t = f["tri"][sh == s]; c = f["c"][np.unique(t)]; n, a = normales(f["c"], t); d = [arbre(j).find_nearest(Vector(x)) for x in c]; k = int(np.argmin([z[3] for z in d])); fin = {f["fin"][m] for m in f["mat"][sh == s]}
    B = BVHTree.FromPolygons(f["c"].tolist(), t.tolist()); c2 = j["c"][((j["c"] > c.min(0) - .6) & (j["c"] < c.max(0) + .6)).all(1)]; m2 = min([B.find_nearest(Vector(x))[3] for x in c2] or [9])
    print("  coque %5d : %3d tri, boite %s .. %s, jeu a la fourche %.3f (sommets) %.3f (inverse) pres de %s ; %s ; croise %d" % (s, len(t), c.min(0), c.max(0), d[k][3], m2, c[k], fin, len(B.overlap(arbre(j)))))
print("=== attaches")
f = N_["PORTE_ATTACHES"]; sh = coques(f["tri"], len(f["c"]))
for s in sorted(set(sh)):
    t = f["tri"][sh == s]; c = f["c"][np.unique(t)]; d = [arbre(j).find_nearest(Vector(x)) for x in c]; k = int(np.argmin([z[3] for z in d])); fin = {f["fin"][m] for m in f["mat"][sh == s]}
    print("  coque %5d : %3d tri, boite %s .. %s, jeu a la fourche %.3f pres de %s ; %s" % (s, len(t), c.min(0), c.max(0), d[k][3], c[k], fin))
print("=== supports fixes des charnieres de porte : distance au voisin le plus proche de l'aile")
aile = [p for p in P if p["os"] == "AILE" and not p["nom"].startswith("PORTE_SUPPORT") and not p["nom"].startswith("ETIQ")]
for nom in ("PORTE_SUPPORT_AR", "PORTE_SUPPORT_AV"):
    f = N_[nom]; sh = coques(f["tri"], len(f["c"]))
    for s in sorted(set(sh)):
        t = f["tri"][sh == s]; c = f["c"][np.unique(t)]; B = BVHTree.FromPolygons(f["c"].tolist(), t.tolist()); best = (9, "")
        for q in aile:
            if (q["c"].max(0) < c.min(0) - .8).any() or (q["c"].min(0) > c.max(0) + .8).any(): continue
            d1 = min(arbre(q).find_nearest(Vector(x))[3] for x in c)
            if B.overlap(arbre(q)): d1 = 0
            if d1 < best[0]: best = (d1, q["nom"])
        print("  %s coque %4d : %3d tri boite %s .. %s ; le plus proche : %s a %.3f" % (nom, s, len(t), c.min(0), c.max(0), best[1], best[0]))
print("=== vis de porte basse : orientation des triangles par matiere")
f = N_["PORTE_BASSE_VIS"]; n, a = normales(f["c"], f["tri"])
for m in sorted(set(f["mat"])): q = f["mat"] == m; print("  ", f["fin"][m], "aire", a[q].sum(), "part tournee vers le dehors (nx>0)", a[q & (n[:, 0] > .3)].sum(), "vers le dedans (nx<0)", a[q & (n[:, 0] < -.3)].sum(), "tranches", a[q & (abs(n[:, 0]) <= .3)].sum())
