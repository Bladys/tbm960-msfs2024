import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(precision=3, suppress=True)
P = lit(A[0], "g", etiquettes=True); pose(P); N_ = {p["nom"]: p for p in P}
print("=== coupelles : vide reel sous la rondelle, mesure le long de sa normale")
for nom in ("SAUMON_VIS_COUPELLES", "SAUMON_VIS_JOINT"):
    p = N_[nom]; sh = coques(p["tri"], len(p["c"])); n, a = normales(p["c"], p["tri"]); sup = [N_[x] for x in ("SAUMON_WINGLET", "SAUMON_CADRE", "SAUMON_BORD", "AILE_EXTRADOS", "AILE_INTRADOS", "SAUMON_GLACE")]
    for s in sorted(set(sh)):
        t = sh == s
        if t.sum() < 30 or "fond_vis" in {p["fin"][z] for z in p["mat"][t]}: continue
        c = p["c"][np.unique(p["tri"][t])]; w = (n[t] * a[t, None]).sum(0); w /= np.linalg.norm(w); m = c.mean(0); r = np.linalg.norm(c - m, axis=1); b = c[r > r.max() * .93]; G_ = []; dess = []
        for v in b:
            h = [(arbre(q).ray_cast(Vector(v + .4 * w), Vector(-w), 1.2), q["nom"]) for q in sup]; h = [(x[0][3] - .4, x[1]) for x in h if x[0][0] is not None]
            if h: z = min(h); G_.append(z[0]); dess.append(z[1])
            else: G_.append(9.0); dess.append("vide")
        G_ = np.array(G_)
        if r.max() < .22: continue
        if G_.max() > .035 or len(set(dess)) > 1: print("  %s centre %s rayon %.3f : vide sous le bord %.3f a %.3f, pose sur %s" % (nom, m.round(2), r.max(), G_.min(), G_.max(), {k: dess.count(k) for k in set(dess)}))
print("=== vis du joint : distance du bord de la rondelle a la ligne de joint (negatif : la rondelle la couvre)")
print("=== bord haut de la porte basse vu du dehors : suite des pieces de y -39.6 a -41.6")
T, I, L_, V, F = reunit(P)
for a in (-168, -164, -160, -156, -153):
    S = []; prec = None
    for y in np.arange(-39.4, -41.8, -.01):
        h, k, i, t = T.ray_cast(Vector((95, y, a)), Vector((-1, 0, 0)), 60); q = "CIEL" if h is None else P[I[i]]["nom"] + ":" + str(P[I[i]]["fin"][P[I[i]]["mat"][L_[i]]])
        if q != prec: S.append([q, 0]); prec = q
        S[-1][1] += .01
    print("  a %d : %s" % (a, " | ".join("%s %.2f" % (x, y) for x, y in S)))
print("=== glace"); g = N_["SAUMON_GLACE"]; sh = coques(g["tri"], len(g["c"])); print("  coques", len(set(sh)), "tri", len(g["tri"]))
import collections
e = collections.Counter(tuple(sorted((t[i], t[(i + 1) % 3]))) for t in g["tri"].tolist() for i in range(3)); b = [k for k, v in e.items() if v == 1]; print("  aretes de bord", len(b))
if b:
    ad = collections.defaultdict(list)
    for x, y in b: ad[x].append(y); ad[y].append(x)
    vus = set()
    for d0 in list(ad):
        if d0 in vus: continue
        L = [d0]; vus.add(d0); cur = d0
        while True:
            q = [z for z in ad[cur] if z not in vus]
            if not q: break
            cur = q[0]; vus.add(cur); L.append(cur)
        C = g["c"][L]; d = np.roll(C, -1, 0) - C; d = d / (np.linalg.norm(d, axis=1)[:, None] + 1e-9); an = np.degrees(np.arccos(np.clip((d * np.roll(d, 1, 0)).sum(1), -1, 1))); k = int(np.argmax(an)); print("  boucle de", len(L), "sommets, angle max %.1f deg en %s, mediane %.1f" % (an.max(), C[k].round(2), np.median(an)))
c = N_["SAUMON_CADRE"]
print("=== lèvre de l'aile devant l'aileron, vue de dessus : largeur de la fente")
for x in (205, 212, 220, 228, 235):
    S = []; prec = None
    for a in np.arange(-161.5, -168.5, -.01):
        h, k, i, t = T.ray_cast(Vector((x, 30, a)), Vector((0, -1, 0)), 60); q = "CIEL" if h is None else P[I[i]]["nom"]
        if q != prec: S.append([q, 0, a]); prec = q
        S[-1][1] += .01
    print("  x %d : %s" % (x, " | ".join("%s %.2f (a %.2f)" % (u, v, w) for u, v, w in S[:7])))
