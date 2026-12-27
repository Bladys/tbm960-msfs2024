# -*- coding: utf-8 -*-
"""Lisse la surface de reference pres du nez et du poste de pilotage ; ecrit peau_lisse.npz, lu par surface_lisse.py.     python ajuster_peau_lisse.py      (Python ordinaire, scipy ; 1 a 2 minutes)

Deux feuilles, le nez (devant la couture basse du pare-brise) et la verriere (derriere), sur une grille theta x a : on cherche les rayons U les plus lisses (derivees troisiemes les plus petites) qui restent
  - pres de S partout ; de moins en moins tenus la ou S a un defaut (marche a 125 degres, fin de la grille de la verriere a a -156, dents du raccord derriere le capot) ;
  - pres de la vraie section du capot devant le joint (a -73,15) : la peau du fuselage part donc tangente au capot ;
  - confondus l'un avec l'autre le long de la couture et partout sous son bout (74 degres).
Un filtre a derivees troisiemes laisse passer sans changement toute forme qui varie sur plus de 25 cm."""
import os, sys, time
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.dirname(ICI)]; sys.dont_write_bytecode = True
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import splu
import surface_fuselage as S
import pieces_capot as C

t0 = time.time(); PI = np.pi; DT, DA = np.radians(.5), .5; T = np.arange(361) * DT; A1 = np.arange(-125.0, -67.9, DA); A2 = np.arange(-182.0, -87.9, DA); nt = len(T); TIP = float(S._verriere()[3][-1]); lis = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); G = np.degrees(T)


def capot(a):
    """rayon de la section du capot a l'abscisse a, courbe fine (8 points la ou le maillage du capot en a un)."""
    s = -3.85 - a; P = np.vstack([C.haut(s, 8), C.bas(s, 8)[1:]]); t = np.arctan2(P[:, 0], P[:, 1] - S.Y0); r = np.hypot(P[:, 0], P[:, 1] - S.Y0); o = np.argsort(t, kind="stable"); return np.interp(T, t[o], r[o])


J = S.A_CAPOT; ac = np.where(T <= TIP, S.a_couture(T), np.nan)                    # couture basse du cadre du pare-brise
# ------------------------------------------------------------------ donnees et poids
th1, a1 = np.meshgrid(T, A1, indexing="ij"); th2, a2 = np.meshgrid(T, A2, indexing="ij"); nez = S.pont(th1, a1) + S._corr(th1, a1); D1 = np.where(a1 > J, 0, S.rayon(th1, np.minimum(a1, J)))
for j in np.flatnonzero(A1 > J): D1[:, j] = capot(A1[j])
D2 = S.rayon(th2, a2); c1 = ac[:, None]; dev1 = np.where(np.isnan(c1), True, a1 > c1 + .02); der2 = np.where(np.isnan(c1), True, a2 <= c1 + .02)
W1 = dev1 * 1.0; W2 = der2 * 1.0; g1, g2 = G[:, None], G[:, None]
W1 = W1 * np.where(a1 > J, 40.0, .03 + .97 * lis(-a1, -J + 1, 90.0))                # derriere le joint : la peau est libre de rejoindre le capot
W1 = W1 * (1 + 30 * lis(g1, 108, 120) * lis(-a1, 74, 84))                          # ventre du nez : menton du capot et bombe devant le train, formes vraies
f = lambda g, a: (1 - lis(g, 125.0, 125.6) * (1 - lis(g, 139, 147)) * lis(-a, 101, 105) * (1 - lis(-a, 160, 166)) * .9995)      # sous la marche de 125 degres
W1, W2 = W1 * f(g1, a1), W2 * f(g2, a2); W2 = W2 * (1 + 300 * lis(-a2, 118, 124) * (1 - lis(g2, 118, 124.9))); W1 = W1 * (1 + 40 * lis(g1, 76, 80) * (1 - lis(g1, 118, 124.9)) * lis(-a1, 88, 95)); W2 = W2 * (1 + 300 * lis(-a2, 164, 170))      # portes et glaces : la surface ne bouge pas
W2 = W2 * np.where((g2 > 100) & (g2 <= 125) & (np.abs(a2 + 156.5) < 7), .02, 1.0)
pied = np.exp(-.5 * ((g1 - 60) / 13) ** 2); W1 = W1 * (1 - .55 * pied * lis(-a1, 80, 92) * (g1 < 82)); W2 = W2 * (1 - .55 * pied * (1 - lis(-a2, 101, 112)) * (g2 < 82))      # coin bas du pare-brise : table relevee a 7 mm pres, moins tenue
D1, W1 = np.where(dev1, D1, nez), np.where(dev1, W1, 0); vb = np.maximum(a2, -200); D2 = np.where(der2, D2, S.verriere(np.minimum(th2, S._verriere()[0][-1]), vb)); W2 = np.where(der2, W2, 0)
# ------------------------------------------------------------------ douceur : derivees troisiemes en pouces, dans les deux sens et croisees
R0 = 26.0; LC = 9.0; lam = (LC / (2 * PI)) ** 6; ht = DT * R0


def derive(n, k, h, miroir):
    """matrice (n + 2 r) x n des differences d'ordre k, points ajoutes par symetrie aux bouts (section) ou bord libre (longueur)."""
    c = np.array({0: [1.0], 1: [-.5, 0, .5], 2: [1, -2, 1.0], 3: [-.5, 1, 0, -1, .5]}[k]) / h ** k; r = len(c) // 2; I, Jj, X = [], [], []
    for i in (range(n) if miroir else range(r, n - r)):
        for d, x in zip(range(-r, r + 1), c):
            q = i + d; q = -q if q < 0 else 2 * (n - 1) - q if q > n - 1 else q; I.append(i); Jj.append(q); X.append(x)
    return sp.csr_matrix((X, (I, Jj)), (n, n))


def douceur(m):
    K = sp.csr_matrix((nt * m, nt * m))
    for i, j, w in ((3, 0, 1), (2, 1, 3), (1, 2, 3), (0, 3, 1)): M = sp.kron(derive(nt, i, ht, True), derive(m, j, DA, False), "csr"); K = K + w * (M.T @ M)
    # differences serrees, pour que la grille elle-meme ne puisse pas onduler d'un point sur l'autre
    M = sp.kron(derive(nt, 2, 1, True), sp.identity(m), "csr"); K = K + .02 * (M.T @ M); M = sp.kron(sp.identity(nt), derive(m, 2, 1, False), "csr"); return K + .02 * (M.T @ M)


m1, m2 = len(A1), len(A2); N1, N2 = nt * m1, nt * m2; K = sp.block_diag([lam * douceur(m1), lam * douceur(m2)], "csr"); W = np.r_[W1.ravel(), W2.ravel()]; D = np.r_[D1.ravel(), D2.ravel()]
# couture : les deux feuilles ont le meme rayon le long de la couture ; sous son bout, elles ne font qu'une
I, Jj, X, k = [], [], [], 0
for i in range(nt):
    if G[i] <= np.degrees(TIP):
        L = [(ac[i], 60.0)]
    else: L = [(a, 300.0) for a in A1[(A1 >= A2[0]) & (A1 <= A2[-1])]]
    for a, w in L:
        for A, n, s in ((A1, 0, 1), (A2, N1, -1)):
            v = (a - A[0]) / DA; j = int(np.clip(np.floor(v), 0, len(A) - 2)); t = v - j; m = len(A)
            for q, y in ((j, 1 - t), (j + 1, t)): I.append(k); Jj.append(n + i * m + q); X.append(s * y * w ** .5)
        k += 1
B = sp.csr_matrix((X, (I, Jj)), (k, N1 + N2)); Mx = (sp.diags(W) + K + B.T @ B).tocsc(); print("systeme %d inconnues, %.0f s" % (N1 + N2, time.time() - t0), flush=True)
U = splu(Mx, permc_spec="MMD_AT_PLUS_A", options=dict(SymmetricMode=True, DiagPivotThresh=0.0)).solve(W * D); U1, U2 = U[:N1].reshape(nt, m1), U[N1:].reshape(nt, m2); print("resolu, %.0f s" % (time.time() - t0), flush=True)
for nom, Uu, Dd, Ww, aa in (("nez", U1, D1, dev1 & (a1 < J), a1), ("verriere", U2, D2, der2, a2)):
    e = np.abs(Uu - Dd) * 25.4
    for lo, hi in ((0, 40), (40, 74), (74, 125), (125, 147), (147, 181)):
        q = Ww & (G[:, None] >= lo) & (G[:, None] < hi); print("  %-9s theta %3d-%3d : ecart a S max %.2f mm, p95 %.2f, moyen %.3f" % (nom, lo, hi, e[q].max(), np.percentile(e[q], 95), e[q].mean()))
f = os.path.join(ICI, "peau_lisse.%d.tmp.npz" % os.getpid()); np.savez_compressed(f, T=T, A1=A1, A2=A2, U1=U1, U2=U2, tip=TIP); os.replace(f, os.path.join(ICI, "peau_lisse.npz")); print("ecrit peau_lisse.npz, %.0f s" % (time.time() - t0))
