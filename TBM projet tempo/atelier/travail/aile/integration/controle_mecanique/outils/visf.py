import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(precision=3, suppress=True)
P = lit(A[0], "g"); pose(P); N_ = {p["nom"]: p for p in P}
f = N_["PORTE_BASSE_VIS"]; sh = coques(f["tri"], len(f["c"])); n, a = normales(f["c"], f["tri"])
print("coques", {int(s): (int((sh == s).sum()), sorted({f["fin"][m] for m in f["mat"][sh == s]})) for s in sorted(set(sh))[:12]}, len(set(sh)))
s0 = sorted(set(sh))[0]; c0 = f["c"][np.unique(f["tri"][sh == s0])].mean(0)
near = [i for i in range(len(f["tri"])) if np.linalg.norm(f["c"][f["tri"][i]].mean(0) - c0) < .25]
for i in near: print("  ", f["fin"][f["mat"][i]], "n", n[i].round(2), "aire %.4f" % a[i], "c", (f["c"][f["tri"][i]].mean(0) - c0).round(3))
r = N_["PUITS_RIVETS"]; sh = coques(r["tri"], len(r["c"])); n, a = normales(r["c"], r["tri"]); print("=== rivets : somme des normales, par coque proche de (53.7,-21.8,-166.7)")
tous = [p for p in P if p["nom"] in ("AILE_LONGERON_AR", "PUITS_RAIDISSEURS", "PUITS_TRANCHEE", "PUITS_NERVURES", "PUITS_BOSSAGE")]
for s in sorted(set(sh)):
    t = sh == s; c = r["c"][np.unique(r["tri"][t])]; m = c.mean(0); w = (n[t] * a[t, None]).sum(0) / a[t].sum(); d = min((arbre(q).find_nearest(Vector(v))[3], q["nom"]) for q in tous for v in c); vol = 0
    ds = [min(arbre(q).find_nearest(Vector(v))[3] for q in tous) for v in c]
    if np.linalg.norm(m - (53.7, -19, -166.7)) < 4.5 or min(ds) > .015: print("  rivet %5d centre %s normale moyenne %s, plus proche paroi %.3f (%s), plus loin %.3f, tri %d" % (s, m.round(2), w.round(2), d[0], d[1], max(ds), t.sum()))
