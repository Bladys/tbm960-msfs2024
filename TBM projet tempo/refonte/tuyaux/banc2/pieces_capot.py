# -*- coding: utf-8 -*-
"""Capot moteur du TBM 960, prise d'air et echappements.
La peau est definie par des coupes a stations s (pouces derriere le cone). Demi-largeurs, dessus et dessous : trois vues officielles Daher ;
flancs, ligne de crete du menton et coupe du joint avant : photo officielle calee sur l'helice ; details : images et video de l'utilisateur."""
import math, os, json
from functools import lru_cache
import numpy as np
from geo import *
from formes import *
from cotes import _pchip
import cotes_moteur as K
import cotes_train as KT                                                        # puits du train avant : ouverture du ventre
from pieces_alentour import loft, rivet, droite

EXT, INT, BORD = "capot_ext", "composite_int", "capot_ext"
S0 = 6.2                                    # la ou le menton rejoint le fuseau avant
S_LEVRE = K.LEVRE["s1"]                      # joint arriere de la levre, debut du menton
S_FIN = 73.5
EP = .14                                    # epaisseur de peau

# ------------------------------------------------------------------ points nommes du demi-contour inferieur, par station
#            A side          E1             B1             B2             V (creux)
_HAUT = {.25: ((8.96, -4.76), (5.82, -8.31), (3.14, -9.65), (1.20, -10.08), (0, -10.15)),
         2.0: ((9.95, -4.70), (6.70, -8.32), (3.70, -9.83), (1.40, -10.37), (0, -10.45)),
         3.7: ((10.8, -4.70), (7.60, -8.30), (4.30, -9.95), (1.60, -10.62), (0, -10.74)),
         4.6: ((11.2, -4.75), (8.20, -8.35), (4.70, -10.0), (1.70, -10.77), (0, -10.90)),
         5.5: ((11.6, -4.80), (8.80, -8.40), (5.20, -10.03), (1.80, -10.95), (0, -11.08)),
         6.2: ((11.9, -4.80), (9.30, -8.42), (5.80, -10.02), (2.20, -11.0), (0, -11.38)),
         7.0: ((12.25, -4.85), (9.90, -8.45), (7.00, -9.95), (4.90, -10.65), (4.13, -11.28)),
         8.0: ((12.6, -4.90), (10.65, -8.50), (8.40, -9.95), (6.95, -10.60), (6.20, -11.12)),
         9.5: ((13.2, -4.90), (11.5, -8.55), (9.90, -9.97), (8.85, -10.53), (8.28, -10.93)),
         12.: ((14.2, -4.90), (12.95, -8.60), (11.85, -10.05), (11.05, -10.7), (10.65, -11.05)),
         15.: ((15.25, -4.9), (14.3, -8.70), (13.45, -10.4), (12.75, -11.2), (12.45, -11.60)),
         18.5: ((16.4, -4.90), (15.7, -8.80), (15.0, -10.9), (14.35, -11.9), (14.10, -12.40)),
         22.: ((17.6, -4.90), (17.15, -8.90), (16.65, -11.2), (16.1, -12.5), (15.85, -13.10)),
         25.: ((18.5, -4.80), (18.0, -9.00), (17.55, -11.4), (17.1, -12.7), (16.85, -13.40)),
         28.5: ((19.5, -4.70), (18.95, -9.0), (18.5, -11.5), (18.1, -12.9), (17.90, -13.70)),
         32.: ((20.5, -4.50), (19.95, -9.0), (19.35, -11.75), (19.05, -13.2), (18.85, -14.2)),
         40.: ((22.3, -4.50), (21.9, -9.0), (21.35, -11.75), (21.0, -13.2), (20.75, -14.2)),
         50.: ((24.25, -4.5), (23.95, -9.0), (23.45, -11.75), (23.1, -13.2), (22.80, -14.2)),
         60.: ((25.2, -4.5), (25.0, -9.0), (24.6, -11.75), (24.3, -13.2), (24.0, -14.2)),
         74.: ((25.7, -4.5), (25.55, -9.0), (25.2, -11.75), (24.9, -13.2), (24.55, -14.2))}
#            V              T2             T1             E2 (crete)      S flanc         C1             C2
_BAS = {4.25: ((0, -11.87), (1.70, -11.85), (5.40, -11.64), (9.15, -11.86), (11.18, -15.9), (9.78, -19.38), (5.80, -21.03)),
        5.5: ((0, -11.75), (1.90, -11.76), (5.70, -11.58), (9.60, -11.82), (11.68, -16.0), (10.22, -19.58), (6.75, -21.24)),
        6.2: ((0, -11.38), (2.20, -11.72), (6.00, -11.54), (9.90, -11.78), (11.95, -16.05), (10.42, -19.68), (7.02, -21.30)),
        7.0: ((4.13, -11.28), (5.00, -11.58), (7.20, -11.50), (10.25, -11.76), (12.22, -16.1), (10.68, -19.79), (7.28, -21.40)),
        8.0: ((6.20, -11.12), (7.00, -11.42), (8.40, -11.44), (10.6, -11.76), (12.53, -16.2), (10.98, -19.92), (7.62, -21.54)),
        9.5: ((8.28, -10.93), (8.90, -11.27), (9.75, -11.43), (11.1, -11.85), (12.97, -16.3), (11.38, -20.08), (8.12, -21.72)),
        12.: ((10.65, -11.05), (10.9, -11.35), (11.4, -11.65), (12.15, -12.15), (13.65, -16.5), (12.10, -20.28), (9.02, -21.99)),
        15.: ((12.45, -11.60), (12.6, -11.95), (12.95, -12.25), (13.4, -12.7), (14.55, -16.8), (13.14, -20.58), (9.93, -22.38)),
        18.5: ((14.10, -12.40), (14.15, -12.75), (14.3, -13.1), (14.6, -13.55), (15.5, -17.1), (14.25, -20.92), (10.9, -22.80)),
        22.: ((15.85, -13.10), (15.85, -13.5), (15.95, -13.9), (16.1, -14.40), (16.45, -17.4), (15.2, -21.2), (11.7, -23.05)),
        25.: ((16.85, -13.40), (16.8, -13.9), (16.8, -14.35), (16.85, -14.85), (16.9, -17.7), (15.7, -21.3), (12.4, -23.15)),
        28.5: ((17.90, -13.70), (17.8, -14.3), (17.7, -14.85), (17.65, -15.40), (17.10, -18.1), (15.65, -21.0), (12.69, -23.19)),
        32.: ((18.85, -14.20), (18.65, -15.0), (18.5, -15.70), (18.3, -16.40), (17.40, -19.0), (15.80, -20.97), (13.12, -23.27)),      # [P] arrondi bas rentre de 0,55 in : vis basses du joint avant, triangulees sur cinq photos
        40.: ((20.75, -14.20), (20.5, -15.0), (20.25, -15.7), (19.95, -16.4), (18.64, -19.0), (16.57, -21.21), (13.55, -23.36)),
        50.: ((22.80, -14.20), (22.5, -15.0), (22.2, -15.7), (21.85, -16.4), (20.4, -19.0), (18.0, -21.6), (14.2, -23.65)),
        60.: ((24.0, -14.20), (23.7, -15.0), (23.4, -15.7), (23.0, -16.40), (21.4, -19.1), (18.8, -21.8), (14.6, -23.95)),
        74.: ((24.55, -14.20), (24.25, -15.0), (23.95, -15.7), (23.55, -16.4), (22.0, -19.1), (19.3, -21.9), (15.0, -24.20))}


def _table(T):
    ss = sorted(T); return [[_pchip(ss, [T[s][k][i] for s in ss]) for i in (0, 1)] for k in range(len(T[ss[0]]))]


_FH, _FB = _table(_HAUT), _table(_BAS)
_exp = _pchip([0, 8, 20, 32, 45, 60, 74], [2.0, 2.0, 2.05, 2.13, 2.35, 2.68, 2.95])
_yw = _pchip([0, 8, 20, 32, 45, 60, 74], [0, .05, .5, .9, .6, .2, 0])
N_HAUT = 18; N_F = 9                                                          # segments : quart superieur, demi-fente
SUB_H = (5, 4, 4); SUB_B = (4, 5, 6, 6, 6); LU = .85                            # L'arrondi de fond de fente s'etend sur LU pouces


def spline(P, d0, d1, sub):
    """Spline cubique C2 a parametre centripete, tangentes imposees aux bouts ; sub : segments par intervalle."""
    P = np.asarray(P, float); n = len(P) - 1; h = np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5, 1e-6); A = np.zeros((n + 1, n + 1)); B = np.zeros((n + 1, P.shape[1])); d = np.diff(P, axis=0) / h[:, None]
    A[0, 0] = A[n, n] = 1; B[0] = np.asarray(d0, float) * np.linalg.norm(d[0]); B[n] = np.asarray(d1, float) * np.linalg.norm(d[-1])
    for i in range(1, n):
        A[i, i - 1], A[i, i], A[i, i + 1] = h[i], 2 * (h[i] + h[i - 1]), h[i - 1]; B[i] = 3 * (h[i] * d[i - 1] + h[i - 1] * d[i])
    M = np.linalg.solve(A, B); out = [P[0]]
    for i in range(n):
        for k in range(1, sub[i] + 1):
            t = k / sub[i]; out.append((2 * t**3 - 3 * t**2 + 1) * P[i] + (t**3 - 2 * t**2 + t) * h[i] * M[i] + (3 * t**2 - 2 * t**3) * P[i + 1] + (t**3 - t**2) * h[i] * M[i + 1])
    return np.array(out)


def _pas(Q, n, k=1.1):
    """Reechantillonne une ligne en n segments, plus serres la ou elle tourne."""
    Q = np.asarray(Q, float); L = longueur(Q); d = np.diff(Q, axis=0); a = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); m = np.zeros(len(Q)); m[1:-1] = np.abs(np.diff(a)); w = L / max(L[-1], 1e-9) + k * np.cumsum(m) / math.pi; u = np.linspace(0, w[-1], n + 1)
    return np.stack([np.interp(u, w, Q[:, i]) for i in (0, 1)], 1)


def _sup(s, n):
    """Quart superieur : du sommet au point le plus large."""
    h, w, yw, e = float(K.hauteur(s)), float(K.demi_largeur(s)), float(_yw(s)), float(_exp(s)); t = np.linspace(0, math.pi / 2, n + 1)
    return np.stack([w * np.sin(t) ** (2 / e), yw + (h - yw) * np.maximum(np.cos(t), 0) ** (2 / e)], 1)


def _p(T, k, s):
    return np.array([float(T[k][0](s)), float(T[k][1](s))])


_yc = _pchip([.25, 2.0, 3.7, 4.6, 5.5, 6.2], [-10.15, -10.45, -10.74, -10.90, -11.08, -11.24])          # dessous du fuseau dans l'axe : paroi haute du col
_ym = _pchip([0, 3, 6, 8.2, 10.65], [-11.42, -11.37, -11.20, -10.93, -11.05])                          # fond du creux, entre cone et levre


def _fente(s, haute):
    """Bord de la fente entre fuseau (haute) et menton, de x = 0 (ou du fond) vers l'exterieur, et sa tangente au bout."""
    q = _p(_FH, 2, s) if haute else _p(_FB, 2, max(s, S_LEVRE)); yc = float(_yc(min(s, S0))) if haute else -11.87 + .05 * min(2.0, s - S_LEVRE); xv = math.sqrt(max(0.0, s - S0) / .047); x = np.unique(np.r_[xv + (q[0] - xv) * np.linspace(0, 1, 160) ** 3, np.linspace(xv, q[0], 60)])
    u = np.clip((s - S0 - .047 * x * x + LU) / LU, 0, 1); y0 = yc + (q[1] - yc) * (x / q[0]) ** 2; ym = _ym(np.minimum(x, 10.6)); y = ym + np.sqrt(np.maximum(0, 1 - u * u)) * (y0 - ym); Q = np.stack([x, y], 1); return Q, norme(Q[-1] - Q[-3])


def _analytique(s, f):
    """Deux demi-contours (fuseau, menton) pour les stations de la fente."""
    w = np.array([float(K.demi_largeur(s)), float(_yw(s))]); Q, t = _fente(s, True)
    h = np.vstack([spline([w, _p(_FH, 0, s), _p(_FH, 1, s), Q[-1]], (0, -1), -t, [f * k for k in SUB_H]), _pas(Q[::-1], N_F * f)[1:]])
    if s < 3.0:
        return h, None
    sb = max(s, S_LEVRE); Q, t = _fente(sb, False)
    return h, np.vstack([_pas(Q, N_F * f), spline([Q[-1]] + [_p(_FB, k, sb) for k in (3, 4, 5, 6)] + [(0.0, -float(K.creux(sb)))], t, (-1, 0), [f * k for k in SUB_B])[1:]])


def _releve(s, f):
    """Memes demi-contours pris dans la table des points releves (derriere la fente)."""
    P = [(float(K.demi_largeur(s)), float(_yw(s)))] + [_p(_FH, k, s) for k in range(5)] + [_p(_FB, k, s) for k in range(1, 7)] + [(0.0, -float(K.creux(s)))]
    sub = [f * k for k in SUB_H] + [12] * 4 + [f * k for k in SUB_B]; q = spline(P, (0, -1), (-1, 0), sub); i = sum(sub[:3]); j = i + 24; k = j + 24
    return np.vstack([q[:i + 1], _pas(q[i:j + 1], N_F * f)[1:]]), np.vstack([_pas(q[j:k + 1], N_F * f), q[k + 1:]])


LEVE = K.leve      # [M] silhouette basse sur N961PG, N330KT et F-HAHF


def _leve(Q, s):
    """Remonte le dessous du capot avant de LEVE(s), en s'effacant sur les flancs."""
    h = float(LEVE(s))
    if h < 1e-4:
        return Q
    Q = np.array(Q, float); t = np.clip((-12.5 - Q[:, 1]) / (float(K.creux(s)) - 12.5), 0, 1); Q[:, 1] += h * t * t * (3 - 2 * t); return Q


@lru_cache(None)
def _coupes(s, f=1):
    if s <= 7.6:
        h, b = _analytique(s, f)
    elif s >= 10.4:
        h, b = _releve(s, f)
    else:
        t = (s - 7.6) / 2.8; t = t * t * (3 - 2 * t); u, v = _analytique(s, f), _releve(s, f); h, b = [p * (1 - t) + q * t for p, q in zip(u, v)]
    return _leve(np.vstack([_sup(s, N_HAUT * f), h[1:]]), s), _leve(b, s)


def haut(s, f=1):
    """Demi-contour du sommet au creux (s >= S0) ou au bas du fuseau avant (s < S0)."""
    return _coupes(s, f)[0]


def bas(s, f=1):
    """Demi-contour du menton : du creux au bas."""
    return _coupes(max(s, S_LEVRE), f)[1]


@lru_cache(None)
def demi(s):
    return np.vstack([haut(s), bas(s)[1:]])


def section(s, n=None):
    """Contour ferme complet a la station s (s > S0), sens trigonometrique vu de face, a partir du bas."""
    d = demi(s)
    if n:
        L = longueur(d); u = np.linspace(0, L[-1], n // 2 + 1); d = np.stack([np.interp(u, L, d[:, i]) for i in (0, 1)], 1)
    g = d[::-1]; return np.vstack([g, (d * [-1, 1])[1:-1]])


# ------------------------------------------------------------------ acces a un point de la peau
def _coupe(s):
    d = demi(round(float(s), 3)); return d, longueur(d)


def abscisse(s, y=None, x=None):
    """Longueur curviligne depuis le sommet du point de hauteur y (ou d'abscisse x, au dessus)."""
    d, L = _coupe(s)
    if x is not None:
        return float(np.interp(x, d[:N_HAUT + 1, 0], L[:N_HAUT + 1]))
    return float(np.interp(-y, np.maximum.accumulate(-d[:, 1]), L))


def pt(s, l, c=1, d=0.0, e=.12):
    """Point de la peau a la longueur curviligne l, decale de d vers l'interieur, cote c ; e : demi-corde qui donne la normale (la section est une ligne brisee : 1 in pour un decalage profond sans marches)."""
    P, L = _coupe(s); q = np.array([np.interp(l, L, P[:, i]) for i in (0, 1)])
    if d:
        a = np.array([np.interp(l - e, L, P[:, i]) for i in (0, 1)]); b = np.array([np.interp(l + e, L, P[:, i]) for i in (0, 1)]); f = l / L[-1]; ds = .25; P1, L1 = _coupe(s + ds); P0, L0 = _coupe(max(.25, s - ds))
        u = np.array([*(b - a), 0]); v = np.array([*(np.array([np.interp(f * L1[-1], L1, P1[:, i]) for i in (0, 1)]) - np.array([np.interp(f * L0[-1], L0, P0[:, i]) for i in (0, 1)])), -(s + ds - max(.25, s - ds))])
        n = norme(np.cross(u, v)); n = n if n[0] * 1 + 0 * n[1] >= 0 or l < 6 else -n
        m = np.array([q[0], q[1] - (-5.0), 0]); n = n if n @ m > 0 else -n
        r = np.array([*q, A_S - s]) - n * d
    else:
        r = np.array([*q, A_S - s])
    return r * [c, 1, 1]


def ny(s, y, c=1, d=0.0):
    return pt(s, abscisse(s, y=y), c, d)


def normale(s, l, c=1):
    return norme(pt(s, l, c, 0) - pt(s, l, c, .2))


def nappe(grille, c, d0, d1, fin, fin_bas=None, fin_cote=None, fin_bout=None, e=.12):
    """Plaque epaisse posee sur la peau : grille[i][j] = (s, l), comprise entre les decalages interieurs d0 (dehors) et d1 (dedans)."""
    m, n = len(grille), len(grille[0]); f0 = d0 if callable(d0) else (lambda i, j: d0); f1 = d1 if callable(d1) else (lambda i, j: d1)
    A = np.array([[pt(*grille[i][j], c, f0(i, j), e) for j in range(n)] for i in range(m)]); B = np.array([[pt(*grille[i][j], c, f1(i, j), e) for j in range(n)] for i in range(m)])
    V = np.vstack([A.reshape(-1, 3), B.reshape(-1, 3)]); F, U, M = [], [], []; u = np.zeros((m, n)); v = np.zeros((m, n))
    u[:, 1:] = np.cumsum(np.linalg.norm(np.diff(A, axis=1), axis=2), 1); v[1:] = np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(1))[:, None]; o = m * n
    for i in range(m - 1):
        for j in range(n - 1):
            q = (i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j); w = [(u[a // n, a % n], v[a // n, a % n]) for a in q]
            F.append(q); U.append(w); M.append(fin); F.append(tuple(a + o for a in q[::-1])); U.append([(x + 200, y) for x, y in w[::-1]]); M.append(fin_bas or fin)
    bord = [(0, j) for j in range(n)] + [(i, n - 1) for i in range(1, m)] + [(m - 1, j) for j in range(n - 2, -1, -1)] + [(i, 0) for i in range(m - 2, 0, -1)]; arc = 0.0; dec = 500.0
    for k in range(len(bord)):
        a, b = bord[k], bord[(k + 1) % len(bord)]; ia, ib = a[0] * n + a[1], b[0] * n + b[1]; l = float(np.linalg.norm(V[ia] - V[ib])); h = float(np.linalg.norm(V[ia] - V[ia + o]))
        if arc > 9:
            arc = 0.0; dec += 30
        F.append((ia, ia + o, ib + o, ib)); U.append([(dec + arc, 0), (dec + arc, h), (dec + arc + l, h), (dec + arc + l, 0)]); M.append(fin_bout if fin_bout and a[0] == b[0] == m - 1 else fin_cote or fin); arc += l
    return Piece().ajoute(V, F, U, M)


# ------------------------------------------------------------------ solides de depart
RANGS_AV = [.25, .6, 1.1, 1.7, 2.4, 3.05, 3.65, S_LEVRE, 4.65, 5.0, 5.35, 5.65, 5.9, 6.08, 6.2, 6.28, 6.4, 6.55, 6.75, 7.0, 7.3, 7.65, 8.05, 8.5, 9.0, 9.6, 10.3, 11.1, 12.0, 13.1, 14.3, 15.6, 17.0, 18.5, 20.0, 21.5, 23.0, 24.5, 26.0, 27.5, 29.0, 30.5, 32.0]
RANGS_AR = [34.5, 37.0, 39.5, 42.0, 44.5, 47.0, 50.0, 53.0, 56.0, 59.0, 62.0, 65.0, 67.5, 69.3, 71.0, S_FIN]


def _bandes(rangs, courbe, fin, v0=0.0):
    """Deux nappes symetriques (gauche et droite) entre les rangs."""
    p = Piece(); C = [courbe(s) for s in rangs]; n = len(C[0])
    for c in (1, -1):
        V, F, U = [], [], []; ls = [longueur(q) for q in C]
        for s, q in zip(rangs, C):
            V += [(c * x, y, A_S - s) for x, y in q]
        for i in range(len(rangs) - 1):
            for j in range(n - 1):
                q = (i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j); F.append(q); U.append([(ls[a // n][a % n], rangs[a // n]) for a in q])
        p = p + Piece().ajoute(V, F, U, fin)
    return p


def _bouchon(contour, s, fin):
    c = [tuple(q) for q in contour]; m = len(c)
    return Piece().ajoute([(x, y, A_S - s) for x, y in c], [tuple(range(m))], [[(x, y) for x, y in c]], fin)


def _boucle(d):
    """Contour ferme a partir d'un demi-contour dont les deux bouts sont sur l'axe."""
    return np.vstack([d, (d * [-1, 1])[1:-1][::-1]])


R_BORD, S_RACC = .50, 3.05                                                      # [E] rayon du bord avant roule (0,4 a 0,6 in sur 98wab3) ; station ou les rangs inclines rejoignent les rangs droits


def s_bord(x, y):
    """Station du bord avant du capot au point (x, y) : plan BORD_* de cotes_moteur.py."""
    return A_S - (K.BORD_A0 + K.BORD_KX * np.asarray(x, float) + K.BORD_KY * np.asarray(y, float))


@lru_cache(None)
def _grille_av():
    ss = np.arange(.25, 3.3, .25); return ss, np.array([haut(float(s), 2) for s in ss])


def _rang_av(c, d, r=0.0, f=0.0):
    """Demi-contour (x, y, s) du fuseau avant, cote c, d pouces derriere le plan du bord avant, rentre de r ; f : part du chemin vers la station droite S_RACC."""
    ss, H = _grille_av(); q = H[3]; n = H.shape[1]
    for _ in range(5):
        s = np.clip(s_bord(c * q[:, 0], q[:, 1]) + d, .25, 3.25); s = s + (S_RACC - s) * f; q = np.array([[np.interp(s[j], ss, H[:, j, i]) for i in (0, 1)] for j in range(n)])
    if r:
        t = np.gradient(q, axis=0); m = np.c_[-t[:, 1], t[:, 0]]; m[[0, -1], 0] = 0; m /= np.linalg.norm(m, axis=1)[:, None]; m = m if m[n // 2] @ (np.array([0, -.5]) - q[n // 2]) > 0 else -m; q = q + m * r; q[[0, -1], 0] = 0; s = s_bord(c * q[:, 0], q[:, 1]) + d
    return np.c_[q, s]


def _eventail(na, nb, ferme=False):
    """Triangles entre une ligne fine de na points (les premiers) et une ligne nb points, dont chaque segment en couvre plusieurs de la fine."""
    F = []; m = nb if ferme else nb - 1; r = na // nb if ferme else (na - 1) // m; A = lambda i: i % na; B = lambda j: na + j % nb
    for j in range(m):
        F += [(A(r * j + i), A(r * j + i + 1), B(j)) for i in range(r // 2)] + [(A(r * j + r // 2), B(j + 1), B(j))] + [(A(r * j + i), A(r * j + i + 1), B(j + 1)) for i in range(r // 2, r)]
    return F


def _nez_capot():
    """Bord avant roule du capot, du plan incline jusqu'a la station droite S_RACC, et sa face avant ; deux fois plus de facettes autour du cone que plus loin."""
    p = Piece(); R = [(R_BORD * (1 - math.sin(a)), R_BORD * (1 - math.cos(a)), 0) for a in np.radians([90, 75, 60, 45, 30, 15, 0])] + [(R_BORD, 0, .3), (R_BORD, 0, .65)]; av = {}
    for c in (1, -1):
        C = [_rang_av(c, *q) for q in R]; Z = np.c_[haut(S_RACC), np.full(len(haut(S_RACC)), S_RACC)]; n = len(C[0]); L = [longueur(q[:, :2]) for q in C]; V, F, U = [], [], []; av[c] = C[0]
        for q in C + [Z]:
            V += [(c * x, y, A_S - s) for x, y, s in q]
        W = [(l, s - .25 * (i == 0)) for i, (q, m) in enumerate(zip(C, L)) for l, s in zip(m, q[:, 2])] + [(l, S_RACC) for l in longueur(Z[:, :2])]
        F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(C) - 1) for j in range(n - 1)] + [tuple(k + (len(C) - 1) * n for k in f) for f in _eventail(n, len(Z))]
        U = [[W[k] for k in f] for f in F]; p = p + Piece().ajoute(V, F, U, EXT)
    B = [(x, y, A_S - s) for x, y, s in av[1]] + [(-x, y, A_S - s) for x, y, s in av[-1][1:-1][::-1]]; return p + Piece().ajoute(B, [tuple(range(len(B)))], [[(x, y) for x, y, _ in B]], EXT)


def exterieur():
    r = [s for s in RANGS_AV if s >= S_RACC] + RANGS_AR; ri = [s for s in r if s >= S_LEVRE]
    p = _bandes(r, haut, EXT) + _bandes(ri, bas, EXT) + _nez_capot() + _bouchon(_boucle(bas(S_LEVRE)), S_LEVRE, EXT) + _bouchon(_boucle(demi(S_FIN)), S_FIN, EXT)
    return p


def _reduit(d, e, pas):
    """Demi-contour decale vers l'interieur de e, echantillonne tous les pas points."""
    P = _boucle(d); P = P[::-1] if aire(P) < 0 else P; Q = np.array(rentre([tuple(q) for q in P], e))
    if len(Q) != len(P):
        raise ValueError
    # retrouve la moitie droite : memes indices
    n = len(d); Q = Q[::-1] if aire(_boucle(d)) < 0 else Q; h = Q[:n].copy(); h[0, 0] = h[-1, 0] = 0.0; h[:, 0] = np.maximum(h[:, 0], 0)
    i = sorted(set(list(range(0, n, pas)) + [n - 1])); return h[i]


def interieurs(e=EP, pas=2):
    """Volumes creux : fuseau avant, menton, partie commune."""
    out = []
    B = [(-.4, .56), (0, .56), (.05, .64), (.12, .69), (.20, .71), (.72, .70), (1.0, .42), (1.3, e)]          # bord roule : retour interieur R 0,2, puis cadre noir mat, derriere le plan incline
    R = [(3.6, e), (5.0, e), (6.2, e), (7.4, e + .05), (8.6, e + .1), (9.75, e + .1)]
    S = [np.c_[_boucle(_reduit(_av(s), k, pas)), np.full(len(_boucle(_reduit(_av(s), k, pas))), A_S - s)] for s, k in R]
    n = len(_av(3.6)); i = 2 * np.array(sorted(set(list(range(0, n, pas)) + [n - 1])))
    tour = lambda d, k, f: (lambda g, h: np.vstack([g, (h * [-1, 1, 1])[1:-1][::-1]]) * [1, 1, -1] + [0, 0, A_S])(*(_rang_av(c, d, k)[f] for c in (1, -1)))
    fin_, gros = [tour(d, k, slice(None)) for d, k in B[:6]], [tour(d, k, i) for d, k in B[6:]]; q = loft(fin_[:5], EXT, bouts=(True, False)) + loft(fin_[4:], "interieur_noir")      # le retour visible suit les facettes fines du bord
    a, b = fin_[-1], gros[0]; F = _eventail(len(a), len(b), True); V = np.vstack([a, b]); q = q + Piece().ajoute(V, F, [[(V[k][0], V[k][1]) for k in f] for f in F], "interieur_noir") + loft(gros + S, INT, bouts=(False, True))
    out.append(q)
    R = [S_LEVRE - .4, S_LEVRE, 5.0, 6.0, 7.4, 8.6, 9.75]
    S = [(lambda q: np.c_[q, np.full(len(q), A_S - s)])(_boucle(_reduit(_me(max(S_LEVRE, s)), e, pas))) for s in R]
    out.append(loft(S, INT, bouts=(True, True)))
    R = [9.6, 10.6, 12.0, 14.3, 17.0, 20.0, 23.0, 26.0, 29.0, 32.0, 37.0, 42.0, 47.0, 53.0, 59.0, 65.0, 69.3, 74.5]
    S = [(lambda q: np.c_[q, np.full(len(q), A_S - s)])(_boucle(_reduit(demi(min(s, S_FIN)), e, pas))) for s in R]
    out.append(loft(S, INT, bouts=(True, True)))
    return out


def _av(s):
    """Fuseau avant referme sur lui-meme, meme derriere S0 (pour le volume creux)."""
    if s <= 4.6:
        return haut(s)
    P = [(float(K.demi_largeur(s)), float(_yw(s))), _p(_FH, 0, s), _p(_FH, 1, s), (5.0, -9.85), (1.7, -10.45), (0.0, -10.52)]
    return np.vstack([_sup(s, N_HAUT), spline(P, (0, -1), (-1, 0), (5, 4, 4, 5, 4))[1:]])


def _me(s):
    if s <= 5.0:
        return bas(s)
    P = [(0.0, -11.95), (1.8, -11.97), (5.6, -11.98), _p(_FB, 3, s) - (.45, .35)] + [_p(_FB, k, s) for k in (4, 5, 6)] + [(0.0, -float(K.creux(s)))]
    return _leve(spline(P, (1, 0), (-1, 0), (3, 4, 5, 5, 6, 6, 7)), s)


# ------------------------------------------------------------------ ecopes laterales
# Celle de droite commence 5,7 in plus en arriere et finit 5,3 in plus en arriere : [M] N961PG et trois images de la video (1158,9 / 1160,2 / 1164,3 s).
# [M] Bords vifs releves sur 98wab3 (TBM 910/930 de 2018 : photo d'appoint, partout ou elle est citee) et N330KT (gauche, les deux photos s'accordent a 0,2 in pres) et sur N961PG (droite) : nez coupe de biais, bord haut 0,4 in plus haut et bord bas 0,3 a 0,5 in plus bas qu'avant.
# La levre arriere est enfoncee : la peau s'incurve de 0,6 in vers l'interieur sur 1,4 in de long (F-HAHF, 98wab3 et JU-CO recoupes) ; la rampe continue dessous, sans marche.
ECOPE = {1: dict(s=(7.05, 22.55), fond=24.60, haut=([7.05, 7.8, 9.1, 10.9, 12.8, 14.3, 16.0, 17.1, 18.3, 19.4, 20.4, 21.3, 22.4, 25.0], [-6.40, -6.26, -6.07, -5.75, -5.43, -5.17, -4.76, -4.42, -3.98, -3.63, -3.42, -3.33, -3.28, -3.25]), bas=([7.05, 7.2, 7.4, 7.6, 8.04, 8.75, 10.26, 11.7, 13.8, 15.46, 16.7, 18.0, 19.2, 20.2, 20.84, 21.45, 22.04, 22.8, 23.4, 24.1, 25.0], [-6.50, -6.62, -6.76, -6.89, -7.09, -7.23, -7.49, -7.78, -8.22, -8.55, -8.84, -9.28, -9.88, -10.46, -10.84, -11.10, -11.24, -11.23, -11.15, -11.0, -10.85])),
         -1: dict(s=(12.75, 27.85), fond=29.90, haut=([12.7, 15.6, 17.3, 19.0, 20.1, 21.3, 22.8, 24.4, 25.8, 26.8, 28.3, 30.0], [-6.55, -6.30, -6.08, -5.79, -5.55, -5.26, -4.80, -4.26, -3.86, -3.64, -3.52, -3.50]), bas=([12.7, 13.0, 13.5, 15.1, 16.25, 17.4, 18.54, 19.7, 20.8, 22.0, 23.1, 24.3, 25.1, 26.0, 27.2, 28.3, 29.0, 30.0], [-7.42, -7.56, -7.69, -7.98, -8.21, -8.45, -8.71, -9.02, -9.43, -9.86, -10.33, -10.79, -11.17, -11.46, -11.58, -11.55, -11.45, -11.30]))}
_EC = {c: (_pchip(*d["haut"]), _pchip(*d["bas"])) for c, d in ECOPE.items()}
CREUX_ECO, LG_ECO = .60, 1.45                                                       # levre arriere : enfoncement et longueur de l'incurve
_ARR = ((-.11, -.012), (-.0464, .0113), (-.0137, .042), (0, .085))                  # arete arrondie R 0,09 : (distance au bord, profondeur)


def bords_ecope(c, s, e=0.0):
    """Hauteurs des deux bords de l'ecope a la station s ; e : elargissement."""
    h, b = (float(f(s)) for f in _EC[c]); return h + e, b - e


def _prof(c, s):
    a, b = ECOPE[c]["s"]; return .10 + 2.72 * max(0.0, (s - a) / (b - a)) ** 1.65


def _tapis(c, rangs, e=0.0, marge=0.0):
    """Grille (s, l) et profondeurs d'un creux borde par les deux lignes de l'ecope. rangs : (s, profondeur au milieu, retrait des deux bords s'il y en a un) ; aretes arrondies, flancs droits, conges au pied. marge : flancs repousses vers le milieu, sans arete arrondie."""
    G, Z = [], []; th = np.radians([15, 30, 45, 60, 75, 90])
    for s, D, *r_ in rangs:
        h, b = bords_ecope(c, s); r_ = r_[0] if r_ else 0.0; la, lb = abscisse(s, y=h) + r_, abscisse(s, y=b) - r_; k = min(1.0, max(D, 0) / .2); w = min(.12 + .5 * max(D, 0), .46, .45 * (lb - la)); a = [(x * (.35 + .65 * k), z * k if z > 0 else z) for x, z in _ARR]
        q = a + [(w * (1 - math.cos(u)), a[-1][1] + (D - a[-1][1]) * math.sin(u)) for u in th] if D > 0 else [(x, D) for x in np.linspace(-.11, w, 10)]
        if marge:
            q = [(marge + (w - marge) * i / 5, a[-1][1] + (D - a[-1][1]) * math.sqrt(max(0.0, 1 - (1 - (marge + (w - marge) * i / 5) / w) ** 2))) for i in range(6)]
        m = [la + w + (lb - la - 2 * w) * i / 4 for i in (1, 2, 3)]; G.append([(s, la + x - e) for x, _ in q] + [(s, l) for l in m] + [(s, lb - x + e) for x, _ in q[::-1]]); Z.append([z + e for _, z in q] + [D + e] * 3 + [z + e for _, z in q[::-1]])
    return G, Z


def outil_ecope(c, e=0.0, fin="capot_ext"):
    """Volumes retires pour l'ecope : la rampe, jusqu'a la levre arriere, puis l'incurve de la peau derriere cette levre ; e : surepaisseur pour la cuvette."""
    a, b = ECOPE[c]["s"]; n = 18; ss = [a + x for x in (.06, .16, .30, .50, .75, 1.0, 1.4, 1.9, 2.5)] + list(np.linspace(a + 3.2, b, n)); ss = ss[2::2] if e else ss; R = [(a - .11, -.012), (a - .0464, .0113), (a - .0137, .042), (a, .085)] + [(s, _prof(c, s)) for s in ss + ([b + e] if e else [])]
    G, Z = _tapis(c, R, e); p = nappe(G, c, -.8, lambda i, j: Z[i][j], fin); r = [(b - .30, .50, .05), (b - .01, .655, .05), (b + .03, .625), (b + .10, CREUX_ECO)] + [(b + .10 + LG_ECO * u, CREUX_ECO * (1 - u) ** 2) for u in (.14, .28, .42, .56, .70, .83)] + [(b + .10 + LG_ECO, -.012)]
    G2, Z2 = _tapis(c, r, e); return p, nappe(G2, c, -.8, lambda i, j: Z2[i][j], fin)


def outil_conduit(c, e=0.0, fin="interieur_noir"):
    """Suite de la rampe sous la levre arriere : meme plancher, peint, plafond noir au dos de la levre ; e : surepaisseur."""
    b, f = ECOPE[c]["s"][1], ECOPE[c]["fond"]; ss = (b - .30, b - .005, b + .035, b + .11, b + .7, b + 1.4, f + e); y = (.72, .72, .765, .79, .79, .79, .79); G, Z = _tapis(c, [(s, _prof(c, s) - .004) for s in ss], e, .12)
    return nappe(G, c, lambda i, j: y[i] - e, lambda i, j: Z[i][j], fin, fin_bas="capot_ext" if fin == "interieur_noir" else fin)


def lames_ecopes():
    """Fond des deux ecopes : cadre mince dont on voit l'arete claire en L (JU-CO, 98wab3, video 18:41), cloison noire au-dessus, lames minces enfoncees dans la partie basse (video, vue de face 18:44)."""
    p = Piece()
    for c in (1, -1):
        s0, f = ECOPE[c]["s"][1] + .80, ECOPE[c]["fond"] - .05; h, b = bords_ecope(c, s0); L = lambda s, y: abscisse(s, y=y); yh, yb = h - 1.27, b + .50; d1 = _prof(c, s0) - .05; bande = lambda a, z, y, e_, x0, x1, fin: nappe([[(a, L(a, y) - e_), (a, L(a, y) + e_)], [(z, L(z, y) - e_), (z, L(z, y) + e_)]], c, x0, x1, fin)
        for y in (yh, yb):
            p = p + bande(s0 + .05, f, y, .025, .84, d1, "noir_satin")
        p = p + bande(s0, s0 + .05, yh, .034, .84, d1, "alu_brut")                                             # arete claire du haut
        yy = np.linspace(yh, yb, 9); p = p + nappe([[(s, L(s, y)) for y in yy] for s in (s0 + .05, f)], c, d1 - .045, d1, "noir_satin") + nappe([[(s, L(s, y)) for y in np.linspace(yh, yh - 1.15, 3)] for s in (s0, s0 + .05)], c, d1 - .062, d1 + .005, "alu_brut")      # joue interieure et le haut de son arete
        mur = lambda s, y0, y1, fin: nappe([[(q, L(q, y)) for y in np.linspace(y0, y1, 4)] for q in (s, s + .05)], c, .84, d1, fin)
        p = p + mur(s0 + .45, h - .10, yh + .03, "interieur_noir") + mur(s0 + .62, yh - .03, yb + 2.56, "noir_satin")      # cloisons : au-dessus du cadre, puis dans le haut du cadre
        for i in range(3):                                                                                       # [V] quatre lames au pas de 0,72 in, la plus basse est la barre du cadre : y -8,5 ; -9,2 ; -9,9 ; -10,6 a gauche
            p = p + bande(s0 + .72, f, yb + .72 * (i + 1), .022, .84, d1 - .05, "noir_satin")
    return p


# ------------------------------------------------------------------ decoupe et tubes d'echappement
DEC_S, DEC_Y, DEC_R = 14.2, .12, 4.33
rayon_dec = lambda a: DEC_R + .60 * np.exp(-((a - .82) / .50) ** 2)                 # [P] bord arriere haut allonge : 4,88 a 5,02 in du centre a 47 deg (N330KT, N960DH, N961PG)
# Tubulure relevee sur six images de la video (19:31 a 19:34, sortie gauche vue de l'arriere) et sur la photo officielle, recoupee avec les vues de dessus et de face.
# Tube droit : [M] ajuste sur N961PG, trois images de la video et la vue officielle de dessus : 20 degres au lieu de 28, un peu plus large et moins haut, sortie 6 cm plus en arriere (+- 3 cm : les sources ne concordent pas mieux).
# [M] Reprise : coude aminci (demi-coupe 3,3 a 3,7 in au passage de la peau, 4,4 avant), qui laisse le jour noir devant et dessous. Gauche : silhouettes de JU-CO, 98wab3, N330KT et N960DH (0,1 a 0,2 in pres) et bord de sortie sur six images de la video
# (1171,0 a 1174,0 s, 0,1 a 0,3 in pres) : le tube monte de 0,25 in vers s 18 et de 0,5 in au bout, sa bouche avance de 0,5 a 0,9 in. Droit : N961PG (0,1 in pres), hauteur et bouche inchangees.
AXE_ECH = {1: [(9.42, 16.71, -.55), (11.14, 16.09, -.27), (13.9, 15.18, .27), (15.73, 14.27, .4), (17.17, 13.83, .3), (18.79, 14.17, .25), (20.18, 15.31, .23), (21.46, 16.91, .28), (22.61, 19.02, .35), (23.71, 21.37, .37), (25.04, 24.02, .25), (26.48, 27.06, .1), (27.81, 29.74, -.06), (29.06, 32.24, -.2)], -1: [(9.42, 16.71, -.55), (10.6, 16.28, -.32), (12.5, 15.67, .15), (14.2, 14.86, .27), (15.85, 14.3, .21), (17.42, 14.2, .16), (18.95, 14.47, .12), (20.1, 15.2, .04), (21, 16.51, -.01), (21.87, 18.63, -.04), (22.84, 21.16, -.08), (23.8, 23.79, -.16), (24.76, 26.42, -.26), (25.73, 29.05, -.4), (26.69, 31.68, -.58), (27.9, 35.03, -.77)]}      # (x, s, y)
LARG_ECH, HAUT_ECH, EXPO_ECH = {1: ([0, 1, 2.5, 5, 7.5, 10, 14, 19, 26], [4.45, 4.38, 3.75, 3.78, 4.02, 4.17, 4.15, 4.1, 4.05]), -1: ([0, 1, 2.5, 5, 7.5, 10, 14, 19, 26], [4.45, 4.38, 3.8, 3.68, 3.72, 3.95, 4.02, 4, 4])}, {1: ([0, 1, 2.5, 5, 7.5, 10, 14, 19, 26], [4.45, 4.38, 3.75, 3.62, 3.49, 3.32, 3.22, 3.26, 3.44]), -1: ([0, 1, 2.5, 5, 7.5, 10, 14, 19, 26], [4.45, 4.38, 3.75, 3.63, 3.57, 3.48, 3.24, 2.98, 2.8])}, ([0, 11], [2, 2.10])      # longueur le long de l'axe : demi-largeur, demi-hauteur, exposant
COUPE_ECH = {1: [(29.36, 20.24), (28.36, 20.46), (27.58, 20.73), (27.14, 20.94), (26.49, 21.3), (25.74, 21.97), (24.95, 22.9), (24.23, 24.11), (23.72, 25.56), (23.5, 27.01), (23.54, 28.37), (23.75, 29.52), (23.9, 29.93), (23.72, 30.05), (23.5, 30.11), (22.83, 30.26)], -1: [(29.9, 22.84), (28.3, 23.54), (27.78, 23.88), (27.09, 24.23), (26.4, 24.83), (25.62, 25.7), (24.84, 26.74), (24.23, 27.86), (23.89, 28.73), (23.63, 29.94), (23.54, 31.15), (23.51, 32.36), (23.46, 32.88), (23.06, 33.08), (21.96, 33.28), (20.5, 33.38)]}      # (x, s) : coupe en creux, puis bout tronque
EP_ECH = .05


def _tube_ech(c, e, cordon=0.0):
    """Anneaux du tube, e pouces sous la surface exterieure. cordon : saillie des deux soudures longitudinales, a mi-hauteur (paroi interieure)."""
    P = np.array([(x, y, A_S - s) for x, s, y in AXE_ECH[c]]); S = souple(P, .8); L = longueur(S); out = []; n = 48; t = np.linspace(0, 2 * math.pi, n, endpoint=False); q = np.zeros(n)
    if cordon:
        w = np.array([-.030, -.014, .014, .030]); t = np.r_[t[1:n // 2], math.pi + w, t[n // 2 + 1:], 2 * math.pi + w]; q = np.r_[np.zeros(n // 2 - 1), 0, cordon, cordon, 0, np.zeros(n // 2 - 1), 0, cordon, cordon, 0]
    for i in range(len(S)):
        d = norme(S[min(i + 1, len(S) - 1)] - S[max(i - 1, 0)]); up = np.array([0, 1.0, 0]); lat = norme(np.cross(up, d)); a, b, ex = np.interp(L[i], *LARG_ECH[c]) - e, np.interp(L[i], *HAUT_ECH[c]) - e, 2 / np.interp(L[i], *EXPO_ECH)
        out.append([S[i] + lat * (a - k) * np.sign(math.cos(u)) * abs(math.cos(u)) ** ex + up * b * np.sign(math.sin(u)) * abs(math.sin(u)) ** ex for u, k in zip(t, q)])
    out = [np.array(q) * [c, 1, 1] for q in out]
    return out


def echappement(c=1):
    """Tube d'echappement : paroi mince polie, coude vers l'arriere, sortie coupee en creux et tronquee au bout, soudures des deux demi-coquilles a l'interieur."""
    KW = dict(souder=0); ext = _tube_ech(c, 0); inn = _tube_ech(c, EP_ECH, .020)
    d = norme(inn[0].mean(0) - inn[2].mean(0)); inn[0] = inn[0] + d * .4
    o = objet(loft(ext, "echappement", bouts=(True, True), lg=60), "ECHAPPEMENT", **KW); i = objet(loft(inn, "echappement_int", bouts=(True, True), lg=60), "dedans", **KW)
    K_ = COUPE_ECH[c]; cut = K_ + [(K_[-1][0], 44), (44, 44), (44, K_[0][1])]
    k = objet(extrusion([(x * c, -(A_S - s)) for x, s in cut], -8, 8, fin="echappement").T(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])), "coupe", **KW)
    booleen(o, [i, k]); jette(i, k); nettoie(o, .3, lisse=40)
    return o


def bride_echappement(c=1):
    """Contre-bride et vis de fixation du tube sur le conduit du moteur ; rang de rivets du tube juste au-dessus."""
    M = repere(pe(c * K.X_PORT, K.Y_PORT, K.E_PORT), (c, 0, 0), (0, 0, -1))
    p = extrusion(cercle(0, 0, 5.18, 60), .01, .17, [cercle(0, 0, 4.40, 60)[::-1]], "inox").T(M)
    E = _tube_ech(c, 0)[1]; m = E.mean(0); p = p + somme([rivet(.075, "echappement").T(repere(q, norme(q - m))) for q in E[::2]])
    return p + aux(ecrou(.19, tige_=.10), [polaire(4.86, 15 + 30 * i) for i in range(12)], .17).T(M)


# ------------------------------------------------------------------ levre de la prise d'air
def _anneau(P, ang, y0):
    """Points d'un contour etoile autour de (0, y0), aux angles donnes."""
    D = np.vstack([P, P[:1]]); a = np.unwrap(np.arctan2(D[:, 1] - y0, D[:, 0])); r = np.hypot(D[:, 0], D[:, 1] - y0); i = np.argsort(a); r = np.interp(np.mod(ang - a[0], 2 * math.pi) + a[0], a[i], r[i]); return np.stack([r * np.cos(ang), y0 + r * np.sin(ang)], 1)


def _bez(P, n, serre=1.35):
    t = np.linspace(0, 1, n)[:, None, None] ** serre; return (1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t ** 2 * (1 - t) * P[2] + t ** 3 * P[3]


Y_BOUCHE = -16.05


def coupes_levre(f=3, next_=12, nint=15):
    """Anneaux 3D de la levre : du joint arriere au nez, puis du nez a la bague interieure."""
    S1 = S_LEVRE; J = _boucle(bas(S1, f)); ang = np.arctan2(J[:, 1] - Y_BOUCHE, J[:, 0]); N = _anneau(K.contour_prise(K.CRETE, 720), ang, Y_BOUCHE); B = _anneau(K.contour_prise(K.BAGUE, 720), ang, Y_BOUCHE)
    z = lambda P, s: np.c_[P, np.full(len(P), A_S - s)]; pente = (_boucle(bas(S1 + .5, f)) - J) / .5; dehors = J - N; L = K.LEVRE["s1"] - K.LEVRE["s0"]
    ext = _bez([z(N, K.LEVRE["s0"]), z(N + dehors * .42, K.LEVRE["s0"]), z(J - pente * .42 * L, S1 - .42 * L), z(J, S1)], next_)
    E = _anneau(K.contour_prise(K.NEZ, 720), ang, Y_BOUCHE); h = np.linalg.norm(E - N, axis=1, keepdims=True); q = .62             # le nez passe par le bord mesure de l'ouverture
    inn = _bez([z(N, K.LEVRE["s0"]), z(N + (E - N) * (1.25 + .08 / h), K.LEVRE["s0"]), z(B - (B - E) * q, K.S_BAGUE - q * (K.S_BAGUE - K.S_NEZ)), z(B, K.S_BAGUE)], nint)
    return list(ext[::-1]) + list(inn[1:]), J


def levre():
    """Levre de la prise d'air : anneau poli d'une seule piece, degivre par les gaz d'echappement, avec son retour interieur et son cadre arriere."""
    f = "levre_polie"; L, C = coupes_levre(); p = loft(L, f, lg=30); y0 = Y_BOUCHE; n = len(C); B = L[-1]
    nez = min(range(len(L)), key=lambda i: L[i][0, 2] * -1); p.angle = 60.0; fin = next(i for i in range(nez, len(L)) if A_S - L[i][0, 2] > K.S_NEZ + .06)
    for k in range(fin * n, (len(L) - 1) * n):                                             # derriere le nez, le retour ne reflete plus que l'interieur sombre
        p.m[k] = "levre_interieure"
    g = B[:, :2] + (C - B[:, :2]) * .06; h = C + (B[:, :2] - C) * .06                          # cadre arriere du caisson degivre
    p = p + loft([np.c_[g, np.full(n, A_S - K.S_BAGUE + .06)], np.c_[h, np.full(n, A_S - S_LEVRE + .06)]], "inox", lg=30)
    ll = longueur(np.vstack([C, C[:1]])); k = 90                                          # vis de fixation sur le pourtour, au pas de 0,62 in [V] (video, 18:17 : 0,60 a 0,69)
    for i in range(k):
        u = (i + .5) / k * ll[-1]; q = np.array([np.interp(u, ll, np.r_[C[:, j], C[0, j]]) for j in (0, 1)]); a = np.array([np.interp((u + .1) % ll[-1], ll, np.r_[C[:, j], C[0, j]]) for j in (0, 1)]) - q; m = norme((a[1], -a[0])); m = m if m @ (q - [0, y0]) > 0 else -m
        p = p + revolution([(0, .13), (.012, .122), (.010, .05), (-.004, 0)], 8, "visserie").T(repere((*(q - m * .10), A_S - S_LEVRE + .30), (*m, .33)))
    Z = np.array(L[nez:])[:, :, 2]; Q = np.array(L[nez:]); z = A_S - K.S_BAGUE + .25; R = np.array([[np.interp(-z, -Z[:, j], Q[:, j, i]) for i in (0, 1)] for j in range(n)]); R1 = np.array([[np.interp(-(z + .2), -Z[:, j], Q[:, j, i]) for i in (0, 1)] for j in range(n)])
    lr = longueur(np.vstack([R, R[:1]])); m = 76                                                 # une rangee de rivets affleurants devant la bague
    for i in range(m):
        u = (i + .5) / m * lr[-1]; q, q1 = (np.array([np.interp(u, lr, np.r_[X[:, j], X[0, j]]) for j in (0, 1)]) for X in (R, R1)); a = np.array([np.interp((u + .1) % lr[-1], lr, np.r_[R[:, j], R[0, j]]) for j in (0, 1)]) - q
        t = norme(np.array([*(q1 - q), .2])); nn = norme(np.cross(np.array([*a, 0]), t)); nn = nn if nn[:2] @ (np.array([0, y0]) - q) > 0 else -nn
        p = p + revolution([(-.012, .125), (.006, .122), (.006, .098), (.000, .090), (.004, .0)], 10, "levre_interieure").T(repere((*q, z), nn))
    return p


def _paroi_col(x, s, haute):
    """Hauteur de la peau en x, dans le creux : dessous du fuseau (haute) ou dessus du menton."""
    Q = haut(s, 3) if haute else bas(s, 3); i = int(np.argmax(Q[:, 0])); Q = Q[i:][::-1] if haute else Q[:i + 1]; return float(np.interp(x, Q[:, 0], Q[:, 1]))


X_COL = 5.95                                                                    # [V] [P] le poli va jusqu'a la couture rivetee, a 0,53 a 0,60 de la demi-largeur de la levre (18:16 a 18:26) ; F-HAHF de profil : la pointe arriere du poli est vers s 8, la ou passe le creux a cette largeur ; au dela, flancs peints


def col_prise():
    """Tole polie du creux entre le cone et la levre, couvre-joint central ; a chaque bout, bande de recouvrement et ses rivets ; flancs peints au dela."""
    f = "tole_polie"; n1, n2 = 14, 8; memo = {}

    def rail(x):
        k = round(float(x), 4); s0 = float(s_bord(x, -10.2)) + R_BORD - .10; x = abs(float(x))
        if k not in memo:
            sa = S0 + .047 * x * x; H = [s0 + (sa - s0) * math.sin(math.pi / 2 * i / n1) for i in range(n1)]; B = [sa - (sa - S_LEVRE - .02) * (1 - math.cos(math.pi / 2 * i / n2)) for i in range(1, n2 + 1)]
            memo[k] = [(_paroi_col(x, s, True), s) for s in H] + [(float(_ym(x)), sa)] + [(_paroi_col(x, s, False), s) for s in B]
        return [(y, A_S - s) for y, s in memo[k]]

    def bande(xs, d0, d1, j0=0, j1=None, fin=f):
        G = np.array([[(x, *q) for q in rail(x)] for x in xs]); X = lambda e: np.array([[(x, *q) for q in rail(x)] for x in np.asarray(xs) + e]); du = X(.05) - X(-.05); dv = np.gradient(G, axis=1); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        N = N if N[len(xs) // 2, 3, 1] < 0 else -N; j1 = G.shape[1] if j1 is None else j1; A, B = (G + N * d1)[:, j0:j1], (G + N * d0)[:, j0:j1]; m, n = A.shape[:2]; o = m * n; V = np.vstack([A.reshape(-1, 3), B.reshape(-1, 3)]); F, U = [], []
        lu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(1))]; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=1), axis=2).mean(0))]
        for i in range(m - 1):
            for j in range(n - 1):
                q = (i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1); F.append(q); U.append([(lu[a // n], lv[a % n]) for a in q])
        bord = [(i, 0) for i in range(m)] + [(m - 1, j) for j in range(1, n)] + [(i, n - 1) for i in range(m - 2, -1, -1)] + [(0, j) for j in range(n - 2, 0, -1)]; arc = 0.0
        for k in range(len(bord)):
            a, b = bord[k], bord[(k + 1) % len(bord)]; ia, ib = a[0] * n + a[1], b[0] * n + b[1]; l = float(np.linalg.norm(V[ia] - V[ib])); F.append((ib, ia, ia + o, ib + o)); U.append([(600 + arc + l, 0), (600 + arc, 0), (600 + arc, d1 - d0), (600 + arc + l, d1 - d0)]); arc += l
        c = V[:o].mean(0); q = Piece().ajoute(V, F, U, fin); e = V[F[0][1]] - V[F[0][0]]; g = V[F[0][3]] - V[F[0][0]]
        if np.cross(e, g) @ N[0, j0] < 0:
            q.f = [t[::-1] for t in q.f]; q.uv = [t[::-1] for t in q.uv]
        return q, G, N
    p, G, N = bande(np.linspace(-X_COL, X_COL, 41), -.03, .012); p = p + bande(np.linspace(-.21, .21, 3), .0, .040)[0] + bande(np.linspace(-.035, .035, 3), .035, .062)[0]
    for c in (-1, 1):
        q, G, N = bande(np.linspace(c * (X_COL - .46), c * (X_COL + .02), 5), -.03, .026); p = p + q; L = longueur(G[2]); u = np.linspace(.55, L[-1] - .45, 7)      # recouvrement large d'un demi-pouce, rivets plats au milieu
        for l in u:
            a, b = (np.array([np.interp(l, L, W[2][:, i]) for i in (0, 1, 2)]) for W in (G, N)); p = p + revolution([(-.01, .085), (.006, .082), (.016, .060), (.018, 0)], 12, "tole_polie", seuil=40).T(repere(a + norme(b) * .026, b))
    p.angle = 50.0; return p


NACA = (40.4, -18.51, 7.67, 2.13, 1.15)                                                                    # a gauche seulement : N961PG, N4MD et D-FBNV n'en ont pas a droite ; [P] reprise sur 98wab3 (160 px/in) et N330KT, d'accord a 0,2 in : pointe s 40,4, bouche s 47,6 a 48,05, large de 2,13
PLATINE = ([(39.50, -18.68), (39.55, -18.42), (39.72, -18.25), (40.05, -18.16), (41.2, -18.08), (43.05, -17.86), (44.4, -17.63), (45.4, -17.31), (46.4, -17.09), (47.35, -16.95), (48.60, -16.90), (48.84, -16.95), (48.93, -17.08)],
           [(48.93, -17.08), (49.06, -18.0), (49.22, -19.05), (49.29, -19.60), (49.24, -19.79), (49.08, -19.86)], [(49.08, -19.86), (48.45, -19.89), (47.35, -19.92), (46.45, -19.88), (45.5, -19.74), (43.7, -19.53), (42.4, -19.36), (40.4, -19.14), (39.85, -19.04), (39.60, -18.90), (39.50, -18.68)])      # [P] contour (s, y) de la platine rapportee : dessus, bout arriere, dessous ; moyenne de 98wab3 et N330KT. Aucune vis visible dessus.


# ------------------------------------------------------------------ lignes de separation des panneaux
yd = lambda s: -5.71 - (s - 32.0) * .0272                                                                  # bas des portes, sur quatre photos calees a 0,1 in pres
yj = lambda s: 2.45 - .030 * (s - 31.5)                                                                     # joint horizontal du capot avant, derriere l'echappement ; devant, il suit l'axe
JEU = .028; X_BANDE = 3.35; X_CHARN = 3.55; OUVERTURE_PORTE = 86.0                                          # [V] ouverture calee sur le bord avant et le coin bas de la porte, six images : 86,2 deg, a 1 deg pres
S_BIAIS, K_BIAIS = 32.67, .0565                                                                           # joint avant : plan de biais, 2,4 in plus en arriere a droite qu'a gauche (N961PG et F-HAHF a droite, trois avions a gauche, vue de dessus)
sx = lambda x: S_BIAIS - K_BIAIS * x                                                                       # station du joint avant a l'abscisse x (> 0 a gauche)
sar = lambda y: np.maximum(69.40, 69.65 + .039 * np.asarray(y, float))                                     # joint arriere, incline de 2,2 deg : +0,65 in en haut (quatre photos)


@lru_cache(None)
def _profil_joint():
    d, L = _coupe(32.7); return np.maximum.accumulate(-d[:, 1]), d[:, 0], L, d[:, 1]


def sj(y, c=1):
    """Station du joint avant a la hauteur y, cote c."""
    h, x, _, _ = _profil_joint(); return float(sx(c * np.interp(-y, h, x)))


def sl(l, c=1):
    """Station du joint avant a la longueur curviligne l depuis le sommet."""
    _, x, L, _ = _profil_joint(); return sx(c * np.interp(l, L, x))


def sarl(l):
    """Station du joint arriere a la longueur curviligne l."""
    d, L = _coupe(69.8); return sar(np.interp(l, L, d[:, 1]))


def _prisme(poly, x0, x1, fin=EXT):
    """Prisme de profil (s, y) entre deux plans x."""
    return extrusion([(-(A_S - s), y) for s, y in poly], x0, x1, fin=fin).T(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.0]]))


def _biais(poly, x0, x1, fin=EXT):
    """Prisme dont le profil (s, y) change lineairement de x0 a x1 : poly(x) rend le contour, toujours avec les memes points."""
    P0, P1 = poly(x0), poly(x1); p = _prisme(P0, x0, x1, fin); s = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip([(-(A_S - q[0]), q[1]) for q in P0], [(-(A_S - q[0]), q[1]) for q in P0[1:] + P0[:1]])); n = len(P0)
    for k, (x, P) in enumerate(((x1, P1), (x0, P0))):
        for i, (s_, y) in enumerate(P[::-1] if s < 0 else P):
            p.v[k * n + i] = (x, y, A_S - s_)
    return p


def _deux_cotes(G, D, B=60.0, e=.002, fin=EXT):
    """Prisme de profil G (s, y) a gauche (x > 0) et D a droite, de meme nombre de points."""
    g = _prisme(G, 0, 1, fin); n = len(G); P = [(-(A_S - q[0]), q[1]) for q in G]; r = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) < 0; G, D = (G[::-1], D[::-1]) if r else (G, D)
    V = [(x, y, A_S - s) for x, Q in ((B, G), (e, G), (-e, D), (-B, D)) for s, y in Q]; F, U, M = [], [], []
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    for k, Q in ((0, G), (3, D)):
        X = [(-(A_S - s), y) for s, y in Q]
        for t in tessellate_polygon([[Vector((a, b, 0)) for a, b in X]]):
            a, b, c = t; q = (X[b][0] - X[a][0]) * (X[c][1] - X[a][1]) - (X[b][1] - X[a][1]) * (X[c][0] - X[a][0])
            if abs(q) < 1e-12: continue
            if (q < 0) != (k == 3): b, c = c, b
            F.append((k * n + a, k * n + b, k * n + c)); U.append([X[i] for i in (a, b, c)]); M.append(fin)
    X = [(-(A_S - s), y) for s, y in G]; h = (B, e, -e, -B)
    for k in range(3):
        arc, dec = 0.0, 4000.0 + 1000 * k
        for i in range(n):
            j = (i + 1) % n; l = math.dist(X[i], X[j])
            if arc > 9.0: arc = 0.0; dec += 30.0
            F.append((k * n + i, (k + 1) * n + i, (k + 1) * n + j, k * n + j)); U.append([(dec + arc, h[k]), (dec + arc, h[k + 1]), (dec + arc + l, h[k + 1]), (dec + arc + l, h[k])]); M.append(fin); arc += l
    return Piece().ajoute(np.array(V), F, U, M)


GPU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gpu_trou.json")      # contour (x, y, a) de la trappe de prise de parc, donne par le fuselage ; absent : capot seul, ferme a cet endroit


def outil_gpu():
    """Volume qui perce la peau a la place de la trappe de prise de parc, suivant la normale moyenne de la peau."""
    Q = np.array(json.load(open(GPU)), float); c = Q.mean(0); d = np.roll(Q, -1, 0) - Q; n = norme(np.cross(Q - c, d).sum(0)); n = n if n[0] > 0 else -n
    e = 1 if np.dot(np.cross(Q - c, d).sum(0), n) > 0 else -1; Q = Q[::e]; return loft([Q - .9 * n, Q + .6 * n], EXT, bouts=(True, True), lg=60)


def panneaux():
    """Tous les panneaux composites, obtenus en decoupant une coque epaisse unique. Rend un dictionnaire d'objets."""
    import bpy
    KW = dict(souder=1e-4); coque = objet(exterieur(), "COQUE", **KW); creux = [objet(q, "creux%d" % i, **KW) for i, q in enumerate(interieurs())]
    elargi = [objet(q, "e", **KW) for c in (1, -1) for q in outil_ecope(c, .13, INT)] + [objet(outil_conduit(c, .10, INT), "f", **KW) for c in (1, -1)] + [objet(naca(1, *NACA, fin=INT, bout=INT, e=.10), "n", **KW), objet(socle_ouverture(), "s", **KW)]
    booleen(creux[0], elargi[:4]); booleen(creux[2], elargi); jette(*elargi)
    T = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.0]]); trous = []
    for c in (1, -1):
        trous += [objet(q, "ecope", **KW) for q in outil_ecope(c)] + [objet(outil_conduit(c), "conduit", **KW)]
        trous.append(objet(extrusion([(-(A_S - DEC_S) + float(rayon_dec(a)) * math.cos(a), DEC_Y + float(rayon_dec(a)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)], *((8, 30) if c > 0 else (-30, -8)), fin=EXT).T(T), "decoupe", **KW))
    # petite entree NACA gauche ; ventre : puits du train, ouies, sorties du separateur, goulotte, joints longitudinaux
    trous += [objet(naca(1, *NACA), "naca", **KW)] + [objet(q, "ventre", **KW) for q in outils_ventre()]
    trous += [objet(outil_gpu(), "gpu", **KW)] if os.path.exists(GPU) else []
    booleen(coque, creux + trous); jette(*(creux + trous)); out = {}
    B, J = 60.0, JEU; ya = yj(DEC_S); ar = lambda y, j: float(sar(y)) + j; zb = yd(69.4)
    porte = lambda x: [(sx(x) + J, yd(sx(x)) + J), (ar(zb, -J), zb + J), (ar(B, -J), B), (sx(x) + J, B)]
    av_inf = lambda c: [(-5, -J), (DEC_S, -J), (DEC_S, ya - J), (sj(2.45, c) - J, yj(sj(2.45, c)) - J)] + [(sj(y, c) - J, y) for y in (-2.0, -5.0, -8.0, -10.0)] + flanc_joint(-J, c) + [(-5, -B)]      # le decrochement tombe dans la decoupe d'echappement
    def inf(c):
        s = sj(yd(32), c); return [(s + J, yd(s) - J), (ar(-9, -J), zb - J), (ar(-9, -J), -B)] + flanc_joint(J, c)[::-1] + [(sj(y, c) + J, y) for y in (-10.0, -8.0)]
    P = dict(CAPOT_AV_SUP=_biais(lambda x: [(-5, J), (DEC_S, J), (DEC_S, ya + J), (sx(x) - J, yj(sx(x)) + J), (sx(x) - J, B), (-5, B)], -B, B), CAPOT_AV_INF=_deux_cotes(av_inf(1), av_inf(-1)), PORTE_G=_biais(porte, X_BANDE + J, B), PORTE_D=_biais(porte, -B, -X_BANDE - J),
             BANDE_CENTRALE=_biais(lambda x: [(sx(x) + J, 0), (ar(0, -J), 0), (ar(B, -J), B), (sx(x) + J, B)], -X_BANDE + J, X_BANDE - J), CAPOT_INF=_deux_cotes(inf(1), inf(-1)),
             VIROLE_AR=_prisme([(ar(-9, J), -B), (80, -B), (80, B), (ar(B, J), B), (ar(-6.41, J), -6.41)], -B, B))
    for nom, q in P.items():
        o = coque.copy(); o.data = coque.data.copy(); o.name = nom; bpy.context.scene.collection.objects.link(o); k = objet(q, "k", **KW)
        if nom in ("CAPOT_AV_INF", "CAPOT_INF"):                                                       # sous le ventre, le joint avant s'avance vers l'arriere en arc
            a = objet(devant_joint(-JEU if nom == "CAPOT_AV_INF" else JEU), "a", **KW); booleen(k, [a], "UNION" if nom == "CAPOT_AV_INF" else "DIFFERENCE"); jette(a)
        booleen(o, [k], "INTERSECT"); jette(k); nettoie(o, .25, lisse=30); out[nom] = o
    jette(coque)
    return out


T_NACA = np.r_[0, .02, np.linspace(.08, 1, 18)]; _larg_naca = _pchip([0, .02, .08, .15, .3, .45, .6, .75, .9, 1], [.02, .06, .10, .14, .245, .41, .61, .82, .96, 1.0])      # stations et loi de largeur de l'entree NACA

BIAIS = .25                                                                                                # la bouche est en biais : son milieu tombe 0,25 in avant NACA[0] + NACA[2], d'ou part la boite a air du radiateur


def naca(c, s0, y0, lg, larg, prof, fin=EXT, bout="interieur_noir", e=0.0):
    """Petite entree NACA : rampe et bouche ; e : surepaisseur pour la cuvette interieure."""
    t = T_NACA; w = _larg_naca(t) * larg / 2 + e; G = []
    for a, b in zip(t, w):
        s = s0 + (lg - BIAIS) * a + (e if a == 1 else 0) - (e if a == 0 else 0); l0 = abscisse(s, y=y0 - .25 * (1 - a * a)); G.append([(s + .21 * b * k * a ** 3, l0 + b * k) for k in (-1, -.5, 0, .5, 1)])      # l'axe remonte de 0,25 in vers l'arriere, la bouche est un peu en biais
    return nappe(G, c, -.5, lambda i, j: .02 + e + prof * t[i] ** 1.25, fin, fin_bout=bout)


def platine_naca(c=1):
    """Platine mince rapportee autour de l'entree NACA : pourtour chanfreine, bord d'ouverture arrondi, face un peu au-dessus de la peau."""
    s0, y0, lg, larg, _ = NACA; bord = lambda k: np.array([(s0 + (lg - BIAIS) * a + .21 * w * k * a ** 3, abscisse(s0 + (lg - BIAIS) * a, y=y0 - .25 * (1 - a * a)) + w * k) for a, w in zip(T_NACA, _larg_naca(T_NACA) * larg / 2)]); h, d = bord(-1), bord(1)

    def r(P, n, serre=.6):                                                                      # courbe lisse par les points releves, plus fine pres des bouts
        P = np.array(P, float); L = longueur(P); u = np.linspace(0, 1, n); u = L[-1] * (u * (1 - serre) + serre * (.5 - .5 * np.cos(math.pi * u))); return np.c_[_pchip(L, P[:, 0])(u), _pchip(L, P[:, 1])(u)]
    O = np.vstack([np.array([(s, abscisse(s, y=y)) for s, y in r(P, n, k)])[:-1] for P, n, k in zip(PLATINE, (36, 11, 36), (.75, .5, .75))]); k = len(T_NACA); q = np.linspace(0, 1, 36); q = q * .25 + .75 * (.5 - .5 * np.cos(math.pi * q)); lisse_ = lambda P: np.c_[np.interp(q, T_NACA, P[:, 0]), np.interp(q, T_NACA, P[:, 1])]
    I = np.vstack([lisse_(h)[:-1], np.linspace(h[-1], d[-1], 11)[:-1], lisse_(d)[::-1][:-1]])

    def rentre_(P, e):
        q = np.roll(P, -1, 0) - np.roll(P, 1, 0); m = np.c_[q[:, 1], -q[:, 0]] / np.linalg.norm(q, axis=1)[:, None]; m = m if ((P.mean(0) - P) * m).sum() > 0 else -m; return P + m * e
    A, B = rentre_(O, .11), rentre_(I, -.05); G = [(O, .02), (O, -.012), (A, -.045), (A * .67 + B * .33, -.047), (A * .33 + B * .67, -.047), (B, -.045), (I, -.028), (I, .006)]; n = len(O); V = [pt(s, l, c, z) for P, z in G for s, l in P]
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(G) - 1) for j in range(n)]; U = [[(G[k // n][0][k % n][1] + 40, G[k // n][0][k % n][0] + 60) for k in f] for f in F]
    p = Piece().ajoute(V, F, U, EXT); p.angle = 30.0; return p


# ------------------------------------------------------------------ ventre : ouverture du train avant, joints, ouies, sorties du separateur, goulotte
# Repere du ventre : (|x|, s, d), d = hauteur au-dessus de la face exterieure de la peau, vers l'interieur ; sur_ventre() passe au repere commun.
# Releve sur la photo de face 3l95vt (N964AR, 2024) et ses agrandissements, camera recalee ; recoupe avec les vues de cote de D-FBNV, N4MD, N961PG et la photo en vol.
OUIES = ((-49.9, -52.3, 11.9), (-54.5, -57.0, 12.1), (-59.1, -61.7, 12.3)); XI_OUIE = 7.7                    # (bord avant, levre arriere, bord exterieur) ; pas de 4,65 in
SORTIE_X, SORTIE_A, SORTIE_R = 11.4, -68.35, 2.42                                                            # trou rond affleurant, un de chaque cote
_jt = {1: _pchip([-6, -3, 0, 3, 6, 10, 12, 14, 16, 18, 20, 22, 24, 26, 27, 28, 30], [34.97, 35.26, 35.35, 35.26, 34.97, 34.32, 33.70, 32.87, 32.22, 32.02, 31.92, 31.84, 31.74, 31.65, 31.61, 31.58, 31.55]),
       -1: _pchip([-6, -3, 0, 3, 6, 10, 12, 14, 16, 18, 20, 24, 28, 30], [34.97, 35.26, 35.35, 35.26, 34.97, 34.34, 34.08, 33.94, 33.87, 33.84, 33.83, 33.82, 33.81, 33.80])}      # joint avant : station selon la longueur d'arc comptee depuis l'axe du ventre (voir ligne_joint)
T_COIN = 16.5                                                                                               # la ou la peau passe a 45 deg : coupe en plan sous le ventre, coupe de profil sur le flanc
_jl = _pchip([36.5, 39.0, 45.0, 52.6, 60.0, 68.4, 77.3], [12.1, 12.3, 12.75, 13.2, 13.7, 14.1, 14.25])
joint_long = lambda a: float(_jl(-a))                                                                       # joints longitudinaux (|x|)
QUARTS = (-46.9, -54.7, -62.7, -71.0)                                                                        # vis quart de tour le long des joints longitudinaux [P] (F-HAHF et N330KT, a 0,4 in pres)
VIS_SORTIE = ((9.3, -66.2), (9.2, -70.7), (13.4, -65.5), (13.6, -70.6))
VIS_GOULOTTE = ((11.62, -44.3), (11.92, -45.3), (12.02, -46.4), (8.58, -46.9), (8.74, -48.2), (9.02, -49.28))


@lru_cache(None)
def _bas_ventre(s):
    """Dessous de la peau a la station s : |x| croissant, hauteur, longueur curviligne depuis le sommet."""
    d, L = _coupe(min(s, S_FIN)); i = len(d) - 1
    while i and d[i - 1, 0] > d[i, 0] + 1e-9:
        i -= 1
    return d[i:, 0][::-1], d[i:, 1][::-1], L[i:][::-1]


def y_bas(x, s):
    X, Y, _ = _bas_ventre(round(float(s), 3)); return float(np.interp(abs(x), X, Y))


def l_bas(x, s):
    X, _, L = _bas_ventre(round(float(s), 3)); return float(np.interp(abs(x), X, L))


@lru_cache(None)
def ligne_joint(c=1):
    """Joint avant du capot inferieur, cote c : colonnes t (arc depuis l'axe du ventre), s, |x|, y. Arc doux sous le ventre (photo de face 3l95vt), vertical sur le flanc (photos de cote), ou il rejoint a y = -12 le joint de biais sj."""
    s1 = sj(-12.0, c); te = float(_coupe(s1)[1][-1] - abscisse(s1, y=-12.0)); G = []
    for t in np.r_[np.arange(0, T_COIN - .4, .75), T_COIN, np.arange(T_COIN + .75, te - .4, .75), te]:
        s = s1 if t == te else float(_jt[c](t)); d, L = _coupe(s); G.append((t, s, *(float(np.interp(L[-1] - t, L, d[:, i])) for i in (0, 1))))
    return np.array(G)


def joint_av(x, c=1):
    """Station du joint avant sous le ventre, a l'abscisse |x|."""
    G = ligne_joint(c); G = G[G[:, 0] <= T_COIN]; return float(np.interp(abs(x), G[:, 2], G[:, 1]))


def joint_fl(y, c=1):
    """Station du joint avant sur le flanc, a la hauteur y."""
    G = ligne_joint(c); G = G[G[:, 0] >= T_COIN]; return float(np.interp(y, G[:, 3], G[:, 1])) if y < -12.0 else sj(y, c)


def flanc_joint(j, c=1, n=22):
    """Profil (s + j, y) du joint sur le flanc, de y = -12 jusque sous le ventre ; toujours n + 1 points."""
    G = ligne_joint(c); G = G[G[:, 0] >= T_COIN]; y0 = float(G[0, 3]); return [(float(np.interp(y, G[:, 3], G[:, 1])) + j, float(y)) for y in np.linspace(-12.0, y0, n)] + [(float(G[0, 1]) + j, -60.0)]


def sur_ventre(p, c=1):
    """Pose sur le ventre une piece dessinee en (|x|, s, d)."""
    q = Piece(); q.v = np.array([(c * x, y_bas(x, s) + d, A_S - s) for x, s, d in p.v]).reshape(-1, 3); q.f = p.f if c > 0 else [f[::-1] for f in p.f]; q.uv = p.uv if c > 0 else [u[::-1] for u in p.uv]; q.m = p.m; return q


def tole(A, B, fin, fin_dedans=None, fin_chant=None, ferme=False, dec=0.0, pli=None):
    """Tole fermee entre deux grilles de points de meme taille : A dehors, B dedans ; ferme : chaque file se referme sur elle-meme. pli : colonne qui reste droite dans l'image, pour qu'une arete vive y suive les pixels au lieu de les couper en biais."""
    A, B = np.asarray(A, float), np.asarray(B, float); m, n = A.shape[:2]; o = m * n; V = np.vstack([A.reshape(-1, 3), B.reshape(-1, 3)]); F, U, M = [], [], []; nj = n if ferme else n - 1
    R = np.concatenate([A, A[:, :1]], 1); u = np.zeros((m, n + 1)); u[:, 1:] = np.cumsum(np.linalg.norm(np.diff(R, axis=1), axis=2), 1); v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(1))]
    if pli is not None: u = u - u[:, [pli]] + u[-1, pli]
    for i in range(m - 1):
        for j in range(nj):
            k = (j + 1) % n; q = (i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j); w = [(u[i, j] + dec, v[i]), (u[i, j + 1] + dec, v[i]), (u[i + 1, j + 1] + dec, v[i + 1]), (u[i + 1, j] + dec, v[i + 1])]
            F.append(q); U.append(w); M.append(fin); F.append(tuple(a + o for a in q[::-1])); U.append([(x + 200, y) for x, y in w[::-1]]); M.append(fin_dedans or fin)
    if ferme:
        bords = [[(i, j) for j in range(n)] + [(i, 0)] for i in (0, m - 1)]
    else:
        bords = [[(0, j) for j in range(n)] + [(i, n - 1) for i in range(1, m)] + [(m - 1, j) for j in range(n - 2, -1, -1)] + [(i, 0) for i in range(m - 2, -1, -1)]]
    for t, bord in enumerate(bords):
        arc, d_ = 0.0, dec + 500.0 + 200 * t
        for (ia, ja), (ib, jb) in zip(bord[:-1], bord[1:]):
            a, b = ia * n + ja, ib * n + jb; l = float(np.linalg.norm(V[a] - V[b])); h = float(np.linalg.norm(V[a] - V[a + o]))
            if arc > 9:
                arc = 0.0; d_ += 30
            F.append((a, a + o, b + o, b)); U.append([(d_ + arc, 0), (d_ + arc, h), (d_ + arc + l, h), (d_ + arc + l, 0)]); M.append(fin_chant or fin); arc += l
    return Piece().ajoute(V, F, U, M)


def _echancrures():
    """Stations (s, retrait) des flancs de l'ouverture : 0,2 in de jeu devant les noeuds des charnieres des trappes, qui affleurent la peau ; la premiere part du coin avant."""
    A = lambda f: A_S - KT.A_AVANT + f * (KT.A_AVANT - KT.A_ARRIERE); (a, b), (c, d) = ([A(f) for f in h] for h in KT.CHARNIERES[:2]); return [(a - 1, .21), (b + .10, .21), (b + .26, 0), (c - .26, 0), (c - .10, .20), ((c + d) / 2, .20), (d + .10, .20), (d + .26, 0)]


def contour_puits(e=0.0, sf=75.2):
    """Contour (x, s) de l'ouverture du train avant, elargi de e : bord avant droit, coins avant arrondis, flancs a KT.paroi_puits, echancres devant les charnieres."""
    s0, r = A_S - KT.A_AVANT - .06, .20; N = _echancrures(); w = lambda s: float(KT.paroi_puits(A_S - s)) + float(np.interp(s, *zip(*N))); x0 = w(s0 + r) - r; av = np.linspace(-x0, x0, 11)
    fl = [s for s, _ in N[1:]]; fl = sorted(fl + [s for s in np.arange(s0 + r + 1.2, sf - .6, 1.5) if min(abs(s - t) for t in fl) > .35] + [sf])
    arc = lambda a0, a1, c: [(c * x0 + r * math.cos(t), s0 + r + r * math.sin(t)) for t in np.radians(np.linspace(a0, a1, 6))]
    P = arc(180, 270, -1) + [(x, s0) for x in av[1:-1]] + arc(270, 360, 1) + [(w(s), s) for s in fl] + [(x, sf) for x in np.linspace(w(sf), -w(sf), 11)[1:-1]] + [(-w(s), s) for s in fl[::-1]]
    return rentre(P, -e) if e else P


def _pile(contours, fin):
    """Volume ferme qui passe par des contours (x, s) superposes ; chaque niveau : (contour, d) si d est une hauteur sur la peau, (contour, None, y) pour un plan."""
    G = [np.array([(x, y_bas(x, s) + q[1] if q[1] is not None else q[2], A_S - s) for x, s in q[0]]) for q in contours]; p = loft(G, fin, bouts=(True, True), lg=60)
    C = np.array(contours[-1][0]); n = len(C); d = np.roll(C, -1, 0) - C; l = np.hypot(*d.T); av = np.roll(d, 1, 0); tourne = np.abs(np.arctan2(av[:, 0] * d[:, 1] - av[:, 1] * d[:, 0], (av * d).sum(1))); arc = k = 0.0      # chants : longueur le long du bord et hauteur vraie, une bande par flanc ; les faces fondues apres la coupe gardent un depliage juste
    for j in range(n):
        if tourne[j] > math.radians(15):
            arc = 0.0; k += 1
        for i in range(len(G) - 1):
            p.uv[i * n + j] = [(5000 + 60 * k + arc + e, float(G[q][t % n][1])) for e, q, t in ((0, i, j), (l[j], i, j + 1), (l[j], i + 1, j + 1), (0, i + 1, j))]
        arc += float(l[j])
    return p


def outil_puits():
    """Ouverture : l'arete exterieure est cassee de 0,03 ; le chant garde la peinture du ventre."""
    C, E = contour_puits(), contour_puits(.07); return _pile([(E, None, -30.0), (E, -.05), (C, .04), (C, None, -17.5)], EXT)


def socle_ouverture():
    """Surepaisseur de peau autour de l'ouverture : le bord replie fait 0,28 in de haut, peau comprise, sur 0,10 de large."""
    C = contour_puits(.10, 75.0); return _pile([(C, -.4), (C, .28)], INT)


Q_PLAN = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]])                              # contour (x, s) -> repere commun, extrusion suivant y


def _perce(contour, c=1, fin=EXT):
    return extrusion([(c * x, s) for x, s in contour], -30, -20.5, fin=fin).T(Q_PLAN)


# Goulotte droite : tube rond, peint comme le ventre, qui sort par un trou ovale plus large que lui et pend vers l'arriere, coupe en biais.
# Cylindre ajuste aux contours de la photo de face (silhouettes et levre a 1,3 pixel pres) ; pente de 22 deg, saillie de 1,1 in et bord arriere confirmes par la vue de cote de N4MD, ou il est peint en dore comme le capot.
GOUL = dict(x=-10.37, a=-47.25, pente=22.0, lacet=-6.5, R=1.22, bout=.25, coupe=-19.5)
CONTOUR_GOUL = courbe([(x, A_S - a) for x, a in ((9.28, -43.85), (9.84, -44.12), (10.42, -44.2), (10.90, -44.36), (11.20, -44.78), (11.36, -45.5), (11.52, -46.4), (11.66, -47.4), (11.5, -48.6), (10.95, -49.14), (10.1, -49.28), (9.48, -49.1), (9.24, -48.6), (9.12, -47.6), (8.95, -46.8), (8.76, -45.9), (8.73, -44.9), (8.80, -44.2), (8.96, -43.93))], 3)      # (|x|, s)


def devant_joint(j):
    """Partie du ventre situee devant le joint avant (station joint_av + j)."""
    G, D = ((lambda q: q[q[:, 0] <= T_COIN])(ligne_joint(c)) for c in (1, -1)); y1 = float(G[-1, 3]) + .03 * (j > 0)      # les deux panneaux ne se touchent pas dans l'epaisseur, au changement de coupe
    return extrusion([(-D[-1, 2], 26.0), (G[-1, 2], 26.0)] + [(x, s + j) for _, s, x, _ in G[::-1]] + [(-x, s + j) for _, s, x, _ in D[1:]], -30, y1, fin=EXT).T(Q_PLAN)


def outils_ventre():
    """Volumes retires de la peau du ventre."""
    T = [outil_puits(), _perce(CONTOUR_GOUL, -1)]
    for c in (1, -1):
        for af, al, xo in OUIES:
            T.append(_perce(rect(xo - XI_OUIE, af - al + .30, .10, (xo + XI_OUIE) / 2, A_S - (af + al - .30) / 2), c))
        T.append(_perce(cercle(SORTIE_X, A_S - SORTIE_A, SORTIE_R, 48), c))
        s0 = next(s for s in np.arange(33.0, 37.0, .01) if s >= joint_av(joint_long(A_S - s), c)); S = np.r_[s0, np.arange(36.0, 69.0, 1.5), 69.4]
        T.append(nappe([[(s, l_bas(joint_long(A_S - s) + k, s)) for k in (-.028, .028)] for s in S], c, -.3, .10, "interieur_noir"))                          # joint longitudinal, dans l'epaisseur de la peau
    return T


def ouie(af, al, xo):
    """Une ouie en tole : bord avant affleurant, volet incline qui descend vers l'arriere, joues triangulaires fermees, semelle collee sous la peau ; ouverte vers l'arriere. Repere du ventre."""
    sf, sl, t, e, xi = A_S - af, A_S - al, .055, .02, XI_OUIE; h0, h1 = EP + .015, EP + .065; chute = lambda x: .70 - .18 * (x - xi) / (xo - xi)
    X, Y = np.linspace(xi + e, xo - e, 7), np.linspace(xi + e + t, xo - e - t, 7); X_, Y_ = np.linspace(xi + e + .05, xo - e - .05, 7), np.linspace(xi + e + t + .05, xo - e - t - .05, 7)

    def file(sc, sp, sq, XX, YY, dp, dq):
        """sc : station de la semelle et du haut des joues ; sp, sq : stations du volet dehors et dedans ; dp, dq : ses hauteurs."""
        return [(xi - .35, sc, h0), (xi + e, sc, h0)] + [(x, sp, dp(x)) for x in XX] + [(xo - e, sc, h0), (xo + .35, sc, h0)], [(xi - .35, sc, h1), (xi + e + t, sc, h1)] + [(x, sq, dq(x)) for x in YY] + [(xo - e - t, sc, h1), (xo + .35, sc, h1)]
    R = [file(sf - .38, sf - .38, sf - .38, X_, Y_, lambda x: h0, lambda x: h1), file(sf + e, sf + e, sf + e + t, X_, Y_, lambda x: h0, lambda x: h1),
         file(sf + e + .001, sf + e, sf + e + t, X, Y, lambda x: .012, lambda x: .012 + t), file(sl + .30, sl, sl, X, Y, lambda x: -chute(x), lambda x: t - chute(x))]
    return tole([r[0] for r in R], [r[1] for r in R], "noir_satin", pli=2)


def ouies_ventre():
    """Trois ouies de ventilation par cote et la bague des deux sorties rondes du separateur, qui depasse a peine de la peau."""
    p = Piece(); s, R = A_S - SORTIE_A, SORTIE_R; P = []
    for af, al, xo in OUIES:
        P.append(ouie(af, al, xo))
    P.append(revolution([(-.022, R - .055), (-.030, R - .045), (-.030, R - .020), (-.022, R - .010), (.62, R - .010), (.62, R - .055)], 48, EXT, ferme=True, seuil=40).T(tra(SORTIE_X, s, 0)))
    for c in (1, -1):
        for q in P:
            p = p + sur_ventre(q, c)
    p.angle = 30.0; return p


def goulotte_ventre():
    """Goulotte d'evacuation du cote droit : tube coupe en biais, embouche evasee dans le compartiment, volet papillon, platine et bride vissees au capot, bord arrondi du trou."""
    g = GOUL; th, ph = math.radians(g["pente"]), math.radians(g["lacet"]); u = np.array([math.sin(ph) * math.cos(th), -math.sin(th), -math.cos(ph) * math.cos(th)]); o = np.array([g["x"], y_bas(g["x"], A_S - g["a"]), g["a"]]); R, e = g["R"], .06
    b = norme(np.array([0, -1.0, 0]) + u[1] * u); l = np.cross(u, b); n = 44; F = np.linspace(0, 2 * math.pi, n, endpoint=False); k = math.tan(math.radians(g["coupe"]))
    anneau = lambda r, t, biais_=0.0: np.array([o + u * (t + biais_ * r * math.cos(q)) + r * (math.cos(q) * b + math.sin(q) * l) for q in F])
    T0 = ((-4.72, .24), (-4.66, .15), (-4.54, .05), (-4.36, 0), (-2.6, 0), (-1.0, 0)); p = tole([anneau(R + d, t) for t, d in T0] + [anneau(R, g["bout"], k)], [anneau(R + d - e, t - .03 * (d > 0)) for t, d in T0] + [anneau(R - e, g["bout"], k)], EXT, "noir_brillant", EXT, ferme=True)
    # volet papillon entrouvert, son axe et son levier
    c = o + u * -2.05; m = norme(math.cos(.95) * u + math.sin(.95) * b); p = p + revolution([(-.025, 0), (-.025, R - e - .05), (.025, R - e - .05), (.025, 0)], 30, "alu_brut").T(repere(c, m)) + tige(-R - .12, R + .34, .075, 10, "acier_usine").T(repere(c, l)) + bloc(enveloppe([(0, 0, .16), (.85, 0, .11)], 14), .20, .28, .02, "alu_brut").T(repere(c + l * R, l, -b))
    # platine collee sous la peau autour du trou, bride et ses deux jambes
    C = [tuple(q) for q in CONTOUR_GOUL]; P = rect(4.30, 6.10, .75, 10.22, A_S + 46.42); p = p + sur_ventre(extrusion(P, EP + .012, EP + .075, [rentre(C, -.03)], "composite_noir"), -1)
    t = -4.02; c = o + u * t; p = p + tube(-.22, .22, R - .01, R + .07, 36, "inox").T(repere(c, u))
    for s_ in (-1, 1):
        q = c + l * s_ * (R + .10); y0 = y_bas(q[0], A_S - q[2]) + EP + .06; p = p + boite((q[0] - .05, q[0] + .05), (y0, q[1] + .05), (q[2] - .20, q[2] + .20), "inox", .02) + bloc(rect(.62, .46, .06), 0, .06, .015, "inox").T(repere((q[0] + s_ * l[0] * .26, y0, q[2]), (0, 1, 0), (1, 0, 0))) + ecrou(.13, tige_=.06).T(repere((q[0] + s_ * l[0] * .36, y0 + .06, q[2]), (0, 1, 0)))
    # bord arrondi du trou
    p = p + sur_ventre(balaye(np.array([(x, s, .035) for x, s in C + C[:1]]), .045, 8, EXT, bouts=False, lg=30), -1); p.angle = 38.0; return p


def bord_ouverture():
    """Plaquette noire au milieu du bord avant de l'ouverture ; a chaque coin avant, equerre blanche vissee sur la face interieure de la peau."""
    s0 = A_S - KT.A_AVANT - .06; p = sur_ventre(bloc(rect(2.26, .17, .08, 0, s0 + .005), -.012, .075, .015, "noir_brillant", .010))
    w = float(KT.paroi_puits(A_S - s0 - .25)) + .34; g = s0 - .13; q = bloc(adouci([(w - 2.16, g - .92), (w + .72, g - .92), (w + .72, g + 1.75), (w, g + 1.75), (w, g), (w - 2.16, g)], [.12, .30, .12, .12, .16, .12]), EP + .012, EP + .092, .02, "soute_blanc")
    q = q + aux(ecrou(.17, tige_=.08, fin="cadmium_jaune"), [(w - 1.76, g - .65), (w + .33, g - .40), (w + .36, g + 1.35)], EP + .090)
    return p + sur_ventre(q, 1) + sur_ventre(q, -1)


# ------------------------------------------------------------------ interieur des portes et du capot avant
OLIVE = "olive_porte"                                                                                         # [V] dedans des portes : un seul brun olive (934, 846, 854)
NERVURES = ((lambda l, c: sl(l, c) + 3.66, 2.73, 5.15, 1.20, 1.30), (lambda l, c: sl(l, c) + 18.71, 2.53, 4.90, 1.10, 1.30), (lambda l, c: sarl(l) - 3.64, 2.42, 4.68, 1.05, 1.02))      # [V] pied avant (station selon la longueur curviligne), largeur, bout droit pres de la charniere, semelles devant et derriere ; pieds a s 36,0 / 51,1 / 66,6
H_NERVURE, H_RAIDISSEUR, K_RAIDISSEUR = .52, .56, (2.62, 3.70)                                                # hauteurs ; raidisseur du bas : ses deux pieds, comptes du bord libre ; sa crete a 2,7 in du bord [V]
FLANC = ((0, 0), (.085, .22), (.20, .76), (.29, .93), (.42, 1.0))                                             # flanc doux et arete arrondie d'une nervure : (chemin depuis le pied, part de la hauteur)


@lru_cache(None)
def _table_peau():
    """Stations, contours fins (quatre points par segment de demi : la vraie courbe, pas sa ligne brisee) et longueur curviligne de chaque point, mesuree sur demi : les abscisses restent les memes partout."""
    S = np.arange(31.0, 71.6, .5); H = [_coupes(float(s), 4) for s in S]; D = np.array([np.vstack([h, b[1:]]) for h, b in H]); L = [longueur(demi(float(s))) for s in S]; return S, D, np.array([np.interp(np.arange(D.shape[1]) / 4, np.arange(len(l)), l) for l in L])


def _sur_peau(s, l, c=1):
    """Comme pt et normale, pour des tableaux entiers : points de la peau et normales sortantes."""
    S, D, L = _table_peau(); s, l = np.broadcast_arrays(np.asarray(s, float), np.asarray(l, float)); f = s.shape; s, l = s.ravel(), l.ravel()

    def P(s, l):
        i = np.clip(((s - S[0]) / .5).astype(int), 0, len(S) - 2); t = ((s - S[i]) / .5)[:, None]; q = [np.array([[np.interp(b, L[a], D[a][:, k]) for k in (0, 1)] for a, b in zip(i + j, l)]) for j in (0, 1)]; return np.c_[q[0] * (1 - t) + q[1] * t, A_S - s]
    p = P(s, l); n = np.cross(P(s, l + .12) - P(s, l - .12), P(s + .25, l) - P(s - .25, l)); n /= np.linalg.norm(n, axis=1)[:, None]; n *= np.where((n * np.c_[p[:, 0], p[:, 1] + 5.0, np.zeros(len(p))]).sum(1) > 0, 1, -1)[:, None]; k = np.array([c, 1, 1.0]); return (p * k).reshape(*f, 3), (n * k).reshape(*f, 3)


def _bosse(w, w0, w1, h, e=.03):
    """Section d'une nervure en omega et de ses semelles d'epaisseur e : [(u, hauteur)], u compte du pied avant."""
    m = [(-.09, e)] + [(u, e + (h - e) * z) for u, z in FLANC]; return [(-w0 - .035, 0), (-w0, e)] + m + [(w - u, z) for u, z in m[::-1]] + [(w + w1, e), (w + w1 + .035, 0)]


def _tranche(g, l, no, c, bord, z):
    """Tranche de la porte, du retour g de la tole (un point par ligne, longueur curviligne l, normale no) jusqu'a la peau. Son bord exterieur suit la vraie courbe, un point tous les 2,4 degres : contre le ciel, on ne voit plus les facettes de 7 degres de la peau. bord : station du bord selon l ; z : 1 devant, -1 derriere. Une seule face, tournee vers le dehors : porte fermee ou vue de dessus, rien ne depasse."""
    m = len(g); k_ = [max(1, math.ceil(math.degrees(math.acos(min(1.0, float(a @ b)))) / 2.4)) for a, b in zip(no, no[1:])]; t = np.array([i + j / k for i, k in enumerate(k_) for j in range(k)] + [m - 1.0]); q = np.interp(t, np.arange(m), l)
    O = _sur_peau(bord(q), q, c)[0] + [0, 0, z * .0085]; V = np.vstack([g, O]); lo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=1))]; uv = np.vstack([np.c_[np.full(m, EP), lo], np.c_[np.zeros(len(t)), np.interp(t, np.arange(m), lo)]]) + [900 + 40 * z, 0]; F = []; o = m
    for i, k in enumerate(k_):
        h = (k + 1) // 2; F += [(i, i + 1, o + 1, o)] if k == 1 else [(i, o + j + 1, o + j) for j in range(h)] + [(i, i + 1, o + h)] + [(i + 1, o + j + 1, o + j) for j in range(h, k)]; o += k
    a, b, d = (V[F[0][j]] for j in range(3)); F = F if np.cross(b - a, d - a)[2] * z > 0 else [f[::-1] for f in F]
    return garde_sens(Piece().ajoute(V, F, [[tuple(uv[a]) for a in f] for f in F], OLIVE))


def dedans_porte(c=1):
    """Face interieure d'une porte, d'une seule nappe : fond, trois nervures en omega a semelles minces, raidisseur le long du bord libre, bourrelet du tour et retour sur le chant. Rien ne se croise : ni bande, ni dent. Releve sur la video (865, 906, 874, 934, 846), camera recalee."""
    J = JEU + .010; S = _table_peau()[0]; yb = lambda s: yd(np.clip(s, 32, 69.4)) + J; tab = lambda f: (lambda T: (lambda s: np.interp(s, S, T)))(np.array([f(float(s)) for s in S])); haut_ = tab(lambda s: abscisse(s, x=X_BANDE + J))
    AV, AR_ = (lambda l: sl(l, c) + J), (lambda l: sarl(l) - J); N = NERVURES; B = [_bosse(w, w0, w1, H_NERVURE) for _, w, _, w0, w1 in N]; k0, k1 = K_RAIDISSEUR
    # colonnes : stations selon la longueur curviligne
    entre = lambda f, g, n: [(lambda l, t=t: f(l) * (1 - t) + g(l) * t) for t in np.linspace(0, 1, n + 2)[1:-1]]; pied = lambda j, u: (lambda l: N[j][0](l, c) + u)
    col = [lambda l, d=d: AV(l) + d for d in (0, .035, .36, .50, .74, .98)] + [pied(0, u) for u, _ in B[0]] + entre(pied(0, B[0][-1][0]), pied(1, B[1][0][0]), 3) + [pied(1, u) for u, _ in B[1]] + entre(pied(1, B[1][-1][0]), pied(2, B[2][0][0]), 3) + [pied(2, u) for u, _ in B[2] if u < N[2][1] + .6] + [lambda l, d=d: AR_(l) - d for d in (.74, .50, .36, .035, 0)]
    # lignes : du bord de la charniere au bord libre ; au milieu, resserrees ou la peau tourne
    l0 = lambda s: np.interp(s, (37.4, 52.4, 67.0), [n[2] for n in N]); K_ = [3.95, k1 + .03] + [k1 - u for u, _ in FLANC] + [k0 + u for u, _ in FLANC[::-1]] + [k0 - .03, 1.55, .80, .52, .36, .035, 0]; bas_ = [tab(lambda s, k=k: abscisse(s, y=float(yb(s)) + k)) for k in K_]
    X = np.linspace(5.2, float(bas_[0](50.0)), 120); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_sur_peau(50.0, X)[1], axis=0), axis=1) ** .55 + .012)]; T = np.interp(np.linspace(0, 1, 19), a / a[-1], (X - X[0]) / (X[-1] - X[0]))[1:-1]
    lig = [lambda s, d=d: haut_(s) + d for d in (0, .55)] + [lambda s, d=d: l0(s) + d for d in (-.335, -.30, -.07, .02, .10, .19, .32)] + [lambda s, t=t: (l0(s) + .32) * (1 - t) + bas_[0](s) * t for t in T] + bas_; m, n = len(lig), len(col); s, l = np.full((m, n), 50.0), np.full((m, n), 14.0)
    for _ in range(7):
        s = np.stack([np.asarray(f(l[:, j]), float) for j, f in enumerate(col)], 1); l = np.stack([np.asarray(g(s[i]), float) for i, g in enumerate(lig)])
    P, no = _sur_peau(s, l, c); k = P[..., 1] - yb(s); av, ar = s - np.stack([AV(q) for q in l]), np.stack([AR_(q) for q in l]) - s; H = []
    for j, (n_, b) in enumerate(zip(N, B)):
        u = s - np.stack([n_[0](q, c) for q in l]); z = np.interp(u, [q[0] for q in b], [q[1] for q in b]); f = np.minimum(z, .03); plat = 1 - .64 * np.interp(l, (21.3, 22.4, 24.9, 26.0), (0, 1, 1, 0)) if j == 2 else 1.0      # la troisieme s'aplatit devant le noeud du bati, a 0,40 in de la peau [E]
        H.append((f * np.interp(l - n_[2], (-.335, -.30), (0, 1)) + (z - f) * np.interp(l - n_[2], (-.07, .02, .10, .19, .32), (0, .16, .72, .93, 1.0)) * plat) * np.interp(k, (k0 + .29, k0 + .42), (0, 1)))
    H.append(H_RAIDISSEUR * np.interp(k, [k0 + u for u, _ in FLANC] + [k1 - u for u, _ in FLANC[::-1]], [z for _, z in FLANC] + [z for _, z in FLANC[::-1]]) * np.interp(av, (.47, .72, .98), (0, .8, 1)) * np.interp(ar, (1.10, 1.24, 1.40), (0, .8, 1)))
    for d, h, e in ((k, .080, .80), (av, .045, .74), (ar, .080, .74)): H.append(np.interp(d, (0, .035, .36, .51, e), (h - .03, h, h, h * .72, 0)))                                  # bourrelet du tour : le stratifie s'epaissit au bord, en pente douce
    H = sum(np.maximum(h, 0) ** 5 for h in H) ** .2; Q = P - no * (EP + H)[..., None]; vers = lambda a, b: (lambda d: P[a] + d / np.linalg.norm(d, axis=-1)[..., None] * .0085 - no[a] * (EP - .006))(P[a] - P[b]); A_ = np.s_[:]
    h_, b_, g_, d_ = vers(0, 1), vers(-1, -2), vers((A_, 0), (A_, 1)), vers((A_, -1), (A_, -2))                                                    # retour : il rejoint le bout du chant de la peau
    G = np.concatenate([h_[None], Q, b_[None]]); bord = lambda e, j: np.concatenate([h_[j][None], e, b_[j][None]])[:, None]; G = np.concatenate([bord(g_, 0), G, bord(d_, -1)], 1); m, n = G.shape[:2]
    U = np.c_[np.zeros(m), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)]; U = U - U[:, n // 2][:, None]; W = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))]
    F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1) if not (i in (0, m - 2) and j in (0, n - 2))]; X = G.reshape(-1, 3); q = (m // 2 * n + n // 2, m // 2 * n + n // 2 + 1, (m // 2 + 1) * n + n // 2)      # aux coins du retour, rien a fermer
    if np.cross(X[q[1]] - X[q[0]], X[q[2]] - X[q[0]]) @ no[m // 2 - 1, n // 2 - 1] > 0: F = [f[::-1] for f in F]
    return garde_sens(Piece().ajoute(X, F, [[(U[a // n, a % n], W[a // n]) for a in f] for f in F], OLIVE)) + _tranche(g_, l[:, 0], no[:, 0], c, AV, 1) + _tranche(d_, l[:, -1], no[:, -1], c, AR_, -1)


def raidisseurs(c=1):
    """Tout le dedans d'une porte : la face interieure et ses nervures, la feuille de charniere a noeuds, le crochet du bas, la coupelle au dos de la prise d'air."""
    p = dedans_porte(c) + feuille_charniere(c) + crochet_bas(c); return p + coupelle_event(c) if c > 0 else p


def coupelle_event(c=1):
    """Coupelle gris vert au dos de la prise d'air en demi-dome [V] (934) : calotte emboutie, bord plat rivete a la peau ; a gauche seulement, comme la prise."""
    s, y, r, h, f = 59.42, -.30, .80, .46, "primaire_vert"; M = _ici(s, y, c, EP); n = 21; pr = [(h, 0), (h - .035, r * .44), (h - .135, r * .75), (h - .28, r * .93), (.045, r + .01), (.035, r + .20), (.0, r + .20)][::-1]
    return garde_sens(revolution(pr, n, f, seuil=60).T(M)) + aux(garde_sens(revolution([(0, .055), (.024, .044), (.034, 0)], 5, "visserie", seuil=70)), [polaire(r + .12, a) for a in (45, 135, 225, 315)], .034).T(M)


NOEUDS_FIXES = [35.44 + .978 * i for i in range(35)]                                                        # [V] stations des noeuds de la lame fixe, dans les encoches de la feuille de porte ; pas de 0,978 in


def sur_axe(s, c):
    """Point de l'axe de charniere a la station s."""
    a, u = charniere(c); return a + u * ((s - 32.6) / -u[2])


def feuille_charniere(c):
    """Feuille de charniere de la porte, primaire vert : 1,0 in de large, coin avant rond, coin arriere abattu, 35 encoches, noeuds serres (0,015 in de jeu : seule la fente au pied de l'encoche se voit), 31 rivets peints au pas de 1,109 in [V]."""
    from pieces_alentour import loft
    v = "primaire_charniere"; a, u = charniere(c); z = -normale(50.0, 4.0, c); z = norme(z - (z @ u) * u); x = np.cross(u, z); x = x if x[0] * c > 0 else -x; o = sur_axe(34.8, c); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = u, x, z, o      # x local = arriere, y = vers le bas de la porte, z = vers l'interieur
    L = (68.85 - 34.8) / -u[2]; p = bloc(adouci([(0, .105), (L, .105), (L, .62), (L - .35, .97), (0, .97)], [0, 0, 0, 0, .26]), -.100, .045, .010, v).T(M)
    N = [(0, NOEUDS_FIXES[0] - .195)] + [(a_ + .195, b_ - .195) for a_, b_ in zip(NOEUDS_FIXES, NOEUDS_FIXES[1:])]; A = [math.radians(q) for q in (31, 75, 120, 165, 210, 255, 298, 339)]; S = [(.085 * math.cos(q), .085 * math.sin(q)) for q in A] + [(.13, -.030), (.13, .045)]
    for s0, s1 in N:
        k0, k1 = (0.0 if s0 == 0 else (s0 - 34.8) / -u[2]), (s1 - 34.8) / -u[2]; p = p + loft([[(M @ np.array([k, y_, z_, 1]))[:3] for y_, z_ in S] for k in (k0, k1)], v)
    return p + aux(garde_sens(revolution([(0, .098), (.034, .070), (.046, 0)], 9, "primaire_vert", seuil=70)), [((35.10 + 1.109 * i - 34.8) / -u[2], .48) for i in range(31)], .043).T(M)      # rivets peints avec la charniere, plus sombres qu'elle [V] (877, 854)


def _ici(s, y, c, d=0.0):
    """Repere d'une ferrure posee sur le flanc d'une porte fermee : x vers l'arriere, y vers le haut le long de la peau, z vers l'interieur ; origine a d pouces sous la peau."""
    l = abscisse(s, y=y); z = -normale(s, l, c); x = np.array([0, 0, -1.0]); x = norme(x - (x @ z) * z); y_ = np.cross(z, x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y_ if y_[1] > 0 else -y_, z, pt(s, l, c, d); return M


PLACES_LOQUETS = {1: (35.9, 50.3, 64.7), -1: (38.9, 51.9, 65.0)}                                             # loquet avant, attache, loquet arriere, comme dans loquets()


def crochet_bas(c):
    """Crochet du milieu, derriere l'attache, triangule sur 934 et 846 : embase ovale a deux tetes rondes claires en biais (0,59 in d'entraxe), bec epais et poli qui monte de 1,65 in et se recourbe vers le bord libre ; gaine rouge sur l'arete du raidisseur derriere le loquet avant ; rivets du bord tous les 3,2 in [V]. A droite, par symetrie [E]."""
    a, m, z = PLACES_LOQUETS[c]; M = _ici(m, yd(m) + .95, c, EP); e1, e2 = np.array([.68, .733, 0]), np.array([-.733, .68, 0]); T_ = ((-.21, -.225), (.21, .225)); poli = "alu_barre"
    p = bloc(enveloppe([(x, y, .24) for x, y in T_] + [(-.52, .07, .15), (-.02, .57, .15)], 16), -.02, .08, .03, "acier_usine").T(M) + aux(revolution([(-.01, .20), (.05, .20), (.115, .165), (.155, .09), (.165, 0)], 14, poli, seuil=50), T_, .08).T(M)
    # bec : une plaque epaisse qui se resserre et se recourbe ; (long de la ligne des deux tetes, en travers, hauteur), demi-largeur, demi-epaisseur
    B = np.array([(.02, .36, .05, .35, .16), (.03, .36, .24, .32, .165), (.07, .36, .50, .285, .17), (.13, .35, .76, .272, .172), (.18, .34, .99, .278, .172), (.19, .32, 1.20, .285, .170), (.14, .30, 1.41, .288, .165), (.02, .26, 1.60, .280, .158), (-.13, .21, 1.735, .262, .147), (-.26, .17, 1.81, .230, .130), (-.345, .145, 1.845, .172, .098), (-.385, .13, 1.86, .085, .048)])
    C = B[:, :1] * e1 + B[:, 1:2] * e2 + B[:, 2:3] * [0, 0, 1.0]; t = np.gradient(C, axis=0); A = [math.radians(15 + 30 * k) for k in range(12)]; S = []
    for q, u, (w, h) in zip(C, t, B[:, 3:]):
        u = norme(u); y = norme(e2 - (e2 @ u) * u); x = np.cross(y, u); S.append([q + x * w * np.sign(math.cos(k)) * abs(math.cos(k)) ** .75 + y * h * np.sign(math.sin(k)) * abs(math.sin(k)) ** .75 for k in A])
    p = p + loft(S, poli, bouts=(False, True)).T(M) + _rivet(.075, .08, 8, "visserie").T(M @ repere(C[4] - e1 * .20, -e1))          # ergot dans le creux du bec
    p = p + balaye(np.array([pt(s, abscisse(s, y=yd(s) + sum(K_RAIDISSEUR) / 2), c, EP + H_RAIDISSEUR - .055) for s in np.linspace(a + 1.8, a + 4.5, 5)]), .135, 10, "silicone_rouge")
    for s in [a + .1] + [m - 7.8 + 3.2 * k for k in range(7) if k != 2]:
        p = p + revolution([(-.01, .085), (.012, .085), (.036, .058), (.046, 0)], 7, "visserie", seuil=70).T(_ici(s, yd(s) + .78, c, EP))
    return p


def ferrure_loquet(c, s, y, sens):
    """Derriere un loquet, triangule sur 934 et 854 : pene plat en acier de 0,58 in de large, rentre a 0,55 in derriere le joint et ecarte de la peau ; platine polie etroite de 0,42 in en deux morceaux, fente, puis un rail ; deux ecrous, gousset du coin [V] ; a l'arriere, platine, rail et pene seuls, retournes [E]."""
    M = _ici(s, y + .10, c, EP) @ np.diag([float(sens), 1.0, 1.0, 1.0]); a = "acier_usine"
    p = bloc(rect(2.36, .44, .05, .15, -.19), -.02, .55, .025, a) + bloc(rect(2.36, .58, .0, .15, .29), -.02, .33, .0, a) + bloc(rect(2.36, .13, .03, .15, .515), .30, .57, .03, "inox_poli") + bloc(rect(.76, .42, .05, -.63, -.19), .545, .625, .025, "inox_poli") + bloc(rect(1.02, .42, .05, .76, -.19), .545, .625, .025, "inox_poli") + aux(bombee(.085, "visserie", 9), [(-.76, -.19), (1.04, -.19)], .622)
    p = p + bloc(adouci([(-.92, -.16), (-.92, .42), (-3.86, .42), (-3.70, -.16)], [.0, .0, .07, .07]), .28, .56, .045, a, .045) + bloc([(-1.0, -.29), (-1.0, -.15), (-3.66, -.15), (-3.62, -.29)], .28, .36, .02, a)
    if sens > 0:                                                                                            # details lus a l'avant seulement
        b = s - sj(y, c); p = p + aux(ecrou(.17, tige_=.06, n=8), [(-3.07, -.60), (2.05, -.22)], -.02) + bloc(adouci([(-b + .80, -1.80), (-b + 2.15, -1.70), (-b + .95, -.70)], .06), -.02, .035, .0, OLIVE)
    return p.T(M)


def _pas_courbe(s, l0, l1, n, p=.65):
    """n abscisses de l0 a l1 a la station s, reparties selon l'angle (p) et selon la longueur (1 - p) : pas de facettes la ou la section tourne."""
    L = np.linspace(l0, l1, 300); d = np.diff(np.array([pt(s, l) for l in L]), axis=0); g = np.linalg.norm(d, axis=1); t = d / g[:, None]; a = np.r_[0, np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1))]
    k = max(2, int(1.3 / g.mean())); q = np.exp(-.5 * (np.arange(-3 * k, 3 * k + 1) / k) ** 2); a = np.convolve(np.pad(a, 3 * k, "edge"), q / q.sum(), "valid")      # la section est une ligne brisee : sans ce lissage, deux points tombent de part et d'autre d'un sommet
    w = np.r_[0, np.cumsum(p * a / a.sum() + (1 - p) * g / g.sum())]; return np.interp(np.linspace(0, 1, n), w / w[-1], L)


def cadre_joints():
    """Encadrement des portes : bord noir, cornieres orange, joints silicone rouges et leurs languettes."""
    p, r_ = Piece(), Piece(); f = "primaire_orange"
    for c in (1, -1):
        mont = lambda s, f: abscisse(s, x=3.0) + (abscisse(s, y=yd(np.clip(s, 32, 69.4)) - .6) - abscisse(s, x=3.0)) * f
        def rang(k, dev, haut_=1.0, n=25):
            """Rangee a k pouces du joint avant (dev > 0) ou arriere, vers l'arriere."""
            s_ = 32.7 if dev > 0 else 69.6; F = _pas_courbe(s_, mont(s_, 0), mont(s_, haut_), n); F = (F - mont(s_, 0)) / (mont(s_, 1) - mont(s_, 0))
            return [(lambda s: (s, mont(s, q)))(float(sl(mont(32.7, q), c) if dev > 0 else sarl(mont(69.6, q))) + k) for q in F]
        for k0, k1, dev in ((-.64, .41, 1), (.10, 1.10, -1)):
            p = p + nappe([rang(k0, dev), rang(k1, dev)], c, EP - .02, .26, "composite_noir", f if dev > 0 else "primaire_vert", e=1.0)      # noir au fond de la fente, porte fermee
            kb = k1 if dev > 0 else k0; p = p + nappe([rang(kb - dev * k, dev) for k in (0, .12)], c, EP, *((1.20, f) if dev > 0 else (1.75, "primaire_vert")), e=1.0)
            if dev > 0: p = p + nappe([rang(kb - k, dev) for k in (0, .12)], c, 1.20, 3.5, "composite_noir", e=1.0)
            else: p = p + nappe([rang(k, dev, .965, 22) for k in (-.80, -.14)], c, .62, .68, "primaire_vert", e=1.0) + nappe([rang(k, dev, .965, 22) for k in (-.14, .12)], c, .62, .68, "composite_noir", e=1.0)                          # aile qui porte le joint du montant arriere et depasse de 0,14 in devant lui [V]
        sb = sj(yd(32), c); se = float(sar(-6.7)); seuil = lambda a, b, n: [[(s, abscisse(s, y=yd(np.clip(s, 32, 69.4)) - .12 - k)) for k in (0, 1.1)] for s in np.linspace(a, b, n)]; p = p + nappe(seuil(sb - .34, se - .16, 15), c, EP - .02, .26, "primaire_vert") + nappe(seuil(se - .16, se + .8, 2), c, EP - .02, .26, "composite_noir")      # noir derriere la fente du joint arriere, ou le vert se voyait
        # bourrelet rouge : montant avant et seuil ; au montant arriere, joint bombe de 0,58 in et son sillon aux deux tiers, contre le bord du panneau suivant (877 : 43 a 46 px, 865 : 0,50 a 0,54 in) [V]
        lh, lb = abscisse(32.1, x=3.0), abscisse(32.1, y=yd(32) + .75); A = [pt(float(sl(l, c)) + .50, l, c, .40, 1.0) for l in _pas_courbe(32.4, lh, lb, 60)] + [ny(sb + .50, yd(sb) + .16, c, .40)]; B = [ny(s, yd(s) + .16, c, .40) for s in np.linspace(sb + 1.5, se - .9, 18)]
        from pieces_alentour import loft
        D = _pas_courbe(69.4, abscisse(69.4, y=yd(69.4) - .12), abscisse(69.4, x=3.0), 28); r_ = r_ + loft([[pt(float(sarl(l)) + k, l, c, d, 1.0) for k, d in ((-.66, .63), (-.66, .40), (-.61, .285), (-.51, .222), (-.37, .215), (-.28, .250), (-.245, .305), (-.21, .262), (-.14, .252), (-.09, .295), (-.075, .40), (-.075, .63))] for l in D], "silicone_rouge", bouts=(True, True))
        T = coude(A + B + [ny(se - .70, yd(se) + .16, c, .40)], .30); r_ = r_ + balaye(allege(T, 4.5, 2.4), .285, 20, "silicone_rouge", lg=10.0)
        S_ = np.linspace(sb + .95, se - .30, 14); H_ = lambda a, b: [[(s, abscisse(s, y=yd(np.clip(s, 32, 69.4)) + k)) for k in (a, b)] for s in S_]; p = p + nappe(H_(-.17, .50), c, .70, .745, "primaire_vert") + nappe(H_(-.17, -.125), c, .24, .72, "primaire_vert")      # corniere du seuil : son aile depasse de 0,06 in derriere le bourrelet, les languettes la traversent [V] (854, 877, 934)
        if c == 1:                                                                                          # il affleure dans la fente, au coin avant du bas de la porte gauche seulement, sur 4 cm [V]
            r_ = r_ + nappe([[(sb + s, abscisse(sb + s, y=yd(sb + s) + k)) for k in (-h, h + .01)] for s, h in ((.45, .020), (.62, .046), (1.50, .042), (2.05, .012))], c, .055, .30, "silicone_rouge")
        L = longueur(T); m = int(L[-1] / 1.57)
        for i in range(m):                                                                                 # languettes de tirage, 0,17 x 1,2 in tous les 1,6 in : vers le moteur, a plat sur le cadre ou au-dessus du seuil
            q, t = au_long(T, (i + .5) / m * L[-1]); s = A_S - q[2]
            if s > 67.9: continue                                                                           # aucune sur le montant arriere
            u = np.array([-c, .06 * math.sin(7.3 * i), 0]) if s > sb + 2.4 else -normale(s, abscisse(s, y=q[1]), c) + np.array([0, 0, (-.30 if s < 40 else .30) + .06 * math.sin(5.1 * i)]); u = norme(u - (u @ t) * t)
            r_ = r_ + boite((-.085, .085), (.22, 1.16 if s < sb + 2.4 else 1.40), (-.025, .025), "silicone_rouge").T(repere(q, np.cross(t, u), t))
    return p, r_


def joint_decoupe(c=1):
    """Jonc noir autour de la decoupe d'echappement."""
    P = []
    for i in range(61):
        a = 2 * math.pi * i / 60; r_ = float(rayon_dec(a)) - .02; P.append(ny(DEC_S + r_ * math.cos(a), DEC_Y + r_ * math.sin(a), c, .06))
    return balaye(np.array(P), .13, 8, "gaine_noire", bouts=False)


# ------------------------------------------------------------------ visserie, loquets, plaques, mat de purge
def tete(d=.32):
    """Vis a empreinte cruciforme et sa rondelle cuvette, relevees sur la video : rondelle de 16 mm, tete de 11 mm. Au-dessous de 9 mm, simple tete ronde."""
    if d < .18:
        return revolution([(-.03, d), (.012, d), (.022, d * .9), (.022, d * .42), (-.012, d * .36), (-.012, 0)], 12, "visserie", seuil=25)
    k = d / .32; w, a = .034, .125; X = [(a, 0), (a, w), (w, w), (w, a), (0, a), (-w, a), (-w, w), (-a, w), (-a, 0), (-a, -w), (-w, -w), (-w, -a), (0, -a), (w, -a), (w, -w), (a, -w)]; G = [i * math.pi / 8 for i in range(16)]
    C = lambda r, z: [(r * math.cos(g), r * math.sin(g), z) for g in G]; E = lambda z: [(x, y, z) for x, y in X]
    return loft([np.array(q) * k for q in (C(.32, -.03), C(.32, .010), C(.235, .046), C(.208, .034), C(.190, .060), E(.060), E(.020))], "visserie", bouts=(False, True), lg=30)      # le fond de la croix reste a 0,02 in de la peau, dont les facettes montent de 0,01 : dessous, la peinture se voyait dans l'empreinte


def pose_vis(p, s, l, c, d=.32):
    return p + tete(d).T(repere(pt(s, l, c), normale(s, l, c)))


def visserie_capot():
    p = {k: Piece() for k in ("CAPOT_AV_SUP", "CAPOT_AV_INF", "PORTE_G", "PORTE_D", "BANDE_CENTRALE", "CAPOT_INF", "VIROLE_AR")}

    def v(q, s, l, c, d=.32):
        p[q] = pose_vis(p[q], s, l, c, d)
    for c in (1, -1):
        P = "PORTE_G" if c > 0 else "PORTE_D"
        for y in (-7.68, -15.10, -21.77):                                                                             # paires de part et d'autre du joint avant
            G = ligne_joint(c); G = G[G[:, 0] >= 12.0]; j = joint_fl(y, c) if y > -20.0 else float(np.interp(y, G[:, 3], G[:, 1]))      # dans l'arrondi du bas, le joint se lit a la hauteur de la vis
            a, b = j - .5, j + .5; v("CAPOT_AV_INF", a, abscisse(a, y=y), c); v("CAPOT_INF", b, abscisse(b, y=y), c)
        for x in (5.1, 11.2):                                                                                        # les memes sous le ventre ; |x| = 5,1 releve sur la photo de face
            a, b = joint_av(x, c) - .5, joint_av(x, c) + .5; v("CAPOT_AV_INF", a, l_bas(x, a), c); v("CAPOT_INF", b, l_bas(x, b), c)
        for a in QUARTS:                                                                                             # vis quart de tour, a l'exterieur des joints longitudinaux
            s = A_S - a; v("CAPOT_INF", s, l_bas(joint_long(a) + .55, s), c)
        for x, a in VIS_SORTIE:                                                                                      # platine de la sortie du separateur
            v("CAPOT_INF", A_S - a, l_bas(x, A_S - a), c, .30)
        for y in (-9.05, -17.35 if c > 0 else -18.20, -22.6):                                                                             # joint arriere : rien derriere lui sur les photos
            v("CAPOT_INF", 68.75, abscisse(68.75, y=y), c, .24)
        v("VIROLE_AR", 70.28, abscisse(70.28, y=3.60), c, .16)
        for q, s, y in (("SUP", 1.8 if c > 0 else 2.6, .47), ("SUP", 7.6 if c > 0 else 8.3, .47), ("SUP", 20.4, yj(20.4) + .37), ("SUP", 25.75, 2.92), ("SUP", sj(3.97, c) - .74, 3.97), ("INF", sj(.83, c) - .80, .83)):      # joint horizontal du capot avant
            v("CAPOT_AV_" + q, s, abscisse(s, y=y), c)
        p["CAPOT_AV_INF"] = p["CAPOT_AV_INF"] + _aplat(c, [(sj(2.4, c) - 1.03, yj(30.6) - .13, sj(2.4, c) - .89, yj(30.6) + .02)], -.004, "interieur_noir")                               # encoche sombre au bord du joint
        for s in np.arange(33.4, 69.8, 2.76):                                                                              # bande centrale
            v("BANDE_CENTRALE", s, abscisse(s, x=2.82), c, .15)
        q = sj(10.5, c) - .74; v("CAPOT_AV_SUP", q, abscisse(q, y=10.5), c, .24); q = float(sx(c * 1.7)) + .5; v("BANDE_CENTRALE", q, abscisse(q, x=1.7), c, .22); v("BANDE_CENTRALE", 69.6, abscisse(69.6, x=1.7), c, .22)
        for s in (12.0, 20.0, 28.0):                                                                                       # dessous du capot avant
            v("CAPOT_AV_INF", s, _coupe(s)[1][-1] - 7.2, c, .17)
    v("CAPOT_AV_SUP", 32.05, .001, 1, .22)
    for x, a in VIS_GOULOTTE:
        p["CAPOT_INF"] = p["CAPOT_INF"] + tete(.15).finition("noir_satin").T(repere(pt(A_S - a, l_bas(x, A_S - a), -1), normale(A_S - a, l_bas(x, A_S - a), -1)))
    p["CAPOT_INF"] = p["CAPOT_INF"] + bord_ouverture()
    return p


def plaque(c, s0, y0, S, B, d0, d1, fin, pente=-.031):
    """Plaquette posee sur la peau, alignee sur le bas de porte : S decalages le long, B decalages en hauteur."""
    return nappe([[(s0 + a, abscisse(s0 + a, y=y0 + pente * a) - b) for b in B] for a in S], c, d0, d1, fin)


def _aplat(c, R, d, fin):
    """Rectangles (s0, y0, s1, y1) sans epaisseur, poses a d pouces sous la peau (negatif : au-dessus), tournes vers l'exterieur."""
    V, F, U = [], [], []
    for s0, y0, s1, y1 in R:
        k = len(V); V += [pt(s, abscisse(s, y=y), c, d) for s, y in ((s0, y0), (s1, y0), (s1, y1), (s0, y1))]; q, u = (k, k + 1, k + 2, k + 3), [(s0 + 800, y0), (s1 + 800, y0), (s1 + 800, y1), (s0 + 800, y1)]; F.append(q if c > 0 else q[::-1]); U.append(u if c > 0 else u[::-1])
    return Piece().ajoute(np.array(V), F, U, fin)


def _lame(c, s, y, S, bas, haut, d0, d1, fin, pente=-.031):
    """Plaquette a bords variables : S abscisses autour de s, bas(a) et haut(a) limites en hauteur autour de y."""
    return nappe([[(s + a, abscisse(s + a, y=y + pente * a + b)) for b in (bas(a), haut(a))] for a in S], c, d0, d1, fin)


LETTRES = dict(P=[(0, 0, .16, 1), (.16, .84, .62, 1), (.16, .42, .62, .58), (.46, .58, .62, .84)], U=[(0, 0, .16, 1), (.46, 0, .62, 1), (.16, 0, .46, .16)], S=[(0, .84, .62, 1), (0, .58, .16, .84), (0, .42, .62, .58), (.46, .16, .62, .42), (0, 0, .62, .16)], H=[(0, 0, .16, 1), (.46, 0, .62, 1), (.16, .42, .46, .58)])      # traits des lettres


def loquet(c, s, y, sens=1):
    """Loquet affleurant de 113 x 23 mm [P] : trois plaques d'inox dans un logement noir, bouton PUSH borde de rouge. sens = -1 : la meme piece tournee d'un demi-tour. Rend ce qui reste sur la porte (logement, corps du loquet), et les plaques, qui se levent avec la palette."""
    L, H, f = 2.22, .46, "inox"; p = Piece()

    def lame(S, m, r, d0, d1, fin, h0=0.0, h1=0.0):
        def recul(a):
            t = L - m - abs(a); return 0.0 if t >= r else r - math.sqrt(max(0.0, r * r - (r - t) ** 2))
        return _lame(c, s, y, sorted(sens * a for a in S), lambda a: -(H - m - h0 - recul(a)), lambda a: H - m - h1 - recul(a), d0, d1, fin)
    A = (0, .03, .07, .13); n = [-L + t for t in A]; g = [-L + .035 + t for t in A]
    fond = lame(n + [-1.0, 0, 1.0] + [-a for a in n], 0, .13, -.006, .10, "interieur_noir"); p = p + lame(g + [-1.165], .035, .12, -.020, .02, f) + lame([.50, 1.27] + [-a for a in g], .035, .12, -.020, .02, f)
    p = p + lame([-1.15, 0, .485], .035, .12, -.012, .02, "rouge_vif") + lame([-1.13, 0, .465], .035, .12, -.026, .02, f, .048, .004)
    R = []; k = .127; x = -(4 * .62 + 3 * .22) * k / 2                                                # le texte se lit de bas en haut sur le loquet avant gauche
    for t in "PUSH":
        for x0, y0, x1, y1 in LETTRES[t]:
            a, b = sorted(-sens * (v - .5) * .18 for v in (y0, y1)); q0, q1 = sorted(c * sens * (x + v * k) for v in (x0, x1)); a, b = a + sens * .17, b + sens * .17; R.append((s + a, y - .031 * a + q0, s + b, y - .031 * a + q1))
        x += .84 * k
    p = p + _aplat(c, R, -.031, "rouge_vif") + _aplat(c, [(s + a - .028, y - .031 * a + b - .045, s + a + .028, y - .031 * a + b + .045) for a in (-2.01, 2.01) for b in (-.375, .375)], -.025, "interieur_noir")
    return fond + ferrure_loquet(c, s, y, sens), p          # logement, corps du loquet derriere la peau ; plaques


PALETTES = {1: (("PALETTE", 35.9, 0, 1), ("PALETTE_AR", 64.7, .12, -1)), -1: (("PALETTE", 38.9, 0, 1), ("PALETTE_AR", 65.0, .12, -1))}      # nom, station, decalage en hauteur, sens
LEVEE_PALETTE = 109.0                                                                                        # [V] 934 : la palette du loquet avant est droite dans l'image ; charniere a son bout arriere (l'autre bout tombe a 5 in de la photo)


def repere_palette(c, s, y, sens):
    """Repere d'une palette couchee : origine sur son axe, x vers le bout libre, z vers le dehors."""
    k = 2.05 * sens; o = ny(s + k, y - .031 * k, c, .10); z = normale(s, abscisse(s, y=y), c); x = ny(s - k, y + .031 * k, c, .10) - o; x = norme(x - (x @ z) * z); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, o; return M


def palette(c, s, y, sens):
    """Palette d'un loquet affleurant : les trois plaques visibles porte fermee, sur un profil en U dont les joues s'arretent avant le bout [V] (934), l'axe, et le petit crochet recourbe qui tenait le cadre, a mi-hauteur [V] (934 : 0,6 in de saillie). Dressee, porte ouverte."""
    M = repere_palette(c, s, y, sens); f = "alu_barre"; g = [(.0, -.10), (.10, -.17), (.42, -.17), (.72, -.31), (1.75, -.31), (3.78, -.17), (3.78, .062), (.0, .062)]      # joue, vue de cote : (vers le bout libre, dehors)
    J = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])                                  # contour (x, z) debite en travers
    p = bloc(adouci([(-.10, -.405), (4.24, -.405), (4.24, .405), (-.10, .405)], [0, .14, .14, 0], 45), .055, .092, 0, f)      # semelle sous les trois plaques
    for k in (-1, 1): p = p + bloc(g, *((.353, .397) if k > 0 else (-.353, -.397))[::k], 0, f).T(J)
    cyl = lambda x, z, r, n: garde_sens(revolution([(-.40, r), (.40, r)], n, "acier_usine")).T(repere((x, 0, z), (0, 1, 0)))
    p = p + cyl(0, 0, .062, 8) + revolution([(0, .075), (.03, .06), (.045, 0)], 7, "acier_usine", seuil=70).T(repere((2.04, .397, -.12), (0, 1, 0))) + revolution([(0, .075), (.03, .06), (.045, 0)], 7, "acier_usine", seuil=70).T(repere((2.04, -.397, -.12), (0, -1, 0))) + cyl(2.04, -.12, .045, 6)
    h = [(1.90, .05), (2.16, .05), (2.17, -.45), (2.08, -.80), (1.88, -1.05), (1.62, -1.14), (1.44, -1.08), (1.42, -.98), (1.60, -.99), (1.76, -.90), (1.87, -.72), (1.92, -.45)]      # crochet : il sort de la palette, puis redescend vers la porte
    return (p + bloc(h, -.085, .085, .014, "acier_usine", .014).T(J)).T(M) + loquet(c, s, y, sens)[1]


def palettes(c):
    """Les deux palettes d'une porte : [(nom sans le cote, piece)], et leurs charnieres pour articulations.py : {nom : point, axe, vers, angle}."""
    P_, A_ = [], {}
    for nom, s, k, sens in PALETTES[c]:
        y = yd(s) + 2.10 + k; M = repere_palette(c, s, y, sens); P_.append((nom, palette(c, s, y, sens))); A_[nom] = dict(point=[float(v) for v in M[:3, 3]], axe=[float(v) for v in np.cross(M[:3, 0], M[:3, 2])], vers=[float(v) for v in M[:3, 0]], angle=LEVEE_PALETTE)
    return P_, A_


def attache(c, s=50.55):
    """Petite attache a ressort en inox au bas de la porte : tete arrondie, languette, chacune dans son logement."""
    y = yd(s) + 2.77; S = lambda l: np.linspace(-l, l, 7); arc = lambda l: (lambda a: -.075 * (a / l) ** 2)
    return _lame(c, s, y, S(.318), lambda a: -.84, arc(.318), -.006, .08, "interieur_noir", 0) + _lame(c, s, y, (-.228, .228), lambda a: -2.02, lambda a: -.80, -.005, .08, "interieur_noir", 0) + \
        _lame(c, s, y, S(.285), lambda a: -.805, lambda a: -.035 - .06 * (a / .285) ** 2, -.034, .0, "inox_poli", 0) + _lame(c, s, y, (-.190, .190), lambda a: -1.985, lambda a: -.79, -.022, .0, "inox", 0)


def event_porte(c):
    """Petit event en demi-ogive, ouvert vers l'arriere, en tole polie ; saillie de 0,45 in [P] (09juco, N330KT)."""
    S0, S1, Y0, l, h, e = 58.60, 60.40, -.30, .785, .45, .060; T = (0, .02, .07, .16, .30, .50, .75, 1.0); n = 17; V, F, U, M = [], [], [], []

    def anneau(t, m, s):
        k = (1 - (1 - t) ** 2.2) ** .5; return [pt(s, abscisse(s, y=Y0 + (l - m) * k * math.cos(a)), c, .02 - (h - m) * k * math.sin(a)) for a in np.linspace(0, math.pi, n)]
    A = [anneau(t, 0, S0 + (S1 - S0) * t) for t in T] + [anneau(1.0, e, S1)] + [anneau(t, e, S0 + (S1 - S0) * t) for t in (.75, .50, .30, .16, .07)] + [anneau(0, e, S0 + .09)]
    V = np.array(A).reshape(-1, 3)
    for i in range(len(A) - 1):
        for j in range(n - 1):
            F.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j)); U.append([(j * .2 + (900 if i > 7 else 0), i * .25), (j * .2 + .2 + (900 if i > 7 else 0), i * .25), (j * .2 + .2 + (900 if i > 7 else 0), i * .25 + .25), (j * .2 + (900 if i > 7 else 0), i * .25 + .25)]); M.append("interieur_noir" if i > 7 else "inox_poli")
    K_ = lambda s: (l - e) * (1 - (1 - (s - S0) / (S1 - S0)) ** 2.2) ** .5
    return Piece().ajoute(V, F, U, M) + _lame(c, 0, Y0, [S0 + (S1 - S0) * t for t in (.12, .30, .50, .75, .985)], lambda s: -K_(s), K_, -.006, .02, "interieur_noir", 0) + _lame(c, 0, Y0, (S1 - .06, S1), lambda s: -l + .02, lambda s: l - .02, -.035, .02, "inox_poli", 0)      # seuil de l'ouverture


def loquets():
    """Deux loquets affleurants par porte (le second tourne d'un demi-tour), l'attache, l'event en demi-ogive ; platine de l'entree NACA a gauche. Places relevees sur la video (15:46) et les deux photos officielles."""
    out = {}
    for c, nom in ((1, "PORTE_G"), (-1, "PORTE_D")):
        m = 50.3 if c > 0 else 51.9; out[nom] = somme([loquet(c, s, yd(s) + 2.10 + k, sens)[0] for _, s, k, sens in PALETTES[c]]) + attache(c, m)      # les palettes, mobiles, sont a part : palettes()
        if c > 0: out[nom] = out[nom] + event_porte(c)
    out["CAPOT_INF"] = platine_naca()
    return out


# ------------------------------------------------------------------ dessous
def purges():
    """Dessous du capot, a gauche : mat de drainage noir, tube blanc, purge a corps six pans. Releves sur la photo de face de N964AR ; [P] tube a a -64,65 et mat juste derriere, accoles (N330KT, N960DH, F-HAHF, a 0,4 in pres) ; purge : profondeur a 0,5 in pres au mieux."""
    def au_ventre(x, a, vers=(0, -1, -.05)):
        return repere((x, y_bas(x, A_S - a), a), vers, (1, 0, 0))
    n = "noir_satin"
    mat = revolution([(-.16, 0), (-.16, .16), (-.02, .16), (-.02, .23), (.035, .23), (.055, .205), (.055, .165), (1.95, .145), (2.10, .145), (2.10, .10), (1.95, .10), (1.95, 0)], 16, n).T(au_ventre(14.22, -65.12))
    blanc = revolution([(-.16, 0), (-.16, .19), (.05, .19), (.09, .23), (.26, .23), (.30, .19), (.30, .135)], 12, n).T(au_ventre(14.22, -64.63)) + revolution([(.24, 0), (.24, .125), (1.58, .125), (1.62, .115), (1.62, .08), (1.45, .08), (1.45, 0)], 12, "teflon").T(au_ventre(14.22, -64.63))
    M = au_ventre(14.60, -68.75); corps = revolution([(-.16, 0), (-.16, .50), (-.01, .50), (-.01, .58), (.05, .58), (.08, .54), (.08, .46)], 20, n) + six_pans(.92, .86, fin=n, z0=.07, deux_faces=True) + revolution([(.90, .46), (1.02, .43), (1.32, .20), (1.42, .17), (2.28, .155), (2.32, .14), (2.32, .09), (2.15, .09), (2.15, 0)], 16, n)
    bouchon = tige(.36, .60, .10, 10, "peinture_blanche").T(repere((0, 0, .80), (1, .35, 0)))
    return mat + blanc + (corps + bouchon).T(M)


S_TIRANT, Y_TIRANT, FUT_TIRANT, COURSE_TIRANT = 64.5, -1.10, 19.40, 4.60          # [V] pivot sur la porte : l'axe du tirant, triangule sur six images, y perce la porte ouverte ; longueur du tube haut, course [E] (la bague du tube bas est a 5,7 in de son bout)
S_AGRAFE, Y_AGRAFE, H_AGRAFE = 46.8, -2.49, 1.25                                    # [V] 934 : agrafe noire qui retient le tirant replie ; axe de la barre rangee a 1,25 in sous la peau : elle passe devant le raidisseur du bas
R_CROCHET, R_HAUT, R_BAS = .14, .1775, .1925                                        # [V] tige verte 0,28 in ; tubes 0,355 et 0,385 in : 865, 873, 874, 876, 877, 854
SORTIE = ((90, 2.6, 1.05), (94, -.25, .75), (98, 0.0, 0.0))                          # fin du depliage : (image, degres avant l'accrochage, pouces de retrait de la tige) ; calcule pour que le crochet entre dans la bouche et descende dans son trou sans toucher (barre_capot/outils/trajet0.py)


def _tirant(c):
    """Geometrie du tirant : axe du pivot, direction rangee, angle, course, temps du mouvement, et passage du repere « porte ouverte » au repere range. Le pied est le bas du crochet, pose au fond du gros tube blanc du bati (pieces_bati.crochet_noeud)."""
    from pieces_bati import _struts, crochet_noeud
    l0 = abscisse(S_TIRANT, y=Y_TIRANT); q = pt(S_TIRANT, l0, c, 1.42); o = tourne_porte(q, c, OUVERTURE_PORTE); N = _struts(c)["noeud"]; F, G, E = crochet_noeud(c); L = float(np.linalg.norm(F - o)); replie = L - COURSE_TIRANT; u = (F - o) / L
    d0 = norme(pt(S_AGRAFE, abscisse(S_AGRAFE, y=Y_AGRAFE), c, H_AGRAFE) - q)                                                     # direction rangee, vers l'agrafe
    w = tourne_porte(np.array([q, q + u]), c, -OUVERTURE_PORTE); d1 = norme(w[1] - w[0]); ax = norme(np.cross(d0, d1)); ang = math.degrees(math.acos(float(np.clip(d0 @ d1, -1, 1)))); course = COURSE_TIRANT

    def range_(X):
        X = np.atleast_2d(tourne_porte(np.atleast_2d(np.asarray(X, float)), c, -OUVERTURE_PORTE)) - q; a = math.radians(-ang)
        X = X * math.cos(a) + np.cross(ax, X) * math.sin(a) + np.outer(X @ ax, ax) * (1 - math.cos(a)); return X + q - d0 * course
    # quart de tour : barre rangee, le crochet se couche contre la porte, pointe vers la charniere
    X = range_(np.array([F, G])); h = X[1] - X[0]; h = norme(h - (h @ d0) * d0); s_ = A_S - X[0][2]; l_ = abscisse(s_, y=float(X[0][1])); w = pt(s_, l_ - .5, c) - pt(s_, l_ + .5, c); w = norme(w - (w @ d0) * d0); vrille = math.degrees(math.atan2(float(np.cross(h, w) @ d0), float(h @ w)))
    temps = dict(temps=([(70, 0.0)] + [(i, (ang - a) / ang) for i, a, _ in SORTIE], [(70, 0.0)] + [(i, (course - r) / course) for i, _, r in SORTIE]), vrille=vrille)
    return dict(q=q, ax=ax, d0=d0, ang=ang, L=L, course=course, F=F, u=u, range_=range_, n=normale(S_TIRANT, l0, c), replie=replie, bouche=np.array(N[0], float), vers=norme(np.array(N[1], float) - np.array(N[0], float)), G=G, E=E, temps=temps)


def _rivet(r=.065, h=.045, n=10, fin="alu_brut"):
    """Tete de rivet ronde, base en z = 0."""
    return revolution([(-.01, r), (.008, r), (h * .62, r * .80), (h, r * .36), (h, 0)], n, fin, seuil=70)


def _serti(p, d, x, l=.27, fin="alu_brut"):
    """Manchon d'aluminium serti, ovale, deux empreintes de pince ; centre p, axe d, grand cote suivant x."""
    k = l / .27; return revolution([(-.135 * k, .030), (-.135 * k, .058), (-.12 * k, .068), (-.075 * k, .068), (-.055 * k, .054), (-.02 * k, .054), (0, .068), (.02 * k, .054), (.055 * k, .054), (.075 * k, .068), (.12 * k, .068), (.135 * k, .058), (.135 * k, .030)], 10, fin, seuil=80).T(repere(p, d, x) @ np.diag([1.35, .85, 1, 1]))


def tirant_porte(c=1):
    """Tirant telescopique de la porte, range le long du panneau quand elle est fermee : tube haut articule sur la porte, tube bas coulissant (diametres 9,0 et 9,8 mm), prolonge par une tige verte en Z
    qui entre dans la bouche du gros tube blanc du bati et ressort par un trou dessous, ou une epingle la verrouille. Rend le tube haut, le tube bas avec son crochet, son epingle et son cable, et la geometrie du mouvement."""
    T = _tirant(c); q, ax, d0, R = T["q"], T["ax"], T["d0"], T["replie"]; M = repere(q, d0, ax); f, a_ = "alu_barre", "acier_usine"; r0, r1, rc = R_HAUT, R_BAS, R_CROCHET; W = lambda x, y, s: np.array([c * x, y, A_S - s])
    # --- tube haut : embout usine a oeil plat, bague, tube
    fut = garde_sens(revolution([(.74, r0), (FUT_TIRANT - .02, r0), (FUT_TIRANT, r0 - .012), (FUT_TIRANT, r0 - .045)], 16, f, seuil=50).T(M))
    fut = fut + revolution([(.38, .155), (.45, .213), (.70, .213), (.76, .205), (.78, r0 + .002)], 16, a_, seuil=25).T(M) + revolution([(.96, r0), (.975, r0 + .016), (1.105, r0 + .016), (1.12, r0)], 16, f, seuil=60).T(M)      # embout, bague sertie
    Mo = repere(q, ax, d0); fut = fut + bloc(enveloppe([(0, 0, .30), (.42, 0, .165)], 18), -.125, .125, .02, a_, .02).T(Mo) + somme([revolution([(.008, .055), (.026, .043), (.035, 0)], 8, f, seuil=70).T(repere(q + d0 * 1.04, k) @ tra(0, 0, r0 + .010)) for k in (ax, -ax)])
    # --- tout le reste est trace porte ouverte, barre accrochee, puis ramene a la position rangee
    u, F, G, E, m = T["u"], T["F"], T["G"], T["E"], T["bouche"]; cote = norme(np.cross(u, (0, 0, 1.0))) * c; cote = cote if cote[0] * c > 0 else -cote; ar = norme(np.cross(cote, u)); ar = ar if ar[2] < 0 else -ar      # cote = vers nous, ar = arriere
    axe = lambda y: F - u * ((y - F[1]) / -u[1]); z1 = R - .655; z0 = z1 - 5.70; bas = F - u * .655                                 # bas : bout du tube, 0,65 in au-dessus du coude
    # tige verte : droite, coude de 0,36 in, longe le fond du gros tube, coude serre au-dessus du trou, bout chanfreine nu
    b_ = norme(E - G); H = coude([bas - u * .10, F, G, E - b_ * .07], [.36, .17], 11); n_ = 16; xb = np.array([-c, 0, 0.0])
    for t_ in list(np.gradient(H, axis=0)[1:-1]) + [b_]: xb = norme(xb - (xb @ norme(t_)) * norme(t_))                            # meme depart angulaire que la tige, sinon son bout fait des dents
    p = garde_sens(balaye(H, rc, n_, "vert_crochet", bouts=False, lg=5.0, aplat=(1, 1, (-c, 0, 0))) + revolution([(-.01, rc + .001), (.030, rc - .002), (.07, rc - .042), (.07, 0)], n_, a_, seuil=35).T(repere(E - b_ * .07, b_, xb)))
    # petit rivet qui tient la tige dans le tube, languette rivetee cote arriere, son bout replie perce, manchon serti du haut
    p = p + _rivet(.060, .040).T(repere(axe(11.13), cote * .96 + ar * -.28) @ tra(0, 0, r1 - .004)) + _rivet(.060, .034).T(repere(axe(11.13), -cote * .96 + ar * .28) @ tra(0, 0, r1 - .004))
    nl = norme(cote * .17 + ar * .985); xl = norme(np.cross(-u, nl)); e = .045; B = axe(11.44) + nl * (r1 - .002); Ml = np.eye(4); Ml[:3, 0], Ml[:3, 1], Ml[:3, 2], Ml[:3, 3] = xl, -u, nl, B; Ml[:3, 0] = np.cross(Ml[:3, 1], Ml[:3, 2]); g = 38.0; hb, ht = .66, .42; k = "champagne"
    arc = lambda r, a0, a1, cy, n=8: [(r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    Mh = Ml @ tra(0, hb, 0) @ rot("X", g); p = p + bloc(arc(.150, 180, 360, .150) + [(.150, hb + e * .34), (-.150, hb + e * .34)], 0, e, .006, k, .006).T(Ml) + bloc([(-.150, -.002), (.150, -.002)] + arc(.150, 0, 180, ht - .150), 0, e, .006, k, .006, trous=[[(.055 * math.cos(t), ht - .165 + .055 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)]]).T(Mh)
    rv = (Ml @ np.array([0, .31, e, 1]))[:3]; p = p + _rivet(.078, .055, 12).T(repere(rv, nl)) + _rivet(.066, .040).T(repere(rv - nl * (2 * r1 + e - .004), -nl))
    trou = (Mh @ np.array([0, ht - .165, e / 2, 1]))[:3]; nh = Mh[:3, 2]
    K1 = W(20.90, 12.34, 65.50); dk = norme(W(21.16, 12.25, 65.90) - K1); zz = norme(np.cross(dk, nh)); p = p + _serti(K1, dk, zz)
    # cable d'acier fin, gaine claire en haut, nu ensuite ; passe devant le gros tube et redescend a l'epingle [V] 865, 873, 874, 877, 854
    C = souple([K1 + dk * .12, W(21.16, 12.25, 65.90), W(21.43, 11.78, 66.42), W(21.60, 11.14, 66.76), W(21.64, 10.55, 66.80), W(21.50, 10.02, 66.56), W(21.24, 9.70, 66.24), W(21.02, 9.55, 66.02)], .11); lc = longueur(C); ig = int(np.argmin(np.abs(C[:, 1] - 11.20) + 9 * (lc < .5)))
    p = p + balaye(allege(C[:ig + 1], 5, .5), .030, 8, "patin_beige", lg=5.0) + balaye(allege(C[ig - 1:], 5, .5), .020, 8, "inox", lg=5.0)      # [V] fil gaine de 1,5 mm (865)
    boucle = lambda a, b, t, w, n=7: [a + (b - a) * (.5 - .5 * math.cos(math.pi * i / n)) + w * math.sin(math.pi * i / n) for i in range(n + 1)]
    b0 = K1 - dk * .12; p = p + balaye(np.array([b0 + zz * .035, trou + nh * .055 + zz * .05, trou + nh * .060, trou - nh * .035, trou - nh * .055 - zz * .02, trou - nh * .02 - (Mh[:3, 1]) * -.115, b0 - zz * .035]), .019, 6, "inox")      # boucle du cable dans la languette
    # epingle beta : un fil d'acier ; branche droite dans le trou de la tige, oeil devant, branche galbee sous le bout, deux queues a l'arriere
    y = lambda s: float(E[1]) + s; xe = float(E[0]) * c; se = A_S - float(E[2]); Q = lambda dx, dy, ds: W(xe + dx, y(dy), se + ds)
    fil = [Q(-.03, .045, .50), Q(-.015, .085, .34), Q(0, .095, .15), Q(0, .095, 0), Q(.02, .092, -.15), Q(.085, .045, -.33)]; o_ = Q(.20, .015, -.615); ro = .105
    fil += [o_ + np.array([c * .010 * i, ro * math.sin(t), -ro * math.cos(t) * -1]) * [1, 1, 1] for i, t in enumerate(np.radians([-118, -80, -40, 0, 40, 80, 115]))]
    fil += [Q(.235, .070, -.42), Q(.215, -.010, -.24), Q(.165, -.045, -.12), Q(.135, -.055, 0), Q(.150, -.040, .12), Q(.165, -.075, .26), Q(.175, -.150, .40)]
    p = p + balaye(allege(souple(fil, .055), 14, .3), .0235, 8, "inox", lg=5.0)
    # manchon serti du bas, sa boucle dans l'oeil, anneau brise
    K2 = W(20.93, 9.505, 65.90); d2 = norme(W(20.86, 9.43, 65.70) - W(21.02, 9.55, 66.02)); x2 = norme(np.cross(d2, (1, 0, 0))); p = p + _serti(K2, d2, x2, .25)
    b1 = K2 + d2 * .11; w_ = o_ + np.array([0, ro, 0]); p = p + balaye(np.array([b1 + x2 * .03, w_ + np.array([c * .075, .045, .0]), w_ + np.array([c * .03, -.055, .03]), w_ + np.array([-c * .055, -.03, .0]), w_ + np.array([-c * .04, .05, -.03]), b1 - x2 * .03]), .019, 6, "inox")
    ra = .150; oa = o_ + np.array([-c * .02, -.02, ro + ra - .045]); na = norme((.80 * c, .15, .55)); p = p + balaye(np.array([oa + ra * (math.cos(t) * norme(np.cross((0, 1, 0), na)) + math.sin(t) * norme(np.cross(na, np.cross((0, 1, 0), na)))) + na * .030 * (t / (2 * math.pi) - .8) for t in np.linspace(0, 3.4 * math.pi, 31)]), .0145, 6, "acier_usine", lg=5.0)
    p.v = T["range_"](p.v)
    # --- tube bas : levre a la jonction, bouton a ressort et sa fente, bout net autour de la tige verte
    tb = revolution([(z0 + .35, r0 + .002), (z0 + .010, r0 + .002), (z0, r0 + .008), (z0, r1 - .006), (z0 + .012, r1), (z1 - .012, r1), (z1, r1 - .010), (z1, rc + .012), (z1 - .10, rc + .012)], 20, f, seuil=40).T(M)
    w = T["range_"](np.array([F, F + cote * .8 + ar * .6])); k = norme(w[1] - w[0]); k = norme(k - (k @ d0) * d0); M_ = repere(q + d0 * z0, k, d0)                       # [V] bouton a 0,3 in sous la levre, petite entaille sombre (854)
    tb = garde_sens(tb) + bloc(adouci([(-.004, -.034), (.17, -.034), (.17, .034), (-.004, .034)], [0, .03, .03, 0], 45), r1 - .05, r1 + .0025, .0, "interieur_noir").T(M_) + revolution([(r1 - .03, .060), (r1 + .004, .060), (r1 + .030, .046), (r1 + .036, .02), (r1 + .036, 0)], 12, a_, seuil=70).T(M_ @ tra(.34, .0, 0)) + revolution([(r1 - .02, .078), (r1 + .002, .078), (r1 + .002, 0)], 12, "interieur_noir").T(M_ @ tra(.34, .0, 0))
    return fut, tb + p, T


def ferrures_tirant(c=1):
    """Chape du tirant boulonnee a la porte [E], son axe, son ecrou et sa goupille ; agrafe noire a ressort qui retient le tirant replie, et patin beige clair [V] (934)."""
    T = _tirant(c); q, ax, n = T["q"], T["ax"], T["n"]; g, v = "primaire_vert", "visserie"; z = norme(np.cross(n, ax)); H = 1.42 - EP; p = Piece()
    for k in (-1, 1):                                                                                                         # deux oreilles, pied elargi, bossage autour de l'axe
        O_ = [(H - .02, -.62), (H - .02, .62), (H - .16, .60)] + [(.30 * math.cos(a), .30 * math.sin(a)) for a in np.linspace(math.radians(48), math.radians(312), 13)] + [(H - .16, -.60)]
        p = p + bloc(O_, -.040, .040, .014, g, .014).T(repere(q + ax * k * .205, ax, n)) + revolution([(.03, .19), (.062, .19), (.070, .18), (.070, 0)], 18, g, seuil=35).T(repere(q + ax * k * .205, ax * k))
    p = p + bloc(rect(1.90, 1.34, .24), -.03, .055, .015, g).T(repere(q + n * (H - .01), -n, z)) + aux(bombee(.135, v), [(x_, y_) for x_ in (-.72, .72) for y_ in (-.46, .46)], .055).T(repere(q + n * (H - .01), -n, z))
    p = p + tige(-.36, .56, .095, 14, "acier_usine").T(repere(q, ax)) + (revolution([(0, .19), (.03, .19), (.03, .1)], 16, v) + six_pans(.30, .13, fin=v, z0=.03, deux_faces=True)).T(repere(q - ax * .275, -ax)) + (revolution([(0, .19), (.03, .19), (.03, .1)], 16, v) + six_pans(.30, .17, fin=v, z0=.03, deux_faces=True)).T(repere(q + ax * .275, ax))
    p = p + balaye(np.array([q + ax * .51 + z * .19, q + ax * .51 - z * .15, q + ax * .55 - z * .17, q + ax * .565 - z * .10]), .020, 6, "inox")                      # goupille fendue
    # agrafe : deux levres evasees sur une embase vissee
    m = q + T["d0"] * float((A_S - 46.50 - q[2]) / T["d0"][2]); s_ = -3.85 - m[2]; l_ = abscisse(s_, y=float(m[1])); n = normale(s_, l_, c); d = T["d0"]; y = norme(np.cross(n, d)); h = H_AGRAFE - EP; b = "noir_satin"
    K_ = [math.radians(k) for k in range(-138, 139, 23)]; arc = lambda r, x, y_: [(-x, y_)] + [(r * math.sin(k), r * math.cos(k)) for k in K_] + [(x, y_)]; U, W_ = arc(.203, .268, -.29), arc(.253, .311, -.262)      # section : (ecart, hauteur vers la porte), bouts evases
    p = p + bloc(U + W_[::-1], -.24, .24, .012, b, .012).T(repere(m, d, y))
    A = [(-.30, h + .01), (-.30, h - .075), (-.155, h - .15), (-.120, .225), (.120, .225), (.155, h - .15), (.30, h - .075), (.30, h + .01)]; p = p + bloc(A[::-1], -.17, .17, .014, b, .014).T(repere(m, d, y)) + aux(_rivet(.055, .035, 10, v), [(0, 0)]).T(repere(m + n * (h - .078) + y * .235, -n)) + aux(_rivet(.055, .035, 10, v), [(0, 0)]).T(repere(m + n * (h - .078) - y * .235, -n))
    return p + bloc(rect(1.50, .38, .09, pas=30), -.02, .40, .07, "patin_beige").T(_ici(44.65, yd(44.65) + 4.0, c, EP))


def charniere(c):
    """Axe de charniere d'une porte : point avant, direction vers l'arriere. Droite la mieux placee sous la peau, a 0,10 a 0,23 in d'elle ; bas de la feuille a la hauteur lue sur la video."""
    a = pt(32.6, abscisse(32.6, x=X_CHARN), c, .20); b = pt(69.0, abscisse(69.0, x=X_CHARN), c, .15); return a, norme(b - a)


def tourne_porte(P, c, deg):
    """Applique l'ouverture de la porte (deg > 0) a des points."""
    a, u = charniere(c); t = math.radians(deg) * (-c); P = np.atleast_2d(np.asarray(P, float)) - a; r = P * math.cos(t) + np.cross(u, P) * math.sin(t) + np.outer(P @ u, u) * (1 - math.cos(t)) + a
    return r if len(r) > 1 else r[0]
