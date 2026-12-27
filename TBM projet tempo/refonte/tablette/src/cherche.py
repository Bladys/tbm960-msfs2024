# -*- coding: utf-8 -*-
"""Essais au hasard de places pour la tablette, filtres puis notes. python cherche.py [nombre] [angle max aux rotules]"""
import sys, time, pickle, os
import numpy as np
import geo as G, cartes as C, place as P
O = P.O; NB = int(sys.argv[1]) if len(sys.argv) > 1 else 400000; AMAX = float(sys.argv[2]) if len(sys.argv) > 2 else 70.; t0 = time.time(); rng = np.random.default_rng(7)
# --- socles possibles
f = os.path.join(G.TRAV, "socles.pkl")
if not os.path.exists(f):
    L = []
    for z in np.arange(-3.60, -3.02, .008):
        for y in np.arange(.30, .64, .008):
            for rho in np.radians([60, 75, 90, 105, 120, 150, 0, 30]):
                r = P.pose_base(z, y, rho)
                if r is None: continue
                c, n, d, e0, e1, X = r; t = np.cross(n, d); a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
                b = np.vstack([c + s * .046 * d + .042 * (np.cos(a)[:, None] * d + np.sin(a)[:, None] * t) + .002 * n for s in (-1, 1)])      # bord des jupes, 4 mm de marge
                k = C.lit(P.K1, b - O); D = C.lit(P.D1, b - O); ok = (P.noms[np.maximum(k, 0)] == "VITRE_PILOTE") & (np.abs(D - np.linalg.norm(b - O, axis=1)) < .02)
                if ok.all() and max(-e0, e1) < 2.6: L.append((c, n, d, max(-e0, e1), z, y, np.degrees(rho)))
    pickle.dump(L, open(f, "wb"))
L = pickle.load(open(f, "rb")); BC, BN, BD, BE = [np.array([l[i] for l in L]) for i in range(4)]; J1 = BC + P.ROT1 * BN; print("%d socles possibles, z %.2f a %.2f, y %.2f a %.2f, %.0f s" % (len(L), BC[:, 2].min(), BC[:, 2].max(), BC[:, 1].min(), BC[:, 1].max(), time.time() - t0), flush=True); AJ = P.cKDTree(J1)
# --- poses
cap, tan = rng.uniform(-85, -15, NB), rng.uniform(-50, 5, NB); Ce = rng.uniform((.36, .24, -3.52), (.60, .56, -3.02), (NB, 3)); h, p = np.radians(cap), np.radians(tan)
g = np.c_[-np.sin(h) * np.cos(p), np.sin(p), np.cos(h) * np.cos(p)]; r = np.c_[-np.cos(h), 0 * h, -np.sin(h)]; u = np.cross(r, g); v = Ce - O; dist = np.linalg.norm(v, axis=1); ang = np.degrees(np.arccos(np.clip((v * g).sum(1) / dist, -1, 1))); q = (ang < 25) & (dist > .33) & (dist < .62); compte = [NB, q.sum()]
J2 = Ce + P.ROT2 * g; dj, _ = AJ.query(J2); q &= dj < P.BRAS + .003; compte.append(q.sum()); I = np.flatnonzero(q)
M = lambda i: np.stack([r[i], g[i], u[i]], 1)      # lignes : axes Blender X, Y, Z dans le repere des modeles
def points(i, S): return Ce[i][:, None] + np.einsum("pk,nkc->npc", S, M(i))
def garde(I, S, test, pas=4000): return np.concatenate([I[k:k + pas][test(points(I[k:k + pas], S))] for k in range(0, len(I), pas)]) if len(I) else I
coins = P.boite((-.130, .131), (-.0102, .006), (-.0957, .0957), (4, 2, 4)); I = garde(I, coins, lambda X: P.dedans(X, .006).all(1)); compte.append(len(I))
I = garde(I, P.MONT, lambda X: P.dedans(X, .004).all(1)); compte.append(len(I))
I = garde(I, P.MONT, lambda X: P.ARBRE.query(X.reshape(-1, 3), distance_upper_bound=.05)[0].reshape(X.shape[:2]).min(1) > .008); compte.append(len(I))
I = garde(I, P.MONT, lambda X: P.AY.query(X.reshape(-1, 3), distance_upper_bound=.05)[0].reshape(X.shape[:2]).min(1) > .020); compte.append(len(I)); print("restent :", compte, "%.0f s" % (time.time() - t0), flush=True)
Pp = O + P.DIR * np.minimum(P.LD, 9)[..., None]; PLANCHE = (Pp[..., 2] > -2.97) & (Pp[..., 1] < .47) & (Pp[..., 1] > .03) & (P.LD < 1.2); CMD = np.isin(P.LK, [i for i, n in enumerate(P.noms) if n.startswith("POSTE_") and "VOLANT" not in n and n != "POSTE_FIXES"]) & (P.LK >= 0); PFD = P.LK == np.flatnonzero(P.noms == "TBM960_ECRAN_G")[0]; VOL = np.isin(P.LK, np.flatnonzero(P.CIBLES["volant"]))
R = []; AV = P.DEHORS & (P.AZ > -45); COTE = P.DEHORS & (P.AZ <= -45); HAUT = P.DEHORS & (P.EL > -12)
for i in I:
    co = P.dist_corps(points(np.array([i]), P.MONT)[0])
    if min(co.values()) < .012 or co["tete"] < .16: continue
    k = np.array(AJ.query_ball_point(J2[i], P.BRAS + .0035)); w = J1[k]; b = J2[i] - w; l = np.linalg.norm(b, axis=1); s = np.abs(l - P.BRAS) < .0035; k, b = k[s], b[s] / l[s][:, None]
    if not len(k): continue
    a1, a2 = np.degrees(np.arccos((b * BN[k]).sum(1))), np.degrees(np.arccos(np.clip(b @ -g[i], -1, 1))); s = (a1 < AMAX) & (a2 < AMAX)
    if not s.any(): continue
    k, b, a1, a2 = k[s], b[s], a1[s], a2[s]; bon = []
    for m in range(len(k)):       # bras : points le long, dedans et a distance du verre ; pas dans la tablette
        X = J1[k[m]] + np.linspace(.0, P.BRAS, 9)[:, None] * b[m]; bon.append(P.ARBRE.query(X)[0].min() > .020 and P.dedans(X, .015).all())
    bon = np.array(bon)
    if not bon.any(): continue
    k, a1, a2 = k[bon], a1[bon], a2[bon]; m = int(np.argmin(a1 + a2 + 6 * BE[k])); kk = k[m]
    A = np.stack([r[i], g[i], u[i]]); ha, _ = P.cache([(Ce[i] + A.T @ np.array([.0005, .0004, .0005]), A, np.array([.1305, .0056, .0905])), (Ce[i] + A.T @ np.array([-.056, .0044, 0]), A, np.array([.0155, .0146, .0957])), (Ce[i] + A.T @ np.array([.056, .0044, 0]), A, np.array([.0155, .0146, .0957]))])
    e = P.boite((-.122, .122), (-.0051, -.005), (-.082, .082), (12, 2, 8)); vu = P.cone(e @ A + Ce[i] - O).mean(); pw = P.POIDS
    R.append((i, kk, a1[m], a2[m], ang[i], dist[i], vu, (pw * (ha & AV)).sum(), (pw * (ha & COTE)).sum(), (pw * (ha & HAUT)).sum(), (pw * (ha & PFD)).sum(), (pw * (ha & CMD)).sum(), (pw * (ha & PLANCHE)).sum(), (pw * (ha & VOL)).sum(), (pw * ha).sum(), min(co.values())))
R = np.array(R); print("%d places possibles, %.0f s" % (len(R), time.time() - t0))
if len(R):
    note = 1.0 * R[:, 7] + .5 * R[:, 8] + 3 * R[:, 9] + 20 * R[:, 10] + 5 * R[:, 11] + 1.5 * R[:, 12] + .5 * R[:, 13] + 3 * R[:, 4] - 220 * R[:, 6] + 3 * np.maximum(R[:, 2] - 50, 0) + 3 * np.maximum(R[:, 3] - 60, 0); o = np.argsort(note); pickle.dump(dict(R=R[o], note=note[o], C=Ce[R[o, 0].astype(int)], cap=cap[R[o, 0].astype(int)], tan=tan[R[o, 0].astype(int)], base=[L[int(k)] for k in R[o, 1]]), open(os.path.join(G.TRAV, "places.pkl"), "wb"))
    print("  note |  centre x y z          | cap  tang | angle  dist | rot1 rot2 | vu%  | cache : dehors av, cote, haut | PFD cmd planche volant | total | corps mm | socle z y rho ecart")
    vus = []
    for j in o:
        c = Ce[int(R[j, 0])]
        if any(np.linalg.norm(c - q) < .02 for q in vus): continue
        vus.append(c); x = R[j]; b = L[int(x[1])]; i = int(x[0]); print("%6.0f | %.3f %.3f %.3f | %5.1f %5.1f | %4.1f %.3f | %4.0f %4.0f | %4.0f | %5.0f %5.0f %5.0f | %4.1f %4.1f %5.0f %5.0f | %5.0f | %4.0f | %.2f %.2f %3.0f %.1f" % (note[j], *c, cap[i], tan[i], x[4], x[5], x[2], x[3], 100 * x[6], *x[7:10], *x[10:14], x[14], x[15] * 1000, b[4], b[5], b[6], b[3]))
        if len(vus) >= 24: break
