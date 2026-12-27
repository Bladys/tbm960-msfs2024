# -*- coding: utf-8 -*-
"""Module `cabine` : interieur du fuselage vu par les portes ouvertes et les vitres (groupe FUSELAGE, atlas C).
Repere H = (x, y, a) en pouces. References : photo guide_p17.png calee (rms 0,15 in), photo hls_vyb.png calee (poste, rms 4 px), photo laterale tbm910_cockpit.jpg calee (profil du poste), figures 7.3.6 a 7.3.19 du manuel.
Sieges : repere local (x lateral, exterieur > 0 ; y hauteur dans H ; q vers l'avant de l'occupant), pose ensuite dans H.
Construction partielle pour les essais : variable d'environnement CABINE=sieges,coque,poste,divers."""
import os, math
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


def vers_x(cote, x, y, a, sens=1):
    """repere dont Z sort vers l'interieur de la cabine depuis une paroi laterale (cote), X vers l'arriere"""
    return X.repere((cote * x, y, a), (-cote, 0, 0), (0, 0, -1))


def reduit_dos(o, k=.07):
    """retrecit dans l'atlas les faces cachees d'une garniture (cote peau, d = -2,5)"""
    me = o.data; uv = me.uv_layers[0].data
    for p in me.polygons:
        L = list(p.loop_indices); u = [uv[i].uv[0] for i in L]
        if max(u) < 700 and min(u) > -700:
            for i in L: uv[i].uv = (uv[i].uv[0] * k - 3000, uv[i].uv[1] * k)
    return o


# ================================================================== sieges
def rc(l, h, r=0.0, cx=0.0, cy=0.0):
    """rectangle a coins arrondis en deux facettes : petites pieces"""
    return X.rect(l, h, r, cx, cy, 45)


def _demi_dossier(hw, wc, bb, th, z0, gc, gb, gch):
    """moitie x > 0 d'une section de dossier : (x, z) du milieu de la face avant au milieu du dos ; gc, gb : creux de couture horizontale au centre et sur les bourrelets ; gch creux des coutures de chant"""
    w = hw - wc; return np.array([(0, z0 - gc), (wc - .42, z0 + .04 - gc), (wc - .09, z0 - .07 - .6 * gc), (wc, z0 - .24), (wc + .09, z0 - .04 - .6 * gb), (wc + .16 * w, z0 + .55 * bb - gb), (wc + .42 * w, z0 + bb - gb), (wc + .70 * w, z0 + .86 * bb - gb), (wc + .90 * w, z0 + .30 * bb - .8 * gb), (hw - .06, z0 - .12 * th), (hw, z0 - .34 * th), (hw - .01, z0 - .50 * th), (hw - .02 - gch, z0 - .54 * th), (hw - .02, z0 - .58 * th), (hw - .05, z0 - .76 * th), (hw - .09 - gch, z0 - .80 * th), (hw - .12, z0 - .84 * th), (hw - .55, z0 - th + .05), (hw - 1.6, z0 - th - .04), (0, z0 - th - .12)])


S1, S2, S3 = 3.05, 13.1, 15.5                      # hauteurs des coutures : lombaire, bourrelets, tete (dossier de 20)
H_DOS = np.array([0, .25, .9, 2.0, S1 - .16, S1, S1 + .16, 4.4, 6.2, 8.4, 10.6, S2 - .9, S2 - .16, S2, S2 + .16, 14.3, S3 - .16, S3, S3 + .16, 16.6, 17.7, 18.6, 19.3, 19.75, 20.0])


def dossier(hw=8.45, haut=20.0, incl=15.5, hip=(-.5, -6.2), bandeau="cuir_noir", fin="cuir_clair", dos="cuir_clair", ep=1.0):
    """dossier a panneau central en sablier, bourrelets, boudin lombaire et bandeau de chant ; rend (piece, coutures, grille, normales)"""
    H = H_DOS; HW = doux(H, [(0, .92), (.3, .965), (1, .99), (3, 1.0), (13, 1.0), (15.5, .99), (17, .955), (18.1, .885), (18.9, .79), (19.5, .68), (20, .52)]) * hw; WC = doux(H, [(0, 3.9), (3.3, 3.9), (7, 4.1), (10.5, 4.9), (13.1, 5.4), (15.6, 4.8), (18, 4.2), (20, 3.6)]) * hw / 8.45
    BB = doux(H, [(0, .35), (3, .75), (6, 1.05), (10, 1.30), (13, 1.2), (16, .75), (18, .35), (20, .05)]); TH = doux(H, [(0, 2.6), (.6, 3.5), (3, 4.1), (10, 4.0), (15, 3.6), (18, 2.9), (19.4, 2.1), (20, 1.1)]) * ep; Z0 = doux(H, [(0, -.9), (.5, -.1), (1.6, .45), (2.6, .42), (3.6, .30), (6, .08), (10, -.05), (15, .0), (18, .0), (19.3, -.35), (20, -.95)])
    ligne = lambda s: np.exp(-((H - s) / .02) ** 2); G1, G2, G3 = ligne(S1), ligne(S2), ligne(S3); g = np.where(H < S2, np.exp(-((H - S2) / 3.4) ** 2), np.exp(-((H - S2) / 3.0) ** 2)); L = []
    for i, h in enumerate(H):
        d = _demi_dossier(HW[i], WC[i], BB[i], TH[i], Z0[i], .15 * G1[i] + .13 * G3[i], .15 * G1[i] + .15 * G2[i], .09); m = np.concatenate([d, d[-2:0:-1] * [-1, 1]]); av = np.zeros(len(d)); av[4:9] = np.clip((d[4:9, 0] - WC[i]) / (HW[i] - WC[i]), 0, 1); av[9:13] = [1, .9, .55, .3]; dy = np.concatenate([av, av[-2:0:-1]]) * 2.1 * g[i] * (HW[i] / hw)
        L.append(np.stack([m[:, 0], (h + dy) * haut / 20.0, m[:, 1]], 1))
    A = np.array(L); r = math.radians(incl); y, z = A[..., 1].copy(), A[..., 2].copy(); A[..., 1] = hip[0] + y * math.cos(r) + z * math.sin(r); A[..., 2] = hip[1] - y * math.sin(r) + z * math.cos(r)
    n = A.shape[1]; demi = [fin] * 12 + [bandeau] * 3 + [dos] * 4; fins = demi + demi[::-1]; p = nappe(A[:, ::-1], fin, fins=fins[::-1], bombe=.12); N = normales_grille(A); N *= np.sign(N[10, 0, 2]); co = []
    for j in (4, 11, 16):
        for jj in (j, n - j): i0 = 3 if j == 4 else 1; co.append(ruban(A[i0:-2, jj], N[i0:-2, jj]))
    return p, somme(co), A, N


def appui_tete(hw=3.65, h=5.2, ep=3.7, base=18.35, incl=15.5, hip=(-.5, -6.2), z=.45, fin="cuir_clair"):
    """appui-tete : coussin arrondi, un peu plus large au-dessous du milieu"""
    U = np.array([0, .03, .10, .22, .38, .56, .74, .88, .96, 1.0]); L = []; n = 24; t = np.linspace(0, 2 * math.pi, n, endpoint=False) - math.pi / 2
    for u in U:
        w = hw * float(doux(u, [(0, .66), (.03, .79), (.10, .91), (.22, .98), (.38, 1.0), (.56, .985), (.74, .94), (.88, .84), (.96, .70), (1, .54)])); e = ep * float(doux(u, [(0, .50), (.03, .66), (.10, .84), (.22, .97), (.38, 1.0), (.6, .96), (.8, .82), (.92, .60), (1, .34)])); c, s = np.cos(t), np.sin(t); m = 2.0 / 3.6; x = w * np.sign(c) * np.abs(c) ** m; q = e / 2 * np.sign(s) * np.abs(s) ** m
        L.append(np.stack([x, np.full(n, base + u * h) + .35 * (1 - u) ** 2 * (np.abs(x) / hw) ** 2, z - q], 1))
    A = np.array(L); r = math.radians(incl); y, zz = A[..., 1].copy(), A[..., 2].copy(); A[..., 1] = hip[0] + y * math.cos(r) + zz * math.sin(r); A[..., 2] = hip[1] - y * math.sin(r) + zz * math.cos(r)
    I = [19, 20, 21, 22, 23, 0, 1, 2, 3, 4, 5]; a = A[2]; N = a[I] - a.mean(0); return nappe(A, fin, bombe=.10, coupe=6), ruban(a[I], N / np.linalg.norm(N, axis=1, keepdims=True))


# chemin du dessus de l'assise au nez roule : (q, y, gorge de couture, bombe des bourrelets, retrait lateral)
CH_ASSISE = [(-9.0, .10, 0, .12, .93), (-8.6, .75, 0, .25, .98), (-7.6, 1.02, 0, .40, 1), (-4.6, 1.0, 0, .47, 1), (-1.6, .96, 0, .50, 1), (1.34, 1.10, 0, .50, 1), (1.5, 1.11, 1, .50, 1), (1.66, 1.12, 0, .50, 1), (3.4, 1.42, 0, .51, 1), (5.2, 1.76, 0, .52, 1), (6.8, 1.92, 0, .52, 1), (8.0, 1.74, 0, .50, .993), (8.95, 1.22, 0, .47, .985), (9.55, .40, 0, .42, .975), (9.85, -.65, 0, .37, .965), (9.88, -1.85, 0, .31, .953), (9.72, -3.0, 0, .25, .94), (9.35, -4.05, 0, .19, .92), (8.8, -4.72, 0, .13, .90), (8.15, -5.0, 0, .08, .87)]
AV_ASSISE = 11                                     # sections du dessus (utile pour poser les sangles)


def assise(ext, int_, wc=3.75, long=1.0, bandeau="cuir_noir", fin="cuir_clair", dessous="garniture_noire", yb=-4.9):
    """coussin d'assise : panneau central, bourrelets, nez roule. ext, int_ : tables (q, demi-largeur) vers l'exterieur et l'interieur"""
    L = []
    for k, (q, y, g, b, rond) in enumerate(CH_ASSISE):
        q = q * long; j_ = max(0, k - 10); I = np.array([min(q, 5.6 * long) - .04 * j_, yb + .03 * j_]); c = np.array([q, y]); d = c - I; l = np.linalg.norm(d); d = d / l; cre = .15 * g; S_ = []; dl = lambda f, v: min(v, f * l)
        for sg, tb in ((1, ext), (-1, int_)):
            hw = float(doux(min(q, 9.0), tb)) * rond; w = hw - wc; D = [(0, -cre), (wc - .4, .02 - cre), (wc - .09, -.07 - .6 * cre), (wc, -.24), (wc + .09, -.04 - .5 * cre), (wc + .18 * w, .55 * b - cre), (wc + .45 * w, b - cre), (wc + .72 * w, .82 * b - cre), (hw - .62, .1 * b - .06), (hw - .18, -dl(.10, .55)), (hw, -dl(.24, 1.25)), (hw - .01, -dl(.30, 1.65)), (hw - .10, -dl(.33, 1.80)), (hw - .01, -dl(.36, 1.95)), (hw - .02, -dl(.50, 2.75)), (hw - .11, -dl(.53, 2.90)), (hw - .03, -dl(.56, 3.05)), (hw - .10, -dl(.86, 5.0)), (hw - .45, -l)]
            S_.append([(sg * x, *(c + d * o)) for x, o in D])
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


PLEIN = [(-9, 8.7), (0, 9.15), (6, 9.3), (9, 9.2)]                                                     # demi-largeurs d'assise
ESCALIER = [(-9, 8.6), (-2.8, 8.5), (-.6, 8.15), (1.5, 7.3), (3.1, 6.5), (5, 6.22), (9, 6.18)]         # cote exterieur gauche : l'escalier releve occupe x > 16,6 devant a = -221
SANGLE = "couture_claire"                                                                              # sangles creme (p17) : la finition textile claire existante


def siege_passager(ext=PLEIN, haut=20.6, incl=15.5, dy=0.0, tete=(18.9, 5.2)):
    """un siege passager en trois lots (repere local, x = 0 au milieu du siege) : cuir, coutures, sangles et ferrures. dy : assise plus basse ; haut : longueur du dossier"""
    hip = (-.5 + dy, -6.2); a, ca, A, N = assise(ext, PLEIN, bandeau="cuir_clair"); D = tra(0, dy, 0); a, ca = a.T(D), ca.T(D); A = A + [0, dy, 0]; d, cd, B, NB = dossier(haut=haut, incl=incl, hip=hip, bandeau="cuir_clair"); t, ct = appui_tete(base=tete[0], h=tete[1], incl=incl, hip=hip); q = Piece(); r = math.radians(incl); n = np.array([0, math.sin(r), math.cos(r)]); u = np.array([0, math.cos(r), -math.sin(r)])
    # renvoi d'epaule chrome, bout de sangle qui passe derriere le dossier
    e = devant_dossier(B, 5.7, 18.0, n); q += ferrure_epaule(X.repere(e + n * .04, n, (1, 0, 0))); P = X.souple(np.array([e - u * .5 + n * .14, e + u * .7 + n * .10, e + u * 1.75 - n * .75, e + u * 1.7 - n * 2.2, e + u * .2 - n * 3.6]), 1.3); q += sangle(P, np.array([n, n, u, u, -n])[np.clip(np.round(np.linspace(0, 4, len(P))).astype(int), 0, 4)], 1.6, .06, SANGLE)
    # sangle ventrale : de la hanche exterieure a la languette, et sa boucle molle posee sur l'assise
    W = [(7.7, -5.7, .05), (5.9, -5.0, .06), (3.7, -4.5, .22), (1.3, -4.4, .50), (-1.1, -4.7, .62), (-3.2, -5.0, .45), (-4.7, -5.2, .24)]; P = X.souple(np.array([dessus_assise(A, x, z) + [0, h, 0] for x, z, h in W]), 1.7); q += sangle(P, np.broadcast_to([0, 1.0, .15], P.shape), 1.6, .06, SANGLE)
    W = [(-4.3, -4.4, .30), (-2.2, -3.4, .16), (.6, -2.6, .10), (2.9, -2.4, .16), (4.1, -3.0, .42), (3.6, -3.8, .78), (1.6, -4.0, .92), (-.9, -3.9, .98), (-3.0, -4.4, .74)]; P = X.souple(np.array([dessus_assise(A, x, z) + [0, h, 0] for x, z, h in W]), 1.5); q += sangle(P, np.broadcast_to([0, .9, .42], P.shape), 1.45, .06, SANGLE)
    q += boucle_ceinture(X.repere(dessus_assise(A, -6.3, -5.2) + [0, .10, 0], (.10, 1, .05), (0, 0, 1)))
    s = _devant(A[15]); x = -6.2; M = X.repere((x, np.interp(x, s[:, 0], s[:, 1]), np.interp(x, s[:, 0], s[:, 2]) + .01), (0, -.05, 1), (1, 0, 0)); q += X.bloc(rc(1.55, .82, .14), -.08, .07, .03, "chrome").T(M) + X.bloc(rc(1.1, .42, .06), .05, .085, .01, "plastique_noir").T(M)      # prise USB au coin du nez
    return a + d + t, ca + cd + ct, q


def pied_siege(x=(-5.0, 8.4), q=(-7.6, 1.75), rails=(-5.05, 5.05), dy=0.0, pattes=(-5.3, 6.5)):
    """pietement : berceau et flancs noirs en retrait, caisson garni de cuir entre deux glissieres a dessus biseaute, pose sur la moquette (p17) ; pattes de cuir sous le nez ; dy : siege plus bas"""
    yh = -5.35 + dy; yc = min(-8.05, yh - 1.35); y0 = YP + .02; M = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]); p = X.bloc(rc(12.4, 11.4, .6), 0, .55, .08, "noir_satin", bas=.08).T(X.repere((0, yh, -2.2), (0, 1, 0), (1, 0, 0)))
    for s in rails: p += X.bloc([(-7.4, yh + .1), (1.4, yh + .1), (.6, yc - .25), (-6.8, yc - .25)], s - .30, s + .30, .05, "noir_satin", bas=.05).T(M) + X.bloc(rc(1.05, 2.0, .3), 0, .55, .06, "alu_brosse").T(X.repere((s, y0 + .10, q[0] - .95), (0, 1, 0), (1, 0, 0)))
    xm, l, hc = (x[0] + x[1]) / 2, x[1] - x[0], yc - y0; p += X.bloc(rc(l - 1.7, hc - .30, .30), 0, q[1] - q[0], .16, "cuir_clair", bas=.05).T(X.repere((xm, y0 + hc / 2 - .13, q[0]), (0, 0, 1), (1, 0, 0)))
    c = [(q[0], y0), (q[1] + .20, y0), (q[1] + .34, y0 + .25), (q[1] + .30, yc - 1.05), (q[1] - .75, yc), (q[0], yc)]; d = np.array([0, -1.05, 1.05]); d = d / np.linalg.norm(d); n = np.array([0, -d[1], d[2]]) @ np.diag([1, 1, 1]); n = np.array([0, .7071, .7071])
    for s in (-1, 1):
        xs = xm + s * (l / 2 - .48); p += X.bloc(c, xs - .48, xs + .48, .07, "cuir_clair", bas=.07).T(M); R = X.repere(np.array([xs, yc - .525, q[1] - .225]), n, (1, 0, 0))
        for k in (-.17, .17): p += X.bloc(rc(.09, 1.02), -.02, .012, .004, "garniture_noire").T(R @ tra(k, 0, 0))
    for s in pattes: p += X.bloc(rc(2.0, 1.1, .2), 0, 2.6, .10, "cuir_clair", bas=.10).T(X.repere((s, yh - .02, 5.2), (0, 0, 1), (1, 0, 0)))
    return p


A_AR, X_AR = -222.9, 10.1                          # sieges arriere (origine locale q = 0) : nez a a = -213,0 mesure sur p17
A_MI, X_MI = -181.5, 11.6                          # sieges intermediaires, tournes vers l'arriere : calage sur p17 (nez, tete, epaule)


def sieges_passagers():
    L = []; ag = siege_passager(ESCALIER); ad = siege_passager(); mi = siege_passager(haut=17.4, incl=23.0, dy=-1.6, tete=(16.1, 5.2)); f = lambda k: somme([pose(ag[k], G_, X_AR, A_AR), pose(ad[k], D_, X_AR, A_AR), pose(mi[k], G_, X_MI, A_MI, -1), pose(mi[k], D_, X_MI, A_MI, -1)]); p0, p1, p2 = pied_siege(pattes=(-5.3, 4.6)), pied_siege(), pied_siege(x=(-6.4, 6.4), q=(-7.6, 3.4), dy=-1.6, rails=(-6.55, 3.55))
    L.append(dict(p=lisse(f(0), 50), nom="CABINE_SIEGES_PASSAGERS", libelle="Quatre sièges passagers en club : coussins de cuir, panneau central en sablier, bourrelets", ref="[P] [M]", eclate=(0, 12, 0), densite=.8))
    L.append(dict(p=f(1), nom="CABINE_SURPIQURES_PASSAGERS", libelle="Surpiqûres claires des sièges passagers", ref="[P]", eclate=(0, 13, 0), densite=.5, niv=1, ouvert=1))
    L.append(dict(p=f(2), nom="CABINE_CEINTURES_PASSAGERS", libelle="Ceintures, boucles, renvois d'épaule et prises USB des sièges passagers", ref="[P] [M]", eclate=(0, 16, 0), densite=.7))
    L.append(dict(p=somme([pose(p0, G_, X_AR, A_AR), pose(p1, D_, X_AR, A_AR), pose(p2, G_, X_MI, A_MI, -1), pose(p2, D_, X_MI, A_MI, -1)]), nom="CABINE_PIEDS_PASSAGERS", libelle="Piètements des sièges passagers : caissons gainés posés au sol et fixations sur rails", ref="[P] [M]", eclate=(0, 6, 0), densite=.6))
    # accoudoir central entre les deux sieges arriere, coiffe de metal ; accoudoirs releves des sieges intermediaires
    r = math.radians(15.5); u = np.array([0, math.cos(r), -math.sin(r)]); n = np.array([0, math.sin(r), math.cos(r)]); o = np.array([0, -.5, A_AR - 6.2]); M = np.eye(4); M[:3, 0] = [1, 0, 0]; M[:3, 1] = n; M[:3, 2] = -u; M[:3, 3] = o + u * 20.0 - n * 1.3
    p = X.bloc(rc(2.95, 3.0, .45), .25, 13.8, .22, "cuir_clair", bas=.02).T(M) + X.bloc(rc(3.05, 3.1, .5), -.12, .30, .06, "alu_brosse", bas=.10).T(M) + X.bloc(rc(1.6, .5, .15, 0, .2), -.16, -.08, .02, "noir_satin").T(M); r = math.radians(23.0); u2 = np.array([0, math.cos(r), math.sin(r)]); n2 = np.array([0, math.sin(r), -math.cos(r)])
    for c in (G_, D_):
        M = np.eye(4); M[:3, 1] = n2; M[:3, 2] = u2; M[:3, 3] = np.array([c * 2.05, -2.1, A_MI + 6.2]) + u2 * .2 - n2 * 1.3; M[:3, 0] = np.cross(n2, u2); p += X.bloc(rc(1.35, 2.5, .45), 0, 12.0, .28, "cuir_clair", bas=.28).T(M) + tige(-.35, .35, .62, 16, "noir_satin", .05).T(M @ tra(0, 0, 1.2) @ rot("Y", 90))
    L.append(dict(p=p, nom="CABINE_ACCOUDOIRS_SIEGES", libelle="Accoudoir central relevé des sièges arrière et accoudoirs relevés des sièges intermédiaires", ref="[P]", eclate=(0, 15, 0), densite=.7))
    return L


A_PI, X_PI = -135.3, 10.3


def sieges_pilotes():
    """deux sieges avant : dossier plus haut et plus incline, appui-tete, harnais quatre points a boucle ronde"""
    ext = [(-9, 7.35), (0, 7.5), (9, 7.35)]; a, ca, A, N = assise(ext, ext, wc=2.85, long=.93, bandeau="cuir_clair"); hip = (-.5, -6.0); d, cd, B, NB = dossier(hw=7.7, haut=20.6, incl=19.0, hip=hip, bandeau="cuir_clair"); t, ct = appui_tete(hw=4.0, h=5.8, ep=3.8, base=18.9, incl=19.0, hip=hip, z=.5); cuir = a + d + t; cout = ca + cd + ct; r = math.radians(19); n = np.array([0, math.sin(r), math.cos(r)]); q = Piece(); bc = dessus_assise(A, 0, -2.6, 1.3) + [0, .25, 0]
    for s in (-1, 1):
        P = [devant_dossier(B, s * (2.3 + .06 * k), h, n) + n * .05 for k, h in enumerate((18.8, 16.2, 13.4, 10.4, 7.4, 4.6))]; k = P[2]; P += [np.array([s * 1.6, bc[1] + 1.6, bc[2] - 1.9]), bc + [s * .75, .18, -.7]]; P = X.souple(np.array(P), 1.8); q += sangle(P, np.broadcast_to(n, P.shape), 1.75, .06, SANGLE) + X.bloc(rc(2.2, .9, .2), 0, .14, .04, "inox_poli").T(X.repere(k + n * .05, n, (1, 0, 0)))
        W = [(s * 6.6, -5.2, .05), (s * 5.0, -4.2, .06), (s * 3.0, -3.3, .10), (s * 1.2, -2.7, .26)]; P = X.souple(np.array([dessus_assise(A, x, z) + [0, h, 0] for x, z, h in W]), 1.6); q += sangle(P, np.broadcast_to([0, 1.0, .1], P.shape), 1.75, .06, SANGLE)
    M = X.repere(bc + [0, .02, 0], (0, .98, .2), (1, 0, 0)); q += revolution([(0, 0), (0, 1.28), (.12, 1.38), (.42, 1.38), (.52, 1.28), (.52, .95), (.60, .85), (.60, 0)], 28, "inox_poli", fins=["inox_poli"] * 4 + ["plastique_noir"] * 3).T(M) + X.bloc(rc(1.5, .28, .1), .58, .72, .04, "rouge_vif").T(M)
    # jupe : deux flancs fonces, tiroir, barre de reglage
    p = X.bloc(X.adouci([(-8.0, -4.95), (6.6, -4.95), (4.6, -9.6), (3.4, YP + .7), (-8.4, YP + .7)], [.4, .8, 1.5, .4, .4]), -6.5, 6.5, .12, "garniture_noire", bas=.12).T(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]))
    for s in (-5.05, 5.05):
        for z in (-7.4, 2.4): p += X.bloc(rc(1.05, 2.3, .3), 0, .5, .06, "alu_brosse").T(X.repere((s, YP + .12, z), (0, 1, 0), (1, 0, 0)))
    p += X.balaye(X.coude([(-5.2, -8.2, 4.4), (-5.2, -8.0, 7.4), (5.2, -8.0, 7.4), (5.2, -8.2, 4.4)], .8), .26, 10, "noir_satin") + X.balaye(np.array([(-2.4, -8.0, 7.4), (2.4, -8.0, 7.4)]), .40, 12, "plastique_noir") + X.bloc(rc(9.4, 3.0, .3), 0, .30, .10, "garniture_grise").T(X.repere((0, -7.0, 5.32), (0, -.42, .9), (1, 0, 0)))
    # accoudoir interieur releve
    u = np.array([0, math.cos(r), -math.sin(r)]); M = np.eye(4); M[:3, 1] = n; M[:3, 2] = u; M[:3, 0] = np.cross(n, u); M[:3, 3] = np.array([-8.35, hip[0], hip[1]]) + u * 5.6 - n * 1.2; ac = X.bloc(rc(1.3, 2.4, .42), 0, 12.0, .26, "cuir_clair", bas=.26).T(M) + tige(-.4, .4, .6, 16, "noir_satin", .05).T(M @ tra(0, 0, 1.0) @ rot("Y", 90))
    f = lambda z: somme([pose(z, c, X_PI, A_PI) for c in (G_, D_)]); L = []
    L.append(dict(p=lisse(f(cuir), 50), nom="CABINE_SIEGES_PILOTES", libelle="Deux sièges avant : coussins de cuir, dossiers hauts et appuis-tête", ref="[P] [M]", eclate=(0, 12, 0), densite=.8))
    L.append(dict(p=f(cout), nom="CABINE_SURPIQURES_PILOTES", libelle="Surpiqûres claires des sièges avant", ref="[P]", eclate=(0, 13, 0), densite=.5, niv=1, ouvert=1))
    L.append(dict(p=f(q), nom="CABINE_HARNAIS", libelle="Harnais quatre points à boucle ronde des sièges avant", ref="[M] [P]", eclate=(0, 17, 0), densite=.7))
    L.append(dict(p=f(p + ac), nom="CABINE_PIEDS_PILOTES", libelle="Jupes, glissières, poignées de réglage et accoudoirs relevés des sièges avant", ref="[P] [M]", eclate=(0, 6, 0), densite=.6))
    return L


# ================================================================== coque : garnitures, plafond, tablettes, plancher, soute
YT = 10.4                                          # dessus des tablettes, mesure sur p17 le long des deux parois (contrat : 11,6)
A_JO, A_FI = -150.0, -245.9                        # joint des garnitures du poste et de la cabine ; bout arriere, contre l'arche C14
x_pan = lambda a: ipl(a, [(-250, 8.2), (-234, 8.7), (-210, 9.1), (-185, 9.3), (-100, 9.4)])          # demi-largeur du panneau central de plafond [M]
y_ligne = lambda a: ipl(a, [(-150, 11.35), (-143, 11.3), (-132.3, 10.1), (-124.7, 8.8), (-111.6, 6.7), (-105, 5.6)])      # limite clair / fonce du poste [M]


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
    L = []; m = dict(d0=-F.GARNI, d1=-F.GARNI + .1, maille=(3.0, 7.0), biseau=.03, fin="garniture_claire", fin_dos="garniture_claire", bord=(2.6, 6.5))
    for c, n in ((G_, "G"), (D_, "D")):
        k = T.Carte(60 * c); a = np.linspace(A_JO - .03, A_FI, 17); C_ = np.concatenate([k.flanc(np.stack([a, np.full(17, YT)], 1), c), k.dessus(np.stack([c * x_pan(a[::-1]), a[::-1]], 1))]); C_ = retire(C_, ouverture(k, "cabine" if c > 0 else "issue"))
        o1 = T.tole("TMP1", k, C_, trous=[ouverture(k, h) for h in (("F1", "F2") if c > 0 else ("R1", "R3", "R4"))], **m)
        a = np.linspace(-109.0, A_JO + .03, 13); h = np.linspace(-112.0, A_JO + .03, 13); C_ = np.concatenate([k.flanc(np.stack([a, y_ligne(a)], 1), c), k.dessus(np.stack([c * x_pan(h[::-1]), h[::-1]], 1)), k.flanc(np.array([(-109.0, 20.0)]), c)])
        C_ = retire(C_, ouverture(k, "pare_brise_g" if c > 0 else "pare_brise_d")); t = []
        if c > 0: C_ = retire(C_, ouverture(k, "pilote"))
        else: t = [ouverture(k, "vitre_droite")]
        o2 = T.tole("TMP2", k, C_, trous=t, **m)
        L.append(dict(p=fusionne("CABINE_GARNI_HAUT_" + n, [o1, o2]), nom="CABINE_GARNI_HAUT_" + n, libelle="Garniture claire de la paroi %s, de la tablette au plafond" % ("gauche" if c > 0 else "droite"), ref="[P] [M]", eclate=(c * 10, 4, 0), densite=.5))
    return L


def plafond():
    """panneau central en retrait, bords releves derriere les garnitures laterales"""
    pr = [(1.055, -2.42), (1.03, -2.28), (1.0, -1.78), (.965, -1.58), (.62, -1.18), (.30, -.95), (0, -.88)]; pr = np.array([(-x, d) for x, d in pr] + pr[-2::-1]); A = np.linspace(-133.4, A_FI, 16); g = lambda e: np.asarray(S.toit(pr[:, 0][None] * np.asarray(x_pan(A))[:, None], np.repeat(A[:, None], len(pr), 1), np.repeat(pr[:, 1][None] + e, len(A), 0)))
    return feuille(g(0), g(.16), "garniture_claire")


def soffite():
    """bandeau clair entre le haut du pare-brise et le coffret de plafond"""
    k = T.Carte(0); C_ = k.dessus(np.array([(-9.45, -133.8), (9.45, -133.8), (9.45, -125.6), (6.5, -124.0), (3.6, -122.8), (0, -122.4), (-3.6, -122.8), (-6.5, -124.0), (-9.45, -125.6)])); return T.tole("CABINE_SOFFITE", k, C_, d0=-F.GARNI, d1=-F.GARNI + .1, maille=(3.0, 4.0), biseau=.03, fin="garniture_claire", fin_dos="garniture_claire", bord=(3, 4))


def tablettes():
    """rebords plaques : bord interieur mesure sur p17, bosse du porte-gobelet a droite"""
    p = Piece()
    for c, st in ((G_, [(-150.1, 22.5), (-165, 22.5), (-180, 22.5), (-188, 22.2), (-193, 21.8), (-195.2, 21.5)]), (G_, [(-241.95, 19.4), (-243.9, 19.3), (-245.85, 19.3)]), (D_, [(-150.1, 21.3), (-161, 21.3), (-172.35, 21.3)]),
                  (D_, [(-193.15, 19.3), (-195, 19.0), (-199, 18.95), (-201.5, 18.75), (-203, 18.25), (-204.6, 18.0), (-206.2, 18.15), (-208, 18.6), (-210.5, 18.95), (-214, 19.05), (-222, 19.1), (-232, 19.1), (-240, 19.1), (-245.85, 18.9)])):
        G = []
        for a, x in st:
            w = _peau_x(YT, a, c, -2.56); G.append([(c * u, YT + v, a) for u, v in ((w, -.02), (x + .30, 0), (x + .10, -.04), (x, -.16), (x, -.56), (x + .08, -.70), (x + .30, -.75), (w, -.75))])
        p += nappe(np.array(G), "bois_vernis")
    # anneau porte-gobelet dans la bosse de la tablette droite
    M = X.repere((-19.95, YT, -204.4), (0, 1, 0), (1, 0, 0)); p += revolution([(-.02, 1.28), (.07, 1.32), (.10, 1.42), (.08, 1.54), (-.02, 1.62)], 28, "chrome", ferme=True).T(M) + revolution([(.02, 0), (.02, 1.35), (-.02, 1.35), (-.02, 0)], 28, "noir_mat").T(M)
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


def matelas(c, a0, a1, y0, y1, fx, fin="cuir_noir", bombe=.12, pas=9.0, ep=.45, haut=None):
    """panneau garni : surface x = fx(y, a) bombee, bords roules. haut : bord superieur variable y1(a)"""
    r = np.array([0, .07, .25, .6]); f = lambda s: np.interp(s, [0, .07, .25, .6], [-.30, -.13, -.03, 0.0]); l = abs(a1 - a0); k = max(1, round((l - 1.2) / pas)); s = np.r_[r, .6 + (l - 1.2) * np.arange(1, k) / k, l - r[::-1]]; h = y1 - y0; kh = max(1, round((h - 1.2) / 6.0)); t = np.r_[r, .6 + (h - 1.2) * np.arange(1, kh) / kh, h - r[::-1]]; G = []
    for y_ in t:
        L = []
        for q in s:
            a = a0 + (a1 - a0) * q / l; y = y0 + y_ if haut is None else y0 + (haut(a) - y0) * y_ / h; e = f(min(q, l - q)) + f(min(y_, h - y_)) + bombe * math.sin(math.pi * q / l) * math.sin(math.pi * y_ / h); L.append((c * (float(fx(y, a)) - max(e, -.36)), y, a))
        G.append(L)
    return plaque(np.array(G), (c * ep, 0, 0), fin, "garniture_noire")


_TX, _YX, _AX = {}, np.arange(-15.0, 33.0, 1.5), np.arange(-276.0, -92.0, 4.0)


def _peau_x(y, a, c, d):
    """|x| de la paroi a la profondeur d, par une table (la surface est symetrique)"""
    if d not in _TX: Y, A = np.meshgrid(_YX, _AX, indexing="ij"); _TX[d] = np.abs(np.asarray(S.flanc(Y.ravel(), A.ravel(), 1, d))[:, 0]).reshape(Y.shape)
    u, v = float(np.clip((y - _YX[0]) / 1.5, 0, len(_YX) - 1.001)), float(np.clip((a - _AX[0]) / 4.0, 0, len(_AX) - 1.001)); i, j = int(u), int(v); u, v = u - i, v - j; t = _TX[d]
    return float((t[i, j] * (1 - v) + t[i, j + 1] * v) * (1 - u) + (t[i + 1, j] * (1 - v) + t[i + 1, j + 1] * v) * u)


mur_d = lambda y, a: min(float(ipl(a, [(-246, 19.35), (-193.5, 19.25), (-189.5, 21.0), (-150, 21.6)])), _peau_x(y, a, -1, -1.2))
mur_g = lambda y, a: min(float(ipl(a, [(-246, 19.6), (-241.9, 19.7), (-195.2, 21.8), (-188, 22.5), (-150, 22.8)])), _peau_x(y, a, 1, -1.2))


def murs_bas():
    """bas des parois : panneaux de cuir noir separes par des joints, plinthe foncee ; joints a a = -190,5 et -201,9 et a y = 5,9 mesures sur p17"""
    R = []
    for c, n, f, haut, bas in ((G_, "G", mur_g, [(-150.1, -172), (-172, -195.2), (-241.95, -245.8)], [(-150.1, -172), (-172, -195.2), (-241.95, -243.8)]), (D_, "D", mur_d, [(-150.1, -172.3), (-193.2, -201.9), (-201.9, -224), (-224, -245.8)], [(-150.1, -170), (-170, -190.5), (-190.5, -201.9), (-201.9, -224), (-224, -243.8)])):
        p = Piece()
        for a0, a1 in haut: p += matelas(c, a0 - .03, a1 + .03, 5.95, YT - .72, f)
        for a0, a1 in bas: p += matelas(c, a0 - .03, a1 + .03, -6.9, 5.88, f)
        for a0, a1 in ([(-150.1, -195.2), (-241.95, -243.8)] if c > 0 else [(-150.1, -243.8)]):                        # plinthe, un peu en retrait
            A = np.linspace(a0, a1, max(2, int(abs(a1 - a0) / 8) + 1)); p += plaque(np.array([[(c * (f(y, a) + .30), y, a) for a in A] for y in (YP + .02, -10.5, -7.6, -6.95)]), (c * .4, 0, 0), "garniture_noire")
        for a0, a1 in ([(-243.85, -245.8)]): p += matelas(c, a0, a1, YP + 6.9, 5.88, f, "garniture_noire", 0)
        if c < 0:                                                                                                       # dessus du mur bas, au droit de l'issue de secours
            A = np.linspace(-172.35, -193.15, 5); p += plaque(np.array([[(-(_peau_x(6.0, a, -1, -2.55) + (f(6, a) - _peau_x(6.0, a, -1, -2.55)) * t), 5.98, a) for a in A] for t in (0, 1)]), (0, -.10, 0), "garniture_noire")
        R.append((p, n))
    return R


def plancher():
    """plancher de cabine et du poste, echancre au droit de la porte ; marche et plancher sureleve de la soute"""
    g = lambda a: float(mur_g(-10, a)) + .5; d = lambda a: -(float(mur_d(-10, a)) + .5); C_ = [(-19.3, 95.3), (-19.35, 149.9), (d(-150.1), 150.05), (d(-170), 170.0), (d(-189.5), 189.5), (d(-193.5), 193.5), (d(-220), 220.0), (d(-236), 236.0), (d(-243.95), 243.95), (g(-243.95), 243.95), (g(-241.5), 241.5), (18.55, 241.4), (18.55, 195.6), (g(-195.2), 195.5), (g(-185), 185.0), (g(-150.1), 150.05), (19.35, 149.9), (19.3, 95.3)]
    M = X.repere((0, YP, 0), (0, 1, 0), (1, 0, 0)); p = extrusion(T.direct([(x, a) for x, a in C_]), -.35, 0, fin="moquette").T(M)
    w = lambda a: _peau_x(-7.0, a, 1, -2.0); A = [244.0, 250.0, 256.0, 262.0, 268.0, 273.2]; C_ = [(w(-a), a) for a in A] + [(-w(-a), a) for a in A[::-1]]; p += extrusion(T.direct(C_), 6.45, 6.8, fin="moquette").T(M)
    w = w(-244) - .3; p += X.bloc(rc(2 * w, 6.38, .05), 0, .16, .03, "moquette").T(X.repere((0, YP + 3.22, -244.12), (0, 0, 1), (1, 0, 0))) + X.bloc(rc(2 * w, 1.0, .06), 0, .22, .06, "alu_brosse").T(X.repere((0, YP + 6.38, -244.02), (0, 0, 1), (1, 0, 0)))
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
    """double moulure claire de l'arche du cadre C14 ; le pied monte derriere le plafond en retrait"""
    k = T.Carte(0); y = np.r_[np.linspace(-6.6, 22, 9)]; a = -246.35; th = np.r_[S.theta_y(y, np.full(9, a), 1), np.linspace(float(S.theta_y(22.0, a, 1)), 0, 11)[1:]]; th = np.r_[th, -th[-2::-1]]; C_ = k.de_theta(np.stack([th, np.full(len(th), a)], 1))
    return lisse(T.moulure(k, C_, [(-.62, -.70), (.62, -.70), (.62, -3.05), (.50, -3.25), (.24, -3.30), (.06, -3.02), (-.06, -3.02), (-.24, -3.30), (-.50, -3.25), (-.62, -3.05)], fin="garniture_claire", ferme=False, bord=(9, 9)), 40)


def soute():
    """parois de la soute arriere et cloison : verticale, puis penchee vers l'avant en haut (manuel fig. 7.3.7)"""
    A = (-246.95, -252.0, -258.0, -263.5, -268.5, -273.0); n = 21; y0 = -6.95; ac = lambda y: ipl(y, [(-7.2, -273.2), (14.3, -273.2), (22, -270.4), (34, -265.6)]); Gi, Ge = [], []
    for a in A:
        b = np.full(n, a)
        for _ in range(4): t0 = float(S.theta_y(y0, a, 1)); th = np.linspace(t0, -t0, n); P = np.asarray(S.point(th, b, -2.3)); b = np.maximum(a, ac(P[:, 1]) + .15)
        P = np.asarray(S.point(th, b, -2.3)).copy(); P[:, 1] = np.maximum(P[:, 1], y0); Gi.append(P); P = np.asarray(S.point(th, b, -2.18)).copy(); P[:, 1] = np.maximum(P[:, 1], y0); Ge.append(P)
    B = Gi[-1][:n // 2 + 1]; o_ = np.argsort(B[:, 1]); L = []
    for y in np.linspace(y0, B[:, 1].max() - .05, 9): x = float(np.interp(y, B[o_, 1], B[o_, 0])) - .02; L.append([(x * t, y, float(ac(y)) + .30) for t in np.linspace(-1, 1, 7)])
    return feuille(Gi, Ge, "garniture_grise"), feuille(np.array(L), np.array(L) - [0, 0, .12], "garniture_claire")


def filet():
    """filet a bagages au cadre C14 : sangle haute, cinq sangles verticales, mailles de cordon, anneaux au sol"""
    p = Piece(); a = -247.3; hw = lambda y: _peau_x(y, a, 1, -3.4); yh = [(-1, 28.2), (-.54, 26.9), (0, 26.6), (.54, 26.9), (1, 28.2)]; w = 14.3; P = np.array([(t * w, y, a) for t, y in yh]); fi = "gaine_noire"; p += sangle(P, (0, 0, 1.0), 1.5, .10, fi)
    top = lambda x: float(np.interp(abs(x) / w, [0, .54, 1], [26.6, 26.9, 28.2])); X_ = (-12.6, -6.3, 0, 6.3, 12.6)
    for x in X_: x1 = x * .92; p += sangle(np.array([(x1, top(x1) + .3, a + .11), (x * 1.02, 12.0, a + .11), (x * 1.04, -6.5, a + .11)]), (0, 0, 1.0), 1.3, .10, fi)
    for y in (18.0, 8.0, -2.0): l = min(hw(y), 19.0); p += sangle(np.array([(-l, y + .3, a - .11), (0, y, a - .11), (l, y + .3, a - .11)]), (0, 0, 1.0), 1.3, .10, fi)
    q = Piece()
    for x in np.arange(-17.5, 17.6, 2.5):
        y1 = min(top(x) if abs(x) < w else 0, float(ipl(abs(x), [(0, 28), (w, 28.2), (17.6, 22.5)]))); q += X.balaye(np.array([(x, -6.6, a), (x, y1, a)]), .05, 4, fi)
    for y in np.arange(-5.2, 26.0, 2.5): l = min(hw(y), 19.0); q += X.balaye(np.array([(-l, y, a), (l, y, a)]), .05, 4, fi)
    for x in (-13.1, -4.4, 4.4, 13.1): p += tore(0, .42, .09, 14, 6, "inox_poli").T(X.repere((x, -6.55, a + .12), (0, 0, 1), (1, 0, 0))) + X.bloc(rc(.9, .7, .15), 0, .16, .03, "inox_poli").T(X.repere((x, -6.99, a + .1), (0, 1, 0), (1, 0, 0)))
    for s in (-1, 1): p += X.bloc(rc(1.5, 1.9, .3), 0, .30, .08, "plastique_noir").T(X.repere((s * (w - .1), 28.2, a + .05), (0, 0, 1), (1, 0, 0)))
    return p, q


def coque():
    L = garnitures_hautes(); aj = lambda p, nom, lib, ref="[P] [M]", ec=(0, 0, 0), **k: L.append(dict(p=p, nom="CABINE_" + nom, libelle=lib, ref=ref, eclate=ec, **k))
    aj(plafond(), "PLAFOND", "Panneau central du plafond, en léger retrait entre les deux garnitures", ec=(0, 8, 0), densite=.5)
    L.append(dict(p=soffite(), nom="CABINE_SOFFITE", libelle="Bandeau clair au-dessus du pare-brise", ref="[P]", eclate=(0, 8, 2), densite=.5))
    aj(tablettes(), "TABLETTES", "Tablettes plaquées au bas des garnitures, avec l'anneau porte-gobelet", ec=(0, 3, 0), densite=.7)
    for p, n in murs_bas(): aj(lisse(p, 45), "MUR_BAS_" + n, "Bas de la paroi %s : panneaux garnis et plinthe foncée" % ("gauche" if n == "G" else "droite"), ec=((8 if n == "G" else -8), 0, 0), densite=.5)
    aj(plancher(), "PLANCHER", "Plancher moquetté, marche et plancher surélevé de la soute arrière", "[R] [M]", (0, -8, 0), densite=.4)
    r, t = rails(); aj(r, "RAILS", "Quatre rails de fixation des sièges", "[M] [P]", (0, -6, 0), densite=.6); aj(t, "RAILS_TROUS", "Trous de blocage des rails, dans l'allée", "[P] [E]", (0, -6, 0), densite=.5, niv=1, ouvert=1)
    aj(arche(), "ARCHE", "Double moulure de l'arche, à l'entrée de la soute arrière", ec=(0, 4, -4), densite=.6)
    p, q = soute(); aj(p, "SOUTE_PAROI", "Parois de la soute arrière", "[M]", (0, 0, -10), densite=.4); aj(q, "SOUTE_CLOISON", "Cloison arrière de la soute, penchée en haut", "[M]", (0, 0, -14), densite=.4)
    p, q = filet(); aj(p + q, "FILET", "Filet à bagages : sangles, mailles et anneaux d'ancrage", ec=(0, 0, -5), densite=.6)
    return L


# ================================================================== poste de pilotage (cotes relevees sur hls_vyb.png et tbm910_cockpit.jpg calees)
MX = np.array([[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])                            # profil (a, y) tendu suivant x


def bt(M, l, h, z0, z1, fin="plastique_noir", c=.02, r=0.0, cx=0.0, cy=0.0):
    """petit pave chanfreine pose dans le repere M (touche, plaque, voyant)"""
    return X.bloc(rc(l, h, r, cx, cy), z0, z1, c, fin).T(M)


def bouton(M, r, h, fin="plastique_noir", n=12, z0=0.0, index=True):
    """bouton tournant et son trait blanc"""
    p = revolution([(z0, 0), (z0, r * 1.16), (z0 + .07, r), (z0 + h - .04, r * .93), (z0 + h, r * .80), (z0 + h, 0)], n, fin).T(M)
    return p + (bt(M, r * .16, r * .75, z0 + h - .01, z0 + h + .012, "plastique_blanc", .004, cy=r * .36) if index else Piece())


def bascule(M, l=.42, h=.62, fin="plastique_noir"):
    """interrupteur a bascule : cadre et touche inclinee"""
    a = extrusion([(-h / 2 + .05, .03), (h / 2 - .05, .03), (h / 2 - .05, .10), (0, .13), (-h / 2 + .05, .24)], -l / 2 + .05, l / 2 - .05, fin=fin).T(M @ np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])); return bt(M, l, h, 0, .07, fin, .02) + a


def levier_inter(M, l=.75, incl=25.0, fin="inox_poli"):
    """interrupteur a levier : ecrou, tige conique a bout rond"""
    return X.bloc([(.24 * math.cos(math.pi / 3 * k), .24 * math.sin(math.pi / 3 * k)) for k in range(6)], 0, .12, .02, fin).T(M) + revolution([(.05, 0), (.05, .07), (l * .8, .10), (l * .95, .105), (l, .06), (l, 0)], 10, fin).T(M @ rot("X", incl))


m_pan = lambda x, y, a: X.repere((x, y, a), (0, 0, -1), (-1, 0, 0))                                   # face tournee vers le pilote, X vers sa droite
m_inc = lambda x, y: X.repere((x, y, -113.2 + .45 * (y - 8.8)), (0, .4104, -.9119), (-1, 0, 0))       # bas de planche incline
m_pla = lambda x, y: X.repere((x, y, -131.3 - .59 * (y - 30.2)), (0, -.5082, -.8613), (-1, 0, 0))     # coffret de plafond
LEVRE = [(0, 22.0), (2.2, 22.0), (4.6, 22.0), (7.4, 22.0), (9.4, 22.0), (10.7, 21.95), (11.9, 21.75), (13.1, 21.45), (14.3, 21.0), (15.4, 20.45), (16.6, 19.95), (18.1, 19.45), (19.4, 19.08), (20.25, 18.62), (20.75, 17.95), (20.9, 17.0), (20.8, 15.6), (20.62, 14.0), (20.5, 12.9)]      # arete arriere de la casquette, a a = -119 [M]


def _levre():
    P = np.array(LEVRE); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); N = np.stack([-t[:, 1], t[:, 0]], 1); N *= np.where(N[:, :1] * P[:, :1] + N[:, 1:] < 0, -1, 1); return P, N


def casquette():
    """casquette noir mat : dessus qui plonge sous le pare-brise, levre roulee, joues, et bosse du bouton HomeSafe"""
    P, N = _levre(); xb, ab = [0, 14, 15.5, 17.5, 19.2, 20.9, 22.2, 23.8], [-96.2, -96.7, -97.0, -97.7, -99.0, -100.7, -102.1, -104.5]; demi = []; n = len(P); xq = np.minimum(P[:, 0] * 1.09, 22.6); aq = np.interp(xq, xb, ab) - 1.3; yq = np.asarray(S.toit(xq, aq, -1.75))[:, 1]
    for i in range(n):
        (x, y), (nx, ny) = P[i], N[i]; Q = np.array([xq[i], yq[i], aq[i]]); t = float(np.clip((i - 12) / 3.0, 0, 1))
        if t > 0: yj = min(12.6 + (y - 12.9) * 1.25, 17.0); q2 = np.array([_peau_x(yj, -110.0, 1, -2.7), yj, -110.0]); Q = Q * (1 - t) + q2 * t
        S_ = []
        for f in (0.0, .12, .3, .52, .76): g = 1 - (1 - f) ** 1.9; S_.append((Q[0] + (x - Q[0]) * g, Q[1] + (y + .02 - Q[1]) * g, Q[2] + (-117.2 - Q[2]) * f))
        for a, h in ((-117.2, .02), (-118.3, 0), (-118.8, -.13), (-119.08, -.40), (-119.08, -.68), (-118.8, -.92), (-118.2, -1.02), (-116.2, -1.05), (-113.95, -1.08)): S_.append((x + h * nx, y + h * ny, a))
        S_.append((Q[0] * .99, Q[1] - .9, Q[2] - .6) if i < 14 else (Q[0] * .99, Q[1], Q[2] - 1.2)); demi.append(S_)
    D = np.array(demi); G = np.concatenate([D[:0:-1] * [-1, 1, 1], D]); p = nappe(G, "noir_mat"); B = []; o = [(4.5, 21.75), (3.6, 22.2), (2.7, 22.62), (1.8, 23.08), (.9, 23.45), (0, 23.6), (-.9, 23.45), (-1.8, 23.08), (-2.7, 22.62), (-3.6, 22.2), (-4.5, 21.75), (-2.4, 21.3), (2.4, 21.3)]
    for a, k, s in ((-118.05, .90, .97), (-117.9, 1.0, 1.0), (-116.4, 1.0, 1.0), (-114.4, .82, .98), (-112.4, .45, .94), (-110.4, .06, .90)): B.append([(x * s, 21.75 + (y - 21.75) * k - max(0.0, (a + 114.4) * .0875), a) for x, y in o])
    p += nappe(np.array(B), "noir_mat")
    for s in (-1, 1):                                                                                                    # petite pince a carte chromee sur chaque joue
        M = X.repere((s * 20.72, 16.2, -119.10), (0, 0, -1), (-1, 0, 0)); p += tore(.10, .17, .045, 12, 6, "inox_poli").T(M @ tra(-.12, .16, 0)) + tore(.10, .17, .045, 12, 6, "inox_poli").T(M @ tra(.12, -.16, 0)) + bt(M, .30, .62, 0, .08, "inox_poli", .02)
    return lisse(p, 48)


POCHE = [(-6.90, 18.26), (-6.88, 20.45), (-7.2, 20.62), (-9.36, 20.65), (-11.76, 20.40), (-14.17, 19.60), (-15.55, 18.72), (-15.50, 18.26)]       # vide-poche, en creux


def planche():
    """tableau de bord : bandeau haut, colonnes, fond derriere les ecrans, bas incline, platines des volants"""
    P, N = _levre(); m = lambda a: X.repere((0, 0, a), (0, 0, -1), (-1, 0, 0)); R = [(x - h, y - k) for (x, y), (h, k) in zip(P[:12], N[:12])] + [(18.6, 17.95)]; C_ = allege(np.array(R + [(-x, y) for x, y in R[:0:-1]]), .01)
    p = extrusion([(-x, y) for x, y in C_], 0, 1.4, [[(-x, y) for x, y in POCHE]], "noir_satin").T(m(-112.6)) + extrusion([(6.6, 18.05), (15.75, 18.05), (15.7, 18.9), (11.8, 20.7), (6.6, 20.72)], -.2, .25, fin="noir_mat").T(m(-112.6))
    p += X.bloc([(-19.45, 8.85), (19.45, 8.85), (19.45, 17.98), (-19.45, 17.98)], 0, .5, .04, "noir_satin").T(m(-112.4))
    for s in (-1, 1): p += X.bloc([(s * x, y) for x, y in [(19.4, 8.85), (21.9, 8.85), (21.55, 11.0), (21.2, 13.0), (20.4, 14.5), (19.95, 16.6), (19.75, 18.1), (18.5, 18.12), (18.5, 17.9), (19.4, 17.88)]], 0, 1.0, .06, "noir_satin").T(m(-112.5))
    p += X.bloc([(-112.0, 8.95), (-113.10, 8.88), (-113.245, 8.70), (-115.081, 4.62), (-115.04, 4.35), (-114.7, 4.12), (-113.6, 4.1), (-111.4, 5.2)], -21.75, 21.75, .12, "noir_satin", bas=.12).T(MX)
    # platines : volants, bloc gauche (deux), train, pression et climatisation, plaque droite
    for s in (-1, 1): p += bt(m_inc(s * 12.4, 6.72), 4.45, 4.75, -.02, .10, "noir_satin", .03, .12)
    for x0, x1, y0, y1 in ((20.2, 15.0, 7.25, 8.80), (20.2, 15.0, 4.50, 7.12), (10.02, 7.72, 4.85, 8.40), (7.50, 4.42, 7.12, 8.80), (7.50, 4.42, 4.50, 7.02), (-15.0, -21.0, 4.50, 8.80)): p += bt(m_inc((x0 + x1) / 2, (y0 + y1) / 2), x0 - x1, (y1 - y0) * 1.097, -.02, .07, "anodise_noir", .02)
    # colonnes : inverseur d'affichage et calage altimetrique ; platine du pilote automatique ; plaque d'immatriculation ; instrument de secours
    for s in (-1, 1): p += bt(m_pan(s * 20.2, 14.8, -113.5), 1.45, 1.05, -.02, .06, "anodise_noir", .02) + bt(m_pan(s * 20.25, 13.42, -113.5), 1.65, 1.10, -.02, .06, "anodise_noir", .02)
    p += bt(m_pan(-.6, 19.05, -114.0), 10.8, 1.52, -.02, .10, "anodise_noir", .03) + bt(m_pan(-.05, 20.40, -114.0), 1.95, .74, -.02, .05, "alu_brosse", .015) + bt(m_pan(9.5, 19.42, -114.0), 5.45, 2.32, -.02, .34, "plastique_noir", .06, .15)
    # collerettes des tubes de volant, ferrure sous la planche
    for s in (-1, 1): p += revolution([(-.05, 1.0), (.04, 1.62), (.16, 1.62), (.24, 1.50), (.30, 1.12), (.30, 1.0)], 24, "caoutchouc_noir", ferme=True).T(m_inc(s * 12.45, 7.45) @ tra(0, 0, .08) @ rot("X", -14))
    return lisse(p, 40)


X_EC = (12.8, 0.0, -12.8)                          # axes des trois grands ecrans [M]


def ecrans():
    """trois ecrans de 14 pouces et deux controleurs tactiles : cadres, touches, molettes ; dalles eteintes a part"""
    c, e = Piece(), Piece(); u = X.rect(10.30, 6.45, 0, 0, .10); q = X.bloc(rc(12.72, 8.56, .30), 0, .38, .09, "plastique_noir", trous=[u]); dal = X.bloc(X.rect(10.36, 6.51, 0, 0, .10), .10, .30, .01, "ecran")
    for k in range(12): q += X.bloc(X.rect(.62, .24, 0, -5.05 + .918 * k, -3.82), .36, .45, .025, "plastique_noir")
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
    """boutons, voyants, interrupteurs et leviers de la planche et du coffret de plafond"""
    p = Piece(); A = lambda x, y: m_pan(x, y, -114.0); C_ = lambda x, y: m_pan(x, y, -113.5) @ tra(0, 0, .06)
    for x, f in ((14.72, "rouge_vif"), (13.46, "jaune_vif")): p += bt(A(x, 18.69), .98, .70, -.02, .10, "plastique_noir", .03) + bt(A(x, 18.69), .82, .54, .09, .15, f, .03)                    # alarme et avertissement
    p += bouton(m_pan(9.42, 18.52, -114.34), .16, .20, n=10, index=False) + bt(A(5.62, 18.7), .52, .52, -.02, .12, "plastique_noir", .03)
    PA = lambda x, y: m_pan(x, y, -114.10)                                                             # bandeau du pilote automatique
    for x, r in ((3.91, .27), (2.38, .27), (-.90, .27), (-3.51, .33), (-5.22, .30)): p += bouton(PA(x, 18.86), r, .38)
    for x in (4.35, 3.45, 2.60, 1.62, .85, .05, -.72, -1.62, -2.45, -4.4): p += bt(PA(x, 19.55), .58, .26, -.01, .07, "plastique_noir", .02)
    for x in (1.35, .55, -1.75, -2.55): p += bt(PA(x, 18.78), .55, .30, -.01, .07, "plastique_noir", .02)
    M = m_pan(0, 22.62, -118.0); p += revolution([(-.02, .44), (.05, .44), (.05, .60), (-.02, .60)], 20, "silicone_orange", ferme=True).T(M) + bouton(M, .33, .22, "rouge_vif", 16, index=False)      # HomeSafe
    for s in (-1, 1): p += bouton(C_(s * 20.15, 14.75), .21, .26, "rouge_vif", 12, index=False) + bouton(C_(s * 20.28, 13.40), .24, .36)
    # bas incline, gauche : horametre, frein de parc, degivrage ; vis des platines de volant
    I = lambda x, y, z=.07: m_inc(x, y) @ tra(0, 0, z); p += bt(I(17.95, 8.10), 2.3, .78, -.01, .08, "plastique_noir", .03) + bt(I(17.95, 8.10), 1.5, .42, .07, .095, "plastique_blanc", .01) + bt(I(15.8, 8.08), .82, .92, -.01, .18, "plastique_noir", .06) + bt(I(19.62, 8.10), .30, .30, -.01, .04, "plastique_blanc", .01)
    for x in (19.4, 18.2, 17.0, 15.8): p += bascule(I(x, 5.75)) + bt(I(x, 6.55), .20, .12, -.01, .05, "plastique_blanc", .01)
    for s in (-1, 1):
        for x, y in ((14.22, 8.57), (10.62, 8.57), (14.22, 4.83), (10.62, 4.83)): p += revolution([(-.02, 0), (-.02, .17), (.03, .17), (.055, .13), (.055, 0)], 10, "inox_poli").T(I(s * x, y, .10))
    # train d'atterrissage : trois voyants verts, voyant rouge, levier a roulette
    for x, y, f in ((9.35, 7.75, "vert_vif"), (8.55, 7.75, "vert_vif"), (8.95, 7.12, "vert_vif"), (9.55, 6.55, "rouge_vif"), (9.55, 5.9, "plastique_blanc"), (9.55, 5.3, "plastique_noir")): p += bt(I(x, y), .46, .40, -.01, .07, f, .02)
    M = I(8.42, 6.30); p += bt(M, .42, 1.75, -.01, .05, "noir_mat", .01) + tige(0, 1.55, .11, 10, "inox_poli", .02).T(M @ tra(0, .35, 0) @ rot("X", -14)) + revolution([(-.17, 0), (-.17, .34), (-.10, .46), (.10, .46), (.17, .34), (.17, 0)], 20, "plastique_blanc").T(M @ tra(0, .75, 1.55) @ rot("Y", 90))
    # pressurisation et climatisation
    p += bt(I(6.60, 7.95), .92, .92, -.01, .06, "rouge_vif", .02) + bt(I(6.60, 7.95), .62, .62, .05, .13, "plastique_noir", .03) + levier_inter(I(5.15, 7.75), .55) + bouton(I(6.55, 6.05), .33, .40) + bouton(I(5.20, 6.05), .33, .40)
    for x in (6.55, 5.22): p += tige(-.01, .12, .15, 12, "plastique_blanc", .03).T(I(x, 4.98))
    p += bouton(I(-12.6, 5.0, .10), .22, .32, index=False) + bt(I(-11.4, 5.0, .10), .55, .36, -.01, .05, "plastique_noir", .015) + bt(I(12.6, 5.0, .10), .9, .36, -.01, .05, "plastique_noir", .015)
    p += X.bloc(rc(.95, .75, .2), 0, .55, .12, "plastique_blanc").T(m_pan(-10.4, 3.72, -114.2))             # tirette blanche EMERGENCY RAM AIR
    # coffret de plafond
    Z = lambda x, y, z=.0: m_pla(x, y) @ tra(0, 0, z); p += tige(-.01, .10, .15, 12, "plastique_blanc", .03).T(Z(11.62, 31.45)) + bouton(Z(10.15, 31.52), .27, .42) + bouton(Z(6.18, 31.55), .29, .42) + bouton(Z(-4.46, 31.52), .25, .42) + bouton(Z(-6.94, 31.52), .25, .42)
    for x in (8.72, 8.08, 7.44, 4.66, 4.02): p += bascule(Z(x, 31.55), .56, .72)
    for x in (3.05, 2.42): p += tige(-.01, .09, .14, 12, "plastique_blanc", .03).T(Z(x, 32.10))
    p += bt(Z(.14, 31.98), 3.35, .34, -.01, .025, "noir_mat", .005)
    for k in range(5): p += bt(Z(1.49 - .675 * k, 31.98), .33, .34, .0, .032, "jaune_vif", .005)
    for x in (.93, -.40): p += levier_inter(Z(x, 31.45), .85, 28.0)
    for x in (1.81, -1.52): p += bt(Z(x, 31.42), .10, .78, -.01, .02, "noir_mat", .004)
    p += X.bloc(rc(.66, 1.02, .08), 0, .46, .08, "rouge_vif").T(Z(-2.74, 31.72)) + bt(Z(-2.74, 32.02), .34, .16, .45, .475, "noir_mat", .005)
    for x in (-3.42, -5.21, -5.91): p += tige(-.01, .09, .14, 12, "plastique_blanc", .03).T(Z(x, 31.52))
    p += levier_inter(Z(-8.54, 31.45), .62, 25.0) + tige(.10, .17, .26, 12, "rouge_vif", .02).T(Z(-8.54, 31.45)) + bt(Z(-10.3, 31.25), 1.72, 1.92, -.01, .05, "plastique_noir", .02) + bascule(Z(-10.45, 31.25, .05), .60, .86) + bt(Z(-10.45, 31.95, .05), .16, .10, -.01, .03, "rouge_vif", .008)
    return lisse(p, 38)


def coffret_plafond():
    """coffret des interrupteurs, au-dessus du pare-brise ; boitier noir du montant ; platine des haut-parleurs"""
    p = X.bloc(rc(24.5, 2.62, .38), -1.35, 0, .07, "anodise_noir").T(m_pla(0, 31.26)); G = []
    for x in (11.15, 6.89, 3.44, -1.95, -7.60, -9.20): p += bt(m_pla(x, 31.40), .022, 1.72, -.005, .008, "plastique_blanc", .002)
    n = np.array([0, .64, .77])
    for a, y, w in ((-122.9, 32.9, 1.70), (-122.75, 32.55, 1.82), (-120.4, 29.8, 1.36), (-118.15, 27.15, .98), (-117.9, 26.75, .86)): c = np.array([0, y, a]); G.append([tuple(c + np.array([u * w, 0, 0]) + n * h) for u, h in ((-1, .9), (-1, .12), (-.86, 0), (.86, 0), (1, .12), (1, .9))])
    p += nappe(np.array(G), "plastique_noir") + tige(-.03, .06, .16, 12, "noir_brillant", .02).T(X.repere((0, 30.95, -121.35), (0, -.64, -.77), (1, 0, 0)))
    # derriere : platine ovale a deux haut-parleurs et rheostat
    y = float(np.asarray(S.toit(np.array([0.0]), np.array([-139.4]), -.90)).reshape(3)[1]); M = X.repere((0, y, -139.4), (0, -1, 0), (1, 0, 0)); p += X.bloc(rc(12.6, 3.7, 1.6), -.05, .16, .05, "plastique_noir").T(M)
    for x in (-3.9, 3.9): p += revolution([(.08, 0), (.08, 1.60), (.10, 1.60), (.22, 1.55), (.26, 1.42), (.20, 1.30), (.13, .6), (.10, 0)], 24, "grille").T(M @ tra(x, 0, 0))
    p += bouton(M @ tra(0, .55, .16), .28, .30)
    return lisse(p, 38)


def pare_soleil():
    """deux visieres fumees sur tringles, avec leurs bras"""
    V_ = [(16.5, 27.8, -129.4), (11.5, 28.4, -127.4), (11.3, 29.0, -127.4), (1.9, 30.2, -123.6), (1.4, 30.2, -123.4), (1.6, 28.5, -122.9), (2.7, 27.6, -123.2), (4.6, 27.05, -123.7), (7.6, 26.5, -124.9), (10.6, 26.1, -126.1), (13.6, 26.0, -127.4), (15.3, 26.05, -128.2), (16.2, 26.3, -128.7), (16.7, 26.9, -129.1)]; v, p = Piece(), Piece()
    for s in (-1, 1):
        P = np.array(V_); u = P[0] - P[3]; u /= np.linalg.norm(u); n = np.cross(u, P[7] - P[3]); n /= np.linalg.norm(n); w = np.cross(n, u); o = P.mean(0); C_ = [((q - o) @ u, (q - o) @ w) for q in P]; q = X.bloc(C_, -.05, .05, .02, "vitre_cabine", bas=.02); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = u, w, n, o; F_ = np.diag([s, 1.0, 1.0, 1.0]); v += q.T(M).T(F_)
        t = X.balaye(np.array([(1.45, 30.42, -123.45), (13.2, 28.75, -128.1)]), .16, 8, "plastique_noir") + X.balaye(np.array([(11.6, 29.05, -127.7), (13.9, 28.75, -129.6)]), .42, 12, "plastique_noir") + X.balaye(np.array([(13.75, 28.7, -129.6), (13.75, 29.9, -129.9)]), .36, 12, "plastique_noir")
        t += X.bloc(rc(2.6, 1.1, .5), 0, .10, .03, "alu_brosse").T(X.repere((13.6, 29.92, -130.0), (-.32, -.86, -.35), (1, 0, 0))) + revolution([(0, 0), (0, .07), (.25, .07), (.30, .22), (.42, .22), (.47, .12), (.47, 0)], 12, "rouge_vif").T(X.repere((10.1, 30.45, -127.1), (-.2, -.86, -.35), (1, 0, 0))); p += t.T(F_)
    return v, p


T_TETE = X.repere((4.50, 12.35, -118.75), (-.08, .33, -.94), (-1, 0, 0))                              # tete de corne, cote exterieur gauche : X vers le moyeu, Y en haut


def _volant_champ():
    """champ d'un volant a cornes : moyeu ovale, bras, coins bas, poignees, tetes (x compte depuis le moyeu, y et a de H)"""
    L = [(.6, 8.50, -119.9, 1.0), (2.0, 8.12, -120.05, .95), (3.4, 7.62, -120.2, .70), (4.7, 7.40, -120.3, .68), (5.45, 7.62, -120.32, .69), (5.80, 8.35, -120.25, .68), (5.80, 9.4, -120.1, .67), (5.66, 10.6, -119.75, .67), (5.25, 11.6, -119.3, .72)]
    demi = [C.capsule(p[:3], q[:3], p[3], q[3]) for p, q in zip(L[:-1], L[1:])]; tete = C.prisme(X.adouci([(-1.5, -.35), (-1.35, .45), (-.55, 1.0), (.45, 1.12), (1.25, .75), (1.52, .10), (1.15, -.55), (.25, -1.05), (-.55, -1.45), (-1.3, -1.25)], .35, 45), T_TETE, -.85, .60, .28)
    d = C.union(*demi, tete, r=.30); moy = C.prisme(X.rect(3.9, 2.1, 1.0), X.repere((0, 8.50, -120.0), (0, .18, -.98), (1, 0, 0)), -1.35, 1.05, .42); m = C.miroir(d, 0); return lambda P: C.union(d, m, moy, r=.45)(P)


def donnees(b):
    """sommets (H), faces, normales et uv par coin, finitions d'un objet a normales exactes, qui est ensuite supprime"""
    import bpy
    me = b.data; n = len(me.vertices); v = np.empty(3 * n); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) / .0254; L = [i for p in me.polygons for i in p.loop_indices]; c = np.empty(3 * len(me.loops)); me.corner_normals.foreach_get("vector", c); c = c.reshape(-1, 3)[L]; u = np.empty(2 * len(me.loops)); me.uv_layers[0].data.foreach_get("uv", u)
    R = (np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1), [tuple(p.vertices) for p in me.polygons], np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1), u.reshape(-1, 2)[L], [me.materials[p.material_index].name.split(".")[0] for p in me.polygons]); bpy.data.objects.remove(b); bpy.data.meshes.remove(me); return R


X_VOL = 12.45


def volants():
    """deux volants a cornes (une seule fonderie, posee deux fois), badge, boutons et tubes"""
    v, f, n, u, m = donnees(C.coule(_volant_champ(), (-7.0, 6.2, -122.4), (7.0, 14.2, -117.2), "TMPV", triangles=2300, fin="plastique_noir", pas=.11, bavard=False)); o = fusionne("CABINE_VOLANTS", [(v + [s * X_VOL, 0, 0], f, n, u, m) for s in (1, -1)]); q = Piece()
    for s in (-1, 1):
        x = X_VOL * s; q += X.balaye(np.array([(x, 7.45, -112.9), (x, 7.95, -116.0), (x, 8.40, -118.9)]), .95, 20, "noir_satin")
        q += X.bloc(X.rect(3.45, 1.52, .75), -.05, .055, .03, "noir_brillant").T(X.repere((x, 8.68, -121.02), (0, .18, -.98), (-1, 0, 0)))
        for k in (-1, 1):
            t = T_TETE; F_ = np.eye(4); F_[0, 0] = k; F_[0, 3] = x; h = tige(.55, .80, .43, 16, "noir_satin", .06).T(t @ tra(.12, .39, 0)) + tige(.78, 1.08, .20, 12, "noir_satin", .06).T(t @ tra(.12, .39, 0)) + tige(.50, .78, .21, 12, "rouge_vif" if k == s else "noir_satin", .05).T(t @ tra(-1.05, -.22, 0)) + bt(t @ tra(-.95, -.98, .50), .48, .34, -.02, .18, "noir_satin", .03); q += h.T(F_)
    return o, lisse(q, 38)


y_pont = lambda a: 2.16 + (a + 121.4) * .2075                                                          # dessus incline du pylone


def pylone():
    """pylone central en porte-a-faux : corps a aretes rondes, fente de tab, quadrant de manette, volets, tab d'aileron, selecteur de carburant"""
    G = []; arc = [math.radians(v) for v in (0, 22.5, 45, 67.5, 90)]
    for y, ar, w, r in ((YP + .02, -117.45, 3.55, .5), (-9.6, -117.75, 3.58, .5), (-8.4, -118.7, 3.6, .5), (-6.25, -121.9, 3.6, .6), (-5.75, -122.6, 3.62, .7), (-5.2, -123.05, 3.62, .7), (-4.6, -123.12, 3.62, .7), (.4, -123.0, 3.62, .7), (None, -123.0, 3.62, .7), (.02, -122.95, 3.60, .7), (.12, -122.80, 3.48, .62)):
        L = [(-w, -109.5)] + [(-w + r - r * math.cos(b), ar + r - r * math.sin(b)) for b in arc] + [(w - r + r * math.cos(b), ar + r - r * math.sin(b)) for b in arc[::-1]] + [(w, -109.5)]; h = {None: -.42, .02: -.10, .12: .02}.get(y, None); G.append([(x, y if h is None else y_pont(a) + h, a) for x, a in L])
    p = nappe(np.array(G), "noir_satin"); d = np.array([0, .2075, 1.0]); d /= np.linalg.norm(d); n = np.array([0, d[2], -d[1]]); H = lambda x, a: X.repere((x, float(y_pont(a)) + .02, a), n, (-1, 0, 0))      # Y local vers l'avant
    # quadrant de manette, fentes
    p += bt(H(.45, -118.2), .72, 5.6, -.05, .16, "noir_satin", .05) + bt(H(-.99, -118.2), .72, 5.6, -.05, .16, "noir_satin", .05) + bt(H(-.27, -118.2), .72, 5.6, -.05, .02, "noir_mat", .005) + bt(H(3.10, -117.0), .56, 3.5, -.05, .03, "noir_mat", .01) + bt(H(-2.8, -118.4), .30, 2.0, -.05, .02, "noir_mat", .005) + bt(H(.9, -114.9), 1.0, .9, -.05, .05, "anodise_noir", .02)
    p += bt(H(2.05, -121.05), 1.62, .82, -.05, .04, "plastique_blanc", .015) + bt(H(2.05, -121.05), 1.48, .68, .03, .06, "noir_mat", .01) + bt(H(2.05, -121.05), .82, .36, .05, .22, "plastique_noir", .06)
    p += revolution([(-.17, 0), (-.17, 1.40), (-.12, 1.50), (.12, 1.50), (.17, 1.40), (.17, 0)], 28, "plastique_noir").T(H(3.10, -117.0) @ tra(0, 0, -1.08) @ rot("Y", 90))                                   # molette du compensateur de profondeur
    q = tige(-.1, 1.75, .12, 10, "alu_brosse", .02).T(H(-2.8, -118.1) @ rot("X", 8)) + X.bloc(X.adouci([(-.42, -.32), (.42, -.32), (.36, .62), (0, .86), (-.36, .62)], .15, 45), -.20, .20, .08, "plastique_blanc", bas=.08).T(H(-2.8, -118.1) @ rot("X", 8) @ tra(0, 0, 1.75) @ rot("X", 90))      # levier de volets
    # selecteur de reservoir
    M = m_pan(0, -1.75, -123.05); q += revolution([(-.03, 0), (-.03, 1.88), (.05, 1.92), (.12, 1.84), (.12, 1.45), (.06, 1.40), (.06, 0)], 36, "anodise_noir").T(M) + revolution([(.04, 0), (.04, 1.12), (.30, 1.08), (.36, 1.0), (.36, 0)], 24, "plastique_noir").T(M) + X.bloc(X.rect(.62, 2.35, .25), .34, .82, .10, "plastique_noir").T(M @ rot("Z", 52)) + X.bloc(X.rect(.10, .55, 0, 0, .80), .81, .835, .008, "plastique_blanc").T(M @ rot("Z", 52))
    for a0 in (-124, -100, -76): t = np.radians(np.linspace(a0, a0 + 20, 4)); q += extrusion([(1.72 * math.cos(b), 1.72 * math.sin(b)) for b in t] + [(1.50 * math.cos(b), 1.50 * math.sin(b)) for b in t[::-1]], .10, .135, fin="rouge_vif").T(M)
    q += bt(m_pan(0, -4.50, -123.10), 3.5, 1.05, -.02, .03, "noir_satin", .01, .1)
    # manette : tige, manchon, poignee gainee de cuir
    q += X.balaye(np.array([(-.27, 2.2, -118.2), (-.27, 3.5, -118.75), (-.30, 4.6, -119.2)]), .20, 10, "alu_brosse") + X.balaye(np.array([(-.29, 4.0, -118.95), (-.31, 4.75, -119.25)]), .36, 12, "alu_brosse"); U = np.array([(.0, .55, .50), (.10, .95, .72), (.35, 1.30, .92), (.75, 1.55, 1.05), (1.20, 1.60, 1.08), (1.60, 1.45, .98), (1.88, 1.05, .74), (1.98, .60, .42)]); t = np.linspace(0, 2 * math.pi, 20, endpoint=False); ax = np.array([0, .93, -.37]); ay = np.cross(ax, [1, 0, 0]); o = np.array([-.33, 4.45, -119.1])
    G = np.array([[o + ax * h + np.array([1, 0, 0]) * w * np.sign(math.cos(b)) * abs(math.cos(b)) ** .8 + ay * e * np.sign(math.sin(b)) * abs(math.sin(b)) ** .8 for b in t] for h, w, e in U]); q += nappe(G, "cuir_noir", bombe=.03); r = G[3] + (G[3] - o - ax * .75) * .004; q2 = ruban(np.r_[r, r[:1]], np.r_[G[3], G[3][:1]] - (o + ax * .75), .05, .012)
    return lisse(p, 42), lisse(q, 42), q2


def palonniers():
    """quatre pedales striees, colonnes de commande et caissons fixes entre les pedales, repose-pied metallique"""
    p = Piece(); c = [(-106.9, -8.3), (-107.15, -7.9), (-106.75, -6.6), (-107.05, -6.35), (-106.55, -4.9), (-106.85, -4.65), (-106.3, -3.2), (-106.6, -2.95), (-106.0, -1.4), (-105.7, -1.15), (-105.2, -1.3), (-106.3, -8.4)]
    for s in (-1, 1):
        for x in (6.55, 16.4): p += X.bloc(c, -2.3, 2.3, .06, "noir_satin", bas=.06).T(tra(s * x, 0, 0) @ MX) + X.balaye(np.array([(s * x, -4.2, -105.9), (s * x, -1.0, -103.4), (s * x, 3.0, -102.6)]), .42, 10, "noir_satin") + X.balaye(np.array([(s * (x - 1.9), -7.4, -106.3), (s * (x + 1.9), -7.4, -106.3)]), .30, 8, "noir_satin")
        x = 11.95 * s; p += X.bloc([(-103.2, -13.7), (-107.35, -13.7), (-107.45, -7.9), (-107.1, -6.9), (-106.2, -6.45), (-103.2, -6.3)], -2.28, 2.28, .08, "noir_satin", bas=.08).T(tra(x, 0, 0) @ MX) + X.bloc([(-103.4, -6.18), (-106.25, -6.33), (-107.2, -6.80), (-107.58, -7.9), (-107.6, -8.9), (-107.40, -8.9), (-107.3, -7.9), (-106.95, -7.0), (-106.1, -6.55), (-103.4, -6.4)], -2.34, 2.34, .02, "alu_brosse", bas=.02).T(tra(x, 0, 0) @ MX)
        p += X.bloc([(-101.0, 4.6), (-108.6, 4.4), (-107.0, -1.0), (-105.6, -6.6), (-101.5, -6.6)], -1.75, 1.75, .15, "noir_mat", bas=.15).T(tra(x, 0, 0) @ MX)
        for u in (-1.7, 1.7): p += tige(0, .07, .22, 10, "or_anodise", .02).T(m_pan(x + u, -9.3, -107.42))
    return lisse(p, 40)


def cotes_poste():
    """cloison avant, panneaux de pieds, bas des parois du poste, console droite a accoudoir"""
    y = np.linspace(YP, 15.5, 8); x = [_peau_x(v, -95.6, 1, -2.4) for v in y]; p = extrusion([(-a, b) for a, b in zip(x, y)][::-1] + [(a, b) for a, b in zip(x, y)], 0, .25, fin="noir_mat").T(X.repere((0, 0, -95.2), (0, 0, -1), (-1, 0, 0)))
    for s in (-1, 1):                                                                                                    # panneaux lateraux de pieds, creux en losange pres de la planche
        A = np.array([-96.0, -101, -106, -111, -114.0, -117.0]); G = np.array([[(s * float(ipl(v, [(-13.8, 18.7), (-5, 19.5), (1, 19.9), (4.6, 20.6)])), v, a) for a in A] for v in (YP + .02, -8, -3, 1.1, 4.6)])
        p += feuille(G, G + [s * .8, 0, 0], "garniture_noire") + X.bloc(X.adouci([(-1.55, 0), (0, 2.1), (1.55, 0), (0, -2.1)], .5), 0, .06, .02, "noir_mat").T(X.repere((s * 19.84, .6, -114.6), (-s, 0, 0), (0, 0, -1)))
        A = np.linspace(-111.0, -113.35 if s > 0 else -150.0, 2 if s > 0 else 9); G = np.array([[(s * _peau_x(v, a, s, -2.7), v, a) for a in A] for v in (YP + .3, -7, -1, 3.5)] + [[(s * _peau_x(float(y_ligne(a)), a, s, -2.7), float(y_ligne(a)) + .03, a) for a in A]]); p += feuille(G, G + [s * .5, 0, 0], "garniture_noire")
        if s > 0: G = np.array([[(_peau_x(v, a, 1, -2.7), v, a) for a in (-147.25, -150.05)] for v in (YP + .3, -7, 0, 6, 11.3)]); p += feuille(G, G + [.5, 0, 0], "garniture_noire")
    # couvre-joint entre les parties claire et foncee, a droite
    p += nappe(np.array([[(-_peau_x(float(y_ligne(a)), a, -1, -2.55) + u, float(y_ligne(a)) + v, a) for u, v in ((0, .16), (.24, .10), (.30, 0), (.24, -.10), (0, -.16))] for a in np.linspace(-111.2, -149.9, 8)]), "garniture_noire")
    # console droite : accoudoir de cuir ondule
    G = []
    for a, v, w in ((-116.2, 5.15, 20.6), (-117.6, 5.25, 19.9), (-121, 5.15, 19.55), (-125, 4.95, 19.5), (-129, 4.55, 19.6), (-133, 3.75, 19.85), (-137, 3.0, 20.1), (-141, 3.1, 20.15), (-144.5, 4.4, 20.0), (-147.5, 4.9, 20.0)): xw = _peau_x(v, a, -1, -2.75); G.append([(-xw, v + .10, a), (-(w + 1.6), v + .06, a), (-(w + .55), v, a), (-(w + .12), v - .28, a), (-w, v - .85, a), (-(w + .12), v - 1.6, a), (-(w + .55), v - 2.05, a), (-xw, v - 2.2, a)])
    return lisse(p, 40), lisse(nappe(np.array(G), "cuir_noir", bombe=.12), 60)


def bouche_air(M, r, fin_ext="alu_brosse", n=24):
    """aerateur orientable : anneau, collerette noire, boule et buse"""
    return revolution([(-.05, r * .80), (-.05, r), (.10, r), (.17, r * .96), (.19, r * .90), (.14, r * .84), (.02, r * .80)], n, fin_ext, ferme=True).T(M) + revolution([(-.03, 0), (-.03, r * .83), (.06, r * .83), (.03, r * .72), (.10, r * .60), (.24, r * .46), (.32, r * .38), (.32, r * .27), (.14, r * .24), (.14, 0)], n, "plastique_noir").T(M)


def disjoncteurs():
    """panneau des disjoncteurs, cote droit : onze rangees de poussoirs, lampe, et extincteur derriere"""
    R = X.repere((-19.18, -2.0, -120.45), (1, .03, 0), (0, 0, -1)); p = X.bloc(rc(8.9, 11.0, .3), -.9, 0, .05, "noir_satin").T(R); d = Piece()
    for i in range(11):
        for j in range(7 if i < 10 else 6): d += revolution([(-.01, .13), (.18, .10), (.18, 0)], 6, "plastique_noir").T(R @ tra(-3.6 + 1.2 * j, 4.4 - .90 * i, 0))
    p += X.balaye(np.array([(-18.95, 4.2, -116.4), (-18.7, 3.9, -118.0)]), .22, 10, "rouge_vif")
    # extincteur : corps, col, poignees, manometre, etrier
    o = np.array([-18.75, 0, -127.0]); H = X.repere(o, (0, 1, 0), (1, 0, 0)); L = X.repere(o, (-1, 0, 0), (0, 0, 1)); e = revolution([(-8.6, 0), (-8.6, 1.15), (-8.45, 1.45), (-8.2, 1.55), (-2.3, 1.55), (-1.5, 1.40), (-.85, .95), (-.55, .52), (-.2, .52), (-.2, 0)], 24, "rouge_vif").T(H) + tige(-.3, .75, .42, 14, "alu_brosse", .05).T(H)
    e += X.bloc(X.adouci([(-.5, .55), (2.4, 1.35), (2.4, 1.70), (-.5, 1.05)], .1, 45), -.28, .28, .05, "noir_satin", bas=.05).T(L) + X.bloc(X.adouci([(-.5, .25), (2.1, .45), (2.1, .72), (-.5, .60)], .08, 45), -.24, .24, .05, "noir_satin", bas=.05).T(L) + tige(0, .5, .34, 14, "inox_poli", .05).T(X.repere(o + [.35, .3, 0], (1, 0, 0), (0, 0, 1)))
    e += revolution([(-6.2, 1.53), (-6.2, 1.58), (-3.0, 1.58), (-3.0, 1.53)], 24, "jaune_vif", ferme=True).T(H) + revolution([(-2.75, 1.52), (-2.75, 1.66), (-2.25, 1.66), (-2.25, 1.52)], 24, "inox", ferme=True).T(H) + bt(X.repere((-20.5, -2.5, -127.0), (1, 0, 0), (0, 0, -1)), 1.2, 6.5, 0, .22, "inox", .03)
    return p, d, lisse(e, 38)


def poste():
    L = []; aj = lambda p, nom, lib, ref="[P]", ec=(0, 0, 0), **k: L.append(dict(p=p, nom="CABINE_" + nom, libelle=lib, ref=ref, eclate=ec, **k))
    aj(casquette(), "CASQUETTE", "Casquette noir mat du tableau de bord, avec la bosse du bouton HomeSafe", ec=(0, 10, 4), densite=.6)
    aj(planche(), "PLANCHE", "Tableau de bord : bandeau haut, colonnes, bas incliné et platines", ec=(0, 0, 8), densite=.7)
    c, e = ecrans(); aj(c, "CADRES_ECRANS", "Cadres des trois écrans Garmin G3000 et des deux contrôleurs tactiles", "[M] [P]", (0, 2, -4), densite=.8); aj(e, "ECRANS", "Dalles éteintes des écrans, des contrôleurs et de l'instrument de secours", "[M] [P]", (0, 2, -7), densite=.6)
    aj(commandes(), "COMMANDES", "Boutons, voyants, interrupteurs et levier de train du tableau de bord et du plafond", "[M] [P]", (0, 2, -10), densite=.8)
    aj(coffret_plafond(), "COFFRET_PLAFOND", "Coffret d'interrupteurs au-dessus du pare-brise, boîtier du montant et platine des haut-parleurs", "[P] [M]", (0, 10, -2), densite=.7)
    v, p = pare_soleil(); aj(v, "PARE_SOLEIL", "Pare-soleil fumés", "[P]", (0, 8, 4), atlas="V", densite=.5); aj(p, "PARE_SOLEIL_BRAS", "Tringles et bras des pare-soleil", "[P]", (0, 8, 3), densite=.6)
    o, q = volants(); aj(o, "VOLANTS", "Les deux volants à cornes", "[P]", (0, 0, -14), densite=.8); aj(q, "VOLANTS_TUBES", "Tubes, badges et boutons des volants", "[P]", (0, 0, -12), densite=.7)
    p, q, r = pylone(); aj(p, "PYLONE", "Pylône central entre les pilotes, avec le quadrant de manette et les compensateurs", "[P] [M]", (0, -2, -8), densite=.7); aj(q, "MANETTE", "Manette unique gainée de cuir, levier de volets et sélecteur de réservoir", "[P] [M]", (0, 4, -14), densite=.8); aj(r, "MANETTE_COUTURE", "Couture de la poignée de manette", "[P]", (0, 4, -14), densite=.5, niv=1, ouvert=1)
    aj(palonniers(), "PALONNIERS", "Palonniers et caissons noirs entre les pédales", "[P]", (0, -4, 6), densite=.6)
    p, q = cotes_poste(); aj(p, "PAROIS_POSTE", "Cloison avant, panneaux de pieds et bas des parois du poste", "[P] [E]", (0, -6, 0), densite=.45); aj(q + bouche_air(X.repere((-22.0, 5.28, -117.9), (.12, .99, 0), (1, 0, 0)), 1.28), "ACCOUDOIR_DROIT", "Accoudoir droit du poste et sa bouche d'air", "[P]", (-10, 4, 0), densite=.6)
    p, d, e = disjoncteurs(); aj(p, "DISJONCTEURS", "Panneau des disjoncteurs, côté droit", "[P]", (6, 0, -6), densite=.6); aj(d, "DISJONCTEURS_POUSSOIRS", "Poussoirs des disjoncteurs", "[P]", (9, 0, -6), densite=.5, niv=1, ouvert=1); aj(e, "EXTINCTEUR", "Extincteur rouge derrière les disjoncteurs", "[P]", (6, 2, -8), densite=.8)
    return L


# ================================================================== assemblage
def pieces():
    choix = os.environ.get("CABINE", "").split(",") if os.environ.get("CABINE") else None; L = []
    for nom, f in (("sieges", sieges_passagers), ("sieges", sieges_pilotes), ("coque", coque), ("poste", poste)):
        if choix is None or nom in choix: L += f()
    for d in L:
        d.setdefault("os_", "FUSELAGE"); d.setdefault("atlas", "C")
    return L
