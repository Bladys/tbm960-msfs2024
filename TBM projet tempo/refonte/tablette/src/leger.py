# -*- coding: utf-8 -*-
"""Allegement des pieces de la tablette : anneaux et points d'anneau en trop retires dans une tolerance donnee (mm), petites pieces reconstruites. Tout reste dans le repere local de la piece."""
import pickle, os, sys, heapq
from collections import Counter, defaultdict
import numpy as np
from structure import anneaux
ICI = os.path.dirname(os.path.abspath(__file__)); LISSE = np.cos(np.radians(61.)); FIN = np.cos(np.radians(36.))


def dseg(P, A, B):
    d = B - A; l = np.einsum("...k,...k->...", d, d); t = np.clip(np.einsum("...k,...k->...", P - A, d) / np.where(l < 1e-18, 1, l), 0, 1); return np.linalg.norm(P - A - t[..., None] * d, axis=-1)


def choix_points(X, e):
    """X [K][N][3] : numeros des points d'anneau gardes"""
    K, N = X.shape[:2]; C = X.mean(1, keepdims=True); R = np.linalg.norm(X - C, axis=2); j = int(R.mean(1).argmax()); G = X[j]; ar = np.linalg.norm(np.roll(G, -1, 0) - G, axis=1)

    def erreur(S):
        S = sorted(S); m = 0.
        for a, b in zip(S, S[1:] + [S[0] + N]):
            if b - a > 1: k = np.arange(a + 1, b) % N; m = max(m, dseg(X[:, k], X[:, [a % N]], X[:, [b % N]]).max())
        return m
    if R[j].std() < .012 * R[j].mean() or N % 4:                       # rond (ou forme a lobes) : un point sur k
        for k in range(N // 6, 0, -1):
            if N % k == 0 and N // k >= 6 and erreur(range(0, N, k)) <= e: return list(range(0, N, k))
        return list(range(N))
    M = N // 4                                                        # boite arrondie : M points par coin
    for dec in range(M):
        l = (np.arange(4) * M + M - 1 + dec) % N
        if ar[l].min() > 1.5 * np.delete(ar, l).max() or M == 1: break
    else:
        S = list(range(N))                                            # forme quelconque : retrait glouton
        while len(S) > 6:
            E = [erreur(S[:i] + S[i + 1:]) for i in range(len(S))]; i = int(np.argmin(E))
            if E[i] > e: break
            S.pop(i)
        return S
    coin = [(np.arange(M) + dec + i * M) % N for i in range(4)]
    for n in range(1, M):                                             # n pans par coin
        p = np.unique(np.round(np.linspace(0, M - 1, n + 1)).astype(int)); S = sorted(int(c[q]) for c in coin for q in p)
        if erreur(S) <= e: return S
    return list(range(N))


def choix_anneaux(X, mat, e):
    """anneaux gardes ; un changement de matiere est toujours garde"""
    S = list(range(len(X)))
    while len(S) > 2:
        E = []
        for i in range(1, len(S) - 1):
            a, b, c = S[i - 1], S[i], S[i + 1]; ok = len(set(mat[a:c])) == 1; E.append(max(dseg(X[k], X[a], X[c]).max() for k in range(a + 1, c)) if ok else 9.)
        i = int(np.argmin(E))
        if E[i] > e: break
        S.pop(i + 1)
    return S


def normales(P, F, G=None, lisse=LISSE):
    """P sommets, F triangles ou polygones : normale par coin, moyenne ponderee par l'aire des faces voisines de meme groupe et d'angle < 61 degres. Rend une liste par face."""
    def nf(f): q = P[list(f)]; c = np.zeros(3); 
    N, A = [], []
    for f in F:
        q = P[list(f)]; n = np.zeros(3)
        for i in range(1, len(q) - 1): n += np.cross(q[i] - q[0], q[i + 1] - q[0])
        a = np.linalg.norm(n); N.append(n / a if a > 0 else n); A.append(a / 2)
    V = defaultdict(list)
    for i, f in enumerate(F):
        for v in f: V[v].append(i)
    R = []
    for i, f in enumerate(F):
        r = []
        for v in f:
            n = sum((N[k] * A[k] for k in V[v] if N[k] @ N[i] > lisse and (G is None or not G(i, k, v))), np.zeros(3)); l = np.linalg.norm(n); r.append(n / l if l > 0 else N[i])
        R.append(r)
    return R, np.array(N), np.array(A)


def triangule(P, f):
    """polygone (presque) plan, convexe ou non : oreilles"""
    f = list(f)
    if len(f) == 3: return [tuple(f)]
    q = P[f]; n = np.zeros(3)
    for i in range(1, len(q) - 1): n += np.cross(q[i] - q[0], q[i + 1] - q[0])
    n /= np.linalg.norm(n) + 1e-30; a = int(np.argmax(np.abs(n))); u, v = [(1, 2), (2, 0), (0, 1)][a]; s = np.sign(n[a]); Q = {k: (P[k][u], P[k][v] * s) for k in f}; T = []
    cr = lambda a, b, c: (Q[b][0] - Q[a][0]) * (Q[c][1] - Q[a][1]) - (Q[b][1] - Q[a][1]) * (Q[c][0] - Q[a][0])
    while len(f) > 3:
        best = None
        for i in range(len(f)):
            a_, b_, c_ = f[i - 1], f[i], f[(i + 1) % len(f)]; k = cr(a_, b_, c_)
            if k <= 1e-16: continue
            if any(cr(a_, b_, x) >= -1e-16 and cr(b_, c_, x) >= -1e-16 and cr(c_, a_, x) >= -1e-16 for x in f if x not in (a_, b_, c_)): continue
            l = max(np.hypot(Q[a_][0] - Q[c_][0], Q[a_][1] - Q[c_][1]), 1e-9); w = k / l ** 2
            if best is None or w > best[0]: best = (w, i)
        i = best[1] if best else 0; T.append((f[i - 1], f[i], f[(i + 1) % len(f)])); f.pop(i)
    T.append(tuple(f)); return T


def grille(X, mat, bouts, pts, ann):
    """maille reduite : sommets, faces, matiere par face"""
    Y = X[ann][:, pts]; K, N = Y.shape[:2]; P = Y.reshape(-1, 3); F, M = [], []; id_ = lambda k, i: k * N + i % N
    for k in range(K - 1):
        for i in range(N): F.append((id_(k, i), id_(k, i + 1), id_(k + 1, i + 1), id_(k + 1, i))); M.append(mat[ann[k]])
    F.append(tuple(id_(0, i) for i in range(N))[::-1]); M.append(bouts[0]); F.append(tuple(id_(K - 1, i) for i in range(N))); M.append(bouts[1])
    c = P.mean(0); vol = sum(np.dot(P[f[0]] - c, np.cross(P[f[i]] - c, P[f[i + 1]] - c)) for f in F for i in range(1, len(f) - 1))
    if vol < 0: F = [f[::-1] for f in F]
    return P, F, M


def soude(P, F, M, eps=1e-7):
    k = {}; r = np.zeros(len(P), int); Q = []
    for i, p in enumerate(P):
        c = tuple(np.round(p / eps).astype(np.int64)); r[i] = k.setdefault(c, len(Q))
        if r[i] == len(Q): Q.append(p)
    G, N = [], []
    for f, m in zip(F, M):
        g = [int(r[v]) for v in f]; g = [v for i, v in enumerate(g) if v != g[i - 1]]
        if len(set(g)) >= 3: G.append(tuple(g)); N.append(m)
    return np.array(Q), G, N


def qem(P, F, M, e):
    """fusion d'aretes par quadriques (Garland et Heckbert), triangles, jusqu'a l'ecart e"""
    T = [list(t) for f in F for t in triangule(P, f)]; TM = [m for f, m in zip(F, M) for _ in range(len(f) - 2)]; P = [np.array(p, float) for p in P]; Q = [np.zeros((4, 4)) for _ in P]; V = defaultdict(set); vivant = [True] * len(T)
    for i, t in enumerate(T):
        a, b, c = [P[v] for v in t]; n = np.cross(b - a, c - a); l = np.linalg.norm(n)
        if l < 1e-16: vivant[i] = False; continue
        n /= l; q = np.r_[n, -n @ a]
        for v in t: Q[v] += np.outer(q, q); V[v].add(i)
    H, ver = [], [0] * len(P)

    def pousse(a, b):
        q = Q[a] + Q[b]; o = [(max(0, float(np.r_[p, 1] @ q @ np.r_[p, 1])), k) for k, p in enumerate((P[a], P[b], (P[a] + P[b]) / 2))]; A = q[:3, :3]
        if np.linalg.cond(A) < 1e5:
            p = np.linalg.solve(A, -q[:3, 3])
            if np.linalg.norm(p - (P[a] + P[b]) / 2) < 1.5 * np.linalg.norm(P[a] - P[b]): o.append((max(0, float(np.r_[p, 1] @ q @ np.r_[p, 1])) * .9, 3)); X = p
        c, k = min(o); p = [P[a], P[b], (P[a] + P[b]) / 2, X if len(o) > 3 else None][k]; heapq.heappush(H, (c + 1e-12 * np.linalg.norm(P[a] - P[b]), a, b, ver[a], ver[b], tuple(p)))
    ar = {tuple(sorted((t[i], t[(i + 1) % 3]))) for k, t in enumerate(T) if vivant[k] for i in range(3)}
    for a, b in ar: pousse(a, b)
    while H:
        c, a, b, va, vb, p = heapq.heappop(H)
        if c > e * e: break
        if ver[a] != va or ver[b] != vb: continue
        p = np.array(p); mal = False
        for k in (V[a] | V[b]) - (V[a] & V[b]):
            t = T[k]; x = [P[v] for v in t]; y = [p if v in (a, b) else P[v] for v in t]; n0, n1 = np.cross(x[1] - x[0], x[2] - x[0]), np.cross(y[1] - y[0], y[2] - y[0])
            if n0 @ n1 < .3 * np.linalg.norm(n0) * np.linalg.norm(n1) or np.linalg.norm(n1) < 1e-14: mal = True; break
        va_, vb_ = {v for k in V[a] for v in T[k]}, {v for k in V[b] for v in T[k]}
        if mal or len((va_ & vb_) - {a, b}) > 2: continue
        P[a] = p; Q[a] = Q[a] + Q[b]
        for k in list(V[a] & V[b]):
            vivant[k] = False
            for v in T[k]: V[v].discard(k)
        for k in list(V[b]): T[k] = [a if v == b else v for v in T[k]]; V[a].add(k)
        V[b] = set(); ver[a] += 1; ver[b] += 1
        for v in {v for k in V[a] for v in T[k]} - {a}: ver[v] += 0; pousse(min(a, v), max(a, v))
    I = [i for i in range(len(T)) if vivant[i]]; u = sorted({v for i in I for v in T[i]}); r = {v: k for k, v in enumerate(u)}
    return np.array([P[v] for v in u]), [tuple(r[v] for v in T[i]) for i in I], [TM[i] for i in I]


def boite(V):
    a, b = V.min(0), V.max(0); P = np.array([[(a, b)[i >> k & 1][k] for k in range(3)] for i in range(8)]); F = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]; return P, F


def piece(nom, o, e):
    """rend (sommets, faces, numero de matiere par face) au plus leger dans la tolerance e (metres)"""
    n = o["normal"]; V = np.array(n["v"], float); m0 = n["m"]; g = anneaux(V, n["f"])
    if g is not None:
        # matiere des bandes entre anneaux et des bouts
        rang = {int(v): (k, i) for k, l in enumerate(g) for i, v in enumerate(l)}; K, N = g.shape; bande = [Counter() for _ in range(K - 1)]; bt = [None, None]
        for f, m in zip(n["f"], m0):
            k = {rang[v][0] for v in f}
            if len(k) == 2: bande[min(k)][m] += 1
            elif len(f) == N: bt[0 if k == {0} else 1] = m
        mat = [c.most_common(1)[0][0] for c in bande]; X = V[g]; S = choix_points(X, e); A = choix_anneaux(X[:, S], mat, e); return grille(X, mat, bt, S, A) + (dict(K=K, N=N, k=len(A), n=len(S)),)
    if len(V) == 56 or "index" in nom: P, F = boite(V); return P, F, [m0[0]] * 6, {}
    s = o.get("nu" if "soft lip" in nom or e > 3e-4 else "pan1", n); P, F, M = np.array(s["v"], float), s["f"], s["m"]
    if "nu" not in o or e > 3e-4: P, F, M = qem(P, F, M, e)
    return P, F, M, {}


TEXTES = ("M_Beam | mark", "M_Front | brand", "Rear logo • Ray", "Rear logo • studio", "TBM engraving")
if __name__ == "__main__":
    D = pickle.load(open(os.path.join(ICI, "..", "travail", "brut.pkl"), "rb"))["objets"]
    for e in (.06, .1, .15, .4, 1.5):
        n = 0; L = []
        for k, o in D.items():
            if k in TEXTES: continue
            P, F, M, i = piece(k, o, e / 1000); t = sum(len(f) - 2 for f in F); n += t; L.append((t, k, i))
        L.sort(key=lambda x: -x[0]); print("tolerance %.2f mm : %d triangles ; les plus lourdes :" % (e, n), [(t, k, "%dx%d->%dx%d" % (i["K"], i["N"], i["k"], i["n"]) if i else "") for t, k, i in L[:16]])
