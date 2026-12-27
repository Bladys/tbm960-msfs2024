# coques qui flottent : aucune autre coque à moins de 0,012 in et aucun croisement
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; COTE = A[1]; SEUIL = float(A[2]) if len(A) > 2 else .012
P = lit(A[0], COTE, etiquettes=False); pose(P); T, I, L, V, F = reunit(P); S = coques(F, len(V)); sv = np.full(len(V), -1); sv[F.ravel()] = np.repeat(S, 3); i = np.arange(80) + .5; ph = np.pi * (1 + 5 ** .5) * i; z = 1 - 2 * i / 80; q = np.sqrt(1 - z * z); D = np.stack([q * np.cos(ph), z, q * np.sin(ph)], 1); N, AR = normales(V, F)
ordre = np.argsort(S, kind="stable"); u, deb = np.unique(S[ordre], return_index=True); fin = np.r_[deb[1:], len(S)]; nb = 0
for s, a, b in zip(u, deb, fin):
    t = ordre[a:b]; p = P[I[t[0]]]
    if p["mod"] not in MIENS: continue
    vi = np.unique(F[t]); c = V[vi]; B = BVHTree.FromPolygons(V.tolist(), F[t].tolist()); touche = False
    for x, y in B.overlap(T):
        if S[y] != s: touche = True; break
    if touche: continue
    dm = 9.0; qui = None
    for r in (.012, .05, .2, .8):
        for x in c:
            for h, n, k, d in T.find_nearest_range(Vector(x), min(r, dm)):
                if S[k] != s and d < dm: dm = d; qui = k
        if qui is not None: break
    lo, hi = c.min(0) - .1, c.max(0) + .1; w = np.nonzero(((V >= lo) & (V <= hi)).all(1) & (sv != s) & (sv >= 0))[0]
    for x in w:
        h, n, k, d = B.find_nearest(Vector(V[x]), dm)
        if h is not None and d < dm: dm = d; qui = np.nonzero((F == x).any(1))[0][0]
    if dm <= SEUIL: continue
    vis = 0; tt = t[np.argsort(-AR[t])[:12]]
    for j in tt:
        x = V[F[j]].mean(0) + N[j] * 1e-3
        for d in D[(D @ N[j]) > .1]:
            if T.ray_cast(Vector(x), d)[0] is None: vis += 1
    nb += 1; print("FLOTTE %-28s (%s) %4d tri, aire %.3f, centre %s, boite %s .. %s, jeu %.3f in avec %s, vue dehors %d" % (p["nom"], p["os"], len(t), AR[t].sum(), c.mean(0).round(2).tolist(), c.min(0).round(2).tolist(), c.max(0).round(2).tolist(), dm, P[I[qui]]["nom"] if qui is not None else "rien a moins de .8", vis), flush=True)
print("RESULTAT", nb, "coques flottent, cote", COTE)
