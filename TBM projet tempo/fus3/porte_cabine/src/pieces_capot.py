# -*- coding: utf-8 -*-
"""Capot moteur du TBM 960, prise d'air et echappements.
La peau est definie par des coupes a stations s (pouces derriere le cone). Demi-largeurs, dessus et dessous : trois vues officielles Daher ;
flancs, ligne de crete du menton et coupe du joint avant : photo officielle calee sur l'helice ; details : images et video de l'utilisateur."""
import math
from functools import lru_cache
import numpy as np
from geo import *
from formes import *
from cotes import _pchip
import cotes_moteur as K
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
        28.5: ((17.90, -13.70), (17.8, -14.3), (17.7, -14.85), (17.65, -15.40), (17.25, -18.1), (16.1, -21.4), (12.9, -23.25)),
        32.: ((18.85, -14.20), (18.65, -15.0), (18.5, -15.70), (18.3, -16.40), (17.6, -19.0), (16.4, -21.5), (13.4, -23.35)),
        40.: ((20.75, -14.20), (20.5, -15.0), (20.25, -15.7), (19.95, -16.4), (18.75, -19.0), (16.9, -21.5), (13.7, -23.40)),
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


@lru_cache(None)
def _coupes(s, f=1):
    if s <= 7.6:
        h, b = _analytique(s, f)
    elif s >= 10.4:
        h, b = _releve(s, f)
    else:
        t = (s - 7.6) / 2.8; t = t * t * (3 - 2 * t); u, v = _analytique(s, f), _releve(s, f); h, b = [p * (1 - t) + q * t for p, q in zip(u, v)]
    return np.vstack([_sup(s, N_HAUT * f), h[1:]]), b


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


def pt(s, l, c=1, d=0.0):
    """Point de la peau a la longueur curviligne l, decale de d vers l'interieur, cote c."""
    P, L = _coupe(s); q = np.array([np.interp(l, L, P[:, i]) for i in (0, 1)])
    if d:
        e = .12; a = np.array([np.interp(l - e, L, P[:, i]) for i in (0, 1)]); b = np.array([np.interp(l + e, L, P[:, i]) for i in (0, 1)]); f = l / L[-1]; ds = .25; P1, L1 = _coupe(s + ds); P0, L0 = _coupe(max(.25, s - ds))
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


def nappe(grille, c, d0, d1, fin, fin_bas=None, fin_cote=None, fin_bout=None):
    """Plaque epaisse posee sur la peau : grille[i][j] = (s, l), comprise entre les decalages interieurs d0 (dehors) et d1 (dedans)."""
    m, n = len(grille), len(grille[0]); f0 = d0 if callable(d0) else (lambda i, j: d0); f1 = d1 if callable(d1) else (lambda i, j: d1)
    A = np.array([[pt(*grille[i][j], c, f0(i, j)) for j in range(n)] for i in range(m)]); B = np.array([[pt(*grille[i][j], c, f1(i, j)) for j in range(n)] for i in range(m)])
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


def exterieur():
    r = RANGS_AV + RANGS_AR; ri = [s for s in r if s >= S_LEVRE]
    p = _bandes(r, haut, EXT) + _bandes(ri, bas, EXT) + _bouchon(_boucle(haut(.25)), .25, EXT) + _bouchon(_boucle(bas(S_LEVRE)), S_LEVRE, EXT) + _bouchon(_boucle(demi(S_FIN)), S_FIN, EXT)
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
    R = [(-.2, .72), (.62, .70), (.9, .40), (1.3, e), (2.4, e), (3.6, e), (5.0, e), (6.2, e), (7.4, e + .05), (8.6, e + .1), (9.75, e + .1)]
    H = lambda s: haut(min(s, 5.0)) if s < 5.0 else _av(s)
    S = [np.c_[_boucle(_reduit(_av(max(.25, s)), k, pas)), np.full(len(_boucle(_reduit(_av(max(.25, s)), k, pas))), A_S - s)] for s, k in R]
    out.append(loft(S, INT, bouts=(True, True)))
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
    return spline(P, (1, 0), (-1, 0), (3, 4, 5, 5, 6, 6, 7))


# ------------------------------------------------------------------ ecopes laterales
_yu = _pchip([6.9, 8.4, 10.4, 12, 14.3, 16.4, 18.0, 19.5, 21.0, 22.8], [-6.50, -6.38, -6.22, -6.05, -5.58, -4.95, -4.25, -3.72, -3.46, -3.40])
_yl = _pchip([6.9, 8.4, 10.4, 13.4, 16.4, 18.0, 19.5, 21.0, 22.8], [-6.57, -6.88, -7.22, -7.75, -8.42, -9.05, -9.92, -10.80, -11.42])
S_ECOPE = (6.95, 22.35)


def _prof(s):
    t = np.clip((s - S_ECOPE[0]) / (S_ECOPE[1] - S_ECOPE[0]), 0, 1); return 2.75 * t ** 1.35


def outil_ecope(c, e=0.0, fin="capot_ext"):
    """Volume retire pour l'ecope ; e : surepaisseur pour la cuvette."""
    ss = list(np.linspace(S_ECOPE[0] - e * 1.5, S_ECOPE[1] + e, 26)); G = []
    for s in ss:
        sc = float(np.clip(s, 6.92, 22.7)); a, b = abscisse(sc, y=float(_yu(sc)) + e), abscisse(sc, y=float(_yl(sc)) - e); G.append([(sc if abs(sc - s) < .3 else s, a + (b - a) * j / 8) for j in range(9)])
    for i, s in enumerate(ss):
        G[i] = [(s, l) for _, l in G[i]]
    return nappe(G, c, -.8, lambda i, j: float(_prof(ss[i])) + e + .015, fin)


def outil_conduit(c, e=0.0, fin="interieur_noir"):
    """Entree d'air proprement dite, sous la levre arriere de l'ecope."""
    G = []; ss = np.linspace(21.9, 28.0 + e, 6)
    for s in ss:
        a, b = abscisse(22.35, y=float(_yu(22.35)) - .35 + e), abscisse(22.35, y=float(_yl(22.35)) + .45 - e); G.append([(s, a + (b - a) * j / 6) for j in range(7)])
    return nappe(G, c, .55 - e, 2.76 + e, fin)


# ------------------------------------------------------------------ decoupe et tubes d'echappement
DEC_S, DEC_Y, DEC_R = 14.2, .12, 4.33
# Tubulure relevee sur six images de la video (19:31 a 19:34, sortie gauche vue de l'arriere) et sur la photo officielle, recoupee avec les vues de dessus et de face.
AXE_ECH = [(9.42, 16.71, -.55), (10.6, 16.1, -.46), (12.5, 15.2, -.22), (14.4, 14.35, -.03), (16.2, 13.95, .03), (18.2, 14.25, .02), (20.0, 15.4, -.03), (21.4, 17.05, -.07), (22.6, 19.2, -.12), (23.75, 21.6, -.19), (25.15, 24.3, -.29), (26.65, 27.4, -.43), (28.0, 30.1, -.58), (29.25, 32.6, -.72)]      # (x, s, y)
LARG_ECH, HAUT_ECH, EXPO_ECH = ([0, 1, 7, 11, 20], [4.45, 4.42, 4.0, 3.92, 3.87]), ([0, 1, 7, 11, 16, 22, 28], [4.45, 4.42, 3.6, 3.36, 3.22, 3.14, 2.92]), ([0, 11], [2, 2.10])      # longueur le long de l'axe : demi-largeur, demi-hauteur, exposant
COUPE_ECH = [(29.5, 20.55), (28.6, 20.95), (27.95, 21.32), (27.62, 21.56), (27.1, 21.98), (26.45, 22.61), (25.77, 23.46), (25.14, 24.54), (24.64, 25.83), (24.40, 27.1), (24.38, 28.32), (24.53, 29.40), (24.70, 30.45), (24.25, 30.64), (24.02, 30.72), (23.0, 30.95)]      # (x, s) : coupe en creux, puis bout tronque
EP_ECH = .05


def _tube_ech(c, e, cordon=0.0):
    """Anneaux du tube, e pouces sous la surface exterieure. cordon : saillie des deux soudures longitudinales, a mi-hauteur (paroi interieure)."""
    P = np.array([(x, y, A_S - s) for x, s, y in AXE_ECH]); S = souple(P, .8); L = longueur(S); out = []; n = 48; t = np.linspace(0, 2 * math.pi, n, endpoint=False); q = np.zeros(n)
    if cordon:
        w = np.array([-.030, -.014, .014, .030]); t = np.r_[t[1:n // 2], math.pi + w, t[n // 2 + 1:], 2 * math.pi + w]; q = np.r_[np.zeros(n // 2 - 1), 0, cordon, cordon, 0, np.zeros(n // 2 - 1), 0, cordon, cordon, 0]
    for i in range(len(S)):
        d = norme(S[min(i + 1, len(S) - 1)] - S[max(i - 1, 0)]); up = np.array([0, 1.0, 0]); lat = norme(np.cross(up, d)); a, b, ex = np.interp(L[i], *LARG_ECH) - e, np.interp(L[i], *HAUT_ECH) - e, 2 / np.interp(L[i], *EXPO_ECH)
        out.append([S[i] + lat * (a - k) * np.sign(math.cos(u)) * abs(math.cos(u)) ** ex + up * b * np.sign(math.sin(u)) * abs(math.sin(u)) ** ex for u, k in zip(t, q)])
    out = [np.array(q) * [c, 1, 1] for q in out]
    return out


def echappement(c=1):
    """Tube d'echappement : paroi mince polie, coude vers l'arriere, sortie coupee en creux et tronquee au bout, soudures des deux demi-coquilles a l'interieur."""
    KW = dict(souder=0); ext = _tube_ech(c, 0); inn = _tube_ech(c, EP_ECH, .020)
    d = norme(inn[0].mean(0) - inn[2].mean(0)); inn[0] = inn[0] + d * .4
    o = objet(loft(ext, "echappement", bouts=(True, True), lg=60), "ECHAPPEMENT", **KW); i = objet(loft(inn, "echappement_int", bouts=(True, True), lg=60), "dedans", **KW)
    cut = COUPE_ECH + [(23.0, 40), (44, 40), (44, COUPE_ECH[0][1])]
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
    ll = longueur(np.vstack([C, C[:1]])); k = 40                                          # vis de fixation sur le pourtour
    for i in range(k):
        u = (i + .5) / k * ll[-1]; q = np.array([np.interp(u, ll, np.r_[C[:, j], C[0, j]]) for j in (0, 1)]); a = np.array([np.interp((u + .1) % ll[-1], ll, np.r_[C[:, j], C[0, j]]) for j in (0, 1)]) - q; m = norme((a[1], -a[0])); m = m if m @ (q - [0, y0]) > 0 else -m
        p = p + revolution([(0, .13), (.012, .125), (.012, .05), (-.01, .04), (-.01, 0)], 8, "visserie").T(repere((*(q - m * .10), A_S - S_LEVRE + .30), (*m, .33)))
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


X_COL = 7.35


def col_prise():
    """Tole polie du creux entre le cone et la levre : couvre-joint central, doublures et vis."""
    f = "tole_polie"; n1, n2 = 14, 8; memo = {}

    def rail(x):
        x = abs(float(x)); k = round(x, 4)
        if k not in memo:
            sa = S0 + .047 * x * x; H = [.42 + (sa - .42) * math.sin(math.pi / 2 * i / n1) for i in range(n1)]; B = [sa - (sa - S_LEVRE - .02) * (1 - math.cos(math.pi / 2 * i / n2)) for i in range(1, n2 + 1)]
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
    p, G, N = bande(np.linspace(-X_COL, X_COL, 41), -.03, .05); p = p + bande(np.linspace(-.21, .21, 3), .04, .075)[0] + bande(np.linspace(-.035, .035, 3), .07, .10)[0]
    for c in (-1, 1):
        p = p + bande(np.linspace(c * 5.95 - .15, c * 5.95 + .15, 3), .04, .075)[0] + bande(np.linspace(c * 6.66 - .05, c * 6.66 + .05, 3), .04, .062, fin="gaine_noire")[0]
        for x, js in ((7.02, (2, 5, 9, 13, 16)), (6.38, (17, 19))):
            _, g, m = bande(np.array([c * x - .1, c * x, c * x + .1]), 0, .05)
            for j in js:
                p = p + tete(.17).T(repere(g[1, j] + m[1, j] * .052, m[1, j]))
    p.angle = 50.0; return p


NACA = (38.0, -18.95, 8.9, 2.3, 1.15)                                                                      # releve sur la photo


# ------------------------------------------------------------------ lignes de separation des panneaux
yd = lambda s: -6.12 - (s - 32.0) * .031                                                                    # bas des portes
yj = lambda s: 2.13 - .065 * (s - 25.5)                                                                     # joint horizontal du capot avant, derriere l'echappement (video, 19:33) ; devant, il suit l'axe
JEU = .028; X_BANDE = 3.35; X_CHARN = 3.365; OUVERTURE_PORTE = 105.0
sj = lambda y: 31.54 + .03 * y                                                                             # joint avant, releve sur la photo


def _prisme(poly, x0, x1, fin=EXT):
    """Prisme de profil (s, y) entre deux plans x."""
    return extrusion([(-(A_S - s), y) for s, y in poly], x0, x1, fin=fin).T(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.0]]))


def panneaux():
    """Tous les panneaux composites, obtenus en decoupant une coque epaisse unique. Rend un dictionnaire d'objets."""
    import bpy
    KW = dict(souder=1e-4); coque = objet(exterieur(), "COQUE", **KW); creux = [objet(q, "creux%d" % i, **KW) for i, q in enumerate(interieurs())]
    elargi = [objet(outil_ecope(c, .13, INT), "e", **KW) for c in (1, -1)] + [objet(outil_conduit(c, .10, INT), "f", **KW) for c in (1, -1)] + [objet(naca(c, *NACA, fin=INT, bout=INT, e=.10), "n", **KW) for c in (1, -1)] + [objet(biais(1, i, .10).finition(INT), "v", **KW) for i in range(3)]
    booleen(creux[0], elargi[:2]); booleen(creux[2], elargi); jette(*elargi)
    T = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.0]]); trous = []
    for c in (1, -1):
        trous += [objet(outil_ecope(c), "ecope", **KW), objet(outil_conduit(c), "conduit", **KW)]
        trous.append(objet(extrusion(cercle(-(A_S - DEC_S), DEC_Y, DEC_R, 72), *((8, 30) if c > 0 else (-30, -8)), fin=EXT).T(T), "decoupe", **KW))
    # rejets du separateur, volets obliques, petite entree NACA
    Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]])
    for x in (-3.2, 3.2):
        trous.append(objet(extrusion(rect(5.45, 6.05, .5, x, 47.6), -30, -21, fin=EXT).T(Q), "rejet", **KW))
    trous += [objet(biais(1, i), "volet", **KW) for i in range(3)] + [objet(naca(c, *NACA), "naca", **KW) for c in (1, -1)]
    booleen(coque, creux + trous); jette(*(creux + trous)); out = {}
    B = 60.0; ya, yb = yj(DEC_S), yj(sj(yj(31.5))); g = lambda y: sj(y) - JEU; h = lambda y: sj(y) + JEU; z = 69.3 - JEU
    P = dict(CAPOT_AV_SUP=_prisme([(-5, JEU), (DEC_S, JEU), (DEC_S, ya + JEU), (g(yb), yb + JEU), (g(B), B), (-5, B)], -B, B), CAPOT_AV_INF=_prisme([(-5, -JEU), (DEC_S, -JEU), (DEC_S, ya - JEU), (g(yb), yb - JEU), (g(-B), -B), (-5, -B)], -B, B),      # le decrochement tombe dans la decoupe d'echappement
             PORTE_G=_prisme([(h(yd(32)), yd(32) + JEU), (z, yd(69.3) + JEU), (z, B), (h(B), B)], X_BANDE + JEU, B), PORTE_D=_prisme([(h(yd(32)), yd(32) + JEU), (z, yd(69.3) + JEU), (z, B), (h(B), B)], -B, -X_BANDE - JEU),
             BANDE_CENTRALE=_prisme([(h(0), 0), (z, 0), (z, B), (h(B), B)], -X_BANDE + JEU, X_BANDE - JEU), CAPOT_INF=_prisme([(h(yd(32)), yd(32) - JEU), (z, yd(69.3) - JEU), (z, -B), (h(-B), -B)], -B, B),
             VIROLE_AR=_prisme([(69.3 + JEU, -B), (80, -B), (80, B), (69.3 + JEU, B)], -B, B))
    for nom, q in P.items():
        o = coque.copy(); o.data = coque.data.copy(); o.name = nom; bpy.context.scene.collection.objects.link(o); k = objet(q, "k", **KW); booleen(o, [k], "INTERSECT"); jette(k); nettoie(o, .25, lisse=30); out[nom] = o
    jette(coque)
    return out


def naca(c, s0, y0, lg, larg, prof, fin=EXT, bout="interieur_noir", e=0.0):
    """Petite entree NACA : rampe et bouche ; e : surepaisseur pour la cuvette interieure."""
    t = np.linspace(0, 1, 12); w = np.interp(t, [0, .15, .3, .45, .6, .75, .9, 1], [.08, .11, .19, .33, .55, .80, .97, 1.0]) * larg / 2 + e; G = []
    for a, b in zip(t, w):
        s = s0 + lg * a + (e if a == 1 else 0) - (e if a == 0 else 0); l0 = abscisse(s, y=y0); G.append([(s, l0 + b * k) for k in (-1, -.5, 0, .5, 1)])
    return nappe(G, c, -.5, lambda i, j: .02 + e + prof * t[i] ** 1.25, fin, fin_bout=bout)


def biais(c, i, e=0.0):
    """Volet oblique du capot inferieur : cuvette noire de faible profondeur."""
    k = 3.3 * i; P = [(9.4 + .12 * i - e, 39.4 + k - e), (13.7 + e, 37.9 + k - e), (13.7 + e, 39.5 + k + e), (9.4 + .12 * i - e, 41.0 + k + e)]
    return extrusion(P if e else adouci(P, .15), -30, -22.75 + e, fin="interieur_noir").T(np.array([[c, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]]))


# ------------------------------------------------------------------ interieur des portes et du capot avant
def raidisseurs(c=1):
    """Raidisseurs en omega et bordures de la face interieure d'une porte."""
    p = Piece(); f = INT
    for s in (40.6, 50.4, 60.2):
        a, b = abscisse(s, x=5.6), abscisse(s, y=yd(s) + 2.4); n = 13; larg = lambda j: 1.25 if 0 < j < n - 1 else .95
        for d0, d1, k in ((EP - .02, .95, .62), (EP - .02, .24, 1.0)):
            G = [[(s + q * larg(j) * k, a + (b - a) * j / (n - 1)) for j in range(n)] for q in (-1, -.55, .55, 1)]
            p = p + nappe(G, c, d0, (lambda i, j, D=d1: D if 0 < i < 3 and 0 < j < n - 1 else (.16 if D > .5 else D)), f)
    for s0, s1 in ((32.25, 33.6), (67.7, 69.05)):
        a = lambda s: abscisse(s, x=4.9); b = lambda s: abscisse(s, y=yd(s) + .2); n = 13; p = p + nappe([[(s, a(s) + (b(s) - a(s)) * j / (n - 1)) for j in range(n)] for s in (s0, s1)], c, EP - .02, .30, f)
    ss = np.linspace(32.25, 69.05, 14); p = p + nappe([[(s, abscisse(s, y=yd(s) + .2 + k)) for k in (0, 1.5)] for s in ss], c, EP - .02, .30, f)
    # demi-charniere en primaire vert
    p = p + nappe([[(s, abscisse(s, x=3.40 + k)) for k in (0, 1.55)] for s in np.linspace(32.6, 69.0, 12)], c, EP - .02, .30, "primaire_vert") + somme([rivet(.10, "primaire_vert").T(repere(pt(s, abscisse(s, x=4.25), c, .29), -normale(s, abscisse(s, x=4.25), c))) for s in np.arange(33.4, 68.8, 1.75)])
    return p


def cadre_joints():
    """Encadrement des portes : bord noir, cornieres orange, joints silicone rouges et leurs languettes."""
    p, r_ = Piece(), Piece(); f = "primaire_orange"
    for c in (1, -1):
        for s0, s1, dev in ((30.9, 31.95, 1), (69.4, 70.4, -1)):
            a = lambda s: abscisse(s, x=3.0); b = lambda s: abscisse(s, y=yd(np.clip(s, 32, 69.3)) - .6); n = 21
            p = p + nappe([[(s, a(s) + (b(s) - a(s)) * j / (n - 1)) for j in range(n)] for s in (s0, s1)], c, EP - .02, .26, *(("composite_noir", f) if dev > 0 else (f,)))
            sb = s1 if dev > 0 else s0; G = [[(sb - dev * k, a(sb) + (b(sb) - a(sb)) * j / (n - 1)) for j in range(n)] for k in (0, .12)]; p = p + (nappe(G, c, EP, 2.05, f) + nappe(G, c, 2.03, 3.5, "composite_noir") if dev > 0 else nappe(G, c, EP, 1.75, "primaire_vert"))
        ss = np.linspace(31.2, 70.1, 15); p = p + nappe([[(s, abscisse(s, y=yd(np.clip(s, 32, 69.3)) - .12 - k)) for k in (0, 1.1)] for s in ss], c, EP - .02, .26, "primaire_vert")
        # bourrelet rouge continu : montant avant, seuil, montant arriere
        A = [pt(32.10, l, c, .52) for l in np.linspace(abscisse(32.1, x=3.0), abscisse(32.1, y=yd(32) + .5), 22)]; B = [ny(s, yd(s) + .10, c, .52) for s in np.linspace(33.2, 68.2, 18)]; D = [pt(69.20, l, c, .52) for l in np.linspace(abscisse(69.2, y=yd(69.3) + .5), abscisse(69.2, x=3.0), 24)]
        T = coude(A + B + D, .8); r_ = r_ + balaye(T, .30, 10, "silicone_rouge", lg=10.0)
        for s0, s1, n in ((31.75, 37.6, 5), (62.2, 69.2, 5)):                                              # il affleure dans la fente, aux deux coins du bas et le long du montant arriere
            r_ = r_ + nappe([[(s, abscisse(s, y=yd(s) + k)) for k in (-.026, .026)] for s in np.linspace(s0, s1, n)], c, .05, .30, "silicone_rouge")
        r_ = r_ + nappe([[(s, abscisse(s, y=yd(s) + k)) for k in (-h, h + .01)] for s, h in ((31.95, .045), (32.2, .050), (33.2, .040), (34.3, .012))], c, -.004, .05, "silicone_rouge")
        r_ = r_ + nappe([[(69.3 + k, l) for l in np.linspace(abscisse(69.3, x=X_BANDE + .1), abscisse(69.3, y=yd(69.3)), 15)] for k in (-.026, .026)], c, .05, .30, "silicone_rouge")
        L = longueur(T); m = int(L[-1] / 1.65)
        for i in range(m):
            q, t = au_long(T, (i + .5) / m * L[-1]); w = norme(np.cross(t, norme((q[0], q[1] + 4, 0)))); w = w if w[2] * (1 if q[2] > A_S - 34 else (-1 if q[2] < A_S - 67.5 else 0)) >= 0 else -w
            if -67.5 + A_S < q[2] < A_S - 34:
                w = np.array([0, -1.0, 0])
            r_ = r_ + boite((-.07, .07), (0, .85), (-.03, .03), "silicone_rouge").T(repere(q + w * .2, np.cross(w, t), t))
    X = lambda x, y, s: repere(ps(x, y, s), (1, 0, 0), (0, 0, -1))                                  # cornet d'angle au bas du cadre avant
    for c in (1, -1):
        q = bloc(adouci([(-1.4, -2.2), (1.7, -2.2), (1.7, -.2), (-.2, 1.9), (-1.4, 1.9)], .35), 0, 1.0, .12, "plenum_beige") + aux(bombee(.17, "cuivre"), [(-.9, 1.3), (-.9, -1.6), (1.2, -1.6)], 1.0)
        p = p + q.T(X(c * 18.6 - (0 if c > 0 else 1.0), -4.6, 34.2))
    return p, r_


def joint_decoupe(c=1):
    """Jonc noir autour de la decoupe d'echappement."""
    P = []
    for i in range(61):
        a = 2 * math.pi * i / 60; P.append(ny(DEC_S + (DEC_R - .02) * math.cos(a), DEC_Y + (DEC_R - .02) * math.sin(a), c, .06))
    return balaye(np.array(P), .13, 8, "gaine_noire", bouts=False)


# ------------------------------------------------------------------ visserie, loquets, plaques, mat de purge
def tete(d=.32):
    """Vis a empreinte cruciforme et sa rondelle cuvette, relevees sur la video : rondelle de 16 mm, tete de 11 mm. Au-dessous de 9 mm, simple tete ronde."""
    if d < .18:
        return revolution([(-.03, d), (.012, d), (.022, d * .9), (.022, d * .42), (-.012, d * .36), (-.012, 0)], 12, "visserie", seuil=25)
    k = d / .32; w, a = .034, .125; X = [(a, 0), (a, w), (w, w), (w, a), (0, a), (-w, a), (-w, w), (-a, w), (-a, 0), (-a, -w), (-w, -w), (-w, -a), (0, -a), (w, -a), (w, -w), (a, -w)]; G = [i * math.pi / 8 for i in range(16)]
    C = lambda r, z: [(r * math.cos(g), r * math.sin(g), z) for g in G]; E = lambda z: [(x, y, z) for x, y in X]
    return loft([np.array(q) * k for q in (C(.32, -.03), C(.32, .010), C(.235, .046), C(.208, .034), C(.190, .056), E(.056), E(.002))], "visserie", bouts=(False, True), lg=30)


def pose_vis(p, s, l, c, d=.32):
    return p + tete(d).T(repere(pt(s, l, c), normale(s, l, c)))


def visserie_capot():
    p = {k: Piece() for k in ("CAPOT_AV_SUP", "CAPOT_AV_INF", "PORTE_G", "PORTE_D", "BANDE_CENTRALE", "CAPOT_INF", "VIROLE_AR")}

    def v(q, s, l, c, d=.32):
        p[q] = pose_vis(p[q], s, l, c, d)
    for c in (1, -1):
        P = "PORTE_G" if c > 0 else "PORTE_D"
        for y in (-8.03, -15.28, -21.3):                                                                             # paires de part et d'autre du joint avant
            a, b = sj(y) - .5, sj(y) + .5; v("CAPOT_AV_INF", a, abscisse(a, y=y), c); v("CAPOT_INF", b, abscisse(b, y=y), c)
        for y in (-9.8, -15.0, -21.6):                                                                               # joint arriere
            v("CAPOT_INF", 68.7, abscisse(68.7, y=y), c, .24); v("VIROLE_AR", 69.95, abscisse(69.95, y=y), c, .24)
        v("VIROLE_AR", 69.66, abscisse(69.66, y=3.70), c, .16)
        for q, s, y in (("SUP", 2.6, .47), ("SUP", 8.5, .47), ("SUP", 20.4, yj(20.4) + .37), ("SUP", 25.75, 2.42), ("SUP", 31.0, 3.17), ("INF", 30.92, .20)):      # joint horizontal du capot avant
            v("CAPOT_AV_" + q, s, abscisse(s, y=y), c)
        p["CAPOT_AV_INF"] = p["CAPOT_AV_INF"] + _aplat(c, [(30.51, yj(30.6) - .13, 30.65, yj(30.6) + .02)], -.004, "interieur_noir")                               # encoche sombre au bord du joint
        for s in np.arange(33.0, 69.2, 2.76):                                                                              # bande centrale
            v("BANDE_CENTRALE", s, abscisse(s, x=2.82), c, .15)
        v("CAPOT_AV_SUP", 31.3, abscisse(31.3, x=7.7), c, .22); v("BANDE_CENTRALE", 32.5, abscisse(32.5, x=1.7), c, .22); v("BANDE_CENTRALE", 68.7, abscisse(68.7, x=1.7), c, .22)
        for s in (12.0, 20.0, 28.0, 36.5, 44.0, 52.0, 60.0, 67.0):                                                         # dessous
            v("CAPOT_AV_INF" if s < 31 else "CAPOT_INF", s, _coupe(s)[1][-1] - 7.2, c, .17)
    v("CAPOT_AV_SUP", 31.4, .001, 1, .22)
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
    """Loquet affleurant de 107 x 23 mm : trois plaques d'inox dans un logement noir, bouton PUSH borde de rouge. sens = -1 : la meme piece tournee d'un demi-tour."""
    L, H, f = 2.10, .46, "inox"; p = Piece()

    def lame(S, m, r, d0, d1, fin, h0=0.0, h1=0.0):
        def recul(a):
            t = L - m - abs(a); return 0.0 if t >= r else r - math.sqrt(max(0.0, r * r - (r - t) ** 2))
        return _lame(c, s, y, sorted(sens * a for a in S), lambda a: -(H - m - h0 - recul(a)), lambda a: H - m - h1 - recul(a), d0, d1, fin)
    A = (0, .03, .07, .13); n = [-L + t for t in A]; g = [-L + .035 + t for t in A]
    p = p + lame(n + [-1.0, 0, 1.0] + [-a for a in n], 0, .13, -.006, .10, "interieur_noir") + lame(g + [-1.10], .035, .12, -.020, .02, f) + lame([.47, 1.2] + [-a for a in g], .035, .12, -.020, .02, f)
    p = p + lame([-1.085, 0, .455], .035, .12, -.012, .02, "rouge_vif") + lame([-1.065, 0, .435], .035, .12, -.026, .02, f, .048, .004)
    R = []; k = .127; x = -(4 * .62 + 3 * .22) * k / 2                                                # le texte se lit de bas en haut sur le loquet avant gauche
    for t in "PUSH":
        for x0, y0, x1, y1 in LETTRES[t]:
            a, b = sorted(-sens * (v - .5) * .18 for v in (y0, y1)); q0, q1 = sorted(c * sens * (x + v * k) for v in (x0, x1)); a, b = a + sens * .17, b + sens * .17; R.append((s + a, y - .031 * a + q0, s + b, y - .031 * a + q1))
        x += .84 * k
    p = p + _aplat(c, R, -.031, "rouge_vif") + _aplat(c, [(s + a - .028, y - .031 * a + b - .045, s + a + .028, y - .031 * a + b + .045) for a in (-1.90, 1.90) for b in (-.375, .375)], -.025, "interieur_noir")
    return p + _lame(c, s, y, (-1.95, 0, 1.95), lambda a: -.40, lambda a: .40, EP - .02, EP + .62, "alu_brut")          # corps du loquet, derriere la peau


def attache(c, s=50.55):
    """Petite attache a ressort en inox au bas de la porte : tete arrondie, languette, chacune dans son logement."""
    y = yd(s) + 2.77; S = lambda l: np.linspace(-l, l, 7); arc = lambda l: (lambda a: -.075 * (a / l) ** 2)
    return _lame(c, s, y, S(.318), lambda a: -.84, arc(.318), -.006, .08, "interieur_noir", 0) + _lame(c, s, y, (-.228, .228), lambda a: -2.02, lambda a: -.80, -.005, .08, "interieur_noir", 0) + \
        _lame(c, s, y, S(.285), lambda a: -.805, lambda a: -.035 - .06 * (a / .285) ** 2, -.034, .0, "inox_poli", 0) + _lame(c, s, y, (-.190, .190), lambda a: -1.985, lambda a: -.79, -.022, .0, "inox", 0)


def event_porte(c):
    """Petit event en demi-ogive, ouvert vers l'arriere, en tole polie."""
    S0, S1, Y0, l, h, e = 58.63, 60.40, -.93, .785, 1.05, .075; T = (0, .02, .07, .16, .30, .50, .75, 1.0); n = 17; V, F, U, M = [], [], [], []

    def anneau(t, m, s):
        k = (1 - (1 - t) ** 2.2) ** .5; return [pt(s, abscisse(s, y=Y0 + (l - m) * k * math.cos(a)), c, .02 - (h - m) * k * math.sin(a)) for a in np.linspace(0, math.pi, n)]
    A = [anneau(t, 0, S0 + (S1 - S0) * t) for t in T] + [anneau(1.0, e, S1)] + [anneau(t, e, S0 + (S1 - S0) * t) for t in (.75, .50, .30, .16, .07)] + [anneau(0, e, S0 + .09)]
    V = np.array(A).reshape(-1, 3)
    for i in range(len(A) - 1):
        for j in range(n - 1):
            F.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j)); U.append([(j * .2 + (900 if i > 7 else 0), i * .25), (j * .2 + .2 + (900 if i > 7 else 0), i * .25), (j * .2 + .2 + (900 if i > 7 else 0), i * .25 + .25), (j * .2 + (900 if i > 7 else 0), i * .25 + .25)]); M.append("interieur_noir" if i > 7 else "inox_poli")
    K_ = lambda s: (l - e) * (1 - (1 - (s - S0) / (S1 - S0)) ** 2.2) ** .5
    return Piece().ajoute(V, F, U, M) + _lame(c, 0, Y0, [S0 + (S1 - S0) * t for t in (.12, .30, .50, .75, .985)], lambda s: -K_(s), K_, -.006, .02, "interieur_noir", 0) + _lame(c, 0, Y0, (S1 - .075, S1), lambda s: -l + .02, lambda s: l - .02, -.055, .02, "inox_poli", 0)      # seuil de l'ouverture


def loquets():
    """Deux loquets affleurants par porte (le second tourne d'un demi-tour), l'attache, l'event en demi-ogive ; trappe basse a gauche. Places relevees sur la video (15:46) et les deux photos officielles."""
    out = {}
    for c, nom in ((1, "PORTE_G"), (-1, "PORTE_D")):
        out[nom] = somme([loquet(c, s, yd(s) + 2.10 + k, sens) for s, sens, k in ((35.9, 1, 0), (64.7, -1, .12))]) + attache(c) + event_porte(c)
    q = plaque(1, 64.6, -20.0, np.linspace(-2.1, 2.1, 5), np.linspace(-2.2, 2.2, 6), -.016, .02, EXT, 0.0); l = abscisse(65.9, y=-18.6)
    out["CAPOT_INF"] = q + pose_vis(Piece(), 65.9, l, 1, .24).T(tra(*(normale(65.9, l, 1) * .016)))
    return out


# ------------------------------------------------------------------ dessous
def purges():
    """Dessous du capot : fonds noirs des volets, mat de purge, petits drains."""
    p = Piece()
    s, x = 52.6, 10.6; y = -float(np.interp(x, demi(s)[-6:, 0][::-1], -demi(s)[-6:, 1][::-1])); M = repere((x, y, A_S - s), (.10, -1, 0))
    p = p + revolution([(-.10, 1.25), (.02, 1.24), (.03, 1.12), (-.03, 1.08), (-.03, 0)], 32, "interieur_noir").T(M) + bloc(adouci([(-.62, -.10), (.62, -.05), (.62, .05), (-.62, .10)], .04), -.05, 1.9, .05, "alu_brut").T(M) + tige(1.7, 1.95, .17, 10, "alu_brut").T(M)
    for s, x, r in ((56.8, 9.2, .26), (59.0, 11.4, .20), (61.0, 7.0, .30), (43.0, -9.0, .26), (57.0, -8.0, .30)):
        d = demi(s); y = -float(np.interp(abs(x), d[-6:, 0][::-1], -d[-6:, 1][::-1])); p = p + tube(-.2, .75, r * .72, r, 12, "inox").T(repere((x, y, A_S - s), (0, -1, -.35)))
    return p


def tirant_porte(c=1):
    """Tirant articule sur la porte : range le long du panneau quand elle est fermee, accroche au bati quand elle est ouverte.
    Rend la piece en position rangee, l'axe d'articulation et l'angle a parcourir."""
    q = pt(65.0, abscisse(65.0, y=2.6), c, 1.42); bas = np.array(ps(c * 16.55, 8.42, 60.9)); o = tourne_porte(q, c, OUVERTURE_PORTE); L = float(np.linalg.norm(bas - o))
    fin = pt(65.0 - L * .9995, abscisse(65.0 - L, y=2.6 + .02), c, 1.42); d0 = norme(fin - q)                                          # direction rangee, vers l'avant le long de la porte
    a, u = charniere(c); w = tourne_porte(np.array([a, a + (bas - o) / L]), c, -OUVERTURE_PORTE); d1 = norme(w[1] - w[0])        # direction ouverte, vue dans le repere de la porte
    ax = norme(np.cross(d0, d1)); ang = math.degrees(math.acos(float(np.clip(d0 @ d1, -1, 1)))); n_ = normale(65.0, abscisse(65.0, y=2.6), c)
    p = balaye(droite(q + d0 * .3, q + d0 * (L - 1.0)), .30, 12, "alu_brut") + revolution([(0, .33), (.5, .36), (.62, .30), (.95, .20), (1.05, 0)], 12, "acier_usine").T(repere(q + d0 * (L - 1.05), d0))
    p = p + revolution([(-.32, 0), (-.32, .36), (.32, .36), (.32, 0)], 16, "acier_usine").T(repere(q, ax)) + tige(-.75, .75, .14, 10, "visserie").T(repere(q, ax))
    for k in (-.55, .55):                                                                                                       # chape rivetee sur la porte
        p = p + bloc(enveloppe([(0, 0, .42), (1.22, 0, .30)], 14), -.05, .05, .015, "primaire_vert").T(repere(q + ax * k, ax, -n_))
    return p, q, ax, ang, L


def crochet_tirant(c=1):
    """Crochet du bati qui recoit le tirant, goupille et cordelette."""
    b = np.array(ps(c * 16.55, 8.42, 60.9)); e = np.array(ps(c * 16.55, 5.35, 60.9))
    p = balaye(coude([b + np.array([0, .75, 0]), b + np.array([0, .1, 0]), b + np.array([-c * .02, -.2, 0]), e], .4), .17, 10, "primaire_vert") + revolution([(0, .17), (0, .40), (.10, .40), (.10, .17)], 14, "visserie").T(repere(b + np.array([0, -.78, 0]), (0, 1, 0)))
    g = e + np.array([0, .35, 0]); p = p + tige(-.45, .5, .05, 6, "visserie").T(repere(g, (0, 0, 1))) + tore(0, .26, .035, 14, 6, "visserie").T(repere(g + np.array([0, 0, -.62]), (0, 1, 0)))
    return p + balaye(souple([g + np.array([0, 0, -.8]), g + np.array([c * .7, -.7, -1.2]), g + np.array([c * 1.15, .9, -.9]), g + np.array([c * .9, 2.6, -.2]), b + np.array([c * .45, .2, .1])], .4), .035, 5, "inox")


def charniere(c):
    """Axe de charniere d'une porte : point avant, direction vers l'arriere."""
    a = pt(32.6, abscisse(32.6, x=X_CHARN), c, .06); b = pt(69.0, abscisse(69.0, x=X_CHARN), c, .06); return a, norme(b - a)


def tourne_porte(P, c, deg):
    """Applique l'ouverture de la porte (deg > 0) a des points."""
    a, u = charniere(c); t = math.radians(deg) * (-c); P = np.atleast_2d(np.asarray(P, float)) - a; r = P * math.cos(t) + np.cross(u, P) * math.sin(t) + np.outer(P @ u, u) * (1 - math.cos(t)) + a
    return r if len(r) > 1 else r[0]
