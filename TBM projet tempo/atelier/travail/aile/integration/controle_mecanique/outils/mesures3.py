import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(precision=3, suppress=True)
P = lit(A[0], "g"); pose(P); N_ = {p["nom"]: p for p in P}
print("=== toutes les vis : aire du fond de croix et part des flancs retournes (normale opposee au centre de l'empreinte)")
for p in P:
    fv = [i for i, f in enumerate(p["fin"]) if f == "fond_vis"]
    if not fv or "VIS" not in p["nom"]: continue
    q = np.isin(p["mat"], fv); n, a = normales(p["c"], p["tri"]); sh = coques(p["tri"], len(p["c"])); ret = 0; tot = 0; nb = 0
    for s in sorted(set(sh)):
        t = np.nonzero((sh == s) & q)[0]
        if len(t) < 6: continue
        nb += 1; c = p["c"][p["tri"][t]].mean(1); k = a[t] > 0
        # normale de la tete : moyenne des normales de la coque hors fond
        h = np.nonzero((sh == s) & ~q)[0]; w = (n[h] * a[h, None]).sum(0) if len(h) else (n[t] * a[t, None]).sum(0); w /= np.linalg.norm(w) + 1e-12; d = n[t] @ w
        flanc = np.abs(d) < .9; tot += a[t][flanc].sum() + a[t][~flanc & (d < 0)].sum(); ret += a[t][d < -.05].sum()
    print("  %-26s %3d vis avec empreinte, flancs %.4f in2, dont retournes %.4f" % (p["nom"], nb, tot, ret))
print("=== rivets du puits"); r = N_["PUITS_RIVETS"]; sh = coques(r["tri"], len(r["c"])); n, a = normales(r["c"], r["tri"]); mur = [N_[x] for x in ("AILE_LONGERON_AR", "PUITS_RAIDISSEURS", "PUITS_TRANCHEE", "PUITS_NERVURES", "PUITS_BOSSAGE")]; L = []
for s in sorted(set(sh)):
    t = sh == s; c = r["c"][np.unique(r["tri"][t])]; m = c.mean(0); w = (n[t] * a[t, None]).sum(0); w /= np.linalg.norm(w) + 1e-12
    d = min((arbre(q).find_nearest(Vector(m))[3], q["nom"], np.round(arbre(q).find_nearest(Vector(m))[1], 2).tolist()) for q in mur); L.append((s, m.round(2).tolist(), w.round(2).tolist(), d))
print("  total", len(L), "; tetes vers l'avant (+a)", sum(1 for x in L if x[2][2] > 0), "; vers l'arriere (-a)", sum(1 for x in L if x[2][2] < 0))
for x in L:
    if x[2][2] < 0: print("   retourne", x)
print("=== largeur du trait noir du joint aile / bout d'aile, vu de dessous et de dessus")
O, nn = G.plan_bout("saumon"); O, nn = np.asarray(O, float), np.asarray(nn, float); nn = nn / np.linalg.norm(nn); print("  plan", O.round(3), nn.round(3))
T_, I, L_, V, F = reunit(P); NN, _ = normales(V, F)
for face, sgn in (("dessous", 1), ("dessus", -1)):
    for a in (-145, -148, -151, -154, -157, -158.5, -159.3, -159.8, -160.4, -161.0, -161.3) + ((-163, -164.5) if sgn < 0 else ()):
        x0 = float(G.x_bout("saumon", np.array([a]), "b" if sgn > 0 else "h")[0]) if hasattr(G, "x_bout") else 238; R = []
        for u in np.arange(-.30, .30, .005):
            h, k, i, d = T_.ray_cast(Vector((x0 + u, -sgn * 20, a)), Vector((0, sgn, 0)), 60); R.append((u, P[I[i]]["nom"] if h is not None else "CIEL", (P[I[i]]["fin"][P[I[i]]["mat"][L_[i]]] if h is not None else ""), None if h is None else h[1]))
        S = []; prec = None
        for u, nom, fin, y in R:
            k = nom + ":" + str(fin)
            if k != prec: S.append([k, u, u]); prec = k
            S[-1][2] = u + .005
        print("  %s a %.1f : %s" % (face, a, " | ".join("%s %.3f" % (s[0], s[2] - s[1]) for s in S[1:-1]) or "aucun"))
print("=== AILERON_BANDE")
Q = lit(A[0], "d"); pose(Q); M = {p["nom"]: p for p in Q}; b = M["AILERON_BANDE"]; n, a = normales(b["c"], b["tri"]); print("  boite", b["c"].min(0), b["c"].max(0), "tri", len(b["tri"]), "somme n*a", (n * a[:, None]).sum(0).round(3)); vol = np.einsum("ij,ij->i", b["c"][b["tri"][:, 0]], np.cross(b["c"][b["tri"][:, 1]], b["c"][b["tri"][:, 2]])).sum() / 6; print("  volume signe", vol)
