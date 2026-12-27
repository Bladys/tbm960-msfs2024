# -*- coding: utf-8 -*-
"""Prise de main du montant oblique de la porte pilote : LE CREUX S'OUVRE VERS LA VITRE (correction de l'utilisateur, DEMANDE_PRISE_DE_MAIN.md). Face cabine lisse, sans creux ni fente.
  ebrasement()      -> Maille : remplace K.ebrasement("vitre_porte6", 12, bord_mm=9, rangs=11, pas_mm=24) sur tout le tour de la glace. Hors du bossage, c'est lui, point pour point ; memes stations que le panneau, donc bord a bord.
  etiquette_prise() -> dict de DECORS (pose_decor), image pp_etiquette_prise : « HANDLE HERE ».      dessine(dossier) ecrit l'image (Pillow, hors de Blender).
  mesures()         -> chiffres de controle.
Coupe du bossage, du siege vers la glace : la face cabine continue S sans pli jusqu'au bord libre, arrondi ; une facette tournee vers la glace et vers le bas porte le creux ; un conge rejoint le bord de la glace.
Reperes : x = abscisse mm le long de la courbe commune vitre_porte (croit vers le haut et l'arriere du montant) ; v = rang de la coupe : 0-1 suite de S, 1-2 bord libre, 2-3 facette, 3-4 conge vers la glace."""
import math
import numpy as np
import peau as K
from peau import Maille, IN

XC = 414.0                                                                            # milieu du bossage : celui de vitre_poignee()
SAILLIE = 23.5                                                                        # mm : la face cabine depasse d'autant la courbe vitre_porte6 ; bord libre a 33 mm devant le bord de la glace (ancienne version approuvee : 28 mm devant la paroi)
FORME = [(-120, 0), (-80, 0), (-74, .14), (-68, .56), (-62, .88), (-56, .985), (-51, 1), (52, 1), (58, .97), (65, .82), (73, .50), (81, .18), (90, 0), (120, 0)]          # silhouette de la saillie le long de x - XC : bout bas court et rond, rampe plus longue en haut
FONDU = (318.0, 350.0, 480.0, 508.0)                                                  # x : hors de ces bornes, ebrasement ordinaire
LA, LC, PHI2 = 15.0, 16.0, math.radians(94)                                           # developpe de l'arrondi du bord libre, du conge vers la glace, et angle final
LONG, LARG, DEPOUILLE, R_BORD, H_CREUX = 120.0, 35.0, 5.0, 2.5, 22.0                  # creux : longueur, largeur, depouille (degres), arrondi du bord, enfoncement suivant l'axe du creux
B0 = 10.0                                                                             # levre : du bord libre au bord du creux
INCL = math.radians(20)                                                               # l'axe du creux : du plan de S, incline d'autant vers la cabine
V_RANGS = np.r_[0, .5, 1 + np.arange(9) / 9, 2, 2.25, 2.5, 2.75, 3, 3.34, 3.68, 4]
U_STD = ((0, 1, 2, 3, 4), (0, .10, .45, .90, 1.0))                                    # rang de la coupe -> parametre de l'ebrasement ordinaire
MAT = "z_sable"
_M = {}
_GX, _GW = np.polynomial.legendre.leggauss(14); _GX, _GW = (_GX + 1) / 2, _GW / 2


def _s(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * t * (10 - 15 * t + 6 * t * t)
def _S(t): return t * t * (3 - 2 * t)
def _u(v): return K._unit(np.asarray(v, float))


def _forme(x):
    X, Y = np.array(FORME, float).T; g = np.arange(-120, 121.0); y = np.interp(g, X, Y); k = np.exp(-.5 * (np.arange(-15, 16) / 5.5) ** 2); y = np.convolve(np.pad(y, 15, mode="edge"), k / k.sum(), "valid"); return np.interp(np.asarray(x) - XC, g, y)


# ------------------------------------------------------------------ surface
def _ordinaire():
    """la nappe de K.ebrasement sans detente, et ses stations (memes calculs que lui)"""
    if "ord" not in _M:
        import pieces6_porte as M
        c = M.vitre_poignee(); m = K.ebrasement("vitre_porte6", 12.0, bord_mm=9.0, rangs=11, pas_mm=24, tendre=False); l = c.stations(24); x = K.C("vitre_porte").proche(c.a(l))[0]; _M["ord"] = (m, l, x, len(l))
    return _M["ord"]


def _table():
    """grandeurs lisses le long de x, au pas de 1 mm : point de vitre_porte6, normale de vitre_porte, bout sur la glace"""
    if "t" in _M: return _M["t"]
    m, l, x, n = _ordinaire(); c0 = K.C("vitre_porte"); c = _porte6(); v = K.verre("vitre_porte"); X = np.arange(280, 561.0); G = m.V.reshape(12, n + 1, 3)
    d = np.convolve(np.pad(_gonfle(X), 6, mode="edge"), np.ones(1), "valid")[6:-6]; q0 = c0.a(X); w = np.exp(-.5 * (np.arange(-12, 13) / 4.) ** 2); w /= w.sum()
    li = lambda A: np.stack([np.convolve(np.r_[2 * a[0] - a[12:0:-1], a, 2 * a[-1] - a[-2:-14:-1]], w, "valid") for a in A.T], 1)          # bruit d'echantillonnage des courbes
    n0 = li(c0.normale(X)); q0 = li(q0); qc = q0 - n0 * (d / IN)[:, None]; i = np.argsort(x); kv = np.interp(X, x[i], v.proche(K.vers_carte(G[-1, :n][i], "X")[0])[0]); qv = li(v.a(kv)); P1 = K.exterieur(qv, 12.0); X1 = -K.normale(qv, K._CX); e = SAILLIE * _forme(X)
    T = dict(X=X, qc=qc, n0=n0, P1=P1, X1=X1, e=e); T["phi"], T["lf"] = _regle(T); _M["t"] = T; return T


def _porte6(): import pieces6_porte as M; return M.vitre_poignee()


def _gonfle(X):
    """recul de vitre_porte6 devant vitre_porte, en mm"""
    c = _porte6(); l = np.arange(280, 590, .5); x, d = K.C("vitre_porte").proche(c.a(l)); i = np.argsort(x); return -np.interp(X, x[i], d[i])


def _I(phi, q):
    """integrale de (cos, sin)(phi S(t)) de 0 a q"""
    a = phi[:, None] * _S(q[:, None] * _GX); return np.stack([(np.cos(a) * _GW).sum(1), (np.sin(a) * _GW).sum(1)], 1) * q[:, None]


def _J(phi, q):
    a = phi[:, None] + (PHI2 - phi[:, None]) * _S(q[:, None] * _GX); return np.stack([(np.cos(a) * _GW).sum(1), (np.sin(a) * _GW).sum(1)], 1) * q[:, None]


def _repere(T):
    q = T["qc"] - T["n0"] * (T["e"] / IN)[:, None]; P, M = K.point(q), K.normale(q); W = -(K._ev(K._CS, q, 1, 0) * T["n0"][:, :1] + K._ev(K._CS, q, 0, 1) * T["n0"][:, 1:]); return P, _u(W - (W * M).sum(1)[:, None] * M), M


def _regle(T):
    """angle et longueur de la facette pour que la coupe finisse au bord de la glace"""
    P, W, M = _repere(T); d = (T["P1"] - P) * IN; b = np.stack([(d * W).sum(1), -(d * M).sum(1)], 1); n = len(b); o = np.ones(n); f = lambda p, L: LA * _I(p, o) + L[:, None] * np.stack([np.cos(p), np.sin(p)], 1) + LC * _J(p, o) - b
    p, L = np.full(n, 1.5), np.full(n, 25.0)
    for _ in range(40):
        r = f(p, L); h = 1e-5; A = (f(p + h, L) - r) / h; C = np.stack([np.cos(p), np.sin(p)], 1); D = A[:, 0] * C[:, 1] - A[:, 1] * C[:, 0]; dp = -(r[:, 0] * C[:, 1] - r[:, 1] * C[:, 0]) / D; dl = -(A[:, 0] * r[:, 1] - A[:, 1] * r[:, 0]) / D; p, L = p + np.clip(dp, -.2, .2), L + np.clip(dl, -8, 8)
    assert abs(f(p, L)).max() < 1e-6 and L.min() > 5, "coupe du bossage"; return p, L


def _lit(x):
    """table lue en x (cubique)"""
    T = _table(); x = np.asarray(x, float); X = T["X"]; i = np.clip(np.floor(x - X[0]).astype(int), 1, len(X) - 3); t = x - X[i]; w = np.stack([-t * (1 - t) ** 2 / 2, 1 + t * t * (3 * t - 5) / 2, t * (1 + t * (4 - 3 * t)) / 2, t * t * (t - 1) / 2], 1); return {k: (A[i[:, None] + np.arange(-1, 3)] * (w if A.ndim == 1 else w[..., None])).sum(1) for k, A in T.items()}


def surface(x, v):
    """points (n, 3) en pouces H de l'ebrasement avec son bossage, sans le creux"""
    x, v = np.broadcast_arrays(np.asarray(x, float), np.asarray(v, float)); x, v = x.ravel(), v.ravel(); T = _lit(x); w = _s(x, *FONDU[:2]) * (1 - _s(x, *FONDU[2:]))
    P, W, M = _repere(T); a = np.clip(v, 0, 1); r = np.clip(v - 1, 0, 1); f = np.clip(v - 2, 0, 1); c = np.clip(v - 3, 0, 1); p, L = T["phi"], T["lf"]; o = np.ones(len(x))
    s = LA * _I(p, r) + (L * f)[:, None] * np.stack([np.cos(p), np.sin(p)], 1) + LC * _J(p, c); fin = LA * _I(p, o) + L[:, None] * np.stack([np.cos(p), np.sin(p)], 1) + LC * _J(p, o); g = ((LA * r + L * f + LC * c) / (LA + L + LC))[:, None]
    X = lambda z: P + (z[:, :1] * W - z[:, 1:] * M) / IN; N = np.where((v < 1)[:, None], K.point(T["qc"] - T["n0"] * (T["e"] * a / IN)[:, None]), X(s) + (T["P1"] - X(fin)) * g * g)
    # ebrasement ordinaire au meme endroit : Hermite de K.ebrasement
    P0, M0 = K.point(T["qc"]), K.normale(T["qc"]); W0 = -(K._ev(K._CS, T["qc"], 1, 0) * T["n0"][:, :1] + K._ev(K._CS, T["qc"], 0, 1) * T["n0"][:, 1:]); W0 = _u(W0 - (W0 * M0).sum(1)[:, None] * M0); d = np.linalg.norm(T["P1"] - P0, axis=1); h0, h1 = np.minimum(9.0 * 3 / IN, 1.6 * d)[:, None], (.9 * d)[:, None]; u = np.interp(v, *U_STD)[:, None]
    H = (1 + 2 * u) * (1 - u) ** 2 * P0 + u * (1 - u) ** 2 * h0 * W0 + u * u * (3 - 2 * u) * T["P1"] + u * u * (u - 1) * h1 * _u(T["X1"]); return H + (N - H) * w[:, None]


def normale(x, v, h=.05, k=.004):
    """normales vers la vitre et vers la cabine (cote vu), par differences centrees"""
    x, v = (np.asarray(z, float).ravel() for z in np.broadcast_arrays(x, v)); a, b = np.clip(v - k, 0, 4), np.clip(v + k, 0, 4); return _u(np.cross(surface(x, b) - surface(x, a), surface(x + h, v) - surface(x - h, v))) * _sens()


def _sens():
    if "sens" not in _M: _M["sens"] = 1.0; n = normale([XC], [2.5])[0]; T = _lit(np.array([XC])); W = _repere(T)[1][0]; _M["sens"] = 1.0 if n @ W > 0 else -1.0
    return _M["sens"]


# ------------------------------------------------------------------ creux
def _axes():
    """repere oblique du creux : origine au bord libre, ea le long du montant (x croissant), eb du bord libre vers la glace dans la facette, D enfoncement"""
    if "ax" in _M: return _M["ax"]
    v = np.linspace(1, 2, 401); T = _lit(np.array([XC])); _, W, M = (z[0] for z in _repere(T)); S = surface(np.full(401, XC), v); i = int(np.argmax((S - S[0]) @ W)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))] * IN; bord = s[-1] - s[i]
    F = surface([XC, XC], [2.0, 3.0]); eb = _u(F[1] - F[0]); A = surface([XC - 45, XC + 45], [2.5, 2.5]); ea = _u(A[1] - A[0]); D = -W * math.cos(INCL) + M * math.sin(INCL); D = _u(D - (D @ ea) * ea); nf = _u(np.cross(ea, eb)); nf = nf * np.sign(nf @ W); o = F[0] - eb * bord / IN; _M["ax"] = dict(o=o, R=np.stack([ea, eb, D], 1), Ri=np.linalg.inv(np.stack([ea, eb, D], 1)), nf=nf, bord=bord, cosd=float(-D @ nf)); return _M["ax"]


def _ab(P): A = _axes(); return ((P - A["o"]) @ A["Ri"].T) * IN


def _pied(ab):
    """(x, v) du point de la surface qui se projette en (a, b) suivant l'axe du creux"""
    ab = np.asarray(ab, float); x, v = XC + ab[:, 0], np.clip(2 + (ab[:, 1] - _axes()["bord"]) / 40, 1.2, 3.8)
    for _ in range(14):
        r = _ab(surface(x, v))[:, :2] - ab; jx = (_ab(surface(x + .2, v))[:, :2] - _ab(surface(x - .2, v))[:, :2]) / .4; jv = (_ab(surface(x, v + .01))[:, :2] - _ab(surface(x, v - .01))[:, :2]) / .02; d = jx[:, 0] * jv[:, 1] - jx[:, 1] * jv[:, 0]; x = x - np.clip((r[:, 0] * jv[:, 1] - r[:, 1] * jv[:, 0]) / d, -5, 5); v = np.clip(v - np.clip((jx[:, 0] * r[:, 1] - jx[:, 1] * r[:, 0]) / d, -.2, .2), 1.05, 3.95)
    assert abs(_ab(surface(x, v))[:, :2] - ab).max() < .01, "pied du creux"; return x, v


R0 = LARG / 2 + R_BORD / 2                                                            # demi-largeur au depart de l'arrondi du bord : le creux mesure LONG x LARG au milieu de l'arrondi


def _profil():
    """(retrait depuis le contour de depart, enfoncement) : bord arrondi, flanc en depouille, fond en demi-ellipse"""
    d = math.radians(DEPOUILLE); w = np.linspace(0, math.pi / 2 - d, 7); A = np.stack([R_BORD * np.sin(w), R_BORD * (1 - np.cos(w))], 1); rf = 12.0; h0 = H_CREUX - rf; a1 = A[-1] + [(h0 + rf * math.sin(d) - A[-1, 1]) * math.tan(d), h0 + rf * math.sin(d) - A[-1, 1]]
    le = (R0 - a1[0]) / math.cos(d); u = np.linspace(d, math.pi / 2, 200); E = np.stack([R0 - le * np.cos(u), h0 + rf * np.sin(u)], 1); E[0] = a1; return A, E


def _h(r):
    """enfoncement au retrait r du contour de depart"""
    A, E = _profil(); P = np.r_[A, E]; return np.interp(r, P[:, 0], P[:, 1])


def _stade(r, n):
    """contour a bouts ronds : demi-largeur r, centres a +-(LONG - LARG)/2 ; n segments par demi-tour ; b compte depuis le bord libre"""
    c = (LONG - LARG) / 2; t = np.linspace(-math.pi / 2, math.pi / 2, n + 1); m = np.linspace(-c, c, 5)[1:-1]; b0 = B0 + LARG / 2; A = np.stack([c + r * np.cos(t), r * np.sin(t)], 1); B = np.stack([-c - r * np.cos(t), -r * np.sin(t)], 1); return np.r_[A, np.stack([m[::-1], np.full(3, r)], 1), B, np.stack([m, np.full(3, -r)], 1)] + [0, b0]


def creux():
    """(rim) points (x, v) du contour sur la surface, et Maille du creux"""
    A = _axes(); D = A["R"][:, 2]; Pf, E = _profil(); k = np.unique(np.r_[0, np.searchsorted(E[:, 0], [E[0, 0] + .35, E[0, 0] + 1.3, E[0, 0] + 2.9, E[0, 0] + 5.2, E[0, 0] + 8.2])]); Q = np.r_[Pf, E[k]]; n = 45; S0 = _stade(R0, n); N0 = None; G = []; NN = []

    def pose(ab, r):
        x, v = _pied(ab); return surface(x, v) + D * (_h(r) / IN)[:, None]

    def pt(j): r = Q[j, 0]; return pose(_stade(R0 - r, n), np.full(len(S0), r))
    P = np.stack([pt(j) for j in range(len(Q))])
    c0 = (LONG - LARG) / 2; b0 = B0 + LARG / 2; X = lambda ab: pose(ab, np.clip(R0 - np.hypot(np.maximum(np.abs(ab[:, 0]) - c0, 0), ab[:, 1] - b0), 0, R0))
    x, v = _pied(S0); rim = (x, v); nr = normale(x, v); w = A["nf"]
    N = np.empty_like(P); N[0] = nr
    for j in range(1, len(Q)):
        ab = _stade(R0 - Q[j, 0], n); s = _stade(1.0, n) - _stade(0.0, n); h = .02; i0, i1 = min(max(j, 1), len(Q) - 1), 0; r = Q[j, 0]; t = np.stack([-s[:, 1], s[:, 0]], 1)
        g = _pente(j, Pf, E, k); Xa = surface(*_pied(ab + t * .5)) - surface(*_pied(ab - t * .5)); Xb = surface(*_pied(ab - s * .5)) - surface(*_pied(ab + s * .5)); dv = Xb * g[0] + D * (g[1] / IN); m = _u(np.cross(Xa, dv)); N[j] = m * np.sign(m @ w + 1e-9)[:, None] if j < 5 else m
    N[1:] *= np.sign((N[3] * nr).sum(1).mean()); m = _nappe(P, N); q = _stade(R0 - Q[-1, 0], n); Y, F = K.remplit([q[_eclaircit(n)] / IN], (22.0, 5.0)); Y = Y * IN; i = _eclaircit(n); V = np.r_[P[-1][i], X(Y[len(i):])]; e = .05; o = Y[len(i):]; dx, dy = X(o + [e, 0]) - X(o - [e, 0]), X(o + [0, e]) - X(o - [0, e]); M = _u(np.cross(dx, dy)); M = M * np.sign(M @ w)[:, None]
    f = Maille(V, np.r_[N[-1][i], M], F, Y, MAT); return rim, S0, m, _oriente(f), P[-1], N[-1], i


def _pente(j, Pf, E, k):
    """tangente (retrait, enfoncement) du profil au rang j"""
    if j < len(Pf): w = (math.pi / 2 - math.radians(DEPOUILLE)) * j / (len(Pf) - 1); return math.cos(w), math.sin(w)
    i = k[j - len(Pf)]; a, b = E[max(i - 1, 0)], E[min(i + 1, len(E) - 1)]
    if i == 0: return math.sin(math.radians(DEPOUILLE)), math.cos(math.radians(DEPOUILLE))
    d = (b - a) / np.linalg.norm(b - a); return d[0], d[1]


def _eclaircit(n): return np.arange(2 * (n + 4) + 0)


def _nappe(P, N):
    """anneau de rangs fermes, avec couture d'UV"""
    m, n = P.shape[:2]; P, N = np.concatenate([P, P[:, :1]], 1), np.concatenate([N, N[:, :1]], 1); lu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[4], axis=0), axis=1))] * IN; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))] * IN; U = np.stack([np.broadcast_to(lu, (m, n + 1)), np.broadcast_to(lv[:, None], (m, n + 1))], -1); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing="ij"); a = (i * (n + 1) + j).ravel(); return _oriente(Maille(P.reshape(-1, 3), N.reshape(-1, 3), np.stack([a, a + 1, a + n + 2, a + n + 1], 1), U.reshape(-1, 2), MAT))


def _oriente(m):
    """chaque face tournee du cote de ses normales ; UV a l'endroit"""
    F = m.F.copy(); V = m.V; g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); s = (g * (m.N[F[:, 0]] + m.N[F[:, 1]] + m.N[F[:, 2]])).sum(1) < 0; q = F[:, 3] >= 0; F[s & q] = F[s & q][:, [0, 3, 2, 1]]; F[s & ~q, :3] = F[s & ~q][:, [0, 2, 1]]; u = m.UV; t = u[F[:, 1]] - u[F[:, 0]], u[F[:, 2]] - u[F[:, 0]]
    return Maille(V, m.N, F, u * [1, 1 if (t[0][:, 0] * t[1][:, 1] - t[0][:, 1] * t[1][:, 0]).sum() > 0 else -1], m.T)


# ------------------------------------------------------------------ assemblage
def ebrasement():
    m, l, x, n = _ordinaire(); G, NG, UG = m.V.reshape(12, n + 1, 3), m.N.reshape(12, n + 1, 3), m.UV.reshape(12, n + 1, 2); Z = np.flatnonzero((x >= FONDU[0] - 4) & (x <= FONDU[3] + 4) & (l > 200) & (l < 700)); ia, ib = Z[0], Z[-1]; R = len(V_RANGS); nz = ib - ia + 1; xz = x[Z]; uv = np.interp(V_RANGS, *U_STD); ut = np.linspace(0, 1, 12) ** 1.25
    V, N, U, F = [G.reshape(-1, 3)], [NG.reshape(-1, 3)], [UG.reshape(-1, 2)], []; tot = 12 * (n + 1); st = lambda j, i: j * (n + 1) + i
    for i in range(n):
        if not (ia - 1 <= i <= ib): F += [[st(j, i), st(j, i + 1), st(j + 1, i + 1), st(j + 1, i)] for j in range(11)]
    P = np.stack([surface(xz, np.full(nz, v)) for v in V_RANGS]); M = np.stack([normale(xz, np.full(nz, v)) for v in V_RANGS]); P[0], P[-1], M[0] = G[0, Z], G[-1, Z], NG[0, Z]; s = np.r_[np.zeros((1, nz)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)] * IN; V.append(P.reshape(-1, 3)); N.append(M.reshape(-1, 3)); U.append(np.stack([np.broadcast_to(l[Z], (R, nz)), s], -1).reshape(-1, 2)); z = lambda j, i: tot + j * nz + i; tot2 = tot + R * nz
    for a, b, f in (((ia - 1), 0, 1), ((ib + 1), nz - 1, -1)):                          # fermeture entre une colonne ordinaire de 12 points et une colonne de R points
        p = q = 0
        while p < 11 or q < R - 1:
            if q == R - 1 or (p < 11 and ut[p + 1] + ut[p] <= uv[q + 1] + uv[q]): t = [st(p, a), z(q, b), st(p + 1, a)]; p += 1
            else: t = [st(p, a), z(q, b), z(q + 1, b)]; q += 1
            F.append((t if f > 0 else t[::-1]) + [-1])
    rim, S0, anneau, fond, *_ = creux(); jf, jb = (int(np.argmin(abs(V_RANGS - k))) for k in (2, 3.34)); c = R0 + (LONG - LARG) / 2 + 2; i0, i1 = np.flatnonzero(xz < XC - c)[-1], np.flatnonzero(xz > XC + c)[0]
    for j in range(R - 1):
        for i in range(nz - 1):
            if not (jf <= j < jb and i0 <= i < i1): F.append([z(j, i), z(j, i + 1), z(j + 1, i + 1), z(j + 1, i)])
    bl = [z(jf, i) for i in range(i0, i1 + 1)] + [z(j, i1) for j in range(jf + 1, jb)] + [z(jb, i) for i in range(i1, i0 - 1, -1)] + [z(j, i0) for j in range(jb - 1, jf, -1)]; Vt = np.concatenate(V); B = _ab(Vt[bl])[:, :2]; X, T = K.remplit([B / IN, S0 / IN], (7.0, 7.0)); X = X * IN; nb = len(bl); xs, vs = rim; Y = X[nb + len(S0):]
    if len(Y): xy, vy = _pied(Y); xs, vs = np.r_[xs, xy], np.r_[vs, vy]
    Pp = surface(xs, vs); num = np.r_[bl, tot2 + np.arange(len(Pp))]; ua = np.r_[np.interp(xs, xz, l[Z])]; ju = np.array([np.interp(v, V_RANGS, [np.interp(xx, xz, s[j]) for j in range(R)]) for xx, v in zip(xs, vs)]); V.append(Pp); N.append(normale(xs, vs)); U.append(np.stack([ua, ju], 1)); F += [[int(num[k]) if k >= 0 else -1 for k in t] for t in T]
    m = Maille(np.concatenate(V), np.concatenate(N), F, np.concatenate(U), MAT); m = _oriente(m._extrait(np.ones(len(m.F), bool))); return K.detend(m) + K.detend(anneau) + K.detend(fond)


# ------------------------------------------------------------------ etiquette
L_ET, H_PL, H_PT = 43.0, 26.0, 6.5                                                    # plaque, et pointe tournee vers le creux (mm)
X_ET = 531.0                                                                          # milieu de l'image le long du montant


def etiquette_prise():
    """HANDLE HERE : sur la face tournee vers la vitre, au-dessus du creux ; haut des lettres vers le haut du montant, pointe vers le creux ; a l'endroit pour qui regarde le montant d'en dessous, glace a gauche"""
    m, l, x, n = _ordinaire(); G = m.V.reshape(12, n + 1, 3)[:, :n]; i = np.argsort(x); g = i[(x[i] > 480) & (x[i] < 600)]; C = np.stack([np.stack([np.interp(X_ET + d, x[g], G[j, g, w]) for w in range(3)], 1) for j in range(12) for d in [np.array([-16., 0, 16.])]])          # (rang, 3 places, xyz)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C[:, 1], axis=0), axis=1))] * IN; p = lambda u, k=1: np.array([np.interp(u, s, C[:, k, w]) for w in range(3)]); um = s[-1] - 3.5 - L_ET / 2; a, b = p(um - L_ET / 2), p(um + L_ET / 2); xx = _u(a - b); haut = _u(p(um, 2) - p(um, 0)); z = _u(np.cross(xx, haut)); haut = _u(np.cross(z, xx)); o = p(um); return dict(nom="pp_etiquette_prise", sur="PP_GARNITURE_HAUT", o=tuple(o), n=tuple(z), x=tuple(xx), l=L_ET / IN, h=(H_PL + H_PT) / IN, forme="rect", libelle="Étiquette HANDLE HERE : prise de main du montant, côté vitre", ref="Demande de l'utilisateur du 26/12, dessin à nous")


def dessine(dossier):
    """pp_etiquette_prise.png, 600 points par pouce : plaque noire a coins ronds, filet clair, deux lignes de capitales blanches, pointe en bas"""
    import os
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dossier, exist_ok=True); q = 600 / IN * 4; w, h = L_ET, H_PL + H_PT; im = Image.new("RGBA", (round(w * q), round(h * q)), (20, 20, 22, 0)); d = ImageDraw.Draw(im); no, bl = (20, 20, 22, 255), (238, 238, 234, 255); P = lambda *v: [round(k * q) for k in v]
    d.rounded_rectangle(P(0, 0, w, H_PL), round(1.6 * q), fill=no); d.polygon(P(w / 2 - 6.2, H_PL - .1, w / 2 + 6.2, H_PL - .1, w / 2, h - .15), fill=no)
    f0 = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 1000); b = f0.getbbox("H", anchor="ls")
    for t, y, cap, larg in (("HANDLE", 11.6, 8.0, 35.5), ("HERE", 22.6, 8.0, 23.0)):
        f = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", round(cap * q * 1000 / (b[3] - b[1]))); g = Image.new("L", (round(f.getlength(t)) + 40, round(cap * q * 1.3)), 0); ImageDraw.Draw(g).text((20, round(cap * q * 1.15)), t, font=f, fill=255, anchor="ls"); g = g.crop(g.getbbox()); g = g.resize((round(larg * q), g.size[1]), Image.LANCZOS); im.paste(Image.new("RGBA", g.size, bl), (round(w / 2 * q - g.size[0] / 2), round(y * q - g.size[1])), g)
    im = im.resize((round(w / IN * 600), round(h / IN * 600)), Image.LANCZOS); im.save(os.path.join(dossier, "pp_etiquette_prise.png")); return im


def mesures():
    """chiffres du bossage et du creux, en mm"""
    A = _axes(); T = _lit(np.array([XC])); _, W, M = (z[0] for z in _repere(T)); P1 = T["P1"][0]; X = np.linspace(XC - 62, XC + 62, 32); r = {}; S = surface(np.repeat(X, 81), np.tile(np.linspace(1, 2, 81), 32)).reshape(32, 81, 3); qx, _ = K.vers_carte(S.reshape(-1, 3), "X"); r["bord libre devant le bord de la glace"] = float(-K.verre("vitre_porte").proche(qx)[1].min())
    rim, S0, an, fo, *_ = creux(); V = np.r_[an.V, fo.V]; r["profondeur du creux sous la facette"] = float((-(V - surface(*_pied(np.array([[0., B0 + LARG / 2]])))) @ A["nf"]).max() * IN); q, e = K.vers_carte(V); r["matiere entre le creux et la face cabine"] = float(-e.max()); r["creux a la face interieure de la glace"] = float((np.abs(K.vers_carte(V, "X")[1]) - 9.2).min())
    x, v = rim; bl = []
    for xx, vv, p in zip(x, v, surface(x, v)):
        if vv < 2.35 or abs(xx - XC) > 50: pass
        t = np.linspace(1, min(vv, 2.2), 60); s = surface(np.full(60, xx), t); w = int(np.argmax((s - s[0]) @ W)); bl.append(np.r_[np.linalg.norm(np.diff(s[w:], axis=0), axis=1).sum() + np.linalg.norm(p - s[-1])] * IN)
    r["levre, du bord libre au depart de l'arrondi"] = float(np.min(bl)); r["angle de la facette sous S"] = float(180 - np.degrees(T["phi"][0])); r["facette"] = float(T["lf"][0]); r["etat"] = dict(bord=A["bord"], cosd=A["cosd"]); return r
