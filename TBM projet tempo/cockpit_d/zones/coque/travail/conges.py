# -*- coding: utf-8 -*-
"""conges.py : arrondis larges entre deux nappes voisines (cretes des montants, raccord avec le plafond) et joints fins entre panneaux."""
from parois import *
import noyau, math
ANG = math.radians(52)
def conge(A, a0, a1, B, b0, b1, d, U0=0.0, U1=2.0, k=.62, corde=(), mini=None):
    """remplace, de part et d'autre de la ligne commune (V = a1 sur A, V = b1 sur B), les deux surfaces par une seule courbe lisse. d(U) : etendue de l'arrondi de chaque cote, en pouces. corde : intervalles de U ou A suit la corde de B"""
    fA, fB = A.f, B.f; cA, cB = {}, {}
    def sect(U):
        q = tuple(np.round(U, 9))
        if q in cA: return cA[q]
        n = len(U); C = paires(fA, U, np.full(n, float(a1))); D = np.maximum(d(U), 1e-5); r = []; K = []
        for f, v0, v1 in ((fA, a0, a1), (fB, b0, b1)): W_ = v1 - (v1 - v0) * np.linspace(0, .99, 90) ** 1.3; G = f(U, W_[::-1])[:, ::-1]; K.append((W_, np.c_[np.zeros(n), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), axis=1)]))      # longueur de la section comptee depuis la ligne commune
        if mini is not None: w = np.clip((1.45 - U) / .30, 0, 1); lm = np.array([np.interp(a1 - mini, a1 - K[0][0], K[0][1][i]) for i in range(n)]); D = D + w * np.maximum(lm - D, 0)      # le long du montant, l'arrondi part toujours avant la levre, de la meme longueur des deux cotes
        for (f, v0, v1), (W_, S_) in zip(((fA, a0, a1), (fB, b0, b1)), K):
            V = np.array([np.interp(min(D[i], .97 * S_[i, -1]), S_[i], W_) for i in range(n)]); V = np.clip(V, v0 + .01 * (v1 - v0), v1 - 1e-5 * (v1 - v0)); P = paires(f, U, V); T = unit(P - paires(f, U, V - 2e-3 * (v1 - v0))); ch = unit(C - P); co = (T * ch).sum(1); lat = unit(T - co[:, None] * ch); T = np.where((co < math.cos(ANG))[:, None], ch * math.cos(ANG) + lat * math.sin(ANG), T); r += [V, P, P + T * (k * np.linalg.norm(C - P, axis=1))[:, None]]      # depart borne a 52 degres de la corde : pas de repli
        cA[q] = r; return r
    def bez(P0, P1, P2, P3, t): t = t[..., None]; return P0[:, None] * (1 - t) ** 3 + 3 * P1[:, None] * t * (1 - t) ** 2 + 3 * P2[:, None] * t ** 2 * (1 - t) + P3[:, None] * t ** 3
    def fait(f, cote):
        def g(U, V):
            U, V = np.asarray(U, float), np.asarray(V, float); X = f(U, V).copy() if len(U) else f(U, V); m = np.nonzero((U > U0 + 1e-9) & (U < U1 - 1e-9))[0]
            if not len(m): return X
            u = U[m]; VA, A0, A1, VB, B0, B1 = sect(u); v0, v1 = (VA, a1) if cote == 0 else (VB, b1); t = (V[None] - v0[:, None]) / (v1 - v0)[:, None]; ok = t > 0; t = np.clip(t, 0, 1) * .5; Y = bez(A0, A1, B1, B0, t if cote == 0 else 1 - t)
            if cote == 0:
                for i0, i1 in corde:
                    h = (u > i0 + 1e-9) & (u < i1 - 1e-9)
                    if h.any(): e = np.array([max(i0, U0 + 1e-6), i1]); s = sect(e); M_ = bez(s[1], s[2], s[5], s[4], np.array([[.5], [.5]]))[:, 0]; w = ((u[h] - i0) / (i1 - i0))[:, None]; Y[h] += ((M_[0] * (1 - w) + M_[1] * w) - bez(A0[h], A1[h], B1[h], B0[h], np.full((h.sum(), 1), .5))[:, 0])[:, None] * ((2 * t[h]) ** 2)[..., None]
            Z = X[m]; Z[ok] = Y[ok]; X[m] = Z; return X
        return g
    nA, nB = fait(fA, 0), fait(fB, 1); A.f, B.f = nA, nB; A.P, B.P = A.f(A.U, A.V), B.f(B.U, B.V)
def paires_f(f, U, W):
    """f aux points (U[i], W[i, j]) : la grille (U, V fins) est calculee une fois, puis lue par spline le long de V"""
    U, W = np.asarray(U, float), np.asarray(W, float)
    if not W.size: return np.empty(W.shape + (3,))
    V = np.unique(np.r_[np.linspace(W.min(), W.max(), 97), W.min(), W.max()]) if W.max() - W.min() > 1e-9 else np.array([W.min() - 1e-3, W.min()]); G = f(U, V); o = np.empty(W.shape + (3,))
    from scipy.interpolate import CubicSpline
    for i in range(len(U)): o[i] = CubicSpline(V, G[i])(W[i]) if len(V) > 3 else G[i][-1:] + (W[i][:, None] - V[-1]) * (G[i][-1] - G[i][0]) / (V[-1] - V[0])
    return o
ETENDUE = [(0, .26), (.25, .40), (.45, .55), (.62, .80), (.8, 1.35), (1.0, 2.0), (1.25, 2.4), (1.5, 1.9), (1.72, 1.05), (1.9, .32), (2, 0)]      # po : crete serree en bas du montant, large en haut (photo D)
d_montant = lambda U: pch(np.clip(U, 0, 2), ETENDUE)
def ruban(noeud, ile, P, N, larg=1.1, h=.40, fin="noir_mat"):
    """joint fin et sombre, cuit dans la carte : ruban de `larg` mm centre sur la ligne P, a h mm au-dessus des normales N"""
    P, N = np.asarray(P, float), unit(np.asarray(N, float)); T = unit(np.gradient(P, axis=0)); S = unit(np.cross(T, N)); V = np.stack([P + S * x * larg / 2 * MM + N * (h - .25 * abs(x)) * MM for x in (-1, 0, 1)], 1); m = len(P); Q = np.array([(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(m - 1) for j in (0, 1)]); V = V.reshape(-1, 3); g = np.cross(V[Q[:, 1]] - V[Q[:, 0]], V[Q[:, 2]] - V[Q[:, 0]]); Q = Q if (g * np.repeat(N[:-1], 2, 0)).sum() > 0 else Q[:, ::-1]; return Brut(noeud, ile, V, Q, fin)
def nap(noeud, ile): return next(n for n in noyau.NAPPES if n.noeud == noeud and n.ile == ile)
def bord_n(N, U, V, dans):
    """points et normales (vers celui qui regarde) d'une nappe le long de V constant"""
    U = np.asarray(U, float); P = N.f(U, np.array([V, V + dans * 1e-2])); T = np.gradient(P[:, 0], axis=0); n = unit(np.cross(T, P[:, 1] - P[:, 0])); c = np.array([0, 12.0, -135.0]); s = np.sign(((c - P[:, 0]) * n).sum(1)); return P[:, 0], n * s[:, None]
def droite():
    """arrondi du montant droit et du ciel : une seule fois ; le montant gauche en est le miroir (porte.montant_gauche)"""
    pb = nap("COQ_PLAFOND", "pb")
    if not getattr(pb, "arrondi", False): conge(nap("COQ_PAROI_D", "vitre_d"), 7, 11, pb, 5, 7, d_montant, mini=7.75); pb.arrondi = True
def tout(): droite()
def joints():
    """lignes sombres fines entre panneaux, dans la forme haute seulement (elles passent dans la carte) : tour du bloc de plafond, limite clair / beige"""
    import haut; T = lambda a, b, n=160: np.linspace(a, b, n)
    def bord(noeud, ile, nom, u, v, larg):
        P, N = bord_n(nap(noeud, ile), u, v, -1); return ruban(noeud, "joint_" + nom, P, N, larg)
    def travers(noeud, ile, nom, u, v, larg, du=1e-3):
        n = nap(noeud, ile); v = np.asarray(v, float); P = n.f(np.array([u, u + du]), v); t = np.gradient(P[0], axis=0); N = unit(np.cross(t, P[1] - P[0])); s = np.sign(((np.array([0, 12.0, -135.0]) - P[0]) * N).sum(1)); return ruban(noeud, "joint_" + nom, P[0], N * s[:, None], larg)
    bord("COQ_PAROI_D", "vitre_d", "bloc_d", T(2.002, 2.998), 11, 2.2); bord("COQ_PAROI_G", "entourage_porte", "bloc_g", T(2.002, 2.998), 7, 2.2)
    bord("COQ_PAROI_D", "vitre_d", "limite_d", T(4.002, 4.995), 11, 2.1)
    travers("COQ_PAROI_G", "entourage_porte", "limite_ar", 4.0, T(2.0, 6.98, 40), 2.1); import porte; travers("COQ_PAROI_G", "entourage_porte", "limite_av", porte.LIM_AV[0], T(2.0, 6.98, 40), 2.1)
