# -*- coding: utf-8 -*-
"""forme.py : surfaces regulieres en quadrangles, sans bpy. Les pieces ont les memes champs que geo.Piece du socle (v, f, uv, m)."""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import Delaunay
MM = 25.4


class Piece:
    def __init__(s): s.v = np.zeros((0, 3)); s.f = []; s.uv = []; s.m = []

    def ajoute(s, V, F, UV, fin):
        o = len(s.v); s.v = np.vstack([s.v, np.asarray(V, float).reshape(-1, 3)]); s.f += [tuple(int(i) + o for i in f) for f in F]; s.uv += [[(float(a), float(b)) for a, b in u] for u in UV]; s.m += [fin] * len(F) if isinstance(fin, str) else list(fin); return s

    def __add__(s, o):
        p = Piece(); n = len(s.v); p.v = np.vstack([s.v, o.v]); p.f = s.f + [tuple(i + n for i in f) for f in o.f]; p.uv = s.uv + o.uv; p.m = s.m + o.m; return p

    def T(s, M):
        M = np.asarray(M, float); p = Piece(); p.v = (np.c_[s.v, np.ones(len(s.v))] @ M.T)[:, :3]
        if np.linalg.det(M[:3, :3]) < 0: p.f = [tuple(reversed(f)) for f in s.f]; p.uv = [list(reversed(u)) for u in s.uv]
        else: p.f, p.uv = list(s.f), [list(u) for u in s.uv]
        p.m = list(s.m); return p

    def fin(s, f): s.m = [f] * len(s.f); return s

    def retourne(s): s.f = [tuple(reversed(f)) for f in s.f]; s.uv = [[(-a, b) for a, b in reversed(u)] for u in s.uv]; return s


def somme(L):
    r = Piece()
    for p in L: r = r + p
    return r


_dec = [0.0]


def raz():
    """Remet a zero le compteur d'ilots (a chaque objet : les coordonnees restent petites)."""
    _dec[0] = 0.0


def _decale():
    """Chaque nappe a son ilot : un decalage de 2000 mm dans les coordonnees de texture."""
    _dec[0] += 1200.0; return _dec[0]


def cum(P):
    P = np.asarray(P, float); return np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]


def _oriente(V, F, vers, loin):
    """Vrai s'il faut retourner les faces."""
    V = np.asarray(V); k = 0.0
    for f in F:
        a, b, c = V[f[0]], V[f[1]], V[f[2]]; n = np.cross(b - a, c - a)
        if len(f) == 4: n = n + np.cross(c - a, V[f[3]] - a)
        d = np.asarray(vers, float) if vers is not None else (V[list(f)].mean(0) - np.asarray(loin, float)); k += float(n @ d)
    return k < 0


def grille(P, fin, vers=None, loin=None, masque=None, fi=False, fj=False, uv=None, ilot=None, fins=None):
    """P[i, j] points ; quadrangles. fi, fj : boucle fermee dans ce sens. vers : direction que regardent les faces ; loin : point que les faces fuient.
    masque[i, j] : cellules gardees. uv : (U[i, j], V[i, j]) en mm, sinon longueurs moyennes. ilot : decalage de texture impose (pour coller deux nappes)."""
    P = np.asarray(P, float); ni, nj = P.shape[:2]; V = P.reshape(-1, 3); ci, cj = ni if fi else ni - 1, nj if fj else nj - 1; dec = _decale() if ilot is None else ilot
    if uv is None:
        Q = np.concatenate([P, P[:1]], 0) if fi else P; Q = np.concatenate([Q, Q[:, :1]], 1) if fj else Q; lu = np.linalg.norm(np.diff(Q, axis=1), axis=2); U = np.zeros(Q.shape[:2]); U[:, 1:] = np.cumsum(np.repeat(lu.mean(0)[None], len(Q), 0), 1); lv = np.linalg.norm(np.diff(Q, axis=0), axis=2); W = np.zeros(Q.shape[:2]); W[1:] = np.cumsum(np.repeat(lv.mean(1)[:, None], Q.shape[1], 1), 0)
    else: U, W = uv
    F, UV, M = [], [], []
    for i in range(ci):
        for j in range(cj):
            if masque is not None and not masque[i, j]: continue
            i1, j1 = (i + 1) % ni, (j + 1) % nj; q = [i * nj + j, i * nj + j1, i1 * nj + j1, i1 * nj + j]; w = [(U[i, j], W[i, j]), (U[i, j + 1 if fj or uv is None else j1], W[i, j + 1 if fj or uv is None else j1]), (U[i + 1 if fi or uv is None else i1, j + 1 if fj or uv is None else j1], W[i + 1 if fi or uv is None else i1, j + 1 if fj or uv is None else j1]), (U[i + 1 if fi or uv is None else i1, j], W[i + 1 if fi or uv is None else i1, j])]
            r, t = [], []
            for a, b in zip(q, w):
                if not r or (np.abs(V[a] - V[r[-1]]).max() > 1e-6): r.append(a); t.append(b)
            if len(r) > 2 and np.abs(V[r[0]] - V[r[-1]]).max() <= 1e-6: r.pop(); t.pop()
            if len(r) < 3: continue
            F.append(tuple(r)); UV.append(t); M.append(fins(i, j) if fins else fin)
    if not F: return Piece()
    if (vers is not None or loin is not None) and _oriente(V, F, vers, loin): F = [tuple(reversed(f)) for f in F]; UV = [list(reversed(u)) for u in UV]
    a = sum((u[1][0] - u[0][0]) * (u[2][1] - u[0][1]) - (u[2][0] - u[0][0]) * (u[1][1] - u[0][1]) for u in UV); s = -1.0 if a < 0 else 1.0; UV = [[(s * x + dec, y) for x, y in u] for u in UV]
    p = Piece(); p.ajoute(V, F, UV, M); return propre(p)


def uv_vraies(P):
    """coordonnees de texture d'une nappe dont les rangs n'ont pas tous la meme hauteur : longueur vraie le long de chaque rang (j), longueur moyenne d'un rang a l'autre (i)"""
    P = np.asarray(P, float); U = np.zeros(P.shape[:2]); U[:, 1:] = np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1); W = np.zeros(P.shape[:2]); W[1:] = np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))[:, None]; return U, W


def uv_rigides(P, U, W, masque=None, tours=80):
    """reprend des coordonnees de texture (U, W, en mm) d'une nappe P[i, j] pour que chaque maille garde au mieux sa vraie forme (« aussi rigide que possible ») : le grain n'est plus etire la ou les rangs se resserrent"""
    import scipy.sparse as sp; from scipy.sparse.linalg import splu
    P = np.asarray(P, float); ni, nj = P.shape[:2]; V = P.reshape(-1, 3); X = np.stack([np.broadcast_to(U, (ni, nj)), np.broadcast_to(W, (ni, nj))], -1).reshape(-1, 2).astype(float).copy(); q = np.arange(ni * nj).reshape(ni, nj); m = np.ones((ni - 1, nj - 1), bool) if masque is None else masque
    a, b, c, d = (x[m] for x in (q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1])); T = np.concatenate([np.stack(t, 1) for t in ((a, b, c), (a, c, d), (a, b, d), (b, c, d))]); E1, E2 = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]; ar = np.linalg.norm(np.cross(E1, E2), axis=1); T, E1, E2 = T[ar > 1e-6], E1[ar > 1e-6], E2[ar > 1e-6]
    l = np.linalg.norm(E1, axis=1); x = E1 / l[:, None]; u2 = (E2 * x).sum(1); v2 = np.linalg.norm(E2 - u2[:, None] * x, axis=1); L = np.zeros((len(T), 3, 2)); L[:, 1, 0] = l; L[:, 2, 0] = u2; L[:, 2, 1] = v2          # chaque triangle a plat, en vraie grandeur
    D = lambda Y: np.stack([Y[T[:, 1]] - Y[T[:, 0]], Y[T[:, 2]] - Y[T[:, 0]]], 1); s = np.sign(np.median(np.linalg.det(D(X)))); L[:, :, 1] *= s; vu = np.unique(T); n = {k: i for i, k in enumerate(vu)}; ix = np.full(ni * nj, -1); ix[vu] = np.arange(len(vu)); t = ix[T]
    ct = np.zeros((len(T), 3))
    for k in range(3): p, r = L[:, (k + 1) % 3] - L[:, k], L[:, (k + 2) % 3] - L[:, k]; ct[:, k] = np.clip((p * r).sum(1) / np.maximum(np.abs(p[:, 0] * r[:, 1] - p[:, 1] * r[:, 0]), 1e-9), .02, 50)          # poids en cotangente, tenus positifs
    I = np.concatenate([t[:, (k + 1) % 3] for k in range(3)]); J = np.concatenate([t[:, (k + 2) % 3] for k in range(3)]); w = np.concatenate([ct[:, k] for k in range(3)]); N = len(vu); K = sp.coo_matrix((np.r_[w, w, -w, -w], (np.r_[I, J, I, J], np.r_[I, J, J, I])), (N, N)).tocsc(); K = K + sp.coo_matrix(([1e-3], ([0], [0])), (N, N)).tocsc(); F = splu(K); Y = X[vu]; x0 = Y.mean(0)
    for _ in range(tours):
        S = np.zeros((len(T), 2, 2))
        for k in range(3): i, j = (k + 1) % 3, (k + 2) % 3; S += ct[:, k, None, None] * np.einsum("na,nb->nab", Y[t[:, j]] - Y[t[:, i]], L[:, j] - L[:, i])
        A, _s, B = np.linalg.svd(S); A[:, :, 1] *= np.sign(np.linalg.det(A @ B))[:, None]; R = A @ B; r = np.zeros((N, 2))
        for k in range(3): i, j = (k + 1) % 3, (k + 2) % 3; g = ct[:, k, None] * np.einsum("nab,nb->na", R, L[:, j] - L[:, i]); np.add.at(r, t[:, j], g); np.add.at(r, t[:, i], -g)
        r[0] += 1e-3 * Y[0]; Y = F.solve(r); Y += x0 - Y.mean(0)
    X[vu] = Y; return X[:, 0].reshape(ni, nj), X[:, 1].reshape(ni, nj)


def propre(p):
    u = sorted({i for f in p.f for i in f}); n = {a: b for b, a in enumerate(u)}; q = Piece(); q.v = p.v[u] if len(u) else p.v[:0]; q.f = [tuple(n[i] for i in f) for f in p.f]; q.uv = p.uv; q.m = p.m; return q


def disque(L, fin, vers, ilot=None, uv2=None, F=None):
    """Ferme une boucle convexe presque plane par des quadrangles en bandes."""
    L = np.asarray(L, float); n = len(L); i, j = (0, n - 1) if F is None else (0, 0); F = [] if F is None else F          # F : faces imposees, quand des points sont alignes
    while j - i >= 3: F.append((i, i + 1, j - 1, j)); i += 1; j -= 1
    if j - i == 2: F.append((i, i + 1, j))
    if uv2 is None:
        c = L.mean(0); k = np.asarray(vers, float); k = k / np.linalg.norm(k); x = L[0] - c; x = x - (x @ k) * k; x = x / np.linalg.norm(x); y = np.cross(k, x); uv2 = np.stack([(L - c) @ x, (L - c) @ y], 1)
    dec = _decale() if ilot is None else ilot; UV = [[(uv2[i][0] + dec, uv2[i][1]) for i in f] for f in F]
    if _oriente(L, F, vers, None): F = [tuple(reversed(f)) for f in F]; UV = [list(reversed(u)) for u in UV]
    p = Piece(); return p.ajoute(L, F, UV, fin)


def _dedans(q, B):
    """points q dans le polygone B (pair-impair)"""
    x, y = q[:, 0:1], q[:, 1:2]; a = B; b = np.roll(B, -1, 0); c = (a[None, :, 1] > y) != (b[None, :, 1] > y); d = np.where(np.abs(b[:, 1] - a[:, 1]) < 1e-12, 1e-12, b[:, 1] - a[:, 1]); return (c & (x < (b[:, 0] - a[:, 0])[None] * (y - a[None, :, 1]) / d[None] + a[None, :, 0])).sum(1) % 2 == 1


def _dbord(q, L):
    d = np.full(len(q), 1e9)
    for B in L:
        a = B; b = np.roll(B, -1, 0); e = b - a; t = np.clip(((q[:, None] - a[None]) * e[None]).sum(2) / np.maximum((e ** 2).sum(1), 1e-12)[None], 0, 1); d = np.minimum(d, np.linalg.norm(q[:, None] - (a[None] + t[..., None] * e[None]), axis=2).min(1))
    return d


def region(dehors, trous, pose, fin, vers, pas=None, uv=None, ilot=None, points=None, ech=(1.0, 1.0)):
    """Region plane (ou parametree) entre une boucle et des trous. pose(ab) -> points 3D. pas : maille interieure. ech : mise a l'echelle du parametre pour la triangulation."""
    e = np.asarray(ech, float); B = [np.asarray(b, float) for b in [dehors, *trous]]; Q = [b * e for b in B]; P = np.vstack(B); A = np.vstack(Q); arr = set(); o = 0
    for b in B: n = len(b); arr |= {(o + i, o + (i + 1) % n) for i in range(n)}; o += n
    X = []
    if pas:
        lo, hi = Q[0].min(0), Q[0].max(0); gx, gy = np.arange(lo[0] + pas / 2, hi[0], pas), np.arange(lo[1] + pas / 2, hi[1], pas); G = np.stack(np.meshgrid(gx, gy), -1).reshape(-1, 2); X.append(G)
    if points is not None: X.append(np.asarray(points, float) * e)
    if X:
        G = np.vstack(X); k = _dedans(G, Q[0])
        for t in Q[1:]: k &= ~_dedans(G, t)
        G = G[k]; G = G[_dbord(G, Q) > .55 * (pas or 1)] if len(G) else G; A = np.vstack([A, G]); P = np.vstack([P, G / e])
    nb_ = sum(len(b) for b in B)
    for essai in range(8):
        T = Delaunay(A).simplices; c = A[T].mean(1); k = _dedans(c, Q[0])
        for t in Q[1:]: k &= ~_dedans(c, t)
        a2 = (A[T[:, 1]] - A[T[:, 0]]); b2 = A[T[:, 2]] - A[T[:, 0]]; s = a2[:, 0] * b2[:, 1] - a2[:, 1] * b2[:, 0]; T = T[k & (np.abs(s) > 1e-9)]; ar = {(min(u, v), max(u, v)) for t in T.tolist() for u, v in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}; man = [x for x in arr if (min(x), max(x)) not in ar]
        if not man: break
        g = np.ones(len(A), bool)
        for u, v in man: m = (A[u] + A[v]) / 2; r = np.linalg.norm(A[u] - A[v]) * (.5 + .12 * (essai + 1)); g[nb_:] &= np.linalg.norm(A[nb_:] - m, axis=1) > r
        if g.all(): break
        A, P = A[g], P[g]
    if man: print("   region : %d aretes de bord absentes" % len(man), [(A[u].round(2).tolist(), A[v].round(2).tolist()) for u, v in man[:3]])
    V = np.asarray(pose(P), float); F = [tuple(t) for t in T.tolist()]; W = P * e if uv is None else np.asarray(uv(P), float); dec = _decale() if ilot is None else ilot; UV = [[tuple(W[i]) for i in f] for f in F]
    if _oriente(V, F, vers, None): F = [tuple(reversed(f)) for f in F]; UV = [list(reversed(u)) for u in UV]
    ar_ = sum((u[1][0] - u[0][0]) * (u[2][1] - u[0][1]) - (u[2][0] - u[0][0]) * (u[1][1] - u[0][1]) for u in UV); sg = -1.0 if ar_ < 0 else 1.0; UV = [[(sg * x + dec, y) for x, y in u] for u in UV]; p = Piece(); return p.ajoute(V, F, UV, fin)


# ------------------------------------------------------------------ contours
def aire(c): x, y = np.asarray(c, float).T; return .5 * float(np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)))


def coins(poly, R, k=3):
    """Polygone aux coins arrondis (rayon par coin ou unique), k segments par coin."""
    m = len(poly); out = []; P = [np.array(p, float) for p in poly]
    for i in range(m):
        r = R[i] if hasattr(R, "__len__") else R; a, b, c = P[i - 1], P[i], P[(i + 1) % m]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u /= lu; v /= lv; an = math.acos(np.clip(u @ v, -1, 1))
        if r < 1e-6 or an > math.pi - .02: out.append(b); continue
        d = min(r / math.tan(an / 2), .49 * lu, .49 * lv); r = d * math.tan(an / 2); w = u + v; w /= np.linalg.norm(w); o = b + w * r / math.sin(an / 2); p0, p1 = b + u * d - o, b + v * d - o; t0 = math.atan2(p0[1], p0[0]); dt = (math.atan2(p1[1], p1[0]) - t0 + math.pi) % (2 * math.pi) - math.pi
        out += [o + r * np.array([math.cos(t0 + dt * j / k), math.sin(t0 + dt * j / k)]) for j in range(k + 1)]
    return np.array(out)


def rect(l, h, r=0., k=3, cx=0., cy=0.): return coins([(cx - l / 2, cy - h / 2), (cx + l / 2, cy - h / 2), (cx + l / 2, cy + h / 2), (cx - l / 2, cy + h / 2)], r, k)


def cercle(r, n, cx=0., cy=0., a0=0.): t = np.radians(a0) + 2 * np.pi * np.arange(n) / n; return np.stack([cx + r * np.cos(t), cy + r * np.sin(t)], 1)


def rentre(C, d):
    """Contour ferme decale de d vers l'interieur (d < 0 : dehors)."""
    P = np.asarray(C, float); s = aire(P); P = P if s > 0 else P[::-1]; e = np.roll(P, -1, 0) - P; e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]; n = np.stack([-e[:, 1], e[:, 0]], 1); m = n + np.roll(n, 1, 0); m /= np.maximum((m * n).sum(1), .35)[:, None]; Q = P + m * d; return Q if s > 0 else Q[::-1]


def dens(C, pas, ferme=True):
    """Ajoute des points sur les cotes plus longs que pas."""
    C = np.asarray(C, float); n = len(C); out = []
    for i in range(n if ferme else n - 1):
        a, b = C[i], C[(i + 1) % n]; k = max(1, int(math.ceil(np.linalg.norm(b - a) / pas - 1e-6))); out += [a + (b - a) * j / k for j in range(k)]
    if not ferme: out.append(C[-1])
    return np.array(out)


def reech(C, n, ferme=True):
    """n points a pas egal le long de la courbe."""
    C = np.asarray(C, float); C = np.vstack([C, C[:1]]) if ferme else C; L = cum(C); d = np.linspace(0, L[-1], n + 1)[:-1] if ferme else np.linspace(0, L[-1], n); return np.stack([np.interp(d, L, C[:, k]) for k in range(C.shape[1])], 1)


def leve(C, z): C = np.asarray(C, float); return np.c_[C[:, :2], np.full(len(C), float(z))]


def pile(C, prof, fin, haut=True, bas=False, loin=None, fins=None, fin_haut=None, vers_haut=(0, 0, 1)):
    """Empilement d'un contour ferme C (2D) : prof = [(retrait, z), ...] ; retrait vers l'interieur. haut/bas : ferme les bouts."""
    N = [leve(rentre(C, d) if abs(d) > 1e-9 else C, z) for d, z in prof]; P = np.stack(N); c = P.mean((0, 1)); p = grille(P, fin, loin=c if loin is None else loin, fj=True, fins=fins)
    if haut: p = p + disque(N[-1], fin_haut or fin, vers_haut)
    if bas: p = p + disque(N[0], fin, -np.asarray(vers_haut, float))
    return p


def puits(C, prof, fin, fond=None, axe=(0, 0, 1)):
    """Parois d'un trou de contour C : prof = [(retrait, z), ...] du bord vers le fond ; faces tournees vers l'interieur. fond : finition du fond, ou rien."""
    N = [leve(rentre(C, d) if abs(d) > 1e-9 else C, z) for d, z in prof]; P = np.stack(N); c = P.mean((0, 1)); p = grille(P, fin, loin=c, fj=True)
    p.retourne(); p.uv = [[(-a, b) for a, b in u] for u in p.uv] if False else p.uv
    if fond: p = p + disque(N[-1], fond, axe)
    return p


def tour(prof, n, fin, haut=True, bas=False, a0=0., fins=None, seg=None):
    """Revolution autour de Z : prof = [(r, z), ...]. haut : ferme le dernier point s'il n'est pas sur l'axe."""
    if haut and len(prof) > 2 and 0 < prof[-1][0] < .05:              # pointe sur l'axe : eventail de triangles vers un seul sommet
        p = tour(prof[:-1], n, fin, False, bas, a0, fins); t = np.radians(a0) + 2 * np.pi * np.arange(n) / n; r = prof[-2][0]; L = np.stack([r * np.cos(t), r * np.sin(t), np.full(n, float(prof[-2][1]))], 1); V = np.vstack([L, [[0, 0, prof[-1][1]]]]); dec = _decale(); q = Piece(); T = [(i, (i + 1) % n, n) for i in range(n)]; return p + q.ajoute(V, T, [[(V[i][0] + dec, V[i][1]) for i in k] for k in T], fin if not fins else fins(len(prof) - 2, 0))
    t = np.radians(a0) + 2 * np.pi * np.arange(n) / n; P = np.array([[(r * np.cos(a), r * np.sin(a), z) for a in t] for r, z in prof]); m = P.mean((0, 1)); m[:2] = 0; p = grille(P, fin, fj=True, fins=fins)
    # sens : le long du profil, matiere a gauche (r, z) -> normale (dz, -dr)
    dr, dz = prof[1][0] - prof[0][0], prof[1][1] - prof[0][1]; a, b, c = p.v[p.f[0][0]], p.v[p.f[0][1]], p.v[p.f[0][2]]; q = np.cross(b - a, c - a); g = (a + b + c) / 3; rr = g[:2] / max(np.linalg.norm(g[:2]), 1e-9); w = np.array([rr[0] * dz, rr[1] * dz, -dr])
    if q @ w < 0: p.retourne()
    if haut and prof[-1][0] > 1e-6: p = p + disque(P[-1], fin if not fins else fins(len(prof) - 2, 0), (0, 0, 1))
    if bas and prof[0][0] > 1e-6: p = p + disque(P[0], fin, (0, 0, -1))
    return p


def arc(r0, z0, r1, z1, n, conv=1):
    """Quart de rond entre deux points (r, z) ; conv=1 : bombe vers (r0, z1)."""
    t = np.linspace(0, np.pi / 2, n + 1); return [(r1 + (r0 - r1) * math.cos(a), z0 + (z1 - z0) * math.sin(a)) for a in t] if conv > 0 else [(r0 + (r1 - r0) * math.sin(a), z1 + (z0 - z1) * math.cos(a)) for a in t]


def segs(r, ecart=.12, mini=8, pas=4): return max(mini, int(math.ceil(math.pi / math.acos(max(0.0, 1 - ecart / max(r, ecart * 1.01))) / pas - 1e-9) * pas))


def tube(P, r, n, fin, bouts=(True, True), haut=(0, 1, 0)):
    """Tube rond le long de la polyligne P ; r unique ou par point."""
    P = np.asarray(P, float); m = len(P); r = np.full(m, float(r)) if np.isscalar(r) else np.asarray(r, float); d = np.diff(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; T = np.vstack([d[:1], d[1:] + d[:-1], d[-1:]]) if m > 2 else np.vstack([d, d]); T /= np.linalg.norm(T, axis=1)[:, None]; x = np.asarray(haut, float); x = x - (x @ T[0]) * T[0]
    if np.linalg.norm(x) < 1e-6: x = np.cross(T[0], (1, 0, 0))
    G = []; a = 2 * np.pi * np.arange(n) / n
    for i in range(m):
        x = x - (x @ T[i]) * T[i]; x /= np.linalg.norm(x); y = np.cross(T[i], x); k = 1 / max(.5, float(T[i] @ d[min(i, m - 2)])); G.append(P[i] + r[i] * k * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y))
    G = np.array(G); p = Piece()
    for i in range(1):
        p = grille(G, fin, fj=True); c = P[0]; f = p.f[0]; q = np.cross(p.v[f[1]] - p.v[f[0]], p.v[f[2]] - p.v[f[0]]); w = p.v[list(f)].mean(0) - (P[0] + P[1]) / 2
        if q @ w < 0: p.retourne()
    if bouts[0]: p = p + disque(G[0], fin, -T[0])
    if bouts[1]: p = p + disque(G[-1], fin, T[-1])
    return p


def tra(x=0., y=0., z=0.): M = np.eye(4); M[:3, 3] = x, y, z; return M


def rot(axe, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); M = np.eye(4); i, j = {"X": (1, 2), "Y": (2, 0), "Z": (0, 1)}[axe]; M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M
