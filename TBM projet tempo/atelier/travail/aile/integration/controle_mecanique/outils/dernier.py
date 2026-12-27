import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(precision=3, suppress=True)
for cote in ("g", "d"):
    P = lit(A[0], cote); pose(P); N_ = {p["nom"]: p for p in P}; sg = 1 if cote == "g" else -1
    print("=== cote", cote, ": fixations a plat, part du dessus de chaque disque recouverte par une autre piece")
    for nom in ("TAB_FIXATIONS", "AILERON_FIXATIONS"):
        if nom not in N_: print("  absent", nom); continue
        p = N_[nom]; sh = coques(p["tri"], len(p["c"])); n, a = normales(p["c"], p["tri"]); autres = [q for q in P if q["nom"] in ("TAB_CORPS", "AILERON_CORPS_G", "AILERON_CORPS_D", "AILERON_CORPS", "TAB_JOINT", "AILERON_CHARNIERE", "TAB_CHARNIERE")]
        for s in sorted(set(sh)):
            t = sh == s; c = p["c"][np.unique(p["tri"][t])]; m = c.mean(0); w = np.array([0, 1.0, 0]); r = np.linalg.norm((c - m)[:, [0, 2]], axis=1).max(); h_ = []; k = 0; cv = 0; qui = {}
            for u in np.linspace(-1, 1, 25):
                for v in np.linspace(-1, 1, 25):
                    if u * u + v * v > .96: continue
                    o = Vector((m[0] + u * r, m[1] + 1, m[2] + v * r)); d = Vector((0, -1, 0)); x = arbre(p).ray_cast(o, d, 3)[0]
                    if x is None: continue
                    k += 1; y = [(arbre(q).ray_cast(o, d, 3)[0], q["nom"]) for q in autres]; y = [(z[0].y, z[1]) for z in y if z[0] is not None]
                    if y:
                        z = max(y); h_.append(x.y - z[0])
                        if z[0] > x.y: cv += 1; qui[z[1]] = qui.get(z[1], 0) + 1
            print("  %s (%.2f, %.2f, %.2f) rayon %.3f : recouvert a %.0f %% %s ; saillie %.4f a %.4f in" % (nom, *m, r, 100 * cv / max(k, 1), qui, min(h_) if h_ else 0, max(h_) if h_ else 0))
P = lit(A[0], "g"); pose(P); N_ = {p["nom"]: p for p in P}
print("=== SPOILER_JOINT_NOIR au repos : ce qu'il y a juste au-dessus de chaque sommet")
j = N_["SPOILER_JOINT_NOIR"]; R = {}; lib = []
for v in j["c"]:
    x = [(arbre(q).ray_cast(Vector(v) + Vector((0, .002, 0)), Vector((0, 1, 0)), 6), q["nom"]) for q in P if q["nom"] in ("SPOILER_PLAQUE", "AILE_EXTRADOS", "AILE_LEVRE_SPOILER", "SPOILER_LANGUETTE")]; x = [(z[0][3], z[1]) for z in x if z[0][0] is not None]; q = min(x)[1] if x else "rien"; R[q] = R.get(q, 0) + 1
    if q == "rien": lib.append(v)
print("  ", R)
if lib:
    lib = np.array(lib); e = np.array([v[1] - float(np.ravel(G.y_haut(v[0], np.array([v[2]])))[0]) for v in lib]); print("   sommets sans rien au-dessus : %d, boite" % len(lib), lib.min(0).round(2), lib.max(0).round(2), "hauteur sur la peau theorique %.3f a %.3f" % (e.min(), e.max())); k = np.argsort(-e)[:6]; print("   les plus hauts :", [(lib[i].round(2).tolist(), round(float(e[i]), 3)) for i in k])
print("=== caisson et panneau de la porte basse : aire a moins de .2 mm, faces subdivisees, faces quasi paralleles, et part vue du dehors")
c = N_["PORTE_BASSE_CAISSON"]; q = N_["PORTE_BASSE_PANNEAU"]; nc, ac = normales(c["c"], c["tri"]); B = arbre(q); T, I, L_, V, F = reunit(P); rng = np.random.default_rng(1); n = int(ac.sum() / .0008); i = rng.choice(len(ac), n, p=ac / ac.sum()); u = rng.random((n, 2)); u[u.sum(1) > 1] = 1 - u[u.sum(1) > 1]; X = c["c"][c["tri"][i]]; pt = X[:, 0] + u[:, :1] * (X[:, 1] - X[:, 0]) + u[:, 1:] * (X[:, 2] - X[:, 0]); w = ac.sum() / n; s = vu = 0; m = []
D = [Vector(d).normalized() for d in ((-1, 0, 0), (-1, .3, .3), (-1, -.3, .3), (-1, .3, -.3), (-1, -.3, -.3), (-.5, -.5, .7), (-.5, -.5, -.7), (-.5, .5, .7), (-.5, .5, -.7))]
for k in range(n):
    h = B.find_nearest(Vector(pt[k]))
    if h[0] is None or h[3] > .0079 or abs(Vector(nc[i[k]]).dot(h[1])) < .9: continue
    s += 1; m.append(pt[k])
    for d in D:
        if Vector(nc[i[k]]).dot(d) > .1 and T.ray_cast(Vector(pt[k]) + d * .012, d, 300)[0] is None: vu += 1; break
m = np.array(m); print("  %.2f in2 dont %.2f vus du dehors ; boite %s %s ; %d points" % (s * w, vu * w, m.min(0).round(2), m.max(0).round(2), n))
