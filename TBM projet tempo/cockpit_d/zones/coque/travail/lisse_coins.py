# -*- coding: utf-8 -*-
"""lisse_coins.py : relache les plis pinces aux deux angles hauts du poste (montant avant, plafond, tour de vitre).
La surface soudee des nappes voisines est tendue (bilaplacien, deplacement selon la normale) : d'abord le cote droit ; le cote porte rejoint ensuite le reflet du droit, puis est tendu a son tour jusqu'au bord cache sous l'habillage de la porte.
Bords d'ouverture et reste de la coque ne bougent pas. applique() remplace n.f (et f_haut) par la meme surface plus un petit deplacement, avant l'affinage et l'export."""
import numpy as np, noyau
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree
from scipy.interpolate import RegularGridInterpolator as RG
C = np.array([16.6, 27.0, -131.5]); R0, R1 = 4.6, 7.6; B0, B1 = .6, 3.2; MU = 4.0; MUG = 4.0; RANG = (3.0, 5.33); RANG2 = (2.0, 3.5); TOURS = 1; ACTIF = True; MUU = 1e-4; MODE = 'brut'; MUD = 1e-2; MUD2 = 0
LESQUELS = ("vitre_d", "pb", "pb_M", "entourage_porte", "bloc_av", "bloc_av_M")
def st(A, k): A = np.asarray(A, float); return np.unique(np.round(np.r_[np.concatenate([np.linspace(a, b, k, endpoint=False) for a, b in zip(A[:-1], A[1:])]), A[-1]], 9))
def pas(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
class Peau:
    """maille soudee des nappes N, chaque cellule basse coupee en trois"""
    def __init__(s, N):
        s.G, P, Q, R, k = [], [], [], [], 0
        for n in N: U, V = st(n.U, 3), st(n.V, 3); X = n.f(U, V); P.append(X.reshape(-1, 3)); Q.append(n.quads(U, V) + k); R.append(np.tile(V if n.ile == "entourage_porte" else np.full(len(V), -1.0), len(U))); s.G.append((n, U, V, k)); k += len(P[-1])
        P, Q, R = np.concatenate(P), np.concatenate(Q), np.concatenate(R); w = np.arange(len(P)); L = cKDTree(P).query_pairs(.012, output_type="ndarray"); L = coo_matrix((np.ones(len(L)), (L[:, 0], L[:, 1])), (len(P),) * 2)
        from scipy.sparse.csgraph import connected_components; s.m, s.w = connected_components(L, directed=False); w, m = s.w, s.m; c = np.bincount(w, minlength=m); s.X = np.stack([np.bincount(w, P[:, i], m) / c for i in range(3)], 1)
        T = w[np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])]; s.T = T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; s.u, nb = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0, return_counts=True); s.bord = np.unique(s.u[nb == 1])
        s.rang = np.full(m, 99.0); g = R >= 0; np.minimum.at(s.rang, w[g], R[g]); hors = np.ones(m, bool); hors[w[~g]] = False; s.porte = hors      # points de l'entourage de porte seul
        blocs = np.concatenate([P[k:k + len(U) * len(V)] for n, U, V, k in s.G if n.ile.startswith('bloc_')]); s.dbloc = cKDTree(blocs).query(s.X)[0]      # les panneaux de plafond et leur joint noir ne bougent pas
        b = s.bord; s.db = cKDTree(s.X[b[~hors[b]]]).query(s.X)[0]; s.dc = np.minimum(*[np.linalg.norm(s.X - C * [e, 1, 1], axis=1) for e in (1, -1)]); s.V_ = coo_matrix((np.ones(len(s.u) * 2), (np.r_[s.u[:, 0], s.u[:, 1]], np.r_[s.u[:, 1], s.u[:, 0]])), (m, m)).tocsr()
    def normales(s, X, tours=0):
        T = s.T; t = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); n = np.zeros((s.m, 3)); [np.add.at(n, T[:, i], t) for i in range(3)]
        for _ in range(tours): n = unit(n); n = n + s.V_ @ n
        return unit(n)
    def tend(s, X0, libre, mu0):
        """surface tendue ; libre 0 (fixe) a 1 ; rend le deplacement selon la normale"""
        T, m = s.T, s.m; I, J, W, A = [], [], [], np.zeros(m); mu = mu0 + (1 - libre) ** 2 * 200.0; mu[libre < 1e-4] = 1e5
        for i in range(3): a, b, o = T[:, i], T[:, (i + 1) % 3], T[:, (i + 2) % 3]; x, y = X0[a] - X0[o], X0[b] - X0[o]; e = np.linalg.norm(np.cross(x, y), axis=1); ct = np.clip((x * y).sum(1) / np.maximum(e, 1e-9), .02, 8) / 2; I += [a, b]; J += [b, a]; W += [ct, ct]; np.add.at(A, a, e / 6)
        L = coo_matrix((np.concatenate(W), (np.concatenate(I), np.concatenate(J))), (m, m)).tocsr(); L = diags(np.asarray(L.sum(1)).ravel()) - L; A = np.maximum(A, 1e-4); f = splu((L @ diags(1 / A) @ L + diags(mu * A)).tocsc()); X = np.stack([f.solve(mu * A * X0[:, i]) for i in range(3)], 1); n = s.normales(X, 6); D = n * ((X - X0) * n).sum(1)[:, None]; D[libre < 1e-4] = 0; return D
    def tend_uni(s, X0, libre, mu0):
        """tension sur le quadrillage lui-meme (poids egaux) : redresse aussi une nappe repliee sur elle-meme"""
        d = np.asarray(s.V_.sum(1)).ravel(); L = diags(np.ones(s.m)) - diags(1 / np.maximum(d, 1)) @ s.V_; mu = mu0 + (1 - libre) ** 2 * 3.0; mu[libre < 1e-4] = 1e5; f = splu((L.T @ L + diags(mu)).tocsc()); return np.stack([f.solve(mu * X0[:, i]) for i in range(3)], 1)
def applique(dit=True):
    if not ACTIF: return
    s = Peau([n for n in noyau.NAPPES if n.ile in LESQUELS and hasattr(n, "f")]); X0 = s.X; zone = (1 - pas(s.dc, R0, R1)) * pas(s.dbloc, .12, 1.8); fb = pas(s.db, B0, B1); g = X0[:, 0] > 0
    D = s.tend(X0, np.where(g, 0, zone * fb), MU); D[g] = 0; X = X0 + D
    no = s.normales(X); r = np.array([-1, 1, 1.0]); d_ = X0[:, 0] < -1; k = np.flatnonzero((X0[:, 0] > 1) & (s.dc < R1)); Pr, Nr = X[d_] * r, no[d_] * r; e, i = cKDTree(Pr).query(X0[k], k=4); w = 1 / (e + 1e-3) ** 2; w /= w.sum(1)[:, None]; h = (((Pr[i] - X0[k][:, None]) * Nr[i]).sum(2) * w).sum(1); ng = unit((Nr[i] * w[..., None]).sum(1)); rl = lambda a: np.where(s.porte, pas(s.rang, *a), 1)
    X[k] = X0[k] + ng * (h * (zone * rl(RANG))[k] * (1 - pas(np.abs(h), .8, 1.3)))[:, None]
    lg = np.where(g, zone * np.where(s.porte, rl(RANG2), fb), 0)
    if TOURS: X[g] = s.tend_uni(X0 if MODE == 'brut' else X, lg, MUU)[g]
    for _ in range(max(0, TOURS - 1)): X = X + s.tend(X, lg, MUG)
    ld = np.where(g, 0, zone * pas(s.db, .9, 2.0))      # derniere passe sur le quadrillage : defait les petites mailles repliees au coin de la couture
    for z_, l_, k_ in ((~g, ld, MUD), (g, lg, MUD2)):
        if k_: X[z_] = s.tend_uni(X, l_, k_)[z_]
    t = s.T; nt = np.cross(X[t[:, 1]] - X[t[:, 0]], X[t[:, 2]] - X[t[:, 0]]); nn = s.normales(X, 8); rv = (nt * nn[t].sum(1)).sum(1) < 0; rv &= (s.dc[t[:, 0]] < R1) & ~(s.rang[t].min(1) < 3); print('mailles repliees :', int((rv & g[t[:, 0]]).sum()), 'a gauche,', int((rv & ~g[t[:, 0]]).sum()), 'a droite')
    D = X - X0; q = np.linalg.norm(D, axis=1) * 25.4
    if dit: [print("coin %s relache : deplacement moyen %.1f mm, au plus %.1f mm (%s)" % (n_, q[z & (q > .1)].mean(), q[z].max(), X0[z][q[z].argmax()].round(1))) for n_, z in (("gauche", g), ("droit", ~g))]
    Dn = D[s.w]
    for n, U, V, k in s.G:
        Z = Dn[k:k + len(U) * len(V)].reshape(len(U), len(V), 3)
        if np.abs(Z).max() < 1e-4: continue
        h = RG((U, V), Z, method="linear", bounds_error=False, fill_value=None)
        def pose(f0, h=h, U=U, V=V):
            def f(u, v): u, v = np.asarray(u, float), np.asarray(v, float); a, b = np.meshgrid(np.clip(u, U[0], U[-1]), np.clip(v, V[0], V[-1]), indexing="ij"); return f0(u, v) + h(np.stack([a, b], -1))
            return f
        n.f = pose(n.f)
        if getattr(n, "f_haut", None): n.f_haut = pose(n.f_haut)
        n.P = n.f(n.U, n.V)
    return X0, D
