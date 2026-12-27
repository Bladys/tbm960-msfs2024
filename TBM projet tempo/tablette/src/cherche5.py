# -*- coding: utf-8 -*-
"""Recherche fine, 4e passe : rien de la planche ne doit etre cache, bord gauche compris (x < 0,546 : ICE LIGHT, AUTO...). Suite de la 3e passe (part des places deja trouvees, moitie de l'ecran au moins dans la vue de base) : la tablette doit se voir au mieux dans la vue de base sans rien cacher de la planche. Butee des rotules 78 degres (mesuree sur le support)."""
import sys, time, pickle, os
import numpy as np
import geo as G, cartes as C, place as P
O = P.O; t0 = time.time(); rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 3); AMAX = 78.
L = pickle.load(open(os.path.join(G.TRAV, "socles.pkl"), "rb")); BC, BN, BD, BE = [np.array([l[i] for l in L]) for i in range(4)]; J1 = BC + P.ROT1 * BN; AJ = P.cKDTree(J1)
AZ, EL = np.meshgrid(np.arange(-110, 25, .8), np.arange(-60, 40, .8)); DIR = np.stack([-np.sin(np.radians(AZ)) * np.cos(np.radians(EL)), np.sin(np.radians(EL)), np.cos(np.radians(AZ)) * np.cos(np.radians(EL))], -1); PW = np.cos(np.radians(EL)) * .64; LK, LD = C.lit(P.K0, DIR), C.lit(P.D0, DIR); DEH = (LK < 0) | (LD > 2.2); P.DIR, P.AZ = DIR, AZ
Pp = O + DIR * np.minimum(LD, 9)[..., None]; PL = (Pp[..., 2] > -2.97) & (Pp[..., 1] < .47) & (Pp[..., 1] > .03) & (LD < 1.2); COL = PL & (Pp[..., 0] > .455); CMD = np.isin(LK, [i for i, n in enumerate(P.noms) if n.startswith("POSTE_") and "VOLANT" not in n and n != "POSTE_FIXES"]) & (LK >= 0); PFD = LK == np.flatnonzero(P.noms == "TBM960_ECRAN_G")[0]; VOL = np.isin(LK, np.flatnonzero(P.CIBLES["volant"])); HAUT = DEH & (EL > -12); ETI = np.isin(LK, [i for i, n in enumerate(P.mats) if "ETIQUETTE" in n]) & (LK >= 0) & (Pp[..., 0] < .47) & PL
PAN = (AZ > -17.3) & (EL < -13.5) & (EL > -33); print('planche : %.0f deg2' % (PAN * PW).sum(), flush=True)
coins = P.boite((-.130, .131), (-.0102, .006), (-.0957, .0957), (4, 2, 4)); ecr = P.boite((-.122, .122), (-.0051, -.005), (-.082, .082), (12, 2, 8)); R = []


def essaie(cap, tan, Ce, garde=9e9):
    """filtre un paquet de poses ; ajoute les bonnes a R"""
    h, p = np.radians(cap), np.radians(tan); g = np.c_[-np.sin(h) * np.cos(p), np.sin(p), np.cos(h) * np.cos(p)]; r = np.c_[-np.cos(h), 0 * h, -np.sin(h)]; u = np.cross(r, g); v = Ce - O; dist = np.linalg.norm(v, axis=1); ang = np.degrees(np.arccos(np.clip((v * g).sum(1) / dist, -1, 1))); J2 = Ce + P.ROT2 * g
    q = (ang < 25) & (dist > .33) & (dist < .55); I = np.flatnonzero(q); dj, _ = AJ.query(J2[I]); I = I[dj < P.BRAS + .003]; M = lambda i: np.stack([r[i], g[i], u[i]], 1); pts = lambda i, S: Ce[i][:, None] + np.einsum("pk,nkc->npc", S, M(i))
    if not len(I): return
    I = I[P.dedans(pts(I, coins), .006).all(1)]
    if not len(I): return
    X = pts(I, ecr) - O; vu = np.array([P.cone(x).mean() for x in X]); I, vu = I[vu > .15], vu[vu > .15]
    if not len(I): return
    k = P.dedans(pts(I, P.MONT), .004).all(1); I, vu = I[k], vu[k]
    if not len(I): return
    X = pts(I, P.MONT); a = P.ARBRE.query(X.reshape(-1, 3), distance_upper_bound=.05)[0].reshape(X.shape[:2]).min(1); b = P.AY.query(X.reshape(-1, 3), distance_upper_bound=.05)[0].reshape(X.shape[:2]).min(1); k = (a > .008) & (b > .022); I, vu, a, b = I[k], vu[k], a[k], b[k]
    for i, vi, ai, bi in zip(I, vu, a, b):
        A = np.stack([r[i], g[i], u[i]]); ha, _ = P.cache([(Ce[i] + A.T @ np.array([.0005, .0004, .0005]), A, np.array([.1305, .0056, .0905])), (Ce[i] + A.T @ np.array([-.056, .0044, 0]), A, np.array([.0155, .0146, .0957])), (Ce[i] + A.T @ np.array([.056, .0044, 0]), A, np.array([.0155, .0146, .0957]))]); s = lambda Q: float((PW * (ha & Q)).sum())
        if s(PFD) > 0 or s(CMD) > .5 or s(PAN) > .01 or s(HAUT) > 6 or s(VOL) > 14: continue
        co = P.dist_corps(pts(np.array([i]), P.MONT)[0])
        if min(co.values()) < .012 or co["tete"] < .16: continue
        k = np.array(AJ.query_ball_point(J2[i], P.BRAS + .0035)); d = J2[i] - J1[k]; l = np.linalg.norm(d, axis=1); q = np.abs(l - P.BRAS) < .0035; k, d = k[q], d[q] / l[q][:, None]
        if not len(k): continue
        a1, a2 = np.degrees(np.arccos((d * BN[k]).sum(1))), np.degrees(np.arccos(np.clip(d @ -g[i], -1, 1))); q = (a1 < AMAX) & (a2 < AMAX); k, d, a1, a2 = k[q], d[q], a1[q], a2[q]; bon = np.array([P.ARBRE.query(J1[m] + np.linspace(0, P.BRAS, 9)[:, None] * e)[0].min() > .020 and P.dedans(J1[m] + np.linspace(0, P.BRAS, 9)[:, None] * e, .015).all() for m, e in zip(k, d)], bool)
        if not len(k) or not bon.any(): continue
        k, a1, a2 = k[bon], a1[bon], a2[bon]; m = int(np.argmin(np.maximum(a1, a2) + .3 * (a1 + a2) + 6 * BE[k])); note = -500 * min(vi, .62) + .30 * s(DEH) + 6 * s(HAUT) + .3 * s(PL) + 4 * s(VOL) + 4 * ang[i] + 2 * max(0, 70 - 1000 * min(co.values())) + 4 * max(a1[m] - 70, 0) + 4 * max(a2[m] - 70, 0) + 200 * max(0, .38 - dist[i]); R.append((note, cap[i], tan[i], *Ce[i], ang[i], dist[i], vi, s(DEH), s(HAUT), s(PL), s(COL), s(CMD), s(VOL), a1[m], a2[m], k[m], ai * 1000, bi * 1000, min(co.values()) * 1000))


lim = float(sys.argv[2]) if len(sys.argv) > 2 else 95
R3 = pickle.load(open(os.path.join(G.TRAV, "places4_5.pkl" if os.path.exists(os.path.join(G.TRAV, "places4_5.pkl")) else "places3_11.pkl"), "rb")); g1 = pickle.load(open(os.path.join(G.TRAV, "places.pkl"), "rb")); q = (g1["R"][:, 6] > .24) & (g1["R"][:, 10] == 0) & (g1["R"][:, 11] < 1)
S0 = np.r_[np.c_[g1["cap"], g1["tan"], g1["C"]][q], np.array([r[1:6] for r in R3[:400:2]])]; S0 = np.r_[S0, S0 + np.array([-4, 0, .012, 0, -.014]), S0 + np.array([-8, 0, .015, .005, -.025])]; print(len(S0), "departs", flush=True); S0 = S0[rng.permutation(len(S0))]
for b in np.array_split(S0, 6):
    if time.time() - t0 < lim * .4: b = np.r_[b, b + rng.normal(size=b.shape) * np.array([4, 4, .008, .010, .012])]; essaie(b[:, 0], b[:, 1], b[:, 2:]); print(len(R), "places, %.0f s" % (time.time() - t0), flush=True)
while time.time() - t0 < lim and R:
    R.sort(); B = np.array([r[1:6] for r in R[:24]]); n = 700; b = B[rng.integers(0, len(B), n)]; e = np.exp(rng.uniform(-3, 0, n))[:, None]; b = b + rng.normal(size=(n, 5)) * np.array([6, 6, .012, .012, .02]) * e; essaie(b[:, 0], b[:, 1], b[:, 2:])
R.sort(); f = os.path.join(G.TRAV, "places5_%s.pkl" % (sys.argv[1] if len(sys.argv) > 1 else "3")); pickle.dump(R, open(f, "wb")); print(len(R), "places en tout, %.0f s" % (time.time() - t0)); vus = []
for r in R:
    c = np.array(r[3:6])
    if any(np.linalg.norm(c - v) < .012 for v in vus): continue
    vus.append(c); b = L[int(r[17])]; print("note %5.0f | %.3f %.3f %.3f | cap %5.1f tan %5.1f | angle %4.1f dist %.3f | vu %3.0f%% | dehors %4.0f haut %3.0f | planche %3.0f colonne %2.0f cmd %2.0f volant %3.0f | rot %2.0f %2.0f | garde paroi %2.0f volant %2.0f corps %3.0f mm | socle z %.2f y %.2f rho %3.0f ecart %.1f" % (r[0], *c, r[1], r[2], r[6], r[7], 100 * r[8], *r[9:15], r[15], r[16], *r[18:21], b[4], b[5], b[6], b[3]))
    if len(vus) >= 16: break
