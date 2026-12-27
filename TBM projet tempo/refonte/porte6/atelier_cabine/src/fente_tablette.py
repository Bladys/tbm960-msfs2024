# -*- coding: utf-8 -*-
"""Fente du logement de la tablette Raystudio, dans le fond du creux de la planche de bord (TBM960_CABINE). numpy seul.

Avant la coupe du fuselage en quatre modeles, tablette/integre_tablette.py la percait apres l'export dans TBM960_FUSELAGE_LOD0 et LOD1. L'exporteur la perce maintenant dans ses tableaux, avant les calculs de vues et
d'allegement : aucun niveau ne peut la perdre. Meme contour et memes triangles qu'avant. Cotes : tablette/sortie/config/logement.json (les memes dans refonte/tablette)."""
import numpy as np

FENTE = (-.3625, -.1735, .465771, .480829); FOND = -2.86639                       # x0, x1, y0, y1 de la fente et plan du fond du creux, qui regarde le pilote (metres, repere des modeles)
croix = lambda a, b: float(a[0] * b[1] - a[1] * b[0])


def _anneau(ext, trou):
    """triangles entre un contour convexe et un trou convexe, tous deux dans le sens direct. ext puis trou : numeros 0..n-1 et n..n+m-1"""
    n, m = len(ext), len(trou); c = trou.mean(0); T = []; an = lambda p: np.arctan2(*(p - c)[::-1]) % (2 * np.pi); i0 = min(range(n), key=lambda i: an(ext[i])); k0 = min(range(m), key=lambda k: an(trou[k])); i = k = 0
    angle = lambda P, o, q: an(P[(o + q) % len(P)]) + (2 * np.pi if q == len(P) else 0)
    while i < n or k < m:
        a, b = (i0 + i) % n, n + (k0 + k) % m
        if k == m or (i < n and angle(ext, i0, i + 1) <= angle(trou, k0, k + 1)): T.append((a, (i0 + i + 1) % n, b)); i += 1
        else: T.append((a, n + (k0 + k + 1) % m, b)); k += 1
    return np.array(T)


def perce(P, C, N, U):
    """P sommets ; C (t, 3) ; N (t, 9) ; U (t, 6). Rend (P, C, N, U, triangle d'origine de chacun, triangles neufs), ou None s'il n'y a plus de matiere a la place de la fente."""
    X = np.asarray(P, float)[C]; x0, x1, y0, y1 = FENTE; D = X[..., :2]; n = np.asarray(N, float).reshape(-1, 3, 3); u = np.asarray(U, float).reshape(-1, 3, 2)
    k = np.flatnonzero((np.abs(X[..., 2] - FOND) < 3e-4).all(1) & (n[..., 2] < -.999).all(1) & (D[..., 0].min(1) < x1) & (D[..., 0].max(1) > x0) & (D[..., 1].min(1) < y1) & (D[..., 1].max(1) > y0))
    if not len(k) or not _dedans(D[k]).any(): return None
    cle = {}; ordre = []                                                          # contour du fond du creux, coins reunis par leur position
    for t in k:
        for c in range(3): ordre += [(t, c)] if cle.setdefault(tuple(np.round(X[t, c, :2], 5)), len(ordre)) == len(ordre) else []
    R = [[cle[tuple(np.round(X[t, c, :2], 5))] for c in range(3)] for t in k]; bords = {(t[i], t[(i + 1) % 3]) for t in R for i in range(3)}; bords = {e for e in bords if e[::-1] not in bords}; suite = dict(bords); assert len(suite) == len(bords) == len(ordre), "fond du creux inattendu : %d bords, %d coins" % (len(bords), len(ordre))
    L = [next(iter(sorted(suite)))]
    while suite[L[-1]] != L[0]: L.append(suite[L[-1]])
    assert len(L) == len(ordre), "le fond du creux n'est pas d'un seul tenant"; A = lambda V: np.array([V[ordre[i]] for i in L], float); Q = A(X)[:, :2]; aire = lambda V: .5 * float(np.sum(V[:, 0] * np.roll(V[:, 1], -1) - np.roll(V[:, 0], -1) * V[:, 1])); sens = np.sign(aire(Q))
    if sens < 0: L = L[::-1]; Q = Q[::-1]
    H = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float); cote = lambda i: Q[(i + 1) % len(Q)] - Q[i]; assert min(croix(cote(i), cote((i + 1) % len(Q))) for i in range(len(Q))) > -1e-9, "contour non convexe"
    assert min(croix(cote(i), h - Q[i]) / np.linalg.norm(cote(i)) for i in range(len(Q)) for h in H) > .002, "la fente sort du fond du creux"
    T = _anneau(Q, H); V = np.r_[Q, H]; S = np.array([aire(V[t]) for t in T]); assert (S > 0).all() and abs(S.sum() - aire(Q) + aire(H)) < 1e-9, "anneau mal ferme"
    co, *_ = np.linalg.lstsq(np.c_[Q, np.ones(len(Q))], A(u), rcond=None); e = np.abs(np.c_[Q, np.ones(len(Q))] @ co - A(u)).max(); assert e < 2e-4, "image du fond du creux non affine : %.5f" % e
    num = np.r_[[C[ordre[i]] for i in L], len(P) + np.arange(4)]; nm = A(n).mean(0); nm /= np.linalg.norm(nm); no = np.r_[A(n), np.tile(nm, (4, 1))]; uv = np.r_[A(u), np.c_[H, np.ones(4)] @ co]; T = T if sens > 0 else T[:, ::-1]
    garde = np.ones(len(C), bool); garde[k] = False; s = np.r_[np.flatnonzero(garde), np.full(len(T), k[0])]; neuf = np.r_[np.zeros(garde.sum(), bool), np.ones(len(T), bool)]; o = np.argsort(s, kind="stable")      # les triangles neufs prennent la place des anciens
    return np.r_[P, np.c_[H, np.full(4, A(X)[:, 2].mean())].astype(np.asarray(P).dtype)], np.r_[C[garde], num[T]][o], np.r_[N[garde], no[T].reshape(-1, 9).astype(N.dtype)][o], np.r_[U[garde], uv[T].reshape(-1, 6).astype(U.dtype)][o], s[o], neuf[o]


def _dedans(D):
    """triangles (t, 3, 2) qui couvrent le milieu de la fente"""
    m = np.array([(FENTE[0] + FENTE[1]) / 2, (FENTE[2] + FENTE[3]) / 2]); a, b = D, np.roll(D, -1, 1); w = (b[..., 0] - a[..., 0]) * (m[1] - a[..., 1]) - (b[..., 1] - a[..., 1]) * (m[0] - a[..., 0]); return (w >= 0).all(1) | (w <= 0).all(1)


def ouverte(X, marge=.006):
    """vrai si aucun triangle (t, 3, 3) tourne vers le pilote ne bouche le milieu de la fente"""
    X = np.asarray(X, float); X = X[(np.abs(X[..., 2] - FOND) < marge).all(1)]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); return not (_dedans(X[..., :2]) & (n[:, 2] < 0)).any()
