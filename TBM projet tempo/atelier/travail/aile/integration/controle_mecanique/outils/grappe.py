# grappes : coques reliées de proche en proche (contact ou jeu < seuil) ; toute grappe séparée du gros de l'ensemble flotte
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; COTE = A[1]; SEUIL = float(A[2]) if len(A) > 2 else .02; ET = A[3] if len(A) > 3 else ""
P = lit(A[0], COTE, etiquettes=False); pose(P, **K.lit(ET)); T, I, L, V, F = reunit(P); S0 = coques(F, len(V)); u, S = np.unique(S0, return_inverse=True); n = len(u); par = np.arange(n); N, AR = normales(V, F)
def r(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for a, b in T.overlap(T):
    if S[a] != S[b]:
        x, y = r(S[a]), r(S[b])
        if x != y: par[y] = x
sv = np.full(len(V), -1); sv[F.ravel()] = np.repeat(S, 3)
for k in range(len(V)):
    if sv[k] < 0: continue
    for h, nn, j, d in T.find_nearest_range(Vector(V[k]), SEUIL):
        x, y = r(sv[k]), r(S[j])
        if x != y: par[y] = x
g = np.array([r(i) for i in range(n)]); aire = np.bincount(S, AR, n); G_ = {}
for i in range(n): G_.setdefault(g[i], []).append(i)
print(len(G_), "grappes, seuil", SEUIL, "etat", ET or "repos")
piece = np.zeros(n, int); piece[S] = I
for k, m in sorted(G_.items(), key=lambda w: -aire[w[1]].sum()):
    q = np.isin(S, m); c = V[F[q]].reshape(-1, 3); noms = sorted({P[piece[i]]["nom"] for i in m}); mods = {P[piece[i]]["mod"] for i in m}
    print("GRAPPE %4d coques aire %9.2f modules %s boite %s .. %s : %s" % (len(m), aire[m].sum(), sorted(mods), c.min(0).round(2).tolist(), c.max(0).round(2).tolist(), ", ".join(noms[:14]) + (" ... (%d)" % len(noms) if len(noms) > 14 else "")))
print("--- jeu de chaque grappe de mes modules avec le reste")
cl = g[S]; tcl = cl; vcl = np.full(len(V), -1); vcl[F.ravel()] = np.repeat(cl, 3); gros = max(G_, key=lambda k: aire[G_[k]].sum())
for k, m in sorted(G_.items(), key=lambda w: -aire[w[1]].sum()):
    if k == gros or not ({P[piece[i]]["mod"] for i in m} & set(MIENS)): continue
    t = np.nonzero(cl == k)[0]; vi = np.unique(F[t]); B = BVHTree.FromPolygons(V.tolist(), F[t].tolist()); best = {}
    c = V[vi]; lo, hi = c.min(0) - .5, c.max(0) + .5
    for x, i0 in zip(c, vi):
        for h, n_, j, d in T.find_nearest_range(Vector(x), .45):
            if cl[j] != k:
                key = P[I[j]]["nom"]
                if d < best.get(key, (9,))[0]: best[key] = (d, np.round(x, 2).tolist())
    w = np.nonzero(((V >= lo) & (V <= hi)).all(1) & (vcl != k) & (vcl >= 0))[0]; pv = np.searchsorted(np.cumsum([len(p["c"]) for p in P]), w, side="right")
    for i0, pk in zip(w, pv):
        h, n_, j, d = B.find_nearest(Vector(V[i0]), .45)
        if h is not None and d < best.get(P[pk]["nom"], (9,))[0]: best[P[pk]["nom"]] = (d, np.round(V[i0], 2).tolist())
    noms = sorted({P[piece[i]]["nom"] for i in m}); print("JEU %s : %s" % (noms[:3], "; ".join("%s %.3f en %s" % (a, b[0], b[1]) for a, b in sorted(best.items(), key=lambda w: w[1][0])[:4]) or "rien a moins de .45 in"), flush=True)
