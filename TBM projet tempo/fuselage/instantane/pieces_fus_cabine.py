# -*- coding: utf-8 -*-
"""Module `cabine` : interieur du fuselage vu par les portes ouvertes et les vitres (groupe FUSELAGE, atlas C).
Repere H = (x, y, a) en pouces. References : photo guide_p17.png calee (rms 0,15 in), photo hls_vyb.png calee (poste, rms 4 px), photo laterale tbm910_cockpit.jpg calee (profil du poste), figures 7.3.6 a 7.3.19 du manuel.
Sieges : repere local (x lateral, exterieur > 0 ; y hauteur dans H ; q vers l'avant de l'occupant), pose ensuite dans H.
Construction partielle pour les essais : variable d'environnement CABINE=sieges,coque,poste,divers."""
import os, math, importlib
import numpy as np
from geo import *
import formes as X
import fonte as C
import tolerie as T
import surface_fuselage as S
import cotes_fuselage as F

G_, D_ = 1, -1
YT, XT, XB, YP = F.Y_TABLETTE, F.X_TABLETTE, F.X_BAS, F.PLANCHER
DECORS, LIGNES, FEUX = [], [], []


# ================================================================== outils
def ipl(x, table):
    """interpolation lineaire par une table [(x, y), ...]"""
    t = np.asarray(table, float); return np.interp(x, t[:, 0], t[:, 1])


def doux(x, table):
    """interpolation lisse (cubique monotone par morceaux) par une table [(x, y), ...]"""
    t = np.asarray(table, float); X0, Y = t[:, 0], t[:, 1]; h = np.diff(X0); s = np.diff(Y) / h; m = np.zeros(len(X0)); m[0], m[-1] = s[0], s[-1]
    for i in range(1, len(X0) - 1):
        m[i] = 0 if s[i - 1] * s[i] <= 0 else 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / s[i - 1] + (h[i] + 2 * h[i - 1]) / s[i])
    x = np.clip(np.asarray(x, float), X0[0], X0[-1]); i = np.clip(np.searchsorted(X0, x) - 1, 0, len(h) - 1); u = (x - X0[i]) / h[i]
    return (2 * u ** 3 - 3 * u ** 2 + 1) * Y[i] + (u ** 3 - 2 * u ** 2 + u) * h[i] * m[i] + (-2 * u ** 3 + 3 * u ** 2) * Y[i + 1] + (u ** 3 - u ** 2) * h[i] * m[i + 1]


def nappe(G, fin, fins=None, boucle=True, bouts=(True, True), bombe=0.0, coupe=0):
    """Solide tendu sur une grille G (m sections, n points, 3) ; sections fermees si boucle ; bouts fermes par un eventail (bombe : saillie du centre). fins : finition par colonne. coupe : colonne ou commence la decoupe d'UV."""
    G = np.asarray(G, float); m, n, _ = G.shape
    if coupe: G = np.roll(G, -coupe, 1); fins = (list(fins[coupe:]) + list(fins[:coupe])) if fins else None
    k = n if boucle else n - 1; du = np.linalg.norm(np.roll(G, -1, 1) - G, axis=2).max(0); u = np.r_[0, np.cumsum(du[:k])]; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).max(1))]; P = Piece(); Q, U, M = [], [], []
    for i in range(m - 1):
        for j in range(k):
            l = (j + 1) % n; Q.append((i * n + j, i * n + l, (i + 1) * n + l, (i + 1) * n + j)); U.append([(u[j], v[i]), (u[j + 1], v[i]), (u[j + 1], v[i + 1]), (u[j], v[i + 1])]); M.append(fins[j] if fins else fin)
    V = [G.reshape(-1, 3)]; o = m * n
    for s, (b, i, i1) in enumerate(((bouts[0], 0, 1), (bouts[1], m - 1, m - 2))):
        if not b or not boucle: continue
        c = G[i].mean(0); ax = c - G[i1].mean(0); ax = ax / max(np.linalg.norm(ax), 1e-9); V.append((c + bombe * ax)[None]); e = G[i] - c; x = e[np.linalg.norm(e, axis=1).argmax()]; x = x / np.linalg.norm(x); y = np.cross(ax, x)
        for j in range(n):
            l = (j + 1) % n; f = (i * n + j, i * n + l, o); w = [(float(e[j] @ x), float(e[j] @ y)), (float(e[l] @ x), float(e[l] @ y)), (0.0, 0.0)]; w = [(a + 300 + 100 * s, b_) for a, b_ in w]
            if s == 0: f, w = f[::-1], w[::-1]
            Q.append(f); U.append(w); M.append(fins[j] if fins else fin)
        o += 1
    return P.ajoute(np.concatenate(V), Q, U, M)


def feuille(Gi, Ge, fin, fin_dos=None):
    """solide mince entre deux grilles de meme taille (m, n, 3) : face vue Gi, dos Ge, chants en quadrilateres"""
    Gi, Ge = np.asarray(Gi, float), np.asarray(Ge, float); m, n, _ = Gi.shape; o = m * n; Q, U, M = [], [], []; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Gi, axis=1), axis=2).max(0))]; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Gi, axis=0), axis=2).max(1))]
    for i in range(m - 1):
        for j in range(n - 1): f = (i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j); w = [(u[j], v[i]), (u[j + 1], v[i]), (u[j + 1], v[i + 1]), (u[j], v[i + 1])]; Q += [f, tuple(o + q for q in f[::-1])]; U += [w, [(x * .1 - 400, y * .1) for x, y in w[::-1]]]; M += [fin, fin_dos or fin]
    b = [j for j in range(n)] + [i * n + n - 1 for i in range(1, m)] + [(m - 1) * n + j for j in range(n - 2, -1, -1)] + [i * n for i in range(m - 2, 0, -1)]; W = Gi.reshape(-1, 3)[b]; L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(W, -1, 0) - W, axis=1))]
    for i in range(len(b)): j = (i + 1) % len(b); e = [float(np.linalg.norm(Gi.reshape(-1, 3)[b[k]] - Ge.reshape(-1, 3)[b[k]])) for k in (i, j)]; Q.append((b[i], o + b[i], o + b[j], b[j])); U.append([(L[i], -60.0), (L[i], -60.0 - e[0]), (L[i + 1], -60.0 - e[1]), (L[i + 1], -60.0)]); M.append(fin)
    return Piece().ajoute(np.concatenate([Gi.reshape(-1, 3), Ge.reshape(-1, 3)]), Q, U, M)


def dessus_assise(A, x, q, l=.87):
    """point du dessus de l'assise releve au plus haut sur la largeur d'une sangle posee en travers"""
    P = [sur_assise(A, x, z) for z in (q - l, q, q + l)]; p = P[1].copy(); p[1] = max(r[1] for r in P); return p


def devant_dossier(B, x, h, n, l=.87):
    """point de la face avant du dossier avance au plus haut sur la largeur d'une sangle verticale"""
    P = [sur_dossier(B, x + k, h) for k in (-l, 0, l)]; return P[1] + n * max(0.0, max(float((r - P[1]) @ n) for r in P))


def normales_grille(G, boucle=True):
    """normales approchees d'une grille de points (m, n, 3)"""
    a = np.gradient(G, axis=0); b = (np.roll(G, -1, 1) - np.roll(G, 1, 1)) if boucle else np.gradient(G, axis=1); N = np.cross(b, a); return N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)


def ruban(P, N, l=.05, h=.012, fin="couture_claire"):
    """fil de couture : bandelette ouverte posee a h au-dessus d'une surface, le long de P (k, 3) de normales N"""
    P, N = np.asarray(P, float), np.asarray(N, float); t = np.gradient(P, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); w = np.cross(N, t); w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9); k = len(P)
    V = np.concatenate([P + h * N - w * l / 2, P + h * N + w * l / 2]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; Q = [(i, k + i, k + i + 1, i + 1) for i in range(k - 1)]; b = np.cross(V[Q[0][1]] - V[Q[0][0]], V[Q[0][3]] - V[Q[0][0]])
    if b @ N[0] < 0: Q = [q[::-1] for q in Q]
    d = np.r_[s, s]; U = [[(float(d[i] % 9.0 if False else d[i]), 0.0 if i < k else l) for i in q] for q in Q]; return Piece().ajoute(V, Q, U, fin)


def sangle(P, N, l=1.75, e=.07, fin="garniture_grise", fin2=None):
    """sangle textile : section rectangulaire (l, e) posee le long de P, face tournee vers N"""
    P, N = np.asarray(P, float), np.asarray(N, float); N = np.broadcast_to(N, P.shape); t = np.gradient(P, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); N = N - (N * t).sum(1, keepdims=True) * t; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); w = np.cross(N, t); G = np.stack([P - w * l / 2, P + w * l / 2, P + w * l / 2 + N * e, P - w * l / 2 + N * e], 1)
    return nappe(G, fin, coupe=0)


def pose(p, cote, x=0.0, a=0.0, sens=1):
    """du repere local (x lateral exterieur, y, q vers l'avant de l'occupant) vers H : cote +1 gauche, -1 droite ; sens +1 occupant tourne vers le nez, -1 vers l'arriere"""
    M = np.eye(4); M[0, 0] = cote; M[2, 2] = sens; M[0, 3] = cote * x; M[2, 3] = a; return p.T(M)


# ================================================================== sieges
def rc(l, h, r=0.0, cx=0.0, cy=0.0):
    """rectangle a coins arrondis en deux facettes : petites pieces"""
    return X.rect(l, h, r, cx, cy, 45)


def _demi_dossier(hw, wc, bb, th, z0, gc, gb, gch):
    """moitie x > 0 d'une section de dossier : (x, z) du milieu de la face avant au milieu du dos ; gc, gb : creux de couture horizontale au centre et sur les bourrelets ; gch creux des coutures de chant"""
    w = hw - wc; return np.array([(0, z0 - gc), (wc - .42, z0 + .04 - gc), (wc - .09, z0 - .07 - .6 * gc), (wc, z0 - .24), (wc + .09, z0 - .04 - .6 * gb), (wc + .16 * w, z0 + .55 * bb - gb), (wc + .42 * w, z0 + bb - gb), (wc + .70 * w, z0 + .86 * bb - gb), (wc + .90 * w, z0 + .30 * bb - .8 * gb), (hw - .06, z0 - .12 * th), (hw, z0 - .34 * th), (hw - .01, z0 - .50 * th), (hw - .02 - gch, z0 - .54 * th), (hw - .02, z0 - .58 * th), (hw - .05, z0 - .76 * th), (hw - .09 - gch, z0 - .80 * th), (hw - .12, z0 - .84 * th), (hw - .55, z0 - th + .05), (hw - 1.6, z0 - th - .04), (0, z0 - th - .12)])


S1, S2, S3 = 2.0, 11.3, 13.85                      # hauteurs des coutures mesurees sur p17 : lombaire, bourrelets (au bord du panneau), tete
H_DOS = np.array([-1.75, -1.15, .3, S1 - .14, S1, S1 + .14, 2.7, 4.4, 6.6, 8.8, S2 - .8, S2 - .15, S2, S2 + .15, 12.6, S3 - .15, S3, S3 + .15, 15.4, 16.8, 17.7, 18.4, 18.95, 19.25, 19.4])


def dossier(hw=(9.3, 7.55), haut=19.4, incl=15.2, hip=(-.5, -9.3), bandeau="cuir_noir", fin="cuir_clair", dos="cuir_clair", ep=1.0, lift=2.4, tap=None):
    """dossier a panneau central en sablier, bourrelets, boudin lombaire et bandeau de chant ; hw : demi-largeurs exterieure et interieure depuis le milieu du panneau (le bourrelet exterieur est bien plus large) ; tap : table (hauteur, facteur) des largeurs, a la place de celles des sieges passagers ; rend (piece, coutures, grille, normales)"""
    H = H_DOS; kw = (hw[0] + hw[1]) / 16.85; HE = doux(H, [(-1.75, .85), (-1.15, .885), (.3, .905), (1.8, .905), (2.2, .94), (3.0, .985), (4.5, 1.0), (13.5, 1.0), (15.5, .985), (16.8, .93), (17.9, .835), (18.7, .70), (19.2, .50), (19.4, .38)]) * hw[0]; HI = doux(H, [(-1.75, .90), (-1.15, .93), (1.8, .94), (2.3, .97), (3.5, 1), (16.6, 1), (17.7, .975), (18.4, .905), (18.95, .78), (19.25, .64), (19.4, .50)]) * hw[1]; WC = doux(H, [(-1.75, 3.7), (2, 3.84), (6, 4.5), (10.9, 5.37), (12.5, 5.15), (13.85, 4.75), (17.7, 3.84), (19.4, 3.2)]) * kw
    BB = doux(H, [(-1.75, .15), (0, .4), (2, .5), (4, 1.05), (7, 1.35), (11, 1.25), (14, .9), (17, .45), (19.4, .05)]); TH = doux(H, [(-1.75, 2.3), (-1.15, 3.2), (.5, 3.8), (3, 4.1), (10, 4.0), (15, 3.6), (17.5, 2.9), (18.9, 2.1), (19.4, 1.1)]) * ep; Z0 = doux(H, [(-1.75, -.75), (-1.15, -.05), (.2, .45), (1.9, .30), (2.5, .22), (4, .12), (10, -.02), (15, .0), (17.6, .0), (18.8, -.30), (19.4, -.85)])
    if tap: HE, HI = doux(H, tap) * hw[0], doux(H, tap) * hw[1]
    ligne = lambda s: np.exp(-((H - s) / .02) ** 2); G1, G2, G3 = ligne(S1), ligne(S2), ligne(S3); g = np.where(H < S2, np.exp(-((H - S2) / 3.4) ** 2), np.exp(-((H - S2) / 3.0) ** 2)); L = []
    for i, h in enumerate(H):
        E_ = []
        for HW, h0 in ((HE[i], hw[0]), (HI[i], hw[1])):
            d = _demi_dossier(HW, WC[i], BB[i], TH[i], Z0[i], .15 * G1[i] + .13 * G3[i], .15 * G1[i] + .15 * G2[i], .09); av = np.zeros(len(d)); av[4:9] = np.clip((d[4:9, 0] - WC[i]) / (HW - WC[i]), 0, 1); av[9:13] = [1, .9, .55, .3]; E_.append((d, av * lift * g[i] * (HW / h0)))
        (d, ve), (e, vi) = E_; m = np.concatenate([d, e[-2:0:-1] * [-1, 1]]); dy = np.concatenate([ve, vi[-2:0:-1]]); L.append(np.stack([m[:, 0], (h + dy) * haut / 19.4, m[:, 1]], 1))
    A = np.array(L); r = math.radians(incl); y, z = A[..., 1].copy(), A[..., 2].copy(); A[..., 1] = hip[0] + y * math.cos(r) + z * math.sin(r); A[..., 2] = hip[1] - y * math.sin(r) + z * math.cos(r)
    n = A.shape[1]; demi = [fin] * 12 + [bandeau] * 3 + [dos] * 4; fins = demi + demi[::-1]; p = nappe(A[:, ::-1], fin, fins=fins[::-1], bombe=.12); N = normales_grille(A); N *= np.sign(N[10, 0, 2]); co = []
    for j in (4, 11, 16):
        for jj in (j, n - j): i0 = 2 if j == 4 else 1; co.append(ruban(A[i0:-2, jj], N[i0:-2, jj]))
    return p, somme(co), A, N


def appui_tete(hw=3.87, h=5.3, ep=3.7, base=17.4, incl=15.2, hip=(-.5, -9.3), z=-.35, fin="cuir_clair", smile=1.0, larg=None):
    """appui-tete : coussin arrondi a couture basse en sourire, presque droit en haut"""
    U = np.array([0, .03, .10, .22, .38, .56, .74, .88, .96, 1.0]); L = []; n = 20; t = np.linspace(0, 2 * math.pi, n, endpoint=False) - math.pi / 2
    for u in U:
        w = hw * float(doux(u, larg or [(0, .76), (.03, .85), (.10, .94), (.22, .99), (.38, 1.0), (.56, .985), (.74, .955), (.88, .885), (.96, .78), (1, .63)])); e = ep * float(doux(u, [(0, .50), (.03, .66), (.10, .84), (.22, .97), (.38, 1.0), (.6, .96), (.8, .82), (.92, .62), (1, .36)])); c, s = np.cos(t), np.sin(t); m = 2.0 / 3.9; x = w * np.sign(c) * np.abs(c) ** m; q = e / 2 * np.sign(s) * np.abs(s) ** m
        L.append(np.stack([x, np.full(n, base + u * h) + smile * (1 - u) ** 2 * (np.abs(x) / hw) ** 2, z - q], 1))
    A = np.array(L); r = math.radians(incl); y, zz = A[..., 1].copy(), A[..., 2].copy(); A[..., 1] = hip[0] + y * math.cos(r) + zz * math.sin(r); A[..., 2] = hip[1] - y * math.sin(r) + zz * math.cos(r)
    I = [16, 17, 18, 19, 0, 1, 2, 3, 4]; a = A[2]; N = a[I] - a.mean(0); return nappe(A, fin, bombe=.10, coupe=5), ruban(a[I], N / np.linalg.norm(N, axis=1, keepdims=True))


# chemin du dessus de l'assise au nez roule : (q, y, gorge de couture, hauteur des bourrelets, retrait lateral) ; dessus en pente vers le dossier, bourrelets releves vers l'avant (p17)
CH_ASSISE = [(-11.4, -2.75, 0, 0, .90), (-11.0, -2.25, 0, 0, .955), (-10.1, -2.0, 0, 0, .985), (-8.0, -1.70, 0, 0, 1), (-4.6, -1.15, 0, .08, 1), (-1.6, -.66, 0, .40, 1), (1.0, -.29, 0, .82, 1), (3.0, -.03, 0, 1.15, 1), (4.84, .20, 0, 1.44, 1), (5.0, .21, 1, 1.46, 1), (5.16, .23, 0, 1.48, 1), (6.6, .40, 0, 1.55, 1), (7.8, .40, 0, 1.44, .998), (8.7, .10, 0, 1.18, .995), (9.3, -.58, 0, .88, .99), (9.6, -1.5, 0, .60, .983), (9.65, -2.5, 0, .40, .97), (9.5, -3.45, 0, .25, .94), (9.05, -4.25, 0, .12, .885), (8.3, -4.72, 0, .04, .80)]
AV_ASSISE = 13                                     # sections du dessus (utile pour poser les sangles)


def assise(ext, int_, wc=((-9, 4.5), (0, 3.7), (9, 3.42)), long=1.0, bandeau="cuir_noir", fin="cuir_clair", dessous="garniture_noire", yb=-4.85, ch=None, b_=1.0):
    """coussin d'assise : panneau central, bourrelets, nez roule. ext, int_ : tables (q, demi-largeur) vers l'exterieur et l'interieur"""
    L = []
    for k, (q, y, g, b, rond) in enumerate(ch or CH_ASSISE):
        q = q * long; j_ = max(0, k - 10); I = np.array([min(q, 5.4 * long) - .04 * j_, yb + .03 * j_]); c = np.array([q, y]); d = c - I; l = np.linalg.norm(d); d = d / l; cre = .15 * g; S_ = []; wq = float(doux(min(q, 9.0), wc))
        for sg, tb in ((1, ext), (-1, int_)): S_.append([(sg * x, *(c + d * o)) for x, o in _flanc_assise(float(doux(min(q, 9.0), tb)) * rond, wq, b * b_, cre, l, sg > 0)])
        L.append(S_[0] + [(0.0, *(c - d * l))] + S_[1][:0:-1])
    A = np.array(L)[..., [0, 2, 1]]; n = A.shape[1]; demi = [fin] * 12 + [bandeau] * 3 + [fin] * 3 + [dessous]; p = nappe(A, fin, fins=demi + demi[::-1], bombe=.05); N = normales_grille(A); N *= np.sign(N[5, 0, 1]); co = []; m = len(A)
    for j in (4, 11, 16):
        for jj in (j, n - j): co.append(ruban(A[1:m - 2, jj], N[1:m - 2, jj]))
    return p, somme(co), A, N


def _devant(r):
    """points du dessus (ou de la face avant) d'une section de coussin, ranges par x croissant"""
    s = np.r_[r[-8:], r[:9]]; return s[np.argsort(s[:, 0])]


def sur_assise(A, x, q):
    """point du dessus de l'assise en (x, q)"""
    H = A[1:AV_ASSISE + 1]; Q = H[:, 0, 2]; i = int(np.clip(np.searchsorted(Q, q) - 1, 0, len(Q) - 2)); t = float(np.clip((q - Q[i]) / (Q[i + 1] - Q[i]), 0, 1)); y = [np.interp(x, _devant(r)[:, 0], _devant(r)[:, 1]) for r in (H[i], H[i + 1])]
    return np.array([x, y[0] * (1 - t) + y[1] * t, q])


def sur_dossier(A, x, h):
    """point de la face avant du dossier a la hauteur h (0 a 20), abscisse x"""
    k = float(np.interp(h, H_DOS, np.arange(len(H_DOS)))); i = int(np.clip(math.floor(k), 0, len(A) - 2)); t = k - i; R = [np.array([np.interp(x, _devant(r)[:, 0], _devant(r)[:, c]) for c in range(3)]) for r in (A[i], A[i + 1])]
    return R[0] * (1 - t) + R[1] * t


def boucle_ceinture(M):
    """boucle : boitier noir, pene et plaquette chromes"""
    return X.bloc(rc(1.7, 2.3, .35), 0, .62, .10, "plastique_noir").T(M) + X.bloc(rc(1.0, .75, .12, 0, .55), .60, .68, .03, "rouge_vif").T(M) + X.bloc(rc(1.9, 1.0, .25, 0, 1.75), .18, .34, .03, "inox_poli").T(M)


def ferrure_epaule(M):
    """ferrure chromee de renvoi de sangle, a l'epaule du dossier"""
    return X.bloc(rc(2.5, 1.35, .45), 0, .16, .05, "chrome").T(M) + X.bloc(rc(2.2, .42, .2, 0, -.2), .10, .42, .08, "chrome").T(M)


PLEIN = [(-11, 8.9), (0, 9.3), (9, 9.3)]                                                               # siege arriere droit, demi-largeur exterieure depuis le milieu du panneau [M]
ESCALIER = [(-11, 8.9), (0, 9.3), (4.0, 9.25), (4.9, 8.6), (5.6, 8.3), (9, 8.2)]                        # cote exterieur gauche : l'escalier releve du module voisin occupe x > 17,9 devant a = -217,5
SANGLE = "couture_claire"                                                                              # sangles creme (p17) : la finition textile claire existante


TETE_PI = [(0, .80), (.03, .88), (.10, .96), (.18, 1.0), (.35, .97), (.55, .90), (.75, .80), (.88, .68), (.95, .54), (1, .38)]        # appui-tete des sieges avant, en ecusson ; forme ajustee sur les silhouettes de hls_vyb et de dh_pilote
DOS_PI = [(-1.75, .85), (0, .875), (2, .89), (4.5, .92), (8.0, .97), (11.7, 1.0), (14.4, .934), (16.7, .847), (18.25, .77), (19.0, .714), (19.4, .653)]      # dossier des memes sieges : large aux epaules, puis fuyant vers la tete


def _flanc_assise(hw, wc, b, cre, l, ext):
    """demi-section d'assise, du milieu du panneau au bord inferieur : l'exterieur monte vite et s'arrondit, l'interieur monte jusqu'au bord"""
    w = hw - wc; dl = lambda f, v: min(v, f * l); f, g, e0, e1, e2 = ((.16, .42, .74), (.66, 1.0, .82), (.72, .46), (.22, .22), .14) if ext else ((.30, .62, .87), (.36, .84, 1.0), (.44, .93), (.11, .72), .48); k = e2 * b
    return [(0, -cre), (wc - .4, .02 - cre), (wc - .09, -.07 - .6 * cre), (wc, -.24), (wc + .09, -.04 - .5 * cre)] + [(wc + a * w, c * b - cre) for a, c in zip(f, g)] + [(hw - e0[0], e0[1] * b - .04), (hw - e1[0], e1[1] * b - dl(.08, .28)), (hw, k - dl(.20, .80)), (hw - .01, k - dl(.27, 1.12)), (hw - .10, k - dl(.30, 1.26)), (hw - .01, k - dl(.33, 1.40)), (hw - .01, k - dl(.40, 1.72)), (hw - .10, k - dl(.43, 1.86)), (hw - .02, k - dl(.46, 2.0)), (hw - .10, -dl(.86, 5.0)), (hw - .45, -l)]


INTER = [(-11, 8.9), (0, 9.05), (9, 9.1)]                                                              # et interieure [M]
EXT_M, INT_M = [(-11, 7.8), (0, 8.15), (6, 8.05), (9, 7.7)], [(-11, 8.2), (0, 8.35), (9, 8.4)]             # sieges intermediaires, bornes par la table repliee [M]
EXT_MG = [(-11, 7.8), (0, 8.1), (3.0, 7.8), (4.6, 7.2), (6.6, 6.3), (8.4, 5.1), (9, 4.8)]                           # a gauche, le coin avant s'efface devant l'escalier releve
A_MI, X_MI, DY_M = -190.8, 12.6, -3.6              # sieges intermediaires, tournes vers l'arriere, 3,6 in plus bas que l'arriere (p17 et photo N330KT) [M]
RECUL = 1.25                                       # charniere du dossier intermediaire en arriere de celle des sieges arriere [M]
INCL_M = 20.5                                      # inclinaison du dossier intermediaire, plus couche que l'arriere [M]


def accoudoir_central():
    """accoudoir central releve entre les deux sieges arriere : partie haute droite, bas ramene vers l'avant, coiffe de metal (p17, photo laterale du 960)"""
    C_ = np.array([(16.35, -236.05), (14.0, -235.72), (12.1, -235.42), (10.4, -235.08), (8.6, -234.50), (6.6, -233.55), (4.7, -232.62), (3.55, -232.12), (3.18, -232.0)]); t = np.gradient(C_, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([-t[:, 1], t[:, 0]], 1); n *= np.sign(-n[:, 1:2])          # n : vers l'arriere
    G = []
    for (y, a), m, e, w in zip(C_, n, (2.7, 2.7, 2.7, 2.7, 2.65, 2.6, 2.5, 2.2, 1.5), (1.55, 1.55, 1.55, 1.55, 1.55, 1.55, 1.55, 1.42, 1.0)): r = min(.42, w * .4); o = 0 if e > 2.3 else (2.5 - e) / 2; G.append([(x, y + m[0] * (z + o), a + m[1] * (z + o)) for x, z in ((-w + r, 0), (w - r, 0), (w - .1, .12), (w, r), (w, e - r), (w - r, e), (-w + r, e), (-w, e - r), (-w, r), (-w + .1, .12))])
    p = nappe(np.array(G), "cuir_clair", bombe=.05); y, a = C_[0]; r = math.radians(8.0); u, m = np.array([0, math.cos(r), -math.sin(r)]), np.array([0, math.sin(r), math.cos(r)]); M = np.eye(4); M[:3, 0] = [1, 0, 0]; M[:3, 1] = m; M[:3, 2] = -u; M[:3, 3] = np.array([0, y, a]) + u * 1.02 - m * 1.33
    return p + X.bloc(rc(3.2, 2.86, .45), 0, 1.10, .14, "alu_brosse", bas=.05).T(M) + X.bloc(rc(1.7, .42, .15, 0, .45), -.05, .06, .02, "noir_satin").T(M)


def siege_passager(ext=PLEIN, int_=INTER, haut=19.4, incl=15.2, tete=(17.4, 5.3), dx=0.0, usb=-6.75, dy=0.0, dos=(9.3, 7.55), recul=0.0, zt=-.35, da=0.0, bour=1.0):
    """un siege passager en trois lots (repere local, x = 0 au milieu du panneau central) : cuir, coutures, sangles et ferrures. haut : longueur du dossier ; dx : dossier et tete decales vers l'exterieur ; dy : siege plus bas ; dos : demi-largeurs du dossier"""
    hip = (-.5 + dy, -9.3 - recul); a, ca, A, N = assise(ext, int_, bandeau="cuir_clair", b_=bour); D = tra(0, dy + da, 0); a, ca = a.T(D), ca.T(D); A = A + [0, dy + da, 0]; d, cd, B, NB = dossier(hw=dos, haut=haut, incl=incl, hip=hip, bandeau="cuir_clair"); t, ct = appui_tete(base=tete[0], h=tete[1], incl=incl, hip=hip, z=zt); K_ = tra(dx, 0, 0); d, cd, t, ct = d.T(K_), cd.T(K_), t.T(K_), ct.T(K_); B = B + [dx, 0, 0]; q = Piece(); r = math.radians(incl); n = np.array([0, math.sin(r), math.cos(r)]); u = np.array([0, math.cos(r), -math.sin(r)])
    # renvoi d'epaule chrome, bout de sangle qui passe derriere le dossier
    e = devant_dossier(B, 5.6 + dx, 17.6, n); q += ferrure_epaule(X.repere(e + n * .04, n, (1, 0, 0))); P = X.souple(np.array([e - u * .5 + n * .14, e + u * .7 + n * .10, e + u * 1.75 - n * .75, e + u * 1.7 - n * 2.2, e + u * .2 - n * 3.6]), 1.3); q += sangle(P, np.array([n, n, u, u, -n])[np.clip(np.round(np.linspace(0, 4, len(P))).astype(int), 0, 4)], 1.6, .06, SANGLE)
    # sangle ventrale : de la hanche exterieure a la languette, et sa boucle molle posee sur l'assise
    W = [(7.5, -8.7, .05), (5.9, -7.9, .06), (3.7, -7.2, .22), (1.3, -7.1, .50), (-1.1, -7.4, .62), (-3.2, -7.8, .45), (-4.9, -8.0, .24)]; P = X.souple(np.array([dessus_assise(A, x, z) + [0, h, 0] for x, z, h in W]), 1.7); q += sangle(P, np.broadcast_to([0, 1.0, .15], P.shape), 1.6, .06, SANGLE)
    W = [(-4.7, -7.5, .55), (-2.6, -6.5, .66), (.2, -5.3, .72), (2.9, -4.7, .74), (4.6, -5.3, .80), (4.7, -6.7, .92), (3.0, -7.6, 1.05), (.4, -6.8, .95), (-1.6, -5.9, .80), (-3.6, -5.8, .72)]; P = X.souple(np.array([dessus_assise(A, x, z) + [0, h, 0] for x, z, h in W]), 1.3); t_ = np.gradient(P, axis=0); q += sangle(P, np.stack([t_[:, 2], np.full(len(P), .55), -t_[:, 0]], 1) * np.array([1, 0, 1]) + np.array([0, .45, 0]), 1.45, .06, SANGLE)
    q += boucle_ceinture(X.repere(dessus_assise(A, -6.6, -7.9) + [0, .10, 0], (.10, 1, .05), (0, 0, 1)))
    s = _devant(A[16]); x = usb; M = X.repere((x, np.interp(x, s[:, 0], s[:, 1]) - .30, np.interp(x, s[:, 0], s[:, 2]) - .01), (0, -.05, 1), (1, 0, 0)); q += X.bloc(rc(1.55, .82, .14), -.08, .07, .03, "chrome").T(M) + X.bloc(rc(1.1, .42, .06), .05, .085, .01, "plastique_noir").T(M)      # prise USB au coin du nez
    return a + d + t, ca + cd + ct, q


def pied_siege(x=(-4.95, 7.85), q=(-7.6, .8), rails=(-4.2, 5.9), pattes=(-6.35, 5.2), yc=-9.6, dy=0.0):
    """pietement : berceau et flancs noirs en retrait, caisson garni de cuir entre deux glissieres a dessus biseaute, pose sur la moquette (p17) ; pattes de cuir sous le nez ; yc : dessus du caisson"""
    yh = -5.05 + dy; y0 = YP + .02; M = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]); p = X.bloc(rc(13.2, 13.4), 0, .55, .08, "noir_satin", bas=.08).T(X.repere((0, yh, -3.4), (0, 1, 0), (1, 0, 0)))
    for s in rails: p += X.bloc([(-7.4, yh + .1), (1.4, yh + .1), (.5, yc - .25), (-6.8, yc - .25)], s - .30, s + .30, .05, "noir_satin", bas=.05).T(M) + X.bloc(rc(1.05, 2.0), 0, .55, .12, "alu_brosse").T(X.repere((s, y0 + .10, q[0] - .95), (0, 1, 0), (1, 0, 0)))
    xm, l, hc = (x[0] + x[1]) / 2, x[1] - x[0], yc - y0; p += X.bloc(rc(l - 1.7, hc - .30, .30), 0, q[1] - q[0], .16, "cuir_clair", bas=.05).T(X.repere((xm, y0 + hc / 2 - .13, q[0]), (0, 0, 1), (1, 0, 0)))
    c = [(q[0], y0), (q[1] + .20, y0), (q[1] + .34, y0 + .25), (q[1] + .30, yc - 1.75), (q[1] - 1.15, yc), (q[0], yc)]; d = np.array([0, 1.45, 1.75]); n = d / np.linalg.norm(d)
    for s in (-1, 1):
        xs = xm + s * (l / 2 - .62); p += X.bloc(c, xs - .62, xs + .62, .07, "cuir_clair", bas=.07).T(M); R = X.repere(np.array([xs, yc - .875, q[1] - .425]), n, (1, 0, 0))
        for k in (-.26, 0, .26): p += X.bloc(rc(.10, 1.75), -.02, .012, .004, "garniture_noire").T(R @ tra(k, 0, 0))
    for s in pattes: p += X.bloc(rc(2.4, 1.2), 0, 2.6, .14, "cuir_clair", bas=.10).T(X.repere((s, yh + .08, 4.9), (0, 0, 1), (1, 0, 0)))
    return p


A_AR, X_AR = -223.3, 9.25                          # sieges arriere (origine locale q = 0) : nez a a = -213,65, dossier a -232,6 en bas [M]


def sieges_passagers():
    L = []; ag = siege_passager(ESCALIER); ad = siege_passager(PLEIN); md, mg = [siege_passager(e, INT_M, haut=17.3, incl=INCL_M, tete=(17.25, 5.3), dx=.3, dy=DY_M, dos=(7.55, 9.3), recul=RECUL, zt=-.48, da=.5, bour=.28) for e in (EXT_M, EXT_MG)]; f = lambda k: somme([pose(ag[k], G_, X_AR, A_AR), pose(ad[k], D_, X_AR, A_AR), pose(mg[k], G_, X_MI, A_MI, -1), pose(md[k], D_, X_MI, A_MI, -1)]); p1, p2 = pied_siege(), pied_siege(x=(-7.0, 5.4), q=(-7.6, 2.4), rails=(-7.55, 2.55), pattes=(-5.4, 3.2), yc=-9.9, dy=DY_M)
    p = Piece()
    for c in (G_, D_):                                                                                  # montants des boucles, de chaque cote de l'accoudoir central
        M = X.repere((c * 1.02, -1.9, -230.6), (-c * .05, 1, 0), (1, 0, 0)); p += X.bloc(rc(.18, .9), 0, 2.2, .04, "inox_poli").T(M) + X.bloc(rc(.34, 1.0, .1), 1.9, 3.3, .08, "plastique_noir").T(M)
    L.append(dict(p=lisse(f(0), 50), nom="CABINE_SIEGES_PASSAGERS", libelle="Quatre sièges passagers en club : coussins de cuir, panneau central en sablier, bourrelets", ref="[P] [M]", eclate=(0, 12, 0), densite=.8))
    L.append(dict(p=f(1), nom="CABINE_SURPIQURES_PASSAGERS", libelle="Surpiqûres claires des sièges passagers", ref="[P]", eclate=(0, 13, 0), densite=.5, niv=1, ouvert=1))
    L.append(dict(p=f(2) + p, nom="CABINE_CEINTURES_PASSAGERS", libelle="Ceintures, boucles, renvois d'épaule et prises USB des sièges passagers", ref="[P] [M]", eclate=(0, 16, 0), densite=.7))
    L.append(dict(p=somme([pose(p1, G_, X_AR, A_AR), pose(p1, D_, X_AR, A_AR), pose(p2, G_, X_MI, A_MI, -1), pose(p2, D_, X_MI, A_MI, -1)]), nom="CABINE_PIEDS_PASSAGERS", libelle="Piètements des sièges passagers : caissons gainés posés au sol et fixations sur rails", ref="[P] [M]", eclate=(0, 6, 0), densite=.6))
    # accoudoir central entre les deux sieges arriere ; accoudoirs releves des sieges intermediaires
    p = accoudoir_central(); r = math.radians(INCL_M); u2 = np.array([0, math.cos(r), math.sin(r)]); n2 = np.array([0, math.sin(r), -math.cos(r)])
    for c in (G_, D_):
        M = np.eye(4); M[:3, 1] = n2; M[:3, 2] = u2; M[:3, 3] = np.array([c * 2.55, -.5 + DY_M, A_MI + 9.3 + RECUL]) + u2 * 1.3 - n2 * 1.6; M[:3, 0] = np.cross(n2, u2); p += X.bloc(rc(1.35, 2.5, .45), 0, 12.0, .28, "cuir_clair", bas=.28).T(M) + tige(-.35, .35, .62, 16, "noir_satin", .05).T(M @ tra(0, 0, 1.2) @ rot("Y", 90))
    L.append(dict(p=p, nom="CABINE_ACCOUDOIRS_SIEGES", libelle="Accoudoir central relevé des sièges arrière et accoudoirs relevés des sièges intermédiaires", ref="[P]", eclate=(0, 15, 0), densite=.7))
    return L


A_PI, X_PI = -135.9, 10.55                         # sieges avant : nez et coutures mesures sur hls_vyb


def sieges_pilotes():
    """deux sieges avant : dossier haut et large aux epaules, appui-tete en ecusson, harnais quatre points a boucle ronde sorti de deux passe-sangles"""
    inc = 15.5; ext = [(-11, 7.35), (0, 7.65), (9, 7.6)]; a, ca, A, N = assise(ext, ext, wc=((-9, 3.6), (0, 3.0), (9, 2.72)), long=.95, bandeau="cuir_clair", b_=.30); hip = (-.5, -9.5); d, cd, B, NB = dossier(hw=(8.8, 8.8), haut=21.0, incl=inc, hip=hip, bandeau="cuir_clair", tap=DOS_PI); t, ct = appui_tete(hw=4.8, h=6.2, ep=3.9, base=17.45, incl=inc, hip=hip, z=.33, larg=TETE_PI); cuir = a + d + t; cout = ca + cd + ct; r = math.radians(inc); n = np.array([0, math.sin(r), math.cos(r)]); q = Piece(); bc = dessus_assise(A, 0, -5.0, 1.3) + [0, .25, 0]
    for s in (-1, 1):
        P = [devant_dossier(B, s * (3.0 - .08 * k), h, n) + n * e for k, (h, e) in enumerate(((15.9, .02), (15.3, .16), (13.3, .05), (10.4, .05), (7.4, .05), (4.6, .05)))]; k = P[2]; q += X.bloc(rc(2.6, .85, .3), -.05, .20, .07, "cadre_porte_gris").T(X.repere(devant_dossier(B, s * 3.0, 15.95, n), n, (1, 0, 0))); P += [np.array([s * 1.6, bc[1] + 1.6, bc[2] - 2.1]), bc + [s * .75, .18, -.7]]; P = X.souple(np.array(P), 1.8); q += sangle(P, np.broadcast_to(n, P.shape), 1.75, .06, SANGLE) + X.bloc(rc(2.2, .9, .2), 0, .14, .04, "inox_poli").T(X.repere(k + n * .05, n, (1, 0, 0)))
        W = [(s * 6.5, -7.9, .05), (s * 5.0, -6.9, .06), (s * 3.0, -5.8, .10), (s * 1.2, -5.1, .26)]; P = X.souple(np.array([dessus_assise(A, x, z) + [0, h, 0] for x, z, h in W]), 1.6); q += sangle(P, np.broadcast_to([0, 1.0, .1], P.shape), 1.75, .06, SANGLE)
    M = X.repere(bc + [0, .02, 0], (0, .98, .2), (1, 0, 0)); q += revolution([(0, 0), (0, 1.28), (.12, 1.38), (.42, 1.38), (.52, 1.28), (.52, .95), (.60, .85), (.60, 0)], 28, "inox_poli", fins=["inox_poli"] * 4 + ["plastique_noir"] * 3).T(M) + X.bloc(rc(1.5, .28, .1), .58, .72, .04, "rouge_vif").T(M)
    # jupe : deux flancs fonces, tiroir, barre de reglage
    p = X.bloc(X.adouci([(-10.2, -4.8), (6.4, -4.8), (4.4, -9.6), (3.2, YP + .7), (-9.6, YP + .7)], [.4, .8, 1.5, .4, .4]), -6.6, 6.6, .12, "garniture_noire", bas=.12).T(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]))
    for s in (-4.6, 5.5):
        for z in (-8.4, 2.2): p += X.bloc(rc(1.05, 2.3), 0, .5, .12, "alu_brosse").T(X.repere((s, YP + .12, z), (0, 1, 0), (1, 0, 0)))
    p += X.balaye(X.coude([(-5.2, -8.2, 4.2), (-5.2, -8.0, 7.2), (5.2, -8.0, 7.2), (5.2, -8.2, 4.2)], .8), .26, 10, "noir_satin") + X.balaye(np.array([(-2.4, -8.0, 7.2), (2.4, -8.0, 7.2)]), .40, 12, "plastique_noir") + X.bloc(rc(9.4, 3.0, .3), 0, .30, .10, "garniture_grise").T(X.repere((0, -7.0, 5.12), (0, -.42, .9), (1, 0, 0)))
    # accoudoir interieur releve
    u = np.array([0, math.cos(r), -math.sin(r)]); M = np.eye(4); M[:3, 1] = n; M[:3, 2] = u; M[:3, 0] = np.cross(n, u); M[:3, 3] = np.array([-9.5, hip[0], hip[1]]) + u * 5.6 - n * 2.7; ac = X.bloc(rc(1.1, 2.4, .4), 0, 12.0, .26, "cuir_clair", bas=.26).T(M) + tige(-.4, .4, .6, 16, "noir_satin", .05).T(M @ tra(0, 0, 1.0) @ rot("Y", 90))
    f = lambda z: somme([pose(z, c, X_PI, A_PI) for c in (G_, D_)]); L = []
    L.append(dict(p=lisse(f(cuir), 50), nom="CABINE_SIEGES_PILOTES", libelle="Deux sièges avant : coussins de cuir, dossiers hauts et appuis-tête", ref="[P] [M]", eclate=(0, 12, 0), densite=.8))
    L.append(dict(p=f(cout), nom="CABINE_SURPIQURES_PILOTES", libelle="Surpiqûres claires des sièges avant", ref="[P]", eclate=(0, 13, 0), densite=.5, niv=1, ouvert=1))
    L.append(dict(p=f(q), nom="CABINE_HARNAIS", libelle="Harnais quatre points à boucle ronde des sièges avant", ref="[M] [P]", eclate=(0, 17, 0), densite=.7))
    L.append(dict(p=f(p + ac), nom="CABINE_PIEDS_PILOTES", libelle="Jupes, glissières, poignées de réglage et accoudoirs relevés des sièges avant", ref="[P] [M]", eclate=(0, 6, 0), densite=.6))
    return L


# ================================================================== coque : garnitures, plafond, tablettes, plancher, soute
YT = 9.35                                          # dessus des tablettes au droit de l'issue de secours, lu par `vitrage` ; trois photos : 9,3 a a = -196, 8,8 a -214, 8,35 a -236 (contrat : 11,6)
A_JO, A_FI = -150.0, -239.2                        # joint des garnitures du poste et de la cabine ; bout arriere, sous le jonc de l'arche


y_tab = lambda a: ipl(a, [(-262, 7.8), (-236, 8.35), (-225, 8.6), (-214, 8.8), (-196, 9.28), (-193.1, YT), (-150, YT)])                 # dessus des tablettes : elles descendent vers l'arriere [M]
plan_p = lambda a: 32.58 + .0347 * (np.asarray(a, float) + 132.55)                                            # panneau central plan et incline [M] 30,7 a a = -186 ; 29,5 a -222 ; 28,2 a -260


# colonnes du panneau central : (fraction de la demi-largeur, remontee du bord) en cabine ; (fraction, profondeur sous la peau) au poste
P_CAB = [(0, 0), (.35, 0), (.70, 0), (.93, 0), (.975, .012), (.993, .10), (1.0, .35), (1.003, 9)]


P_POS = [(0, -1.0), (.30, -1.0), (.62, -1.0), (.925, -1.0), (.965, -1.12), (1.0, -1.40), (1.03, -1.95), (1.055, -2.42)]


def _voisin(module, nom, repli=None):
    """valeur prise dans le module d'un voisin s'il existe (importe a l'appel), sinon la valeur de repli"""
    try: return getattr(importlib.import_module(module), nom)
    except Exception: return repli


def _mel(a):
    """passage de la cabine (0) au poste (1) dans la forme du panneau central"""
    t = np.clip((np.asarray(a, float) + 158.0) / 12.0, 0, 1); return t * t * (3 - 2 * t)


def y_toit(x, a, d):
    """hauteur de la surface de profondeur d a l'abscisse reelle x (S.toit prend l'abscisse sur la peau)"""
    x, a = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.asarray(a, float)); u = x.copy()
    for _ in range(6): P = np.asarray(S.toit(u, a, d)); u = u + x - P[:, 0]
    return np.asarray(S.toit(u, a, d))[:, 1]


# bord interieur des tablettes, (a, |x|) mesure sur p17 : a ras du cuir devant ; a droite un S derriere l'issue, le lobe du porte-gobelet, un second lobe, puis un bandeau etroit a ras du cuir
TAB_G = [(-150.1, 22.7), (-172, 22.6), (-186, 22.4), (-195.24, 22.3)]


TAB_D = [(-197.3, 22.4), (-198.05, 22.05), (-198.8, 21.45), (-199.5, 20.9), (-200.5, 20.52), (-203.5, 20.4), (-205.5, 20.45), (-207.5, 20.72), (-209.8, 20.78), (-211.6, 20.55), (-212.9, 20.12), (-214.2, 19.85), (-215.5, 19.85), (-216.4, 20.05), (-216.85, 20.4), (-220.6, 20.5), (-220.85, 20.7), (-220.95, 21.75), (-235, 20.95), (-243.9, 20.45)]


# murs bas : |x| a y = 4,5 mesure sur p17 le long des joints, fruit vers le bas
MUR_D = [(-246, 20.0), (-240, 20.2), (-235, 20.55), (-217, 21.6), (-208, 21.95), (-195, 21.95), (-172, 22.0), (-150, 22.1)]


MUR_G = [(-246, 20.6), (-238, 21.0), (-195.2, 21.85), (-186, 21.95), (-172, 22.2), (-150, 22.4)]
_fruit = lambda y, h: (y - 4.5) * (h if y > 4.5 else .06)


# joint horizontal des panneaux : a droite il remonte au droit de l'issue, dont le troncon mobile (voisin `vitrage`) commence a y = 5,93 ; a gauche il plonge vers la porte
y_jd = lambda a: ipl(a, [(-246, 3.5), (-235, 3.6), (-217, 3.95), (-209.8, 4.05), (-197.2, 4.35), (-193.2, 5.86), (-172.3, 5.86), (-150, 5.6)])


y_jg = lambda a: ipl(a, [(-246, 3.5), (-238, 3.7), (-196.2, 2.7), (-194, 3.2), (-191.4, 3.8), (-190.2, 4.1), (-186.9, 4.2), (-172, 4.5), (-150, 5.0)])
bord_pc = lambda y: ipl(y, [(-15, -237.8), (-11, -238.2), (-5, -238.8), (1, -239.4), (5, -239.85), (8, -240.15), (12, -240.55)])      # bord arriere de l'encadrement de la porte de cabine (voisin)


def _anneau(prof, c, bas, haut, n=(8, 7), fin="garniture_claire", yx=22.0):
    """arceau de section constante le long d'une paroi : prof = [(a, d)] fermee ; du bas (y) au haut (|x| sur la peau), cote c"""
    A, D = np.array(prof, float).T; k = len(A); yb = np.linspace(bas, yx, n[0]) if bas < yx else np.array([]); th = []
    if len(yb): th.append(np.asarray(S.theta_y(np.repeat(yb, k), np.tile(A, len(yb)), c)).reshape(-1, k))
    t0 = np.asarray(S.theta_y(np.full(k, max(bas, yx)), A, c)); x0 = np.abs(np.asarray(S.point(t0, A, 0.0))[:, 0]); t = np.linspace(0, 1, n[1])[1 if len(yb) else 0:, None]; th.append(np.asarray(S.theta_x((c * (x0 + (haut - x0) * t)).ravel(), np.tile(A, len(t)))).reshape(-1, k))
    th = np.concatenate(th); m = len(th); return nappe(np.asarray(S.point(th.ravel(), np.tile(A, m), np.tile(D, m))).reshape(m, k, 3), fin)
# demi-largeur du panneau central de plafond : constante en cabine (p17), evasement du poste (hls_vyb)
x_pan = lambda a: ipl(a, [(-270, 8.95), (-160, 9.0), (-150, 11.2), (-140, 12.5), (-131.5, 13.4), (-126, 13.9), (-100, 13.9)])
y_ligne = lambda a: ipl(a, [(-150, 10.35), (-134.5, 10.5), (-132.3, 10.1), (-124.7, 8.8), (-111.6, 6.7), (-105, 5.6)])      # limite clair / fonce du poste [M]


A_HAUT, A_BAS = -132.55, -131.10                   # aretes haute et basse du ressaut ou est pose le coffret


def y_plaf(x, a):
    """hauteur du panneau central, a <= A_HAUT : plan suspendu en cabine, bride par le toit au poste"""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); s = x.shape; x, a = x.ravel(), a.ravel(); u = np.abs(x) / np.asarray(x_pan(a)); P, t = plan_p(a), _mel(a)
    return ((P + ipl(u, P_CAB[:7])) * (1 - t) + np.minimum(P, np.asarray(S.toit(x, a, ipl(u, P_POS)))[:, 1]) * t).reshape(s)


def _rangs(A):
    """demi-sections du panneau central aux stations A, de l'axe vers la gauche : x (m, 8), y (m, 8)"""
    A = np.asarray(A, float); t = np.asarray(_mel(A))[:, None]; u0, u1, d = np.array([q[0] for q in P_CAB]), np.array([q[0] for q in P_POS]), np.array([q[1] for q in P_POS]); x = (u0 * (1 - t) + u1 * t) * np.asarray(x_pan(A))[:, None]; P = plan_p(A)[:, None]; m = len(A)
    c = np.concatenate([P + np.array([q[1] for q in P_CAB[:7]]), y_toit(x[:, 7], A, -2.42)[:, None]], 1); h = np.minimum(P, np.asarray(S.toit(x.ravel(), np.repeat(A, 8), np.tile(d, m)))[:, 1].reshape(m, 8)); return x, c * (1 - t) + h * t


def m_plaf(x, a, e=0.0):
    """repere pose sur le panneau central : Z vers le plancher, X vers la gauche, a e pouces de la surface"""
    y = y_plaf([x, x + .3, x - .3, x, x], [a, a, a, a + .5, a - .5]); n = np.cross([.6, y[1] - y[2], 0], [0, y[3] - y[4], 1.0]); n = n / np.linalg.norm(n) * -np.sign(n[1]); return X.repere(np.array([x, y[0], a]) + n * e, n, (1, 0, 0))


def bord_pb(x):
    """a du bord haut de l'ouverture du pare-brise (bord de garniture), en fonction de |x|"""
    k, _ = F.contour("pare_brise_g"); P = k.point(F.dans(k, "pare_brise_g", F.BORD_GARNI)); P = P[(P[:, 2] < -121.2) & (P[:, 0] < 16.5) & (P[:, 1] > 26)]; i = np.argsort(P[:, 0]); return np.interp(np.abs(x), P[i, 0], P[i, 2])


def allege(C, tol=.05):
    """retire d'un contour ferme les points inutiles (Douglas-Peucker)"""
    C = np.asarray(C, float); n = len(C); m = int(np.linalg.norm(C - C[0], axis=1).argmax()); g = {0, m}; P = np.r_[C, C[:1]]; pile = [(0, m), (m, n)]
    while pile:
        i, j = pile.pop()
        if j - i < 2: continue
        d = P[j] - P[i]; q = P[i + 1:j] - P[i]; l = np.hypot(*d); e = np.abs(d[0] * q[:, 1] - d[1] * q[:, 0]) / l; k = int(e.argmax())
        if e[k] > tol: g.add((i + 1 + k) % n); pile += [(i, i + 1 + k), (i + 1 + k, j)]
    return C[sorted(g)]


def retire(C, H):
    """contour C moins l'ouverture H, quand les deux bords se croisent en deux points exactement"""
    C, H = T.direct(C), T.direct(H); n, m = len(C), len(H); s = np.roll(H, -1, 0) - H; K = []
    for i in range(n):
        p, r = C[i], C[(i + 1) % n] - C[i]; den = r[0] * s[:, 1] - r[1] * s[:, 0]; den = np.where(np.abs(den) < 1e-12, 1e-12, den); d = H - p; t = (d[:, 0] * s[:, 1] - d[:, 1] * s[:, 0]) / den; w = (d[:, 0] * r[1] - d[:, 1] * r[0]) / den
        for j in np.nonzero((t >= 0) & (t < 1) & (w >= 0) & (w < 1))[0]: K.append((i, float(t[j]), int(j), float(w[j]), p + t[j] * r, den[j] < 0))
    if len(K) != 2 or K[0][5] == K[1][5]: raise ValueError("retire : %d croisements" % len(K))
    e = [k for k in K if k[5]][0]; x = [k for k in K if not k[5]][0]                    # e : C entre dans H (H direct : matiere a gauche) ; x : C en sort
    k = (e[0] - x[0]) % n; k = n if k == 0 and x[1] > e[1] else k; Q = [x[4]] + [C[(x[0] + 1 + q) % n] for q in range(k)] + [e[4]]; k = (e[2] - x[2]) % m; k = m if k == 0 and e[3] < x[3] else k; Q += [H[(e[2] - q) % m] for q in range(k)]
    return T.propre(np.array(Q), .02)


def ouverture(k, nom, tol=.05):
    """bord de la garniture autour d'une ouverture du contrat (recouvert par la collerette du voisin)"""
    return allege(F.dans(k, nom, F.BORD_GARNI), tol)


def fusionne(nom, objs):
    """plusieurs objets a normales exactes reunis en un seul"""
    V, Fa, N, U, M, o = [], [], [], [], [], 0
    for b in objs: v, f, n, u, m = donnees(b) if not isinstance(b, tuple) else b; V.append(v); Fa += [tuple(i + o for i in q) for q in f]; N.append(n); U.append(u); M += m; o += len(v)
    return T._objet(nom, np.concatenate(V), Fa, np.concatenate(N), np.concatenate(U), M)


def garnitures_hautes():
    """habillage clair, de la tablette au panneau central du plafond ; une piece par cote, en deux panneaux joints a a = -150"""
    L = []; m = dict(d0=-F.GARNI, d1=-F.GARNI + .1, maille=(3.6, 10.0), biseau=.03, fin="garniture_claire", fin_dos="garniture_claire", bord=(2.8, 7.0)); ci = _voisin("pieces_fus_vitrage", "coupe_garniture_issue")
    for c, n in ((G_, "G"), (D_, "D")):
        k = T.Carte(60 * c); a = np.linspace(A_JO - .03, A_FI, 17); C_ = np.concatenate([k.flanc(np.stack([a, y_tab(a)], 1), c), k.dessus(np.stack([c * x_pan(a[::-1]), a[::-1]], 1))]); C_ = retire(C_, ouverture(k, "cabine") if c > 0 else allege(ci(k)) if ci else ouverture(k, "issue"))
        o1 = T.tole("TMP1", k, C_, trous=[ouverture(k, h) for h in (("F1", "F2") if c > 0 else ("R1", "R3", "R4"))], **m)
        a = np.linspace(-109.0, A_JO + .03, 13); h = np.linspace(-112.0, A_JO + .03, 13); C_ = np.concatenate([k.flanc(np.stack([a, y_ligne(a)], 1), c), k.dessus(np.stack([c * x_pan(h[::-1]), h[::-1]], 1)), k.flanc(np.array([(-109.0, 20.0)]), c)])
        C_ = retire(C_, ouverture(k, "pare_brise_g" if c > 0 else "pare_brise_d")); t = []
        if c > 0: C_ = retire(C_, ouverture(k, "pilote"))
        else: t = [ouverture(k, "vitre_droite")]
        o2 = T.tole("TMP2", k, C_, trous=t, **m)
        L.append(dict(p=fusionne("CABINE_GARNI_HAUT_" + n, [o1, o2]), nom="CABINE_GARNI_HAUT_" + n, libelle="Garniture claire de la paroi %s, de la tablette au plafond" % ("gauche" if c > 0 else "droite"), ref="[P] [M]", eclate=(c * 10, 4, 0), densite=.5))
    return L


def plafond():
    """panneau central : plan suspendu entre les garnitures jusque derriere l'arche, puis bandeau presque plat au-dessus du pare-brise"""
    m = lambda x, y, a: np.stack([np.r_[-x[:0:-1], x], np.r_[y[:0:-1], y], np.r_[np.broadcast_to(a, 8)[:0:-1], np.broadcast_to(a, 8)]], 1); A = [-262.3, -240.0, -215.0, -190.0, -170.0, -158.0, -155.0, -152.5, -150.0, -147.5, -145.0, -142.0, -139.0, -136.0, -133.8, A_HAUT]; Xr, Yr = _rangs(A); x, y = Xr[0], Yr[0]; P = float(plan_p(-262.3)); R = []
    for a, l in ((-262.52, y_toit(x, np.full(8, -262.5), -2.15)), (-262.49, P + .35), (-262.44, P + .10)): R.append(m(x, np.maximum(y, l), a))
    R += [m(p, q, a) for p, q, a in zip(Xr, Yr, A)]
    u = np.array([q[0] for q in P_POS]); s = np.array([0, .33, .67, 1.0]); X4 = u * np.asarray(x_pan(A_BAS + 5 * s))[:, None]; Ae = bord_pb(X4.ravel()).reshape(4, 8); A4 = A_BAS + s[:, None] * (Ae - A_BAS); h = np.asarray(S.toit(X4.ravel(), Ae.ravel(), -2.5))[:, 1].reshape(4, 8); k = np.asarray(S.toit(X4.ravel(), A4.ravel(), -2.42))[:, 1].reshape(4, 8); b = np.where(u < .93, 29.98, np.where(u < .98, 30.20, k[0]))
    for i in range(4): R.append(m(X4[i], np.where(u < .98, b * (1 - s[i]) + h[i] * s[i], k[i]), A4[i]))
    G = np.array(R); N = normales_grille(G, False); N = .14 * N * np.sign(N[5, 7, 1])
    for i, v in enumerate(((0, 0, .14), (0, 0, .14), (0, .06, .14))): N[i] = np.where(np.abs(N[i, :, :1]) > .09, N[4], v)                 # retour vertical derriere l'arche
    return feuille(G, G + N, "garniture_claire")


def tablettes():
    """rebords plaques, chant arrondi ; anneau chrome du porte-gobelet dans le lobe de la tablette droite"""
    p = Piece(); t0, t1 = _voisin("pieces_fus_vitrage", "A_TABLE", (-172.47, -193.03))
    for c, st in ((G_, TAB_G), (G_, [(-240.3, 21.2), (-243.9, 21.0)]), (D_, [(-150.1, 22.45), (-161, 22.45), (t0 + .12, 22.4)]), (D_, [(t1 - .12, 22.4)] + TAB_D)):
        G = []
        for a, x in st:
            w = _peau_x(y_tab(a), a, c, -2.56); G.append([(c * u, float(y_tab(a)) + v, a) for u, v in ((w, -.02), (x + .30, 0), (x + .10, -.03), (x, -.12), (x, -.34), (x + .08, -.43), (x + .30, -.46), (w, -.46))])
        p += nappe(np.array(G), "bois_vernis")
    a = -214.9; M = X.repere((-21.52, float(y_tab(a)), a), (0, 1, -.02), (1, 0, 0)); p += revolution([(-.05, 1.26), (.06, 1.29), (.10, 1.36), (.08, 1.48), (-.05, 1.55)], 28, "chrome", ferme=True).T(M) + revolution([(.022, 0), (.022, 1.32), (-.02, 1.32), (-.02, 0)], 28, "noir_mat").T(M)
    return lisse(p, 50)


def plaque(G, dos, fin, fin_dos=None):
    """solide : face avant sur une grille G (m, n, 3), chants, et dos plat decale du vecteur dos"""
    G = np.asarray(G, float); m, n, _ = G.shape; dos = np.asarray(dos, float); v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).max(1))]; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2).max(0))]; Q, U = [], []
    for i in range(m - 1):
        for j in range(n - 1): Q.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j)); U.append([(u[j], v[i]), (u[j + 1], v[i]), (u[j + 1], v[i + 1]), (u[j], v[i + 1])])
    b = [j for j in range(n)] + [i * n + n - 1 for i in range(1, m)] + [(m - 1) * n + j for j in range(n - 2, -1, -1)] + [i * n for i in range(m - 2, 0, -1)]; k = len(b); o = m * n; W = G.reshape(-1, 3)[b]; L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(W, -1, 0) - W, axis=1))]; e = float(np.linalg.norm(dos)); fins = [fin] * len(Q)
    uv = np.array([(u[i % n], v[i // n]) for i in b]) * .12
    for i in range(k):
        j = (i + 1) % k; Q.append((b[i], o + i, o + j, b[j])); U.append([(L[i], -60.0), (L[i], -60.0 - e), (L[i + 1], -60.0 - e), (L[i + 1], -60.0)]); fins.append(fin)
        Q.append((o + i, o + k, o + j)); U.append([(uv[i, 0] - 400, uv[i, 1]), (uv[:, 0].mean() - 400, uv[:, 1].mean()), (uv[j, 0] - 400, uv[j, 1])]); fins.append(fin_dos or fin)
    B = W + dos; return Piece().ajoute(np.concatenate([G.reshape(-1, 3), B, B.mean(0)[None]]), Q, U, fins)


def matelas(c, a0, a1, y0, y1, fx, fin="cuir_noir", bombe=.12, pas=9.0, ep=.45, sup=()):
    """panneau garni : surface |x| = fx(y, a) bombee, bords roules. a0, a1 : bouts, nombres ou fonctions de y ; y0, y1 : bas et haut, nombres ou fonctions de a ; sup : stations supplementaires"""
    A0, A1, Y0, Y1 = [v if callable(v) else (lambda _, v=v: v) for v in (a0, a1, y0, y1)]; am = .5 * (float(A0(0)) + float(A1(0))); ym = .5 * (float(Y0(am)) + float(Y1(am))); l = abs(float(A1(ym)) - float(A0(ym))); h = float(Y1(am)) - float(Y0(am))
    f = lambda s: np.interp(s, [0, .10, .45], [-.30, -.09, 0.0]); r = np.array([0, .10, .45]); k = max(1, round((l - .9) / pas)); s = np.r_[r, .45 + (l - .9) * np.arange(1, k) / k, l - r[::-1]]; e = [abs(q - float(A0(ym))) for q in sup]; s = np.sort(np.r_[[q for q in s if all(abs(q - v) > .8 for v in e)], e]); kh = max(1, round((h - .9) / 6.0)); t = np.r_[r, .45 + (h - .9) * np.arange(1, kh) / kh, h - r[::-1]]; G = []
    for y_ in t:
        L = []
        for q in s:
            a = float(A0(ym)) + (float(A1(ym)) - float(A0(ym))) * q / l; y = float(Y0(a)) + (float(Y1(a)) - float(Y0(a))) * y_ / h; a = float(A0(y)) + (float(A1(y)) - float(A0(y))) * q / l; b = f(min(q, l - q)) + f(min(y_, h - y_)) + bombe * math.sin(math.pi * q / l) * math.sin(math.pi * y_ / h); L.append((c * (float(fx(y, a)) - max(b, -.36)), y, a))
        G.append(L)
    return plaque(np.array(G), (c * ep, 0, 0), fin, "garniture_noire")


_TX, _YX, _AX = {}, np.arange(-15.0, 33.0, 1.5), np.arange(-276.0, -92.0, 4.0)


def _peau_x(y, a, c, d):
    """|x| de la paroi a la profondeur d, par une table (la surface est symetrique)"""
    if d not in _TX: Y, A = np.meshgrid(_YX, _AX, indexing="ij"); _TX[d] = np.abs(np.asarray(S.flanc(Y.ravel(), A.ravel(), 1, d))[:, 0]).reshape(Y.shape)
    u, v = float(np.clip((y - _YX[0]) / 1.5, 0, len(_YX) - 1.001)), float(np.clip((a - _AX[0]) / 4.0, 0, len(_AX) - 1.001)); i, j = int(u), int(v); u, v = u - i, v - j; t = _TX[d]
    return float((t[i, j] * (1 - v) + t[i, j + 1] * v) * (1 - u) + (t[i + 1, j] * (1 - v) + t[i + 1, j + 1] * v) * u)


mur_d = lambda y, a: min(float(ipl(a, MUR_D)) + _fruit(y, .10), _peau_x(y, a, -1, -1.2))
mur_g = lambda y, a: min(float(ipl(a, MUR_G)) + _fruit(y, .10), _peau_x(y, a, 1, -1.2))


def murs_bas():
    """bas des parois : panneaux de cuir separes par des joints, plinthe foncee ; joints a a = -197,2 et -209,85 mesures sur p17 ; creux du vide-poche a cote du siege arriere droit"""
    R = []; yb = -9.45; j = .03; t0, t1 = _voisin("pieces_fus_vitrage", "A_TABLE", (-172.47, -193.03)); t0, t1 = t0 + .12, t1 - .12; AR = -243.85
    for c, n, f, yj, haut, bas in ((G_, "G", mur_g, y_jg, [(-150.1, -172, 11, .45), (-172, -195.24, 4, .45), (bord_pc, AR, 9, 3.0)], [(-150.1, -172, 11, .45), (-172, -195.24, 4, .45), (bord_pc, AR, 9, 3.0)]),
                                   (D_, "D", mur_d, y_jd, [(-150.1, t0, 11, .45), (t1, -197.2, 9, .45), (-197.2, -209.85, 7, .45), (-209.85, AR, 9, 1.9)], [(-150.1, t0, 11, .45), (t0, -197.2, 9, .45), (-197.2, -209.85, 9, .45), (-209.85, -221.0, 6, 1.9)])):
        p = Piece(); ho = lambda a: float(y_tab(a)) - .45; jh, jb = (lambda a: float(yj(a)) + .03), (lambda a: float(yj(a)) - .03)
        for a0, a1, pas, ep in haut: p += matelas(c, a0 if callable(a0) else a0 - j, a1 + j, jh, ho, f, pas=pas, ep=ep)
        for a0, a1, pas, ep in bas: p += matelas(c, a0 if callable(a0) else a0 - j, a1 + j, yb, jb, f, pas=pas, ep=ep, sup=(t1,) if c < 0 and a1 == -197.2 else ())
        g = lambda y, a: min(f(y, a) + .30, _peau_x(y, a, c, -1.9))
        for a0, a1 in ([(-150.1, -195.24), (None, AR)] if c > 0 else [(-150.1, AR)]):                                  # plinthe, un peu en retrait
            S_ = np.linspace(0, 1, 6 if a0 else 2); b0 = (lambda y: a0) if a0 else (lambda y: float(bord_pc(y)) - .02); p += plaque(np.array([[(lambda a: (c * g(y, a), y, a))(b0(y) + (a1 - b0(y)) * s) for s in S_] for y in (YP + .02, -11.6, yb - .05)]), (c * (.4 if a0 else 2.6), 0, 0), "garniture_noire")
        if c < 0:                                                                                                       # dessus du mur bas au droit de l'issue, puis creux fonce du vide-poche derriere le coussin
            A = np.linspace(t0, t1, 4); p += plaque(np.array([[(-(_peau_x(6.0, a, -1, -2.55) + (f(6, a) - _peau_x(6.0, a, -1, -2.55)) * t), 5.88, a) for a in A] for t in (0, 1)]), (0, -.10, 0), "garniture_noire")
            A = np.linspace(-220.8, AR, 4); p += plaque(np.array([[(-(f(y, a) + 1.45), y, a) for a in A] for y in (yb + .02, -3.0, 3.35)]), (-.35, 0, 0), "plastique_noir")
        # retours : contre l'encadrement de la porte de cabine, derriere le poste, et a l'entree de la soute
        for a, s, bas_, x0 in (((-195.27, -1, YP + .02, 0), (-150.07, 1, YP + .02, 0), (AR - .02, -1, YP + 6.9, -2.36)) if c > 0 else ((-150.07, 1, YP + .02, 0), (AR - .02, -1, YP + 6.9, -2.36))):
            Y = (bas_, yb if bas_ < yb else -6.0, -2.0, float(yj(a)), 7.0, float(y_tab(a)) - .48); G = np.array([[(c * x, y, a) for x in ((lambda u, v: (u, max(u + .25, v)))(f(y, a - s) + .02, _peau_x(y, a, c, x0 or (-2.8 if a < -160 else -2.55))))] for y in Y]); p += feuille(G, G + [0, 0, .12 * s], "garniture_noire")
        R.append((p, n))
    return R


def plancher():
    """plancher de cabine et du poste, echancre au droit de la porte ; marche et plancher sureleve de la soute"""
    g = lambda a: min(float(mur_g(-10, a)) + .5, _peau_x(-14.1, a, 1, -1.7)); d = lambda a: -min(float(mur_d(-10, a)) + .5, _peau_x(-14.1, a, -1, -1.7)); r = lambda a: -_peau_x(-14.1, a, -1, -2.0); l = lambda a: _peau_x(-14.1, a, 1, -2.0); C_ = [(-19.3, 95.3), (r(-111.0), 111.0), (r(-120), 120.0), (r(-130), 130.0), (r(-140), 140.0), (r(-149.9), 149.9), (d(-150.1), 150.05), (d(-170), 170.0), (d(-189.5), 189.5), (d(-205), 205.0), (d(-220), 220.0), (d(-230), 230.0), (d(-237), 237.0), (d(-243.95), 243.95), (g(-243.95), 243.95), (g(-241.5), 241.5), (18.55, 241.4), (18.55, 195.6), (g(-195.2), 195.5), (g(-190), 190.0), (g(-185), 185.0), (g(-150.1), 150.05), (l(-149.9), 149.9), (l(-140), 140.0), (l(-130), 130.0), (l(-120), 120.0), (l(-111.0), 111.0), (19.3, 95.3)]
    M = X.repere((0, YP, 0), (0, 1, 0), (1, 0, 0)); p = extrusion(T.direct([(x, a) for x, a in C_]), -.35, 0, fin="moquette").T(M)
    w = lambda a: _peau_x(-7.0, a, 1, -2.0); A = [244.0, 250.0, 256.0, 262.0, 268.0, 273.2]; C_ = [(w(-a), a) for a in A] + [(-w(-a), a) for a in A[::-1]]; p += extrusion(T.direct(C_), 6.45, 6.8, fin="moquette").T(M)
    w = min(w(-244), _peau_x(-13.8, -244, 1, -1.7)) - .3; p += X.bloc(rc(2 * w, 6.38, .05), 0, .16, .03, "moquette").T(X.repere((0, YP + 3.22, -244.12), (0, 0, 1), (1, 0, 0))) + X.bloc(rc(2 * w, 1.0, .06), 0, .22, .06, "alu_brosse").T(X.repere((0, YP + 6.38, -244.02), (0, 0, 1), (1, 0, 0)))
    return p


def rails():
    """quatre rails de siege en aluminium, gorge ouverte ; trous de blocage visibles dans l'allee"""
    p = Piece(); S_ = [(-.66, .005), (-.66, .06), (-.58, .11), (-.22, .11), (-.22, -.06), (.22, -.06), (.22, .11), (.58, .11), (.66, .06), (.66, .005), (.5, -.12), (-.5, -.12)]; fi = ["alu_brosse"] * 3 + ["alu_brosse", "noir_mat", "alu_brosse"] + ["alu_brosse"] * 6
    for x in (-15.15, -5.05, 5.05, 15.15):
        G = [[(x + u, YP + v, a) for u, v in S_] for a in (-119.0, -160.0, -202.0, -243.6)]; p += nappe(np.array(G), "alu_brosse", fins=fi)
    t = Piece(); n = 8
    for x in (-5.05, 5.05):
        for a in np.arange(-165.5, -217, -1.0):
            if a < -172 and a > -186: continue
            an = np.arange(n) * 2 * math.pi / n + math.pi / n; V = np.array([(x + .37 * math.cos(b), YP + .114, a + .37 * math.sin(b)) for b in an]); t += Piece().ajoute(V, [tuple(range(n))[::-1]], [[(.37 * math.cos(b), .37 * math.sin(b)) for b in an][::-1]], "noir_mat")
    return p, t


def arche():
    """arche du cadre C13bis : jonc clair arrondi puis bandeau rentrant, en deux moities de la tablette (a droite) ou de l'encadrement de porte (a gauche) jusqu'au bord du panneau central"""
    P = [(-239.15, -2.34), (-239.15, -3.24), (-239.24, -3.48), (-239.48, -3.60), (-239.73, -3.50), (-239.86, -3.24), (-240.15, -2.98), (-241.2, -2.82), (-242.22, -2.86), (-242.40, -2.74), (-242.40, -2.34)]
    return lisse(_anneau(P, D_, 7.2, 10.4) + _anneau(P, G_, 25.0, 10.4, (3, 6), yx=26.0), 40)


def soute():
    """parois de la soute arriere et cloison : verticale, puis penchee vers l'avant en haut (manuel fig. 7.3.7)"""
    A = (-241.1, -246.5, -252.0, -258.0, -263.5, -268.5, -273.0); n = 21; y0 = -6.95; ac = lambda y: ipl(y, [(-7.2, -273.2), (14.3, -273.2), (22, -270.4), (34, -265.6)]); Gi, Ge = [], []
    for a in A:
        b = np.full(n, a)
        for _ in range(4): t0 = float(S.theta_y(y0, a, 1)); th = np.linspace(t0, -t0, n); P = np.asarray(S.point(th, b, -2.3)); b = np.maximum(a, ac(P[:, 1]) + .15)
        P = np.asarray(S.point(th, b, -2.3)).copy(); P[:, 1] = np.maximum(P[:, 1], y0); Gi.append(P); P = np.asarray(S.point(th, b, -2.18)).copy(); P[:, 1] = np.maximum(P[:, 1], y0); Ge.append(P)
    B = Gi[-1][:n // 2 + 1]; o_ = np.argsort(B[:, 1]); L = []
    for x, y in zip(np.abs(B[o_, 0]) + .07, B[o_, 1]): L.append([(x * t, y, float(ac(y)) + .30) for t in np.linspace(-1, 1, 7)])                        # memes hauteurs que les sommets de la paroi : pas de jour dans l'angle
    return feuille(Gi, Ge, "garniture_grise"), feuille(np.array(L), np.array(L) - [0, 0, .12], "garniture_claire")


def filet():
    """filet a bagages au cadre C14 : sangle haute tendue entre deux platines, cinq sangles verticales, trois sangles basses, anneaux au plancher"""
    p, q = Piece(), Piece(); a = -245.9; fi = "gaine_noire"; hw = lambda y: _peau_x(y, a, 1, -2.9); yh = [(-13.35, 25.80), (-12.4, 25.0), (-7.0, 23.78), (0, 23.49), (7.0, 23.78), (12.4, 25.0), (13.35, 25.80)]; top = lambda x: float(ipl(x, yh)); y0 = YP + 7.1
    p += sangle(np.array([(x, y, a) for x, y in yh]), (0, 0, 1.0), 1.5, .10, fi)
    for x in (-12.5, -7.0, 0, 7.0, 12.5): p += sangle(np.array([(x, top(x) - .2, a + .11), (x, 12.0, a + .11), (x, y0 + .9, a + .11)]), (0, 0, 1.0), 1.3, .10, fi); q += tore(0, .42, .09, 10, 5, "inox_poli").T(X.repere((x, y0 + .55, a + .12), (0, 0, 1), (1, 0, 0))) + X.bloc(rc(1.1, .8, .15), 0, .16, .03, "inox_poli").T(X.repere((x, y0 - .13, a + .12), (0, 1, 0), (1, 0, 0)))
    for y in (12.5, 5.0, -2.5): l = min(hw(y), 19.6); p += sangle(np.array([(-l, y + .25, a - .11), (0, y, a - .11), (l, y + .25, a - .11)]), (0, 0, 1.0), 1.3, .10, fi)
    for s in (-1, 1):                                                                                                   # platine ovale sur la paroi, piton chrome et boucle de la sangle haute
        M = m_toit(s * 14.5, -245.35, -2.3); o = np.array([s * 13.0, 26.35, -245.35]); M = X.repere(M[:3, 3], M[:3, 2], (0, 0, 1)); h = float((o - M[:3, 3]) @ M[:3, 2])
        q += X.bloc(X.adouci([(-1.9, -.85), (1.9, -.85), (1.9, .85), (-1.9, .85)], .84, 30), -.35, .32, .08, "garniture_claire").T(M) + tige(.15, h + .1, .28, 12, "chrome", .05).T(M) + revolution([(h - .14, 0), (h - .14, .48), (h, .56), (h + .14, .48), (h + .14, 0)], 12, "chrome").T(M) + X.bloc(rc(1.75, .8, .2), -.12, .14, .05, "chrome").T(X.repere((s * 12.9, 25.45, a + .02), (0, 0, 1), (s * .76, .65, 0)))
    return p, q


def coque():
    L = garnitures_hautes(); aj = lambda p, nom, lib, ref="[P] [M]", ec=(0, 0, 0), **k: L.append(dict(p=p, nom="CABINE_" + nom, libelle=lib, ref=ref, eclate=ec, **k))
    aj(plafond(), "PLAFOND", "Panneau central du plafond, en retrait entre les garnitures, et bandeau au-dessus du pare-brise", ec=(0, 8, 0), densite=.5)
    aj(tablettes(), "TABLETTES", "Tablettes plaquées au bas des garnitures, avec l'anneau porte-gobelet", ec=(0, 3, 0), densite=.7)
    for p, n in murs_bas(): aj(lisse(p, 45), "MUR_BAS_" + n, "Bas de la paroi %s : panneaux garnis et plinthe foncée" % ("gauche" if n == "G" else "droite"), ec=((8 if n == "G" else -8), 0, 0), densite=.5)
    aj(plancher(), "PLANCHER", "Plancher moquetté, marche et plancher surélevé de la soute arrière", "[R] [M]", (0, -8, 0), densite=.4)
    r, t = rails(); aj(r, "RAILS", "Quatre rails de fixation des sièges", "[M] [P]", (0, -6, 0), densite=.6); aj(t, "RAILS_TROUS", "Trous de blocage des rails, dans l'allée", "[P] [E]", (0, -6, 0), densite=.5, niv=1, ouvert=1)
    aj(arche() + couvre_joint(), "ARCHE", "Double moulure de l'arche de la soute arrière, et bande nervurée du cadre entre le poste et la cabine", ec=(0, 4, -4), densite=.6)
    p, q = soute(); aj(p, "SOUTE_PAROI", "Parois de la soute arrière", "[M]", (0, 0, -10), densite=.4); aj(q, "SOUTE_CLOISON", "Cloison arrière de la soute, penchée en haut", "[M]", (0, 0, -14), densite=.4)
    p, q = filet(); aj(p + q, "FILET", "Filet à bagages : sangles, mailles et anneaux d'ancrage", ec=(0, 0, -5), densite=.6)
    return L


# ================================================================== poste de pilotage (cotes relevees sur hls_vyb.png et tbm910_cockpit.jpg calees)
MX = np.array([[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])                            # profil (a, y) tendu suivant x


def bt(M, l, h, z0, z1, fin="plastique_noir", c=.02, r=0.0, cx=0.0, cy=0.0):
    """petit pave chanfreine pose dans le repere M (touche, plaque, voyant)"""
    return X.bloc(rc(l, h, r, cx, cy), z0, z1, c, fin).T(M)


def bouton(M, r, h, fin="plastique_noir", n=11, z0=0.0, index=True):
    """bouton tournant et son trait blanc"""
    p = revolution([(z0, 0), (z0, r * 1.16), (z0 + .07, r), (z0 + h - .04, r * .93), (z0 + h, r * .80), (z0 + h, 0)], n, fin).T(M); l = r * .08
    return p + (extrusion([(-l, r * .02), (l, r * .02), (l, r * .74), (-l, r * .74)], z0 + h - .01, z0 + h + .012, fin="plastique_blanc").T(M) if index else Piece())


def bascule(M, l=.42, h=.62, fin="plastique_noir"):
    """interrupteur a bascule : cadre et touche inclinee"""
    a = extrusion([(-h / 2 + .05, .03), (h / 2 - .05, .03), (h / 2 - .05, .10), (0, .13), (-h / 2 + .05, .24)], -l / 2 + .05, l / 2 - .05, fin=fin).T(M @ np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])); return bt(M, l, h, 0, .07, fin, .02) + a


def levier_inter(M, l=.75, incl=25.0, fin="inox_poli"):
    """interrupteur a levier : ecrou, tige conique a bout rond"""
    return X.bloc([(.24 * math.cos(math.pi / 3 * k), .24 * math.sin(math.pi / 3 * k)) for k in range(6)], 0, .12, .02, fin).T(M) + revolution([(.05, 0), (.05, .07), (l * .8, .10), (l * .95, .105), (l, .06), (l, 0)], 10, fin).T(M @ rot("X", incl))


m_pan = lambda x, y, a: X.repere((x, y, a), (0, 0, -1), (-1, 0, 0))                                   # face tournee vers le pilote, X vers sa droite
m_inc = lambda x, y: X.repere((x, y, -113.2 + .45 * (y - 8.8)), (0, .4104, -.9119), (-1, 0, 0))       # bas de planche incline
m_pla = lambda x, y: X.repere((x, y, -131.3 - .59 * (y - 30.2)), (0, -.5082, -.8613), (-1, 0, 0))     # coffret de plafond
LEVRE = [(0, 22.0), (2.2, 22.0), (4.6, 22.0), (7.4, 22.0), (9.4, 22.0), (10.7, 21.95), (11.9, 21.75), (13.1, 21.45), (14.3, 21.0), (15.4, 20.45), (16.6, 19.92), (17.9, 19.52), (19.2, 19.2), (20.25, 18.92), (20.86, 18.42), (21.07, 17.72), (20.97, 16.9), (20.72, 15.3), (20.46, 12.92)]      # arete arriere de la casquette, a a = -119 [M]


def _levre():
    P = np.array(LEVRE); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); N = np.stack([-t[:, 1], t[:, 0]], 1); N *= np.where(N[:, :1] * P[:, :1] + N[:, 1:] < 0, -1, 1); return P, N


def casquette():
    """casquette noir mat : dessus qui plonge sous le pare-brise, levre roulee, joues a face plate dont le retour s'evase et degage les colonnes, et bosse du bouton HomeSafe"""
    P, N = _levre(); xb, ab = [0, 14, 15.5, 17.5, 19.2, 20.9, 22.2, 23.8], [-96.2, -96.7, -97.0, -97.7, -99.0, -100.7, -102.1, -104.5]; demi = []; n = len(P); xq = np.minimum(P[:, 0] * 1.09, 22.6); aq = np.interp(xq, xb, ab) - 1.3; yq = np.asarray(S.toit(xq, aq, -1.75))[:, 1]
    for i in range(n):
        (x, y), (nx, ny) = P[i], N[i]; Q = np.array([xq[i], yq[i], aq[i]]); t = float(np.clip((i - 12) / 3.0, 0, 1)); w = float(np.clip((i - 12.5) / 2.5, 0, 1)); l = 1.02 + .65 * w      # l : largeur de la face arriere
        if t > 0: yj = min(12.6 + (y - 12.9) * 1.25, 17.0); q2 = np.array([_peau_x(yj, -110.0, 1, -2.7), yj, -110.0]); Q = Q * (1 - t) + q2 * t
        S_ = []
        for f in (0.0, .12, .3, .52, .76): g = (1 - (1 - f) ** 1.9) * (1 - t) + f ** 1.3 * t; S_.append((Q[0] + (x - Q[0]) * g, Q[1] + (y + .02 - Q[1]) * g, Q[2] + (-117.2 - Q[2]) * f))
        for a, h in ((-117.2, .02), (-118.3, 0), (-118.8, -.13), (-119.08, -.40), (-119.08, .34 - l), (-118.8, .10 - l)): S_.append((x + h * nx, y + h * ny, a))
        if i in PIED_J: c = P[i] - (l - .45 * w) * N[i]; b = np.array(PIED_J[i]); m = .55 * c + .45 * b + [.10 * w, 0]; S_ += [(*c, -118.2), (*m, -116.2), (*b, -113.42)]
        else: S_ += [(x + h * nx, y + h * ny, a) for a, h in ((-118.2, -l), (-116.2, -1.05), (-113.95, -1.08))]
        S_.append((Q[0] * .99, Q[1] - .9, Q[2] - .6) if i < 14 else (Q[0] * .99, Q[1], Q[2] - 1.2)); demi.append(S_)
    D = np.array(demi); G = np.concatenate([D[:0:-1] * [-1, 1, 1], D]); p = nappe(G, "noir_mat"); B = []; o = [(4.5, 21.75), (3.6, 22.2), (2.7, 22.62), (1.8, 23.08), (.9, 23.45), (0, 23.6), (-.9, 23.45), (-1.8, 23.08), (-2.7, 22.62), (-3.6, 22.2), (-4.5, 21.75), (-2.4, 21.3), (2.4, 21.3)]
    for a, k, s in ((-118.05, .90, .97), (-117.9, 1.0, 1.0), (-116.4, 1.0, 1.0), (-114.4, .82, .98), (-112.4, .45, .94), (-110.4, .06, .90)): B.append([(x * s, 21.75 + (y - 21.75) * k - max(0.0, (a + 114.4) * .0875), a) for x, y in o])
    p += nappe(np.array(B), "noir_mat")
    for s in (-1, 1):                                                                                                    # petite pince a carte chromee sur chaque joue
        M = X.repere((s * 19.78, 16.45, -119.07), (0, 0, -1), (-1, 0, 0)) @ rot("Z", 25 * s); p += tore(.10, .17, .045, 10, 5, "inox_poli").T(M @ tra(-.12, .16, 0)) + tore(.10, .17, .045, 10, 5, "inox_poli").T(M @ tra(.12, -.16, 0)) + bt(M, .26, .56, -.02, .07, "inox_poli", .02)
    return lisse(p, 48)


POCHE = [(-6.90, 18.26), (-6.88, 20.45), (-7.2, 20.62), (-9.36, 20.65), (-11.76, 20.40), (-14.17, 19.60), (-15.55, 18.72), (-15.50, 18.26)]       # vide-poche, en creux


def planche():
    """tableau de bord : bandeau haut, colonnes, fond derriere les ecrans, bas incline, platines des volants, patte des prises"""
    P, N = _levre(); m = lambda a: X.repere((0, 0, a), (0, 0, -1), (-1, 0, 0)); R = [(x - h, y - k) for (x, y), (h, k) in zip(P[:12], N[:12])] + [(18.6, 17.95)]; C_ = allege(np.array(R + [(-x, y) for x, y in R[:0:-1]]), .01)
    p = extrusion([(-x, y) for x, y in C_], 0, 1.4, [[(-x, y) for x, y in POCHE]], "noir_satin").T(m(-112.6)) + extrusion([(6.6, 18.05), (15.75, 18.05), (15.7, 18.9), (11.8, 20.7), (6.6, 20.72)], -.2, .25, fin="noir_mat").T(m(-112.6))
    p += X.bloc([(-19.45, 8.85), (19.45, 8.85), (19.45, 17.98), (-19.45, 17.98)], 0, .5, .04, "noir_satin").T(m(-112.4))
    for s in (-1, 1):                                                                                                    # colonnes : fond noir derriere les joues, et platine des commandes
        p += X.bloc([(s * x, y) for x, y in [(19.4, 8.85), (22.55, 8.85), (22.6, 10.5), (22.45, 12.2), (21.9, 13.0), (21.6, 14.0), (21.3, 15.3), (21.0, 16.5), (20.4, 17.5), (19.6, 18.08), (18.5, 18.34), (18.5, 17.9), (19.4, 17.88)]], 0, .6, .04, "noir_mat").T(m(-112.5)) + X.bloc([(s * x, y) for x, y in COLONNE], .5, 1.0, .05, "noir_satin").T(m(-112.5))
    p += X.bloc([(-112.0, 8.95), (-113.10, 8.88), (-113.245, 8.70), (-115.081, 4.62), (-115.04, 4.35), (-114.7, 4.12), (-113.6, 4.1), (-111.4, 5.2)], -21.75, 21.75, .12, "noir_satin", bas=.12).T(MX)
    # platines : volants, horametre, degivrage, train, pression et climatisation, plaque droite (contours resolus sur hls_vyb)
    for x0, x1, y0, y1, e, r in ((14.75, 10.47, 4.55, 8.89, .10, .12), (-10.55, -15.02, 4.55, 8.89, .10, .12), (21.2, 14.85, 7.25, 8.85, .07, 0), (21.2, 14.85, 4.50, 7.14, .07, 0), (7.52, 4.42, 4.52, 8.97, .07, 0), (-15.12, -21.0, 4.50, 8.85, .07, 0)): p += bt(m_inc((x0 + x1) / 2, (y0 + y1) / 2), x0 - x1, (y1 - y0) * 1.0966, -.02, e, "noir_satin" if r else "anodise_noir", .03 if r else .02, r)
    for x in (20.98, 15.08, 16.50): p += bt(m_inc(x, 5.56) @ tra(0, 0, .07), .022, 1.21, -.005, .010, "plastique_blanc", .002)                    # montants des cadres du degivrage
    # plaque d'immatriculation, laissee vierge ; instrument de secours (les platines du pilote automatique et du train sont avec leurs commandes)
    p += bt(m_pan(-.02, 20.41, -114.0), 1.82, .70, -.02, .05, "alu_brosse", .015) + bt(m_pan(9.5, 19.42, -114.0), 5.45, 2.32, -.02, .34, "plastique_noir", .06, .15)
    # collerettes des tubes de volant ; patte des prises, sous la platine gauche
    for s in (-1, 1): p += revolution([(-.05, 1.0), (.04, 1.62), (.16, 1.62), (.24, 1.50), (.30, 1.12), (.30, 1.0)], 22, "caoutchouc_noir", ferme=True).T(m_inc(s * 12.45, 7.45) @ tra(0, 0, .08) @ rot("X", -14))
    return lisse(p + X.bloc([(-13.35, 4.4), (-13.3, 3.45), (-12.65, 2.50), (-11.45, 2.50), (-10.55, 3.45), (-10.5, 4.4)], 0, .22, .04, "noir_satin").T(m(-114.2)), 40)


X_EC = (12.8, 0.0, -12.8)                          # axes des trois grands ecrans [M]


def ecrans():
    """trois ecrans de 14 pouces et deux controleurs tactiles : cadres, touches, molettes ; dalles eteintes a part"""
    c, e = Piece(), Piece(); u = X.rect(10.30, 6.45, 0, 0, .10); q = X.bloc(rc(12.72, 8.56, .30), 0, .38, .09, "plastique_noir", trous=[u]); dal = X.bloc(X.rect(10.36, 6.51, 0, 0, .10), .10, .30, .01, "ecran")
    for k in range(12): q += extrusion(X.rect(.62, .24, 0, -5.05 + .918 * k, -3.82), .36, .45, fin="plastique_noir")
    for y in (1.75, .37): q += X.bloc(X.rect(.13, 1.10, 0, 5.80, y), .36, .392, .008, "noir_mat")
    for x, y in ((-6.05, 3.95), (6.05, 3.95), (-6.05, -3.95), (6.05, -3.95)): q += tige(.35, .395, .085, 8, "visserie", .01).T(tra(x, y, 0))
    q += X.bloc(rc(2.6, .30, .1, 0, 3.92), .36, .40, .01, "noir_satin")
    for x in X_EC: M = m_pan(x, 13.50, -112.88); c += q.T(M); e += dal.T(M)
    q = X.bloc(rc(7.42, 4.62, .25), 0, .32, .08, "plastique_noir", trous=[X.rect(5.30, 3.02, 0, -.70, .20)]) + tige(.30, .72, .30, 14, "plastique_noir", .05).T(tra(3.10, 1.62, 0)) + tige(.70, .98, .19, 12, "plastique_noir", .04).T(tra(3.10, 1.62, 0)); dal = X.bloc(X.rect(5.36, 3.08, 0, -.70, .20), .05, .25, .01, "ecran")
    for k in range(4): q += X.bloc(X.rect(.62, .34, 0, 3.05, .72 - .62 * k), .30, .38, .03, "plastique_noir")
    for x in (.60, -7.0): M = m_inc(x, 6.62) @ tra(0, 0, -.02); c += q.T(M); e += dal.T(M)
    for x, y in ((10.72, 19.36), (8.12, 19.36)): e += bt(m_pan(x, y, -114.34), 2.05, 1.60, -.02, .02, "ecran", .008)
    return lisse(c, 35), e


def commandes():
    """boutons, voyants, interrupteurs et leviers de la planche et du coffret de plafond ; positions resolues sur hls_vyb et sur les figures 7.3 a 7.14 du manuel du 960"""
    p = Piece(); A = lambda x, y: m_pan(x, y, -114.0); C_ = lambda x, y: m_pan(x, y, -113.5); touche = lambda M, l=.72, k=.56, f="cadre_porte_gris": bt(M, l, l, -.02, .12, "plastique_noir", .03) + bt(M, k, k, .10, .15, f, .02)
    for x, f in ((14.72, "rouge_vif"), (13.46, "jaune_vif")): p += bt(A(x, 18.69), .98, .70, -.02, .10, "plastique_noir", .03) + bt(A(x, 18.69), .82, .54, .09, .15, f, .03)                    # alarme et avertissement
    p += bouton(m_pan(9.42, 18.52, -114.34), .16, .20, n=9, index=False) + touche(A(5.66, 18.80), .74, .58, "anodise_gris")                                                                  # molette de l'instrument de secours, touche LVL
    # pilote automatique : touches, molettes, molette verticale de tangage, molette double de vitesse
    PA = lambda x, y: m_pan(x, y, -114.10); p += bt(m_pan(-.645, 19.05, -114.0), 10.86, 1.62, -.02, .10, "anodise_noir", .03) + bt(m_inc(9.015, 6.765), 2.83, 3.37 * 1.0966, -.02, .07, "anodise_noir", .02)
    for x, y in [(x, 19.62) for x in (3.94, 3.21, 2.40, 1.53, .77, .06, -.84, -1.71, -4.29)] + [(x, 18.55) for x in (3.21, 1.53, .42, -1.71)] + [(.42, 19.09)]: p += extrusion(X.rect(.46, .27), -.01, .07, fin="plastique_noir").T(PA(x, y))
    for x, r in ((3.96, .30), (2.43, .30), (-.84, .30), (-5.24, .31)): p += bouton(PA(x, 18.98), r, .40, n=10, index=False)
    p += bouton(PA(-3.55, 19.0), .36, .26, n=11, index=False) + bouton(PA(-3.55, 19.0), .22, .26, n=9, z0=.24, index=False) + extrusion([(.50 * math.cos(b), .62 * math.sin(b) - .36) for b in np.linspace(math.radians(35), math.radians(145), 6)], -.11, .11, fin="noir_mat").T(PA(-2.45, 19.09) @ rot("Z", 90) @ rot("X", 90))
    # HomeSafe : bouton rouge orange dans son anneau
    M = m_pan(-.04, 22.66, -118.02); p += revolution([(-.02, .33), (.05, .34), (.05, .42), (-.02, .45)], 18, "noir_brillant", ferme=True).T(M) + revolution([(-.02, 0), (-.02, .31), (.10, .29), (.16, .18), (.18, 0)], 14, "silicone_orange").T(M)
    # colonnes : inverseur d'affichage rouge et molette de calage des deux cotes ; eclairage des disjoncteurs et chauffage des sieges a gauche seulement
    for s in (-1, 1): p += bouton(C_(s * 20.18, 14.80), .25, .26, "rouge_vif", 11, index=False) + bouton(C_(s * 20.30, 13.42), .30, .42, n=10)
    p += poussoir(C_(20.36, 12.05)) + poussoir(C_(20.42, 10.62)); I = lambda x, y, z=.07: m_inc(x, y) @ tra(0, 0, z)
    # horametre : chronometre, poussoir et afficheur eteint, touche MICRO MASK
    p += poussoir(I(20.42, 8.05)) + poussoir(I(19.42, 8.12)) + bt(I(17.92, 8.05), 2.05, .98, -.01, .03, "ecran", .01) + touche(I(15.95, 8.08), .82, .62)
    # degivrage : quatre poussoirs, trois touches carrees
    for x in (20.58, 18.37, 17.63, 16.88): p += poussoir(I(x, 5.72))
    for x in (19.90, 19.13, 15.94): p += touche(I(x, 5.74), .66, .52)
    # train : trois voyants verts, GEAR UNSAFE, deux poussoirs, fente et levier a bouton ovoide noir, en bas
    for x, y in ((9.18, 7.86), (9.60, 7.46), (8.77, 7.46)): p += extrusion(cercle(0, 0, .19, 10), -.01, .05, fin="vert_vif").T(I(x, y))
    p += bt(I(9.15, 6.99), 1.24, .36, -.01, .04, "plastique_blanc", .01) + poussoir(I(9.22, 6.26), .11) + poussoir(I(9.20, 5.74), .11) + bt(I(8.19, 7.12), .11, 1.75, -.01, .02, "noir_mat", .004); M = I(8.19, 6.45)
    p += tige(0, 1.25, .11, 8, "inox_poli", .02).T(M @ rot("X", 12)) + revolution([(-.62, 0), (-.56, .20), (-.36, .34), (-.05, .39), (.28, .32), (.48, .18), (.55, 0)], 12, "noir_satin").T(M @ tra(-.10, -.32, 1.22) @ rot("X", -78))
    # pressurisation et climatisation : DUMP sous garde rouge, BLEED, ventilation, temperature, deux poussoirs
    p += bt(I(6.63, 7.80), .92, .98, -.01, .15, "rouge_vif", .03) + bt(I(6.63, 7.78), .60, .64, .13, .19, "noir_brillant", .02) + bt(I(6.63, 8.34), .92, .16, .0, .26, "cadre_porte_gris", .03) + levier_inter(I(5.15, 7.72), .55, fin="plastique_noir") + bouton(I(6.61, 6.13), .30, .40, n=10) + bouton(I(5.29, 6.13), .30, .40, n=10) + poussoir(I(6.58, 5.08), .15) + poussoir(I(5.25, 5.08), .15)
    # platines des volants : quatre grosses vis fendues chacune ; frein de parc ; prise statique de secours
    for x, y in ((14.30, 8.55), (10.88, 8.55), (14.12, 4.88), (10.80, 4.88), (-11.02, 8.55), (-14.70, 8.55), (-10.92, 4.94), (-14.62, 4.94)): M = I(x, y, .10); p += revolution([(-.02, 0), (-.02, .18), (.05, .16), (.05, 0)], 9, "alu_brosse").T(M) + extrusion([(-.12, -.016), (.12, -.016), (.12, .016), (-.12, .016)], .04, .056, fin="noir_mat").T(M @ rot("Z", 12))
    M = I(12.62, 5.20, .10); p += revolution([(-.02, 0), (-.02, .56), (.10, .52), (.16, .40), (.16, 0)], 16, "noir_satin").T(M) + X.bloc([(-1.02, -.10), (-.86, -.18), (.34, -.17), (.44, 0), (.34, .17), (-.86, .18), (-1.02, .10)], .12, .58, .07, "plastique_noir").T(M @ rot("Z", -3))
    p += revolution([(-.02, 0), (-.02, .56), (.12, .54), (.14, .46), (.46, .50), (.58, .42), (.60, 0)], 14, "plastique_noir").T(I(-12.10, 5.16, .10))
    # prises : USB et jack sous la platine gauche, deux USB sur la plaque droite, connecteur blanc sous la platine droite
    for x, y in ((-17.55, 6.42), (-17.55, 6.12)): p += bt(I(x, y), .52, .20, -.01, .04, "alu_brosse", .01)
    M = m_pan(0, 0, -114.42); p += revolution([(-.02, .09), (-.02, .24), (.06, .22), (.06, .09)], 10, "alu_brosse", ferme=True).T(M @ tra(-12.0, 3.02, 0)) + bt(M, .52, .18, -.01, .03, "alu_brosse", .01, cx=-11.05, cy=3.62) + X.bloc(rc(.98, .82, .16), 0, .55, .10, "plastique_blanc").T(m_pan(-12.45, 2.78, -114.0)) + X.bloc(rc(1.7, .9), 0, .9, .05, "noir_mat").T(m_pan(-12.45, 3.95, -113.3))
    # coffret de plafond
    Z = lambda x, y, z=.0: m_pla(x, y) @ tra(0, 0, z); p += poussoir(Z(11.62, 31.45), .15) + bouton(Z(10.15, 31.52), .27, .42) + bouton(Z(6.18, 31.55), .29, .42) + levier_inter(Z(-4.46, 31.52), .60, 25.0, "plastique_noir") + levier_inter(Z(-6.94, 31.52), .60, 12.0, "plastique_noir")
    for x in (8.72, 8.08, 7.44, 4.66, 4.02): p += bascule(Z(x, 31.55), .56, .72)
    for x in (3.05, 2.42): p += poussoir(Z(x, 32.10))
    p += bt(Z(.14, 31.98), 3.35, .34, -.01, .025, "noir_mat", .005)
    for k in range(5): p += bt(Z(1.49 - .675 * k, 31.98), .33, .34, .0, .032, "jaune_vif", .005)
    for x in (.93, -.40): p += levier_inter(Z(x, 31.45), .85, 28.0)
    for x in (1.81, -1.52): p += bt(Z(x, 31.42), .10, .78, -.01, .02, "noir_mat", .004)
    p += X.bloc(rc(.66, 1.02, .08), 0, .46, .08, "rouge_vif").T(Z(-2.74, 31.72)) + bt(Z(-2.74, 32.02), .34, .16, .45, .475, "noir_mat", .005)
    for x in (-3.42, -5.21, -5.91): p += poussoir(Z(x, 31.52))
    p += levier_inter(Z(-8.54, 31.45), .62, 25.0) + tige(.10, .17, .26, 10, "rouge_vif", .02).T(Z(-8.54, 31.45)) + bascule(Z(-10.45, 31.25, .05), .60, .86) + bt(Z(-10.45, 31.95, .05), .16, .10, -.01, .03, "rouge_vif", .008)
    # oxygene : deux plaquettes a levier, l'une derriere l'autre (la seconde commande les masques des passagers)
    for k in (0, 1): M = m_oxy(k) @ tra(0, 0, .16); p += bt(M, 1.09, 1.81, -.02, .03, "noir_mat", .01, .12) + tige(.0, .07, .24, 12, "inox_poli", .02).T(M @ tra(.02, -.07, .02)) + tige(.03, .66, .11, 10, "inox_poli", .05).T(M @ tra(.02, -.07, .02) @ rot("X", -38))
    return lisse(p, 38)


m_oxy = lambda k: p_plaf(-2.32, -137.40 - 2.25 * k, 1.1) @ rot("Z", 180)                                               # plaquettes d'oxygene du plafond, l'une derriere l'autre
NICHE = [(-1.02, -1.80), (-.80, -2.04), (.80, -2.04), (1.02, -1.80), (1.02, 1.0), (.94, 1.39), (.72, 1.72), (.39, 1.95), (0, 2.04), (-.39, 1.95), (-.72, 1.72), (-.94, 1.39), (-1.02, 1.0)]      # niche d'eclairage de secours : 2,04 x 4,08, bout avant rond (manuel, figure 7.3.2)
Y_AV = lambda a: 3.18 + .673 * (a + 116.57)                                                            # plaque avant du pylone, plus raide, jusque sous la planche
H_PY = lambda x, a, h=.02: X.repere((x, float(y_pont(a)) + h, a), (0, .97914, -.20317), (-1, 0, 0))      # repere sur le dessus du pylone : X vers la droite, Y vers l'avant
H_AV = lambda x, a, h=.0: X.repere((x, float(Y_AV(a)) + h, a), (0, .82963, -.55834), (-1, 0, 0))


def manette():
    """manette unique : plat d'aluminium qui sort de la fente, poignee trapezoidale, dessus de cuir gris entre deux joues claires ; levier de volets ; bouton du selecteur de reservoir"""
    q = X.bloc([(-.45, 1.9), (.45, 1.9), (.36, .9), (.14, .15), (.09, -.3), (-.09, -.3), (-.14, .15), (-.36, .9)], -.16, .16, .05, "alu_brosse", bas=.05).T(X.repere((-.13, 2.60, -119.1), (0, 0, -1), (-1, 0, 0)))
    o, u, n = np.array([-.44, 5.12, -119.55]), np.array([0, -.55, -.835]), np.array([0, .835, -.55]); t = np.radians([172, 150, 132, 122, 106, 74, 58, 48, 30, 8, -15, -45, -75, -105, -135, -165]); T_ = [(-1.30, .72, .30, -.12), (-1.16, 1.10, .52, -.06), (-.75, 1.42, .72, .0), (-.15, 1.57, .80, .0), (.40, 1.30, .76, .0), (.85, .98, .64, -.02), (1.14, .76, .46, -.06), (1.26, .50, .24, -.10)]
    G = np.array([[o + u * h + np.array([1, 0, 0]) * w * np.sign(math.cos(b)) * abs(math.cos(b)) ** .75 + n * (d + e * np.sign(math.sin(b)) * abs(math.sin(b)) ** .75) for b in t] for h, w, e, d in T_]); q += nappe(G, "garniture_grise", fins=["garniture_grise"] * 3 + ["feutre"] * 3 + ["garniture_grise"] * 10, bombe=.03); N = normales_grille(G); N *= np.sign(N[3, 4] @ n); r = Piece()
    for j in (3, 6): r += ruban(G[1:-1, j], N[1:-1, j], .06, .016, "rouge_vif")
    # levier de volets : tige et palette blanche
    M = H_PY(-2.78, -119.35) @ rot("X", 8); q += tige(-.1, .72, .12, 8, "alu_brosse", .02).T(M) + X.bloc(X.adouci([(-.42, -.32), (.42, -.32), (.36, .62), (0, .86), (-.36, .62)], .15, 45), -.20, .20, .08, "plastique_blanc", bas=.08).T(M @ tra(0, 0, .80) @ rot("X", 90))
    M = m_pan(-.05, -1.77, -123.05); q += revolution([(.10, 0), (.10, 1.16), (.30, 1.10), (.36, 1.0), (.36, 0)], 22, "plastique_noir").T(M) + X.bloc(X.rect(.60, 2.30, .22), .34, .82, .10, "plastique_noir").T(M @ rot("Z", 63)) + X.bloc(X.rect(.20, .22, .03, 0, .98), .81, .835, .008, "plastique_blanc").T(M @ rot("Z", 63))
    return lisse(q, 42), r


def coffret_plafond():
    """coffret des interrupteurs, au-dessus du pare-brise ; boitier noir du montant ; derriere, plaquettes d'oxygene, molette et niches de l'eclairage de secours (hls_vyb et figure 7.3.2)"""
    p = X.bloc(rc(24.5, 2.62, .38), -1.35, 0, .07, "anodise_noir").T(m_pla(0, 31.26)) + bt(m_pla(-10.3, 31.25), 1.72, 1.92, -.01, .05, "plastique_noir", .02); G = []
    for x in (11.15, 6.89, 3.44, -1.95, -7.60, -9.20, -11.38): p += bt(m_pla(x, 31.26), .022, 2.30, -.005, .008, "plastique_blanc", .002)
    p += bt(m_pla(-.115, 32.241), 22.53, .022, -.005, .009, "plastique_blanc", .002)
    for a, y, w in ((-130.75, 30.15, 1.24), (-130.45, 29.92, 1.33), (-126.0, 29.09, 1.22), (-121.0, 28.12, 1.10), (-116.3, 27.22, .98), (-115.9, 27.38, .88)): G.append([(u * w, y + h, a) for u, h in ((-1, 1.7), (-1, .14), (-.88, 0), (.88, 0), (1, .14), (1, 1.7))])
    p += nappe(np.array(G), "plastique_noir") + tige(-.03, .06, .14, 10, "noir_brillant", .02).T(X.repere((0, 29.28, -127.0), (0, -.98, -.19), (1, 0, 0)))
    for k in (0, 1): p += bt(m_oxy(k), 1.22, 1.95, -.25, .16, "garniture_claire", .05, .15)
    p += X.bloc(rc(.46, 1.08), -.10, .13, .05, "caoutchouc_noir").T(p_plaf(0, -146.2, .6)) + X.bloc(rc(.72, 1.34, .10), -.06, .04, .02, "garniture_claire").T(p_plaf(0, -146.2, .6))
    for s in (-1, 1):
        o = np.array([s * 7.16, -150.6]); K_ = [np.array(X.rentre(NICHE, d)) + o if d else np.array(NICHE) + o for d in (0, .05, .17, .24)]; p += nappe(np.array([f_plaf(K_[i], h) for i, h in ((0, -.05), (0, .10), (1, .14), (2, .14), (3, .03))]), "garniture_claire") + nappe(np.array([f_plaf(K_[3], h) for h in (.0, .05)]), "garniture_grise") + tige(.03, .22, .43, 11, "plastique_blanc", .06).T(p_plaf(o[0], o[1] - 1.30, .5))
    return lisse(p, 38)


def pare_soleil():
    """deux visieres fumees pendues a leur tringle, avec bras articule, platine et bouton rouge"""
    V_ = [(16.1, 27.7, -129.6), (10.7, 28.1, -128.9), (10.55, 28.60, -128.87), (1.55, 29.20, -127.7), (1.15, 29.0, -127.65), (1.18, 27.56, -127.65), (2.6, 26.85, -127.85), (3.9, 26.42, -128.0), (6.6, 25.98, -128.35), (9.6, 25.74, -128.75), (12.6, 25.70, -129.1), (14.4, 25.85, -129.35), (15.5, 26.12, -129.5), (16.1, 26.75, -129.6)]; v, p = Piece(), Piece()
    c = np.array([13.85, float(np.asarray(S.toit(np.array([13.85]), np.array([-129.4]), -2.6)).reshape(3)[1]), -129.4]); n = -np.asarray(S.normale(np.array([float(S.theta_x(np.array([13.85]), np.array([-129.4]))[0])]), np.array([-129.4]))).reshape(3)
    for s in (-1, 1):
        P = np.array(V_); u = P[0] - P[3]; u /= np.linalg.norm(u); m = np.cross(u, P[9] - P[3]); m /= np.linalg.norm(m); w = np.cross(m, u); o = P.mean(0); q = X.bloc([((k - o) @ u, (k - o) @ w) for k in P], -.05, .05, .02, "vitre_cabine", bas=.02); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = u, w, m, o; F_ = np.diag([s, 1.0, 1.0, 1.0]); v += q.T(M).T(F_)
        t = X.balaye(np.array([(1.45, 29.44, -127.70), (11.5, 29.10, -128.55)]), .25, 10, "plastique_noir") + X.balaye(np.array([(11.25, 29.11, -128.52), (13.75, 29.02, -129.35)]), .42, 12, "plastique_noir") + X.balaye(np.array([(c[0], 28.62, c[2]), c + [0, .02, 0]]), .38, 12, "plastique_noir")
        t += X.bloc(rc(2.4, 1.1, .5), -.04, .10, .03, "alu_brosse").T(X.repere(c, n, (1, 0, -.3))) + revolution([(-.1, 0), (-.1, .07), (.20, .07), (.25, .22), (.37, .22), (.42, .12), (.42, 0)], 12, "rouge_vif").T(X.repere((10.28, 30.0, -127.75), (0, -1, 0), (1, 0, 0))); p += t.T(F_)
    return v, p


T_TETE = X.repere((4.72, 12.12, -120.10), (-.34, .33, -.88), (-1, 0, 0))                             # tete de corne, cote exterieur gauche : X vers le moyeu, Y en haut ; tournee de 21 degres vers le moyeu [M]


def _volant_champ():
    """champ d'un volant a cornes : moyeu ovale en retrait, bras, coins bas, poignees avancees vers le pilote, tetes en palette (x compte depuis le moyeu, y et a de H) ; cotes relevees sur hls_vyb"""
    L = np.array([(.5, 8.56, -119.15, 1.02), (1.65, 8.32, -119.6, .98), (3.0, 7.95, -120.3, .80), (4.1, 7.76, -120.85, .70), (4.86, 7.98, -121.2, .68), (5.14, 8.75, -121.35, .67), (5.17, 9.8, -121.3, .66), (5.14, 10.8, -121.0, .66), (5.04, 11.6, -120.6, .70)]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L[:, :3], axis=0), axis=1))]
    # courbe lissee : tangentes centrees (Hermite), pour eviter les bosses aux raccords des troncons
    t = np.gradient(L, s, axis=0); w = np.linspace(0, s[-1], 34); i = np.clip(np.searchsorted(s, w) - 1, 0, len(s) - 2); h = s[i + 1] - s[i]; k = ((w - s[i]) / h)[:, None]; h = h[:, None]; Q = (2 * k ** 3 - 3 * k ** 2 + 1) * L[i] + (k ** 3 - 2 * k ** 2 + k) * h * t[i] + (-2 * k ** 3 + 3 * k ** 2) * L[i + 1] + (k ** 3 - k ** 2) * h * t[i + 1]
    bras = C.boudin(Q[:, :3], Q[:, 3]); tete = C.prisme(X.adouci([(-1.08, -1.20), (-1.32, -.10), (-.90, .80), (-.02, 1.32), (.70, 1.28), (1.24, .82), (1.34, .20), (1.0, -.45), (.12, -1.12)], .35, 45), T_TETE, -.80, .55, .28)
    d = C.union(bras, tete, r=.26); moy = C.prisme([(1.98 * math.cos(b), 1.10 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 28, endpoint=False)], X.repere((0, 8.60, -119.2), (0, .18, -.98), (1, 0, 0)), -1.25, .92, .22); m = C.miroir(d, 0); return lambda P: C.union(d, m, moy, r=.35)(P)


def donnees(b):
    """sommets (H), faces, normales et uv par coin, finitions d'un objet a normales exactes, qui est ensuite supprime"""
    import bpy
    me = b.data; n = len(me.vertices); v = np.empty(3 * n); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) / .0254; L = [i for p in me.polygons for i in p.loop_indices]; c = np.empty(3 * len(me.loops)); me.corner_normals.foreach_get("vector", c); c = c.reshape(-1, 3)[L]; u = np.empty(2 * len(me.loops)); me.uv_layers[0].data.foreach_get("uv", u)
    R = (np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1), [tuple(p.vertices) for p in me.polygons], np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1), u.reshape(-1, 2)[L], [me.materials[p.material_index].name.split(".")[0] for p in me.polygons]); bpy.data.objects.remove(b); bpy.data.meshes.remove(me); return R


X_VOL = 12.3


def volants():
    """deux volants a cornes (une seule fonderie, posee deux fois), badge ovale a lisere, creux du pouce, boutons et tubes"""
    v, f, n, u, m = donnees(C.coule(_volant_champ(), (-6.5, 6.2, -122.4), (6.5, 14.2, -117.2), "TMPV", triangles=1500, fin="plastique_noir", pas=.09, bavard=False)); o = fusionne("CABINE_VOLANTS", [(v + [s * X_VOL, 0, 0], f, n, u, m) for s in (1, -1)]); q = Piece(); el = lambda a, b, k=20: [(a * math.cos(w), b * math.sin(w)) for w in np.linspace(0, 2 * math.pi, k, endpoint=False)]
    c, z = np.array([0, 8.60, -119.2]), np.array([0, .18, -.98]) / math.hypot(.18, .98); d = v - c; e = np.linalg.norm(d - (d @ z)[:, None] * z, axis=1); zs = float((d @ z)[(d[:, 0] / 1.75) ** 2 + (((d @ z)[:, None] * z - d)[:, 1] / .92) ** 2 < 1].max())               # face avant du moyeu relevee sur la fonderie
    for s in (-1, 1):
        x = X_VOL * s; q += X.balaye(np.array([(s * 12.45, 7.45, -112.9), (s * 12.4, 7.95, -115.8), (x, 8.45, -118.4)]), .95, 16, "noir_satin")
        M = X.repere(c + [x, 0, 0] + z * zs, z, (-1, 0, 0)); q += nappe(np.array([[(a, b, h) for a, b in el(k * 1.75, k * .92 - (1 - k) * .6)] for h, k in ((-.40, 1.0), (.03, 1.0), (.075, .965), (.075, .93), (.045, .905))]), "noir_satin").T(M) + extrusion(el(1.50, .72), .0, .06, fin="noir_brillant").T(M)
        for k in (-1, 1):
            t = T_TETE; F_ = np.eye(4); F_[0, 0] = k; F_[0, 3] = x; ext = k == s; h = extrusion([(.50 + a * .94 - b * .34, .28 + a * .34 + b * .94) for a, b in el(1.0, .66, 12)], .40, .575, fin="noir_mat").T(t) + tige(.50, .74, .47 if ext else .40, 11, "noir_satin", .06).T(t @ tra(.60, .44, 0)) + tige(.70, 1.02, .28 if ext else .22, 9, "noir_satin", .07).T(t @ tra(.60, .44, 0)) + tige(.45, .74, .22, 9, "rouge_vif" if ext else "noir_satin", .05).T(t @ tra(-.80, .02, 0)) + tige(.45, .70, .20, 8, "noir_satin", .05).T(t @ tra(-.62, -.76, 0)); q += h.T(F_)
    return o, lisse(q, 38)


y_pont = lambda a: 2.16 + (a + 121.4) * .2075                                                          # dessus incline du pylone


def pylone():
    """pylone central en porte-a-faux : corps a aretes rondes, plaque avant relevee, platine de manette a fente en U, volets, compensateurs, couronne du selecteur de carburant"""
    G = []; arc = [math.radians(v) for v in (0, 22.5, 45, 67.5, 90)]
    for y, ar, w, r in ((YP + .02, -115.2, 3.55, .5), (-9.8, -115.6, 3.56, .5), (-8.6, -117.0, 3.56, .5), (-6.7, -121.8, 3.40, .6), (-6.2, -122.6, 3.55, .7), (-5.6, -123.02, 3.62, .7), (-4.9, -123.12, 3.62, .7), (.4, -123.0, 3.62, .7), (None, -123.0, 3.62, .7), (.02, -122.95, 3.60, .7), (.12, -122.80, 3.48, .62)):
        L = [(-w, -109.5)] + [(-w + r - r * math.cos(b), ar + r - r * math.sin(b)) for b in arc] + [(w - r + r * math.cos(b), ar + r - r * math.sin(b)) for b in arc[::-1]] + [(w, -109.5)]; h = {None: -.42, .02: -.10, .12: .02}.get(y, None); G.append([(x, y if h is None else y_pont(a) + h, a) for x, a in L])
    p = nappe(np.array(G), "noir_satin") + X.bloc([(-116.62, float(y_pont(-116.62)) - .10), (-116.57, 3.18), (-114.40, float(Y_AV(-114.4))), (-110.6, 4.64), (-110.6, 3.9)], -3.55, 3.55, .05, "noir_satin").T(MX)
    # platine de manette, en relief, et sa fente en U garnie de deux levres grises
    u = [(-.62, 2.45)] + [(-.62 * math.cos(b), -1.92 - .62 * math.sin(b)) for b in np.linspace(0, math.pi, 7)] + [(.62, 2.45)]; M = H_PY(-.14, -119.48); q0 = X.bloc(rc(2.46, 5.55), -.05, .13, .04, "anodise_noir", trous=[u]); p += q0.T(M)
    for s in (-1, 1): p += X.bloc([(s * .025, 2.5), (s * .66, 2.5), (s * .66, -1.95), (s * .45, -2.42), (s * .025, -2.6)], -.04, .05, .02, "anodise_gris").T(M)
    # fente et molette du compensateur de profondeur : grand disque dont seul le croissant depasse
    p += bt(H_PY(3.30, -117.75), .62, 5.35, -.05, .015, "noir_mat", .006); c, R = np.array([-117.43, 1.39]), 3.04; b = np.radians(np.linspace(106.9 - 60, 106.9 + 60, 13)); p += X.bloc([(c[0] + R * math.cos(k), c[1] + R * math.sin(k)) for k in b], -.21, .21, .05, "caoutchouc_noir", bas=.05).T(tra(3.32, 0, 0) @ MX)
    # crans des volets, basculeur des ailerons, garde de GND FEATHER
    p += bt(H_PY(-2.78, -119.9), .30, 2.3, -.05, .012, "noir_mat", .005) + bt(H_PY(-2.62, -120.35), .34, .24, -.05, .02, "noir_mat", .005) + bt(H_PY(2.17, -121.33), 1.36, .54, -.05, .02, "noir_mat", .005) + bt(H_PY(2.17, -121.42), 1.22, .24, .0, .12, "plastique_blanc", .04) + bt(H_PY(2.17, -121.34), .12, .42, .0, .22, "plastique_blanc", .03)
    M = H_AV(1.36, -115.80); p += bt(M, .92, 1.0, -.05, .10, "plastique_noir", .03) + bt(M, .56, .62, .08, .20, "noir_satin", .03) + bt(M, .96, .05, .20, .27, "plastique_noir", .015) + bt(M, .05, 1.04, .20, .27, "plastique_noir", .015) + bt(M, .96, .10, .0, .27, "plastique_noir", .02, cy=.50)
    # couronne du selecteur et plaque du dessous
    return lisse(p + revolution([(-.03, 0), (-.03, 1.86), (.05, 1.92), (.12, 1.84), (.12, 0)], 34, "anodise_noir").T(m_pan(-.05, -1.77, -123.05)) + bt(m_pan(-.07, -4.71, -123.10), 3.39, 1.16, -.02, .03, "noir_satin", .01, .1), 42)


def palonniers():
    """quatre pedales striees, colonnes de commande et caissons fixes entre les pedales, repose-pied metallique"""
    p = Piece(); c = [(-106.9, -8.3), (-107.15, -7.9), (-106.75, -6.6), (-107.05, -6.35), (-106.55, -4.9), (-106.85, -4.65), (-106.3, -3.2), (-106.6, -2.95), (-106.0, -1.4), (-105.7, -1.15), (-105.2, -1.3), (-106.3, -8.4)]
    for s in (-1, 1):
        for x in (6.55, 16.4): p += X.bloc(c, -2.3, 2.3, .06, "noir_satin", bas=.06).T(tra(s * x, 0, 0) @ MX) + X.balaye(np.array([(s * x, -4.2, -105.9), (s * x, -1.0, -103.4), (s * x, 3.0, -102.6)]), .42, 10, "noir_satin") + X.balaye(np.array([(s * (x - 1.9), -7.4, -106.3), (s * (x + 1.9), -7.4, -106.3)]), .30, 8, "noir_satin")
        x = 11.95 * s; p += X.bloc([(-103.2, -13.7), (-107.35, -13.7), (-107.45, -7.9), (-107.1, -6.9), (-106.2, -6.45), (-103.2, -6.3)], -2.28, 2.28, .08, "noir_satin", bas=.08).T(tra(x, 0, 0) @ MX) + X.bloc([(-103.4, -6.18), (-106.25, -6.33), (-107.2, -6.80), (-107.58, -7.9), (-107.6, -8.9), (-107.40, -8.9), (-107.3, -7.9), (-106.95, -7.0), (-106.1, -6.55), (-103.4, -6.4)], -2.34, 2.34, .02, "alu_brosse", bas=.02).T(tra(x, 0, 0) @ MX)
        p += X.bloc([(-101.0, 4.6), (-108.6, 4.4), (-107.0, -1.0), (-105.6, -6.6), (-101.5, -6.6)], -1.75, 1.75, .15, "noir_mat", bas=.15).T(tra(x, 0, 0) @ MX)
        for u in (-1.7, 1.7): p += tige(0, .07, .22, 10, "or_anodise", .02).T(m_pan(x + u, -9.3, -107.42))
    return lisse(p, 40)


LAM = .2162                                        # pente du revetement interieur du cote droit : 12,2 degres [M] hls_vyb
x_lam = lambda y: -21.45 + LAM * (2.6 - y)          # face vue de ce revetement
N_LAM = np.array([1.0, LAM, 0.0]) / math.hypot(1.0, LAM)
h_lam = lambda a, y, z=0.0: X.repere(np.array([x_lam(y), y, a]) + N_LAM * z, N_LAM, (0, 0, -1))      # repere sur ce revetement : X vers l'arriere, Y montant, Z vers les pilotes


def cote_droit():
    """cote droit du poste : garniture de pieds, revetement incline, creux du coude, niches des disjoncteurs et de l'extincteur ; accoudoir de cuir et son nez qui porte la bouche d'air (hls_vyb, ho_pilote)"""
    # garniture de pieds : s'evase vers l'avant, bourrelet au pied, poche et levier de reglage des pedales
    V_, A = (YP + .02, -8.3, -6.5, -3.0, 1.1, 4.6), (-96.0, -101.0, -106.0, -111.0, -114.0, -117.0); f = (0, .12, .26, .50, .74, 1.0); K = [(21.5, 21.3, 21.7, 21.8, 21.9, 22.0), (0, -.1, .0, 0, 0, 0)]
    G = np.array([[(-(K[0][i] * (1 - t) - x_lam(v) * t) + (.45 * math.sin(math.pi * t) if i == 1 else 0), v, a) for a, t in zip(A, f)] for i, v in enumerate(V_)]); p = feuille(G, G - [.8, 0, 0], "garniture_noire")
    xt = lambda y, a: float(np.interp(-a, [-q for q in A], [np.interp(y, V_, G[:, j, 0]) for j in range(6)])); o = np.array([xt(-.4, -112.4), -.4, -112.4]); u = np.array([xt(-.4, -114.6), -.4, -114.6]) - np.array([xt(-.4, -109.6), -.4, -109.6]); w = np.array([xt(1.0, -112.4), 1.0, -112.4]) - np.array([xt(-2.6, -112.4), -2.6, -112.4]); n = np.cross(u, w); n *= np.sign(n[0]); M = X.repere(o, n, u)
    p += X.bloc(X.adouci([(-3.95, -1.9), (-1.15, 1.25), (1.5, 1.5), (2.5, .9), (2.5, -1.0), (1.95, -2.0), (-1.5, -3.0)], .35), -.1, .07, .05, "plastique_noir").T(M) + X.bloc(X.adouci([(.15, 1.1), (1.5, 1.3), (2.3, .8), (2.3, -.95), (1.85, -1.8), (.5, -.85), (.05, .3)], .2, 45), .0, .085, .01, "noir_mat").T(M) + bt(M @ tra(1.25, -.05, .10) @ rot("Z", -14), .40, 1.75, 0, .16, "anodise_gris", .04)
    # revetement : partie basse, niche de l'extincteur, remontee arriere autour du creux du coude
    yl = lambda a: float(y_ligne(a)); Mo = X.repere((x_lam(0), 0, 0), N_LAM, (0, 0, -1)); pl = lambda L: [(-a, y / .9774) for a, y in L]
    C_ = [(-117.9, YP + .02), (-117.65, -8.5), (-122.8, -8.5), (-122.8, 2.75), (-124.2, 3.3), (-126.3, 3.95), (-127.6, 4.0), (-129.0, 3.9), (-131.0, 3.6), (-133.4, 3.1), (-136.0, 2.55), (-138.5, 2.0), (-140.2, 1.7), (-140.7, 2.9), (-141.2, 4.0), (-141.95, 6.35), (-142.2, 7.9), (-141.9, 8.9), (-141.0, yl(-141) - .95), (-140.6, yl(-141) - .5), (-147.0, yl(-147) - .5), (-147.0, YP + .02)]
    nb = [(-124.1, -9.5), (-124.12, 1.43), (-125.2, 1.92), (-126.4, 2.55), (-127.6, 2.75), (-129.1, 2.6), (-130.5, 2.5), (-131.6, 2.3), (-131.6, -9.5)]; p += X.bloc(pl(C_), -.5, 0, .06, "cuir_noir", trous=[pl(nb)]).T(Mo)
    # interieur de la niche de l'extincteur, puis joue avant de la remontee arriere
    r0, r1 = [np.array([[x, y, z] for x, y in P]) for P, z in ((T.direct(pl([(a * 1.0 + (.15 if a > -128 else -.15), y + (.15 if y > 0 else -.15)) for a, y in nb])), -.4), (T.direct(pl(nb)), -.4))]; w3 = lambda P, z: (np.c_[P[:, :2], np.full(len(P), z), np.ones(len(P))] @ Mo.T)[:, :3]; p += nappe(np.array([w3(r0, -3.05), w3(r0, -.42), w3(r1, -.42), w3(r1, -2.9)]), "garniture_noire")
    K = [(-140.2, 1.7), (-140.7, 2.9), (-141.2, 4.0), (-141.95, 6.35), (-142.2, 7.9), (-141.9, 8.9), (-141.0, yl(-141) - .95)]; G = np.array([[(x_lam(y) - .3, y, a) for a, y in K], [(-23.55, y, a) for a, y in K]]); p += feuille(G, G + [0, 0, -.12], "cuir_noir")
    # fond du creux du coude, et bandeau superieur sous la garniture claire
    A = np.linspace(-111.0, -143.2, 8); G = np.array([[(-_peau_x(v, a, -1, -2.7), v, a) for a in A] for v in (1.6, 3.9)] + [[(-_peau_x(yl(a) - .55, a, -1, -2.7), yl(a) - .55, a) for a in A]]); p += feuille(G, G - [.5, 0, 0], "garniture_noire"); R = []
    for a in (-111.2, -116.0, -122.0, -128.0, -134.5, -141.0, -147.0): y = yl(a); g, h = -_peau_x(y, a, -1, -2.52), -_peau_x(y - 1.0, a, -1, -2.5); R.append([(g, y + .10, a), (x_lam(y) - .12, y + .10, a), (x_lam(y), y - .02, a), (x_lam(y - .9), y - .9, a), (x_lam(y - 1.0) - .12, y - 1.0, a), (h, y - 1.02, a)])
    p += nappe(np.array(R), "cuir_noir")
    # accoudoir : (bord interieur, bord contre la paroi, normale du dessus) ; nez incline vers le pilote de droite
    n = np.array([.47, .38, -.795]); n /= np.linalg.norm(n); C = np.array([-22.2, 5.52, -117.58]); e1 = np.array([1.0, 0, 0]) - n * n[0]; e1 /= np.linalg.norm(e1); e2 = np.cross(e1, n); e2 *= np.sign(e2[1]); S_ = [(C + e1 * a + e2 * v, C + e1 * b + e2 * v, n) for v, a, b in ((1.58, .34, -.22), (1.38, .64, -.64), (.90, .98, -1.17), (.20, 1.34, -1.45), (-.47, 1.55, -1.48), (-1.30, 1.58, -1.37))]
    S_ += [(np.array(i), np.array(o), np.array(m)) for i, o, m in (((-21.0, 3.40, -118.21), (-23.42, 3.78, -118.95), (.35, .65, -.60)), ((-21.02, 3.11, -119.3), (-23.42, 3.32, -119.9), (.15, .93, -.33)), ((-21.08, 3.0, -120.45), (-23.42, 3.14, -121.0), (0, 1, -.03)), ((-21.12, 3.1, -121.5), (-23.42, 3.2, -121.95), (0, .98, .2)), ((-21.15, 3.35, -122.6), (-23.42, 3.62, -122.9), (0, .94, .34)), ((-21.15, 3.8, -123.9), (-23.42, 4.18, -123.95), (0, .95, .3)), ((-21.15, 4.2, -124.9), (-23.42, 4.51, -124.9), (0, .97, .22)), ((-21.15, 4.5, -126.3), (-23.42, 4.69, -126.2), (0, 1, .05)), ((-21.15, 4.55, -127.6), (-23.42, 4.7, -127.6), (0, 1, -.06)), ((-21.15, 4.42, -129.0), (-23.42, 4.45, -129.0), (0, .99, -.13)), ((-21.17, 4.12, -131.0), (-23.42, 4.13, -131.0), (0, .98, -.18)), ((-21.25, 3.65, -133.4), (-23.42, 3.70, -133.4), (0, .98, -.21)), ((-21.35, 3.1, -136.0), (-23.42, 3.15, -136.0), (0, .98, -.21)), ((-21.45, 2.55, -138.5), (-23.42, 2.6, -138.5), (0, .98, -.22)), ((-21.55, 2.05, -140.75), (-23.42, 2.05, -140.75), (0, .98, -.22)))]
    G = []; r = .36
    for i, o, m in S_: m = m / np.linalg.norm(m); t = o - i; t /= np.linalg.norm(t); k = min(1.0, np.linalg.norm(o - i) / 2.0); q = r * k; G.append([o, o * .65 + i * .35 + m * (.35 * q + .06 * k), o * .3 + i * .7 + m * (.75 * q + .06 * k), i + t * .45 * q + m * .86 * q, i, i + t * .35 * q - m * .9 * q, i + t * .9 * k - m * 1.3 * q, o - m * 1.2 * k])
    return lisse(p, 40), lisse(nappe(np.array(G), "cuir_noir", bombe=.06), 60) + bouche_air(X.repere(C + n * .24, n, e1), 1.08, anneau="plastique_noir")


def cotes_poste():
    """cloison avant, panneaux de pieds, bas de la paroi gauche autour de la porte pilote"""
    y = np.linspace(YP, 15.5, 8); x = [_peau_x(v, -95.6, 1, -2.4) for v in y]; p = extrusion([(-a, b) for a, b in zip(x, y)][::-1] + [(a, b) for a, b in zip(x, y)], 0, .25, fin="noir_mat").T(X.repere((0, 0, -95.2), (0, 0, -1), (-1, 0, 0)))
    A = np.array([-96.0, -101, -106, -111, -114.0, -117.0]); G = np.array([[(float(ipl(v, [(-13.8, 18.7), (-5, 19.5), (1, 19.9), (4.6, 20.6)])), v, a) for a in A] for v in (YP + .02, -8, -3, 1.1, 4.6)])
    p += feuille(G, G + [.8, 0, 0], "garniture_noire") + X.bloc(X.adouci([(-1.55, 0), (0, 2.1), (1.55, 0), (0, -2.1)], .5), 0, .06, .02, "noir_mat").T(X.repere((19.84, .6, -114.6), (-1, 0, 0), (0, 0, -1)))
    A = np.array([-111.0, -113.35]); L = [np.array([[(_peau_x(v, a, 1, -2.7), v, a) for a in A] for v in (YP + .3, -7, -1, 3.5)] + [[(_peau_x(float(y_ligne(a)), a, 1, -2.7), float(y_ligne(a)) + .03, a) for a in A]])]
    L.append(np.array([[(_peau_x(v, a, 1, -2.7), v, a) for a in (-147.25, -150.05)] for v in (YP + .3, -7, 0, 6, 11.3)]))
    for G in L: p += feuille(G, G + [.5, 0, 0], "garniture_noire")
    return p


def bouche_air(M, r, n=14, anneau="alu_brosse"):
    """aerateur orientable : large anneau d'aluminium brosse, puits noir et buse carree a palette (p17)"""
    return revolution([(-.25, 0), (-.25, r), (.07, r), (.15, r * .94), (.17, r * .80), (.11, r * .73), (-.03, r * .70), (-.03, 0)], n, anneau, fins=["plastique_noir"] + [anneau] * 4 + ["noir_mat"] * 2).T(M) + X.bloc(rc(r * .66, r * .66, r * .14), -.05, .16, .05, "anodise_gris").T(M @ rot("Z", 35)) + bt(M @ rot("Z", 35), r * .56, r * .12, .15, .16 + r * .09, "plastique_noir", .02)


def disjoncteurs():
    """panneau des disjoncteurs, d'apres la figure 7.9.3 du manuel, echelle et pose calees sur hls_vyb : soixante-sept poussoirs, cadres blancs, bandes de couleur, garde rouge ; extincteur dans sa niche"""
    M = h_lam(-122.43, -.51, -.42); s = .00836; q = lambda x, y: ((x - 838) * s, -(y - 320) * s); p = X.bloc([(-6.45, -8.3), (.85, -8.3), (.85, 3.8), (-6.45, 3.8)], -.2, 0, .02, "noir_satin").T(M); d = Piece()
    for C_ in ([(78, 304), (851, 304), (851, 178), (91, 178)], [(190, 1230), (851, 1230), (851, 311), (91, 311)]): p += X.bloc([q(*c) for c in C_], -.02, .05, .02, "anodise_noir").T(M)
    p += X.bloc(rc(1.2, .52, .06, *q(195, 232)), .0, .42, .06, "rouge_vif").T(M) + bt(M @ tra(*q(195, 232), .40), .30, .22, 0, .14, "plastique_noir", .03)
    def plat(P, f, h=.062): P = np.array([(*c, h) for c in P]); return Piece().ajoute(P, [tuple(range(len(P)))], [[tuple(c[:2]) for c in P]], [f])
    def trait(a, b, f="plastique_blanc", e=.035, h=.062): a, b = np.array(q(*a)), np.array(q(*b)); u = (b - a) / np.linalg.norm(b - a); n = np.array([-u[1], u[0]]) * e / 2; u = u * e / 2; return plat([a - u - n, b + u - n, b + u + n, a - u + n], f, h)
    for a, b in (((104, 320), (838, 320)), ((838, 320), (838, 1200)), ((200, 1200), (838, 1200)), ((104, 320), (200, 1200)), ((116, 429), (838, 429)), ((127, 534), (651, 534)), ((651, 534), (651, 655)), ((651, 655), (838, 655)), ((152, 749), (838, 749)), ((175, 964), (838, 964)), ((188, 1084), (585, 1084)), ((585, 1084), (585, 1200)), ((628, 180), (628, 303))): d += trait(a, b)
    d += trait((300, 187), (846, 187), "vert_vif", .10, .058)
    for a, b, f in (((106, 332), (114, 418), "plastique_blanc"), ((118, 440), (127, 524), "plastique_blanc"), ((131, 556), (150, 738), "vert_vif"), ((156, 760), (173, 953), "vert_vif"), ((178, 975), (187, 1074), "vert_vif"), ((192, 1096), (201, 1190), "rouge_vif")): d += trait((a[0] - 9, a[1]), (b[0] - 9, b[1]), f, .09, .058)
    T_ = {240: (343, 424, 506, 589, 671), 398: (209, 280, 347, 412, 479, 548, 615, 682, 749, 806), 500: (209, 280, 347, 412, 479, 548, 615, 682, 749, 806), 624: (210, 281, 348, 413, 480, 548, 807), 717: (210, 281, 348, 413, 480, 615, 680), 835: (280, 347, 412, 479, 548, 615, 682, 749, 807), 931: (281, 348, 413, 480, 548, 683), 1053: (281, 348, 413, 548, 683, 749), 1159: (281, 348, 413, 480, 617, 683, 749)}; H = [(.19 * math.cos(math.pi / 3 * k), .19 * math.sin(math.pi / 3 * k)) for k in range(6)]
    for y, L in T_.items():
        for x in L: c = q(x, y); d += plat([(c[0] + a, c[1] + b) for a, b in H], "plastique_blanc", .068) + revolution([(.03, .115), (.36, .095), (.36, 0)], 6, "plastique_noir").T(tra(*c, 0))
    # extincteur : corps debout dans la niche, robinet horizontal, manometre, leviers, bande claire, etiquettes jaune et blanche
    o = np.array([-21.6, 0, -125.9]); H = X.repere(o, (0, 1, 0), (0, 0, -1)); e = revolution([(-10.8, 0), (-10.8, 1.2), (-10.5, 1.6), (-10.0, 1.75), (-.35, 1.75), (.15, 1.58), (.50, 1.15), (.72, .62), (.78, .40), (1.5, .40), (1.5, 0)], 18, "rouge_vif", fins=["rouge_vif"] * 7 + ["alu_brosse"] * 3).T(H)
    e += tige(-.70, 1.02, .30, 10, "alu_brosse", .05).T(X.repere(o + [0, 1.22, 0], (1, 0, 0), (0, 0, 1))) + revolution([(-.05, 0), (-.05, .38), (.12, .38), (.16, .32), (.16, 0)], 14, "inox_poli", fins=["inox_poli"] * 3 + ["plastique_blanc"]).T(X.repere(o + [1.05, 1.22, 0], (1, 0, 0), (0, 0, 1)))
    L = X.repere(o, (0, 0, 1), (1, 0, 0)); e += X.bloc([(.62, 1.62), (.62, 2.0), (.2, 2.38), (-1.2, 2.72), (-1.2, 2.44), (.0, 2.06), (.3, 1.62)], -.27, .27, .05, "rouge_vif", bas=.05).T(L) + X.bloc([(.45, 1.42), (.45, 1.72), (-1.25, 1.98), (-1.25, 1.74)], -.24, .24, .05, "noir_satin", bas=.05).T(L)
    t = lambda b, r, y: (r * math.sin(math.radians(b)), y, -r * math.cos(math.radians(b)))
    for y0, y1, b0, b1, f in ((-2.45, -.42, 46, 116, "jaune_vif"), (-4.1, -2.49, 46, 116, "plastique_blanc")): B = np.linspace(b0, b1, 5); G = np.array([[o + np.array(t(b, 1.768, y)) for b in B] for y in (y0, y1)]); I = np.array([[o + np.array(t(b, 1.68, y)) for b in B] for y in (y0, y1)]); e += feuille(G, I, f)
    G = []; u = np.array([.917, 0, .399]); m = np.array([.399, 0, -.917])
    for y, r in ((2.5, 1.98), (1.7, 2.08), (.7, 2.08), (-.5, 2.0), (-1.5, 1.86)): c = o + m * r + [0, y, 0]; G.append([c - u * .40, c + u * .40, c + u * .40 + m * .10, c - u * .40 + m * .10])
    return p, d.T(M), lisse(e, 38) + nappe(np.array(G), "garniture_claire")


def poste():
    L = []; aj = lambda p, nom, lib, ref="[P]", ec=(0, 0, 0), **k: L.append(dict(p=p, nom="CABINE_" + nom, libelle=lib, ref=ref, eclate=ec, **k))
    aj(casquette(), "CASQUETTE", "Casquette noir mat du tableau de bord, avec la bosse du bouton HomeSafe", ec=(0, 10, 4), densite=.6)
    aj(planche(), "PLANCHE", "Tableau de bord : bandeau haut, colonnes, bas incliné et platines", ec=(0, 0, 8), densite=.7)
    c, e = ecrans(); aj(c, "CADRES_ECRANS", "Cadres des trois écrans Garmin G3000 et des deux contrôleurs tactiles", "[M] [P]", (0, 2, -4), densite=.8); aj(e, "ECRANS", "Dalles éteintes des écrans, des contrôleurs et de l'instrument de secours", "[M] [P]", (0, 2, -7), densite=.6)
    aj(commandes(), "COMMANDES", "Boutons, voyants, interrupteurs et levier de train du tableau de bord et du plafond", "[M] [P]", (0, 2, -10), densite=.8)
    aj(coffret_plafond(), "COFFRET_PLAFOND", "Coffret d'interrupteurs au-dessus du pare-brise, boîtier du montant, niches de l'éclairage de secours", "[P] [M]", (0, 10, -2), densite=.7)
    v, p = pare_soleil(); aj(v, "PARE_SOLEIL", "Pare-soleil fumés", "[P]", (0, 8, 4), atlas="V", densite=.5); aj(p, "PARE_SOLEIL_BRAS", "Tringles et bras des pare-soleil", "[P]", (0, 8, 3), densite=.6)
    o, q = volants(); aj(o, "VOLANTS", "Les deux volants à cornes", "[P]", (0, 0, -14), densite=.8); aj(q, "VOLANTS_TUBES", "Tubes, badges et boutons des volants", "[P]", (0, 0, -12), densite=.7)
    p, (q, r) = pylone(), manette(); aj(p, "PYLONE", "Pylône central entre les pilotes : platine de manette, compensateurs et garde GND FEATHER", "[P] [M]", (0, -2, -8), densite=.7); aj(q, "MANETTE", "Manette unique, levier de volets et bouton du sélecteur de réservoir", "[P] [M]", (0, 4, -14), densite=.8); aj(r, "MANETTE_COUTURE", "Couture de la poignée de manette", "[P]", (0, 4, -14), densite=.5, niv=1, ouvert=1)
    aj(palonniers(), "PALONNIERS", "Palonniers et caissons noirs entre les pédales", "[P]", (0, -4, 6), densite=.6)
    p, q = cote_droit(); aj(cotes_poste() + p, "PAROIS_POSTE", "Cloison avant, panneaux de pieds, bas des parois du poste et niches du côté droit", "[M] [P] [E]", (0, -6, 0), densite=.45); aj(q, "ACCOUDOIR_DROIT", "Accoudoir droit du poste et sa bouche d'air", "[P]", (-10, 4, 0), densite=.6)
    p, d, e = disjoncteurs(); aj(p, "DISJONCTEURS", "Panneau des disjoncteurs, côté droit", "[P]", (6, 0, -6), densite=.6); aj(d, "DISJONCTEURS_POUSSOIRS", "Poussoirs des disjoncteurs", "[P]", (9, 0, -6), densite=.5, niv=1, ouvert=1); aj(e, "EXTINCTEUR", "Extincteur rouge derrière les disjoncteurs", "[P]", (6, 2, -8), densite=.8)
    return L


# ================================================================== amenagement : bouches d'air, lumieres, oxygene, ecran, accoudoirs, table, armoires


def pastille(C_, f, h0, h1, fin, c=.05, anneaux=(.62, .25)):
    """plaque mince a bord chanfreine qui epouse une surface : contour C_ (n, 2), f(P, h) -> points (n, 3) a la hauteur h de la surface"""
    C_ = np.asarray(T.direct(C_), float); m = C_.mean(0); I = np.asarray(X.rentre([tuple(q) for q in C_], c)); return nappe(np.array([f(C_, h0), f(C_, h1 - c), f(I, h1)] + [f(m + (I - m) * k, h1) for k in anneaux]), fin)


f_toit = lambda P, h: np.asarray(S.toit(P[:, 0], P[:, 1], -F.GARNI - h))                                # garniture haute, P = (x, a)
f_mur = lambda c: (lambda P, h: np.array([(c * ((mur_g if c > 0 else mur_d)(y, a) - h), y, a) for a, y in P]))      # mur bas, P = (a, y)


def m_paroi(y, a, c, e=0.0):
    """repere pose sur la garniture haute d'une paroi : Z vers l'interieur, X dans le sens de lecture, Y en haut"""
    y, a = np.array([float(y)]), np.array([float(a)]); th = np.asarray(S.theta_y(y, a, c)).reshape(1); n = -np.asarray(S.normale(th, a)).reshape(3); return X.repere(np.asarray(S.flanc(y, a, c, -F.GARNI)).reshape(3) + n * e, n, (0, 0, c))


def m_toit(x, a, d=-F.GARNI, u=(0, 0, 1)):
    """repere pose sur la garniture du plafond : Z vers l'interieur, X selon u"""
    x, a = np.array([float(x)]), np.array([float(a)]); return X.repere(np.asarray(S.toit(x, a, d)).reshape(3), -np.asarray(S.normale(np.asarray(S.theta_x(x, a)).reshape(1), a)).reshape(3), u)


BOUCHES = [(7.0, -186.2, 1.80), (6.75, -218.0, 1.80), (6.6, -241.7, 1.75)]          # aerateurs du plafond : (|x|, a, rayon) ; trois paires mesurees sur p17 ; au poste, le manuel du 960 (figure 7.3.2) ne montre que des projecteurs


def plafond_equipe():
    """aerateurs orientables par paires, cerclages des plafonniers et des projecteurs ; diffuseurs a part (lumiere)"""
    p, l = Piece(), Piece()
    for x, a, r in BOUCHES:
        for s in (-1, 1): p += bouche_air(p_plaf(s * x, a, r), r)
    for s in (-1, 1):
        for M, r, n, piece in ((p_plaf(s * 6.9, -166.0, 1.6), 1.6, 18, "acces"), (p_plaf(s * 7.7, -140.6, .7), .66, 12, "poste"), (m_toit(s * 7.0, -259.5, -2.3), 1.35, 13, "soute")):
            p += revolution([(-.25, r * .74), (-.25, r), (.09, r), (.15, r * .88), (.06, r * .74)], n, "chrome", ferme=True).T(M); l += revolution([(-.20, 0), (-.20, r * .77), (.05, r * .75), (.12, r * .5), (.14, 0)], n - 2, "eclairage").T(M); q = M @ np.array([0, 0, .4, 1.0]); FEUX.append(dict(nom="CABINE_FEU_%s_%s" % (piece.upper(), "G" if s > 0 else "D"), genre="cabine", p=tuple(float(v) for v in q[:3]), dir=tuple(float(v) for v in M[:3, 2]), piece="CABINE_PLAFONNIERS"))
    return lisse(p, 40), l


def trappes_oxygene():
    """deux trappes des masques des passagers, fermees : gauche devant la porte, droite entre les deux derniers hublots ; contours resolus sur p17"""
    p = Piece()
    for C_, R in (([(11.9, -186.0), (16.35, -185.2), (16.5, -194.2), (12.0, -194.7)], [1.0, 1.1, .9, .7]), ([(-16.25, -211.9), (-11.9, -211.4), (-11.55, -218.9), (-16.05, -219.6)], [1.0, .55, .3, 1.0])): p += pastille(X.adouci(C_, R, 30), f_toit, -.05, .10, "garniture_claire", .035)
    return lisse(p, 30)


def masques_equipage():
    """deux masques a pose rapide de l'equipage, pendus a leur support de plafond derriere chaque siege avant (manuel 7.11, photo N330KT)"""
    sec = lambda L, n=10: np.array([[(x, r * math.cos(b), z + q * math.sin(b)) for b in np.linspace(0, 2 * math.pi, n, endpoint=False)] for x, r, q, z in L]); R = lambda o, z: X.repere(o, z, (1, 0, 0) if abs(z[0]) < .8 else (0, 1, 0)); f = "noir_satin"
    q = X.bloc(X.adouci([(-2.3, -1.4), (1.5, -1.5), (2.3, -.5), (2.2, 1.1), (-.4, 1.7), (-2.2, 1.2)], .3, 45), -.15, .24, .07, f) + X.bloc(rc(3.9, 1.15, .25), -.20, .20, .07, f, bas=.07).T(tra(2.6, 0, 1.2) @ rot("Y", -30))                                    # platine et bras (Z vers le bas, X vers le nez, Y vers l'exterieur)
    q += nappe(sec([(3.3, .8, .8, 2.5), (3.6, 1.55, 1.5, 2.5), (4.5, 2.15, 1.95, 2.5), (5.8, 2.30, 2.05, 2.55), (7.0, 1.90, 1.70, 2.65), (7.6, 1.0, .9, 2.7)]), "caoutchouc_noir")
    q += tige(0, 1.35, .98, 11, f, .15).T(R((5.3, -.4, 3.9), (.2, -.2, 1))) + tige(0, .30, .55, 9, "alu_brosse", .06).T(R((5.55, -.65, 5.2), (.2, -.2, 1))) + tige(0, .40, .40, 9, "rouge_vif", .08).T(R((4.8, -1.95, 2.1), (-.1, -1, -.1)))
    q += X.bloc(rc(1.75, .62, .15), -.17, .17, .06, "rouge_vif", bas=.06).T(R((7.1, -1.35, 4.15), (.35, -.55, .75))) + X.bloc(rc(1.25, .55, .15), -.17, .17, .06, "rouge_vif", bas=.06).T(R((4.2, .2, 4.75), (-.3, -.4, .85)))
    for P in ([(6.0, -1.5, .75), (7.4, -1.75, 1.15), (8.15, -1.7, 2.5), (7.7, -1.55, 3.9), (6.3, -1.2, 4.6)], [(5.8, -.4, .6), (7.7, -.5, 1.0), (8.7, -.45, 2.6), (8.1, -.35, 4.1), (6.4, -.2, 4.9)]): q += X.balaye(X.souple(np.array(P, float), 1.7), .36, 6, "gaine_noire")
    return lisse(somme([q.T(m_toit(s * 14.2, -160.8) @ np.diag([1.0, -s, 1.0, 1.0])) for s in (-1, 1)]), 42)


def ecran_confort():
    """ecran tactile des passagers, au-dessus de la tablette droite, devant le hublot R3 : temperature, ventilation, eclairage (eteint)"""
    M = m_paroi(14.9, -198.35, -1); return X.bloc(rc(5.40, 3.95, .28), -.35, .30, .09, "plastique_noir").T(M) + X.bloc(rc(4.62, 3.12, .08), .28, .312, .008, "ecran").T(M)


def _croissant(c, f, P, yh, ep):
    """accoudoir de paroi en croissant : P = [(a, saillie)] ; yh : hauteur du dessus, nombre ou fonction de a ; dessus legerement creuse, bord roule, dessous qui rentre vers le mur"""
    G = []; h = yh if callable(yh) else (lambda _: yh)
    for a, w in P: y = float(h(a)); x = f(y, a); G.append([(c * (x - u), v, a) for u, v in ((-.35, y), (w * .45, y - .12 * min(1, w)), (w * .84, y + .02), (w * .96, y - .08), (w, y - .36), (w * .95, y - .70), (w * .42, y - ep * .78), (-.35, y - ep))])
    return nappe(np.array(G), "cuir_noir")


def accoudoirs_parois():
    """accoudoirs en croissant des quatre places, porte-gobelet rabattable a gauche, vide-poche a loquet a droite ; contours lus sur p17"""
    p = _croissant(D_, mur_d, [(-194.7, .06), (-194.2, .55), (-193.2, 1.05), (-191.9, 1.55), (-190.4, 1.95), (-188.8, 2.15), (-187.2, 2.15), (-185.8, 1.90), (-184.5, 1.35), (-183.4, .65), (-182.8, .06)], 4.75, 2.0)
    p += _croissant(D_, mur_d, [(-214.7, .06), (-215.3, .85), (-216.3, 1.75), (-217.4, 2.5), (-218.8, 3.15), (-220.8, 3.6), (-223.2, 3.75), (-225.8, 3.5), (-227.8, 3.1), (-229.6, 2.5), (-231.0, 1.7), (-233.5, 1.2), (-236.0, .06)], lambda a: y_jd(a) - .04, 1.15)
    p += _croissant(G_, mur_g, [(-195.0, .06), (-194.6, .85), (-193.6, 1.50), (-192.3, 1.88), (-190.3, 2.15), (-188.5, 2.25), (-187.0, 2.2), (-185.5, 1.85), (-184.1, 1.25), (-183.0, .55), (-182.4, .06)], lambda a: y_jg(a) - .04, 1.9)
    # loquet chrome du vide-poche, dans le creux fonce sous l'accoudoir arriere droit
    M = X.repere((-(mur_d(.2, -227.6) + 1.45), .2, -227.6), (1, 0, 0), (0, 0, -1)); p += bt(M, 2.5, 1.7, -.05, .10, "noir_satin", .03, .15) + bt(M, 1.75, .34, .08, .24, "chrome", .05, .1)
    # porte-gobelet : cadre, volet a bord courbe, loquet
    p += pastille(X.adouci([(-194.95, 4.85), (-189.15, 5.65), (-189.0, 8.2), (-189.4, 8.62), (-192.9, 8.60), (-193.55, 8.05), (-194.7, 7.95)], [.2, .3, .15, .15, .2, .1, .2], 45), f_mur(G_), -.35, .06, "cuir_noir", .04)
    p += pastille([(-194.72, 5.08), (-189.4, 5.86), (-189.28, 7.92), (-190.4, 7.55), (-191.6, 7.40), (-192.8, 7.42), (-193.8, 7.60), (-194.55, 7.78)], f_mur(G_), .0, .36, "cuir_noir", .08)
    M = X.repere((mur_g(8.0, -190.6) - .05, 8.0, -190.6), (-1, 0, 0), (0, 0, 1)); return lisse(p + bt(M, 1.45, .42, -.1, .16, "alu_brosse", .05), 42)


def table_rangee():
    """table de travail du club, repliee contre le mur droit, au-dessus de la plinthe : grand volet au bout abattu, charniere a l'avant, loquet noir ; contour lu sur p17"""
    n = np.array([.9982, .06, 0]); M = X.repere((-21.18, -4.1, -193.4), n, (0, 0, -1)); C_ = X.adouci([(3.2, -3.9), (24.6, -3.9), (21.5, 1.35), (18.9, 3.35), (15.3, 3.95), (3.2, 3.95)], [.06, .5, 1.6, 2.2, 1.0, .06], 15)
    p = X.bloc(C_, -.30, .34, .07, "bois_vernis", bas=.07).T(M) + X.bloc(rc(2.95, 7.7, .10), -.30, .26, .05, "bois_vernis", bas=.05).T(M @ tra(1.58, .05, 0)) + X.bloc(rc(.10, 7.2, .02), .20, .30, .03, "alu_brosse").T(M @ tra(3.12, 0, 0))
    for y in (-2.6, 2.6): p += tige(-.45, .45, .16, 8, "alu_brosse", .03).T(M @ tra(3.12, y, .34) @ rot("X", 90))
    return p + X.bloc(rc(1.05, .42, .08), -.03, .10, .03, "noir_satin").T(X.repere((-21.08, -.09, -208.3), (0, 1, 0), (0, 0, -1)))


def armoires():
    """deux petits meubles bas derriere les sieges avant (bras 5,175 m), a deux tiroirs, dessus plaque et porte-gobelet"""
    p = Piece(); y0, y1 = YP + .02, 1.0; h = y1 - y0
    for s in (-1, 1):
        x = 14.45 * s; p += X.bloc(rc(12.1, 10.6, .45), 0, h, .10, "cuir_noir").T(X.repere((x, y0, -160.4), (0, 1, 0), (1, 0, 0))) + X.bloc(rc(12.7, 11.2, .7), -.05, .50, .12, "bois_vernis", bas=.08).T(X.repere((x, y1, -160.4), (0, 1, 0), (1, 0, 0)))
        R = X.repere((x, y0, -165.68), (0, 0, -1), (-1, 0, 0))
        for a, b in ((1.2, 7.3), (7.55, 13.6)): p += bt(R @ tra(0, (a + b) / 2, 0), 11.2, b - a, -.05, .28, "cuir_noir", .10, .2) + bt(R @ tra(0, b - 1.1, .26), 2.6, .55, -.05, .10, "alu_brosse", .04, .2)
        H = X.repere((x + s * 3.2, y1 + .50, -158.6), (0, 1, 0), (1, 0, 0)); p += revolution([(-.02, 1.28), (.05, 1.32), (.08, 1.44), (-.02, 1.60)], 20, "chrome", ferme=True).T(H) + extrusion(cercle(0, 0, 1.34, 20), -.03, .012, fin="noir_mat").T(H)
        p += bt(X.repere((s * 14.0, YP + .01, -168.6), (0, 1, 0), (1, 0, 0)), 7.0, 1.9, -.02, .09, "grille", .03, .15)                                                       # sortie d'air au plancher, entre le meuble et le siege
    return lisse(p, 42)


def trappe_train():
    """languette grise d'acces a la pompe de secours du train, sur la moquette, au pied du pylone, a droite (figure 7.6 du manuel, hls_vyb)"""
    M = X.repere((-1.42, YP, -118.4), (0, 1, 0), (-1, 0, 0)); return bt(M, 1.72, 6.4, -.02, .10, "garniture_grise", .03) + bt(M @ tra(0, -3.05, 0), 1.60, .34, .08, .15, "garniture_grise", .03)


def vis():
    """vis visibles : coffret de plafond, colonnes et platines de la planche"""
    P = [m_pla(x, y) for x in (-11.75, 11.75) for y in (30.45, 32.10)] + [m_pan(s * x, 9.32, -113.5) for s in (-1, 1) for x in (19.72, 21.42)] + [m_inc(x, y) @ tra(0, 0, .07) for x, y in ((20.95, 7.48), (15.10, 8.62), (20.95, 6.88), (20.95, 4.75), (10.24, 8.26), (7.80, 8.26), (10.24, 5.28), (7.80, 5.28), (-15.55, 8.62), (-20.7, 8.5), (-20.7, 4.8), (-15.42, 4.90))]
    return T.seme(T.vis_fraisee(.22, "visserie", "six", n=7), P)


def divers():
    L = []; aj = lambda p, nom, lib, ref="[P] [M]", ec=(0, 0, 0), **k: L.append(dict(p=p, nom="CABINE_" + nom, libelle=lib, ref=ref, eclate=ec, **k)); FEUX[:] = []
    p, l = plafond_equipe(); aj(p, "BOUCHES_AIR", "Bouches d'air orientables du plafond et cerclages des plafonniers", ec=(0, 4, 0), densite=.8); aj(l, "PLAFONNIERS", "Diffuseurs des plafonniers d'accès, des projecteurs du poste et de la soute", "[O] [P]", (0, 2, 0), atlas="L", densite=.8)
    aj(trappes_oxygene(), "TRAPPES_OXYGENE", "Trappes des masques à oxygène des passagers, fermées", ec=(0, 3, 0), densite=.8); aj(masques_equipage(), "MASQUES_EQUIPAGE", "Masques à oxygène à pose rapide de l'équipage, sur leurs supports", "[O] [P] [E]", (0, -6, 0), densite=.8)
    aj(ecran_confort(), "ECRAN_CONFORT", "Écran tactile de confort des passagers, éteint", ec=(5, 0, 0)); aj(accoudoirs_parois(), "ACCOUDOIRS_PAROIS", "Accoudoirs des parois, porte-gobelet rabattable et vide-poche à loquet", ec=(0, 6, 0), densite=.8)
    aj(table_rangee(), "TABLE", "Table du club, repliée contre la paroi droite", ec=(9, 0, 0), densite=.8); aj(armoires(), "ARMOIRES", "Petits meubles bas derrière les sièges avant, sorties d'air du plancher et patères à casque", "[O] [E]", (0, 9, 0), densite=.7)
    aj(trappe_train(), "TRAPPE_TRAIN", "Languette d'accès à la pompe de secours du train, au pied du pylône", "[O] [P]", (0, 6, 0), densite=.6); aj(vis(), "VIS", "Vis des platines et des panneaux", "[P]", (0, 3, -9), densite=.5, niv=1, ouvert=1)
    return L


PIED_J = {13: (19.55, 17.95), 14: (20.2, 17.5), 15: (20.6, 16.95), 16: (20.85, 16.3), 17: (21.15, 15.05), 18: (21.72, 12.92)}       # pied du retour des joues, a a = -113,42, au ras des colonnes
COLONNE = [(19.40, 8.87), (21.76, 8.87), (21.76, 10.8), (21.68, 11.9), (21.48, 12.8), (21.26, 13.5), (21.0, 14.35), (20.72, 15.33), (20.30, 16.05), (19.90, 16.40), (19.58, 16.36), (19.40, 16.05)]       # platine des colonnes [M]
poussoir = lambda M, r=.14: extrusion(cercle(0, 0, r, 9), -.01, .10, fin="plastique_blanc").T(M)                        # poussoir lumineux blanc


def p_plaf(x, a, r):
    """repere ajuste (moindres carres) sur le panneau central dans un disque de rayon r : Z vers le plancher, X vers la gauche, sorti juste assez pour que le bombe ne mange pas le disque"""
    b = np.linspace(0, 2 * math.pi, 16, endpoint=False); X_, A_ = np.r_[x, x + r * np.cos(b), x + .5 * r * np.cos(b)], np.r_[a, a + r * np.sin(b), a + .5 * r * np.sin(b)]; Y_ = y_plaf(X_, A_); k = np.linalg.lstsq(np.stack([np.ones(len(X_)), X_ - x, A_ - a], 1), Y_, rcond=None)[0]
    n = np.array([k[1], -1.0, k[2]]); n /= np.linalg.norm(n); o = np.array([x, k[0], a]); return X.repere(o + n * max(0.0, float(((np.stack([X_, Y_, A_], 1) - o) @ n).max())), n, (1, 0, 0))


f_plaf = lambda P, h: np.stack([P[:, 0], y_plaf(P[:, 0], P[:, 1]) - h, P[:, 1]], 1)                    # panneau central, P = (x, a)


def couvre_joint():
    """bande claire a deux nervures sur le cadre qui separe le poste de la cabine, a droite, du bas de la paroi au plafond (photos N330KT et F-HOTL)"""
    k = T.Carte(-60); a = -148.6; y = np.linspace(4.4, 20.5, 6); t = np.asarray(S.theta_y(y, np.full(6, a), -1)); t1 = float(S.theta_x(np.array([-11.25]), np.array([a]))[0]); th = np.r_[t, np.linspace(t[-1], t1, 9)[1:]]
    return T.moulure(k, k.de_theta(np.stack([th, np.full(len(th), a)], 1)), [(-1.7, -2.55), (1.7, -2.55), (1.7, -2.82), (1.58, -2.95), (1.42, -2.95), (1.30, -2.80), (-1.30, -2.80), (-1.42, -2.95), (-1.58, -2.95), (-1.7, -2.82)], fin="garniture_claire", ferme=False, bord=(9, 9))


# -*- coding: utf-8 -*-
def etiquettes():
    """marquages et consignes : remplit DECORS ; les tailles viennent de dessins_fus_cabine.py, qui les dessine ; chaque etiquette est projetee sur une seule piece du module"""
    TA = importlib.import_module("dessins_fus_cabine").TAILLES; DECORS[:] = []; Z = lambda x, dy: m_pla(x, 31.26 + dy / 1.161); P_ = lambda x, y: m_pan(x, y, -114.0)

    def e(nom, sur, M, lib, plat=None, ref="[O]", forme="rect"):
        l, h = TA[nom]; d = dict(nom="cab_" + nom, sur="CABINE_" + sur, o=tuple(float(v) for v in M[:3, 3]), n=tuple(float(v) for v in M[:3, 2]), x=tuple(float(v) for v in M[:3, 0]), l=l, h=h, forme=forme, libelle=lib, ref=ref); DECORS.append(dict(d, plat=plat) if plat else d)
    # bas incline de la planche
    e("train", "COMMANDES", m_inc(9.015, 6.765), "Repères du panneau LANDING GEAR", "mediane"); e("voyants", "COMMANDES", m_inc(9.16, 7.43), "Voyants du train et GEAR UNSAFE", "haut"); e("ecs", "PLANCHE", m_inc(5.97, 6.745), "Repères de la pressurisation et de la climatisation"); e("horametre", "PLANCHE", m_inc(18.025, 8.05), "Repères de l'horamètre et de la touche MICRO/MASK", "mediane")
    e("degivrage", "PLANCHE", m_inc(18.025, 6.60), "Panneau DE ICE SYSTEM : titres"); e("degivrage_bas", "PLANCHE", m_inc(18.025, 4.80), "Panneau DE ICE SYSTEM : bas des cadres"); e("parc", "PLANCHE", m_inc(11.60, 5.50), "Frein de parc", "mediane"); e("statique", "PLANCHE", m_inc(-11.12, 5.52), "Prise statique de secours : consigne 13"); e("air_dyn", "PLANCHE", m_inc(-13.775, 5.10), "Air dynamique de secours : consigne 13"); e("usb_d", "PLANCHE", m_inc(-17.55, 6.30), "Prises USB du passager avant", ref="[P]")
    # colonnes, pilote automatique, HomeSafe
    for c, s in (("g", 1), ("d", -1)): e("colonne_" + c, "PLANCHE", m_pan(s * 20.01, 14.09, -113.5), "Repères de l'inverseur d'affichage et du calage altimétrique")
    e("cb_light", "PLANCHE", m_pan(20.48, 11.42, -113.5), "Éclairage des disjoncteurs et chauffage des sièges"); e("afcs", "COMMANDES", m_pan(-.645, 19.055, -114.1), "Repères de la commande du pilote automatique", "mediane"); e("touches_h", "COMMANDES", m_pan(-.175, 19.62, -114.1), "Touches hautes du pilote automatique", "haut"); e("touches_b", "COMMANDES", m_pan(.75, 18.55, -114.1), "Touches basses du pilote automatique", "haut"); e("touche_at", "COMMANDES", m_pan(.42, 19.09, -114.1), "Touche de l'automanette", "haut")
    e("homesafe", "CASQUETTE", m_pan(-.04, 22.63, -118.05), "Arc, consigne et pictogramme du bouton HomeSafe"); e("usage_homesafe", "PLANCHE", m_pan(3.10, 20.44, -114.0), "Emploi de la fonction HomeSafe : consigne 32")
    # pylone
    e("prof", "PYLONE", H_PY(2.68, -118.4), "Compensateur de profondeur : consigne 6"); e("aileron", "PYLONE", H_PY(2.17, -121.10), "Compensateur d'ailerons : consigne 6", "mediane"); e("volets", "PYLONE", H_PY(-2.32, -120.40), "Positions des volets : consigne 6"); 
    for n, x, y in (("feather", 0, .685), ("feather_g", -.60, -.05), ("feather_d", .60, -.05)): e(n, "PYLONE", H_AV(1.36, -115.80) @ tra(x, y, 0), "Drapeau au sol, GND FEATHER : consigne 6")
    for n, a in (("max", -117.32), ("ral", -118.75), ("rev", -121.10)): e("gaz_%s_g" % n, "PYLONE", H_PY(.79, a), "Position de la manette : consigne 6"); e("gaz_%s_d" % n, "PYLONE", H_PY(-1.07, a), "Position de la manette : consigne 6")
    e("selecteur", "PYLONE", m_pan(-.05, -1.77, -123.05), "Couronne du sélecteur de réservoir : consigne 7", forme="disque"); e("train_secours", "TRAPPE_TRAIN", X.repere((-1.42, YP + .1, -117.45), (0, 1, 0), (0, 0, -1)), "Accès de secours au train : consigne 10")
    # coffret de plafond : bande des noms et des cadres, positions des commandes, plaquettes d'oxygene
    e("coffret", "COFFRET_PLAFOND", Z(1.0, -.755), "Noms des interrupteurs du coffret de plafond"); e("elt_bas", "COFFRET_PLAFOND", Z(-10.29, -1.14), "Titre de la commande de la balise de détresse"); e("elt", "COFFRET_PLAFOND", Z(-10.30, -.01), "Commande de la balise de détresse")
    for n, x, y, l in (("test", 11.62, 31.05, "Essai des voyants"), ("phares", 10.75, 31.42, "Phares d'atterrissage et de roulage"), ("feux_marche", 9.20, 31.52, "Feux extérieurs"), ("lum_marche", 5.10, 31.52, "Éclairage intérieur"), ("lumieres", 6.18, 31.55, "Éclairage du tableau de bord"), ("gen_reset", 2.735, 31.375, "Réarmement des génératrices"), ("source", 1.41, 31.39, "Source électrique"), ("generateur", .12, 31.39, "Choix de la génératrice"),
                       ("moteur", -2.17, 31.50, "Mode moteur"), ("allumage", -3.42, 31.83, "Allumage"), ("pompe", -3.94, 31.50, "Pompe auxiliaire"), ("carburant", -5.21, 31.83, "Sélecteur automatique de réservoir"), ("demarreur", -6.44, 31.55, "Démarreur"), ("trims", -8.00, 31.45, "Pilote automatique et compensateurs")): e(n, "COFFRET_PLAFOND", m_pla(x, y), l + " : positions")
    for k, n in ((0, "oxy_av"), (1, "oxy_ar")): e(n, "COMMANDES", m_oxy(k), "Commande de l'oxygène " + ("de l'équipage" if k == 0 else "des passagers"), "mediane")
    # cabine : haut-parleur, masques, tablette, interdiction de fumer, soute
    e("haut_parleur", "PLAFOND", p_plaf(0, -150.6, 3.6), "Perforations du haut-parleur", ref="[P] [M]", forme="disque")
    for c, x, a in ((1, 13.42, -189.0), (-1, -12.53, -214.05)): e("masques_" + ("g" if c > 0 else "d"), "TRAPPES_OXYGENE", m_toit(x, a, u=(0, 0, c)), "OXYGEN MASKS : consigne 27", ref="[O] [P]")
    e("tablette", "GARNI_HAUT_D", m_paroi(9.98, -198.35, -1), "Tablette rangée au décollage et à l'atterrissage : consigne 12"); e("fumer", "MUR_BAS_G", X.repere((mur_g(8.0, -186.9), 8.0, -186.9), (-1, 0, 0), (0, 0, 1)), "Interdiction de fumer : consigne 11", ref="[O] place [E]")
    e("cent_kg", "SOUTE_CLOISON", X.repere((0, 7.5, -272.9), (0, 0, 1), (1, 0, 0)), "Charge maximale de la soute : consigne 2", ref="[O] place [E]"); e("filet", "MUR_BAS_D", X.repere((-mur_d(-.4, -205.0), -.4, -205.0), (1, 0, 0), (0, 0, -1)), "Limites du petit filet à bagages : consigne 3", ref="[O] place [E]")
    # volants, touches lumineuses
    for c, s in (("g", 1), ("d", -1)): e("badge_" + c, "VOLANTS_TUBES", X.repere((X_VOL * s, 8.60, -119.4), (0, .18, -.98), (-1, 0, 0)), "Monogramme TBM du volant", ref="[P]")
    for n, M, l in (("t_auto", m_inc(19.90, 5.74), "AUTO du dégivrage"), ("t_arret", m_inc(19.13, 5.74), "INERT SEP"), ("t_marche", m_inc(15.94, 5.74), "réchauffage des pitots"), ("t_micro", m_inc(15.95, 8.08), "MICRO/MASK"), ("t_norm", m_inc(6.63, 7.78), "DUMP"), ("t_lvl", P_(5.66, 18.80), "LVL"), ("t_alarme", P_(14.72, 18.69), "WARNING"), ("t_avert", P_(13.46, 18.69), "CAUTION")): e(n, "COMMANDES", M, "Touche " + l, "haut")


# ================================================================== assemblage
def pieces():
    choix = os.environ.get("CABINE", "").split(",") if os.environ.get("CABINE") else None; L = []
    for nom, f in (("sieges", sieges_passagers), ("sieges", sieges_pilotes), ("coque", coque), ("poste", poste), ("divers", divers)):
        if choix is None or nom in choix: L += f()
    etiquettes()
    for d in L:
        d.setdefault("os_", "FUSELAGE"); d.setdefault("atlas", "C")
    return L
