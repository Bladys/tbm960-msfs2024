import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(precision=3, suppress=True)
P = lit(A[0], "d"); pose(P); N_ = {p["nom"]: p for p in P}; b = N_["AILERON_BANDE"]; n, a = normales(b["c"], b["tri"]); B = arbre(b); mal = []
for i, t in enumerate(b["tri"]):
    if a[i] < 1e-6: continue
    m = b["c"][t].mean(0); d = Vector(n[i] + np.array([.0123, .0311, .0077])).normalized(); o = Vector(m + 1e-4 * n[i]); k = 0
    for _ in range(20):
        h = B.ray_cast(o, d, 100)
        if h[0] is None: break
        k += 1; o = h[0] + d * 1e-5
    if k % 2: mal.append(i)
print("triangles dont la normale regarde vers l'interieur :", len(mal), "aire", a[mal].sum() if mal else 0)
for i in mal[:20]: print("   ", b["c"][b["tri"][i]].round(3).tolist(), "n", n[i].round(2), "aire %.4f" % a[i], b["fin"][b["mat"][i]])
for nom in ("ROUEP_REPERE_PNEU", "SAUMON_VIS_JOINT", "SAUMON_VIS_COUPELLES", "AILERON_FIXATIONS", "TAB_FIXATIONS"):
    p = N_.get(nom)
    if p is None: continue
    sh = coques(p["tri"], len(p["c"])); sup = [q for q in P if q["nom"] in ("SAUMON_WINGLET", "SAUMON_BORD", "SAUMON_CADRE", "AILE_EXTRADOS", "AILE_INTRADOS", "ROUEP_PNEU", "ROUEP_JANTE_INT", "ROUEP_JANTE_EXT", "AILERON_CORPS_G", "AILERON_CORPS_D", "AILERON_CORPS", "TAB_CORPS")]
    print("===", nom, p["c"].min(0), p["c"].max(0))
    for s in sorted(set(sh)):
        t = sh == s; c = p["c"][np.unique(p["tri"][t])]; m = c.mean(0); r = min(((arbre(q).find_nearest(Vector(m))[3], q["nom"]) for q in sup)); q = N_[r[1]]; D = []
        for v in c:
            h, nn, k, d = arbre(q).find_nearest(Vector(v)); D.append(d if (Vector(v) - h).dot(nn) >= 0 else -d)
        nn_ = arbre(q).find_nearest(Vector(m))[1]; print("   %5d centre %s sur %-16s hauteur %.4f a %.4f ; %s" % (s, m.round(2), r[1], min(D), max(D), sorted({p["fin"][z] for z in p["mat"][t]})))
