import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(precision=3, suppress=True)
P = lit(A[0], "g", etiquettes=True); pose(P); N_ = {p["nom"]: p for p in P}
def raies(o, d, m=8.0, sauf=(), n=8):
    d = Vector(d).normalized(); r = []
    for p in P:
        if p["nom"] in sauf or p["nom"].startswith("ETIQ"): continue
        c = p["c"]; oo = np.array(o); e = oo + np.array(d) * m
        if (np.maximum(oo, e) < c.min(0) - .01).any() or (np.minimum(oo, e) > c.max(0) + .01).any(): continue
        s0 = Vector(o); s = 0
        for _ in range(12):
            h, nn, k, t = arbre(p).ray_cast(s0, d, m - s)
            if h is None: break
            s += t; r.append((round(s, 3), p["nom"], "avant" if nn.dot(d) < 0 else "dos", p["fin"][p["mat"][k]] if hasattr(p["mat"], "__len__") else "")); s0 = h + d * 1e-4; s += 1e-4
    return sorted(r)[:n]
print("=== col AR : faces de la porte derriere la patte (x du caisson, x du panneau exterieur)")
for y in (-22.0, -21.6, -21.2, -20.8, -20.4, -20.2):
    L = []
    for a in (-162.05, -161.8, -161.58, -161.3, -161.1):
        x = [None, None]
        for i, n in enumerate(("PORTE_JAMBE_CAISSON", "PORTE_JAMBE_PANNEAU")):
            h = arbre(N_[n]).ray_cast(Vector((81.2, y, a)), Vector((1, 0, 0)), 5)[0]; x[i] = None if h is None else round(h[0], 3)
        L.append(tuple(x))
    print("  y %.2f a -162.05..-161.10 :" % y, L)
print("=== bras de la ferrure : que touche le boulon (axe z,y) ; rayon vers -x puis +x depuis (79.5,-39.587,-158.18)")
for o in ((79.5, -39.587, -158.18), (79.5, -39.9, -158.4), (80.2, -40.2, -158.85)):
    print("  de", o, "vers -x", raies(o, (-1, 0, 0), 6, ("PORTE_FERRURE",))); print("      vers +x", raies(o, (1, 0, 0), 6, ("PORTE_FERRURE",))); print("      vers -a", raies(o, (0, 0, -1), 6, ("PORTE_FERRURE",))); print("      vers +a", raies(o, (0, 0, 1), 6, ("PORTE_FERRURE",)))
print("=== voisins les plus proches de la patte vissee de la ferrure (coque du bras, x < 80.5, y > -40.62)")
f = N_["PORTE_FERRURE"]; c = f["c"]; q = c[(c[:, 0] < 79.72) & (c[:, 1] > -40)]; r = []
for p in P:
    if p is f or p["nom"].startswith("ETIQ"): continue
    if (p["c"].max(0) < q.min(0) - 2).any() or (p["c"].min(0) > q.max(0) + 2).any(): continue
    d = [arbre(p).find_nearest(Vector(v)) for v in q]; k = int(np.argmin([z[3] for z in d])); r.append((round(d[k][3], 3), p["nom"], p["os"], np.round(d[k][0], 2).tolist()))
print("  boite", q.min(0), q.max(0)); [print("   ", x) for x in sorted(r)[:8]]
print("=== joint de l'aile et du bout d'aile, ruban noir : etendue"); j = N_["SAUMON_JOINTS"]; sh = coques(j["tri"], len(j["c"]))
for s in sorted(set(sh)): t = j["tri"][sh == s]; c = j["c"][np.unique(t)]; print("  coque", s, len(t), {j["fin"][m] for m in j["mat"][sh == s]}, c.min(0), c.max(0))
print("=== jonction, rayons verticaux du dessous vers le haut le long du joint, a = -163.8..-161.3")
for a in (-163.6, -163.0, -162.4, -161.8, -161.4):
    prec = None; L = []
    for x in np.arange(237.6, 239.9, .02):
        r = raies((x, -3, a), (0, 1, 0), 12, n=1); k = (r[0][1], r[0][2]) if r else ("CIEL", "")
        if k != prec: L.append("%.2f %s/%s" % (x, *k)); prec = k
    print("  a %.1f :" % a, " | ".join(L))
