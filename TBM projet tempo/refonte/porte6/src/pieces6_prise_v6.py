# -*- coding: utf-8 -*-
"""Prise de main du montant oblique de la porte pilote, VERSION 6 (26/12, 23 h), apres la photo 07 du retour sur la copie 6 : de l'oeil du pilote on LIT la joue moulee et la fente. Versions d'avant : pieces6_prise_v1.py a _v5.py.
Changement de principe : plus aucun bossage au-dela de la glace. L'arete du montant, cote cabine, recule un peu de la vitre au droit de la prise (recul(x), RECUL mm au plus) ; l'ebrasement devient la une JOUE en pan coupe, tournee vers la glace ET vers le pilote ; le creux s'ouvre dans cette joue, toujours du cote de la vitre. Le bord de la glace, lui, file droit : silhouette tendue.
  contour()         -> Courbe : ouverture de la glace dans la garniture (vitre_porte + recul). pieces6_porte.vitre_poignee() la rend.
  ebrasement()      -> Maille : remplace K.ebrasement("vitre_porte6", 12, bord_mm=9, rangs=11, pas_mm=24) sur tout le tour de la glace. Hors de la prise, c'est lui, point pour point ; memes stations que le panneau, donc bord a bord.
  etiquette_prise() -> dict de DECORS (pose_decor), image pp_etiquette_prise : « HANDLE HERE », a plat sur la face CABINE du montant, au-dessus de la joue, pointe vers elle.      dessine(dossier) ecrit l'image (Pillow, hors de Blender).
  decolle(etiquette, garniture) : ecarte l'etiquette de 0,32 mm au moins de la garniture. APPLIQUE TOUT SEUL : etiquette_prise() branche _branche() sur atlas.pose_decor.
  mesures()         -> chiffres de controle.
Reperes : x = abscisse mm le long de la courbe commune vitre_porte (croit vers le haut et l'arriere du montant) ; v = 0 a l'arete cote cabine, 4 au bord de la glace."""
import math
import numpy as np
import peau as K
from peau import Maille, Courbe, IN

XC = 384.0                                                                            # milieu du creux
RECUL = 22.0                                                                          # mm : recul de l'arete au plus large de la joue
HAUT_, BAS = (96.0, -28.0), (-58.0, -136.0)                                          # x - XC : la joue nait en pointe (haut) et s'elargit jusque-la ; elle finit plus court (bas)
ZONE = (XC - 160.0, XC + 150.0)                                                       # x : hors de ces bornes, ebrasement ordinaire
ARETE = 18.0                                                                          # mm : douceur de l'arete de la joue (bras du conge ; ordinaire : 27) ; petit = arete plus lisible
PLAT = .42                                                                            # bras du cote de la glace (ordinaire : 0,9) ; petit = joue plus plane
VC = 1.90                                                                             # place du creux sur la joue (v)
LONG, LARG, DEPOUILLE, R_BORD, H_CREUX = 108.0, 21.0, 5.0, 2.0, 18.0                  # creux : longueur, largeur, depouille (degres), arrondi du bord, enfoncement suivant l'axe du creux
INCL = 0.0                                                                            # degres : axe du creux, incline vers la cabine depuis la normale de la joue
B0 = -LARG / 2                                                                        # le contour du creux est compte depuis son milieu
ANGLE_R, ANGLE_C, PAS_R = 6.0, 3.0, 3.4                                               # maillage : degres au plus entre deux rangs, entre deux colonnes, et mm au plus entre deux rangs
MAT = "z_sable"
_M = {}


def _s(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * t * (10 - 15 * t + 6 * t * t)
def _u(v): return K._unit(np.asarray(v, float))


def recul(x):
    """recul de l'arete (mm) : pointe longue en haut, bout bas plus court, courbure continue"""
    d = np.asarray(x, float) - XC; t = np.clip((HAUT_[0] - d) / (HAUT_[0] - HAUT_[1]), 0, 1); return RECUL * _s(t ** .85, 0, 1) * (1 - _s(d, BAS[0], BAS[1]))


def contour():
    if "ct" not in _M: c = K.C("vitre_porte"); l = c.l[:len(c.q)]; import pieces6_fente as PF; g = recul(l) + PF.recul(l, 1); q = c.q.copy(); k = np.flatnonzero(g > 1e-6); q[k] += c.normale(l[k], 4.0) * (g[k] / IN)[:, None]; q = np.roll(q, -int(np.argmin(abs(l - 1000.0))), 0); _M["ct"] = Courbe(q, True, "vitre_porte6")          # la courbe part du haut arriere : le coin avant bas (fente) et la prise de main sont loin de sa couture
    return _M["ct"]


# ------------------------------------------------------------------ surface
def _ordinaire():
    """la nappe de K.ebrasement sans detente, et ses stations (memes calculs que lui)"""
    if "ord" not in _M:
        import pieces6_porte as M
        c = M.vitre_poignee(); l = c.stations(24); x = K.C("vitre_porte").proche(c.a(l))[0]; import pieces6_fente as PF; m = K.ebrasement("vitre_porte6", 12.0, bord_mm=PF.bords(x, 1), rangs=11, pas_mm=24, tendre=False); _M["ord"] = (m, l, x, len(l))
    return _M["ord"]


def _table():
    """grandeurs lisses le long de x, au pas de 1 mm : arete, sa normale dans la carte, bout sur la glace, sens, douceur"""
    if "t" in _M: return _M["t"]
    m, l, x, n = _ordinaire(); c0 = K.C("vitre_porte"); v = K.verre("vitre_porte"); X = np.arange(170, 606.0); G = m.V.reshape(12, n + 1, 3); w = np.exp(-.5 * (np.arange(-12, 13) / 4.) ** 2); w /= w.sum()
    li = lambda A: np.stack([np.convolve(np.r_[2 * a[0] - a[12:0:-1], a, 2 * a[-1] - a[-2:-14:-1]], w, "valid") for a in A.T], 1)          # bruit d'echantillonnage des courbes
    i = np.argsort(x); kv = np.interp(X, x[i], v.proche(K.vers_carte(G[-1, :n][i], "X")[0])[0]); qv = li(v.a(kv)); q0, n0 = li(c0.a(X)), li(c0.normale(X)); qc = q0 + n0 * (recul(X) / IN)[:, None]
    P = K.point(qc); S1, S2, M = K._ev(K._CS, qc, 1, 0), K._ev(K._CS, qc, 0, 1), K.normale(qc); T_ = _u(np.gradient(P, axis=0)); W = np.cross(M, T_); W = _u(W * np.sign((W * (K.exterieur(qv, 12.0) - P)).sum(1))[:, None])          # W : dans S, d'equerre a l'arete, vers la glace
    e = np.maximum(recul(X) / RECUL, 0); T = dict(X=X, qc=qc, P=P, M=M, W=W, P1=K.exterieur(qv, 12.0), X1=-K.normale(qv, K._CX), e=e); _M["t"] = T; return T


def _repere(T): return T["P"], T["W"], T["M"]


def _hermite(T, u):
    """ebrasement ordinaire (le Hermite de K.ebrasement), aux bras raccourcis au droit de la joue"""
    P, W, _ = _repere(T); u = np.asarray(u, float)[:, None]; e = _s(T["e"], 0, .55); d = np.linalg.norm(T["P1"] - P, axis=1); h0 = (np.minimum(9.0 * 3 / IN, 1.6 * d) * (1 - e) + ARETE / IN * e)[:, None]; h1 = (.9 * d * (1 - e) + PLAT * d * e)[:, None]; return (1 + 2 * u) * (1 - u) ** 2 * P + u * (1 - u) ** 2 * h0 * W + u * u * (3 - 2 * u) * T["P1"] + u * u * (u - 1) * h1 * _u(T["X1"])


def _lit(x):
    """table lue en x (cubique)"""
    T = _table(); x = np.asarray(x, float); X = T["X"]; i = np.clip(np.floor(x - X[0]).astype(int), 1, len(X) - 3); t = x - X[i]; w = np.stack([-t * (1 - t) ** 2 / 2, 1 + t * t * (3 * t - 5) / 2, t * (1 + t * (4 - 3 * t)) / 2, t * t * (t - 1) / 2], 1); return {k: (A[i[:, None] + np.arange(-1, 3)] * (w if A.ndim == 1 else w[..., None])).sum(1) for k, A in T.items()}


def surface(x, v):
    """points (n, 3) en pouces H de l'ebrasement avec sa joue, sans le creux"""
    x, v = np.broadcast_arrays(np.asarray(x, float), np.asarray(v, float)); x, v = x.ravel(), v.ravel(); return _hermite(_lit(x), v / 4)


def normale(x, v, h=.05, k=.004):
    """normales vers la vitre et vers la cabine (cote vu), par differences centrees"""
    x, v = (np.asarray(z, float).ravel() for z in np.broadcast_arrays(x, v)); a, b = np.clip(v - k, 1e-3, 4), np.clip(v + k, 1e-3, 4); return _u(np.cross(surface(x, b) - surface(x, a), surface(x + h, v) - surface(x - h, v))) * _sens()


def _sens():
    if "sens" not in _M: _M["sens"] = 1.0; n = normale([XC], [2.0])[0]; T = _lit(np.array([XC])); W = _repere(T)[1][0]; _M["sens"] = 1.0 if n @ W > 0 else -1.0
    return _M["sens"]


def _rangs():
    """rangs de la coupe : ANGLE_R degres et PAS_R mm au plus entre deux ; et les deux rangs qui encadrent le creux"""
    if "rg" in _M: return _M["rg"]
    v = np.linspace(0, 4, 1601); S = surface(np.full(1601, XC), v); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))] * IN; t = _u(np.gradient(S, s, axis=0)); w = np.maximum(np.degrees(np.linalg.norm(np.gradient(t, s, axis=0), axis=1)) / ANGLE_R, 1 / PAS_R); q = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(s))]
    x, vc = _pied(_stade(R0 + COLLET, 46)); dv = 1.3 / (s[-1] / 4); K_ = [0, vc.min() - dv, vc.max() + dv, 4]; R = [0.0]
    for a_, b_ in zip(K_[:-1], K_[1:]): qa, qb = np.interp([a_, b_], v, q); n = max(1, int(math.ceil(qb - qa - .05))); R += list(np.interp(np.linspace(qa, qb, n + 1)[1:], q, v))
    R = np.array(R); _M["rg"] = (R, int(np.argmin(abs(R - K_[1]))), int(np.argmin(abs(R - K_[2])))); return _M["rg"]


# ------------------------------------------------------------------ creux
def _axes():
    """repere du creux : origine en (XC, VC), ea le long du montant, eb vers la glace dans la joue, D enfoncement"""
    if "ax" in _M: return _M["ax"]
    f = lambda x, v: surface([x], [v])[0]; o = f(XC, VC); ea = _u(f(XC + 40, VC) - f(XC - 40, VC)); eb = f(XC, VC + .3) - f(XC, VC - .3); mmv = np.linalg.norm(eb) * IN / .6; eb = _u(eb - (eb @ ea) * ea); nf = _u(np.cross(ea, eb)); T = _lit(np.array([XC])); W, M = T["W"][0], T["M"][0]; nf = nf * np.sign(nf @ W)
    i = math.radians(INCL); D = -(nf * math.cos(i) - eb * math.sin(i)); R = np.stack([ea, eb, D], 1); _M["ax"] = dict(o=o, R=R, Ri=np.linalg.inv(R), nf=nf, mmv=mmv); return _M["ax"]


def _ab(P): A = _axes(); return ((P - A["o"]) @ A["Ri"].T) * IN


def _pied(ab):
    """(x, v) du point de la surface qui se projette en (a, b) suivant l'axe du creux"""
    ab = np.asarray(ab, float); x, v = XC + ab[:, 0], np.clip(VC + ab[:, 1] / _axes()["mmv"], .6, 3.8)
    for _ in range(20):
        r = _ab(surface(x, v))[:, :2] - ab; jx = (_ab(surface(x + .2, v))[:, :2] - _ab(surface(x - .2, v))[:, :2]) / .4; jv = (_ab(surface(x, v + .01))[:, :2] - _ab(surface(x, v - .01))[:, :2]) / .02; d = jx[:, 0] * jv[:, 1] - jx[:, 1] * jv[:, 0]; x = x - np.clip((r[:, 0] * jv[:, 1] - r[:, 1] * jv[:, 0]) / d, -5, 5); v = np.clip(v - np.clip((jx[:, 0] * r[:, 1] - jx[:, 1] * r[:, 0]) / d, -.2, .2), .3, 3.95)
    assert abs(_ab(surface(x, v))[:, :2] - ab).max() < .01, "pied du creux"; return x, v


R0 = LARG / 2 + R_BORD / 2                                                            # demi-largeur au depart de l'arrondi du bord : le creux mesure LONG x LARG au milieu de l'arrondi


def _profil():
    """(retrait depuis le contour de depart, enfoncement) : bord arrondi, flanc en depouille, fond en demi-ellipse"""
    d = math.radians(DEPOUILLE); w = np.linspace(0, math.pi / 2 - d, 7); A = np.stack([R_BORD * np.sin(w), R_BORD * (1 - np.cos(w))], 1); rf = 9.0; h0 = H_CREUX - rf; a1 = A[-1] + [(h0 + rf * math.sin(d) - A[-1, 1]) * math.tan(d), h0 + rf * math.sin(d) - A[-1, 1]]
    le = (R0 - a1[0]) / math.cos(d); u = np.linspace(d, math.pi / 2, 200); E = np.stack([R0 - le * np.cos(u), h0 + rf * np.sin(u)], 1); E[0] = a1; return A, E


def _h(r):
    """enfoncement au retrait r du contour de depart"""
    A, E = _profil(); P = np.r_[A, E]; return np.interp(r, P[:, 0], P[:, 1])


def _stade(r, n):
    """contour a bouts ronds : demi-largeur r, centres a +-(LONG - LARG)/2 ; n segments par demi-tour ; b compte depuis le bord libre"""
    c = (LONG - LARG) / 2; t = np.linspace(-math.pi / 2, math.pi / 2, n + 1); m = np.linspace(-c, c, 5)[1:-1]; b0 = B0 + LARG / 2; A = np.stack([c + r * np.cos(t), r * np.sin(t)], 1); B = np.stack([-c - r * np.cos(t), -r * np.sin(t)], 1); return np.r_[A, np.stack([m[::-1], np.full(3, r)], 1), B, np.stack([m, np.full(3, -r)], 1)] + [0, b0]


COLLET = 1.2                                                                          # mm : anneau regulier autour du bord du creux, avant le maillage libre
N_C = 40                                                                              # segments par demi-tour du contour (multiple de 4)
FOND_U = (15.3, 24.6, 34.0, 43.3, 52.6, 62.0, 71.3, 80.7)                             # anneaux du fond : degres sur la demi-ellipse, de la depouille a l'axe (90)


def creux():
    """(rim) points (x, v) du contour sur la surface, bord arrondi et flanc, fond. Le fond est fait d'anneaux reguliers jusqu'a l'axe : stations divisees par 2 puis par 4 a mesure qu'ils raccourcissent, aucun long triangle"""
    A = _axes(); D = A["R"][:, 2]; Pf, E = _profil(); n = N_C; S0 = _stade(R0, n); w = A["nf"]; c0 = (LONG - LARG) / 2; b0 = B0 + LARG / 2; d = math.radians(DEPOUILLE); le = (R0 - E[0, 0]) / math.cos(d); rf = 9.0; h0 = H_CREUX - rf

    def pose(ab, h): x, v = _pied(ab); return surface(x, v) + D * (np.broadcast_to(h, len(x)) / IN)[:, None]

    def normale_(ab, s, r_, h_):
        """normale au point ab, de tangentes : le long du contour, et vers l'axe (s = vers le dehors) ou le profil avance de r_ et s'enfonce de h_"""
        t = np.stack([-s[:, 1], s[:, 0]], 1); f = lambda q: surface(*_pied(q)); m = _u(np.cross(f(ab + t * .5) - f(ab - t * .5), (f(ab - s * .5) - f(ab + s * .5)) * r_ + D * (h_ / IN))); return m * np.sign(m @ w + (m @ -D) * 1e-3)[:, None]
    s = _stade(1.0, n) - _stade(0.0, n); Q = np.r_[Pf, E[:1]]; x, v = _pied(S0); rim = (x, v); P, N = [surface(x, v)], [normale(x, v)]
    for j in range(1, len(Q)): a = (math.pi / 2 - d) * min(j / (len(Pf) - 1), 1); ab = _stade(R0 - Q[j, 0], n); P.append(pose(ab, Q[j, 1])); m = normale_(ab, s, math.cos(a), math.sin(a)); N.append(m * np.sign((m * N[0]).sum(1).mean()) if j == 1 else m * np.sign((m * N[-1]).sum(1))[:, None])
    P, N = np.stack(P), np.stack(N); an = _nappe(P, N)          # fond
    V, M, U, R, F, num = [P[-1]], [N[-1]], [_stade(R0 - Q[-1, 0], n)], [(np.arange(len(S0)), n)], [], len(S0)
    for u in FOND_U:
        k = n if u < 45 else n // 2 if u < 65 else n // 4; a = math.radians(u); ab = _stade(le * math.cos(a), k); s_ = _stade(1.0, k) - _stade(0.0, k); m = normale_(ab, s_, le * math.sin(a), rf * math.cos(a)); g = np.linalg.norm(M[-1][:1] - m[:1], axis=1)[0] > 1; m = -m if g else m; V.append(pose(ab, h0 + rf * math.sin(a))); M.append(m); U.append(ab); R.append((num + np.arange(len(ab)), k)); num += len(ab)
    for (I, a), (J, b) in zip(R[:-1], R[1:]):          # deux anneaux de meme trace ; l'un peut avoir deux fois moins de points par demi-tour
        q = a // b; J_ = np.repeat(J, 1)
        i_, j_ = 0, 0; na, nb = len(I), len(J)
        for z in range(nb):          # segment z de l'anneau interieur : q segments en face sur un demi-tour, 1 sur un cote droit
            p = q if z % (b + 4) < b else 1; I_ = [int(I[(i_ + t) % na]) for t in range(p + 1)]; a0, a1 = int(J[z]), int(J[(z + 1) % nb]); i_ += p
            if p == 1: F.append([I_[0], I_[1], a1, a0])
            else: F += [[I_[0], I_[1], a0, -1], [I_[1], a1, a0, -1], [I_[1], I_[2], a1, -1]]
    J, b = R[-1]; m = np.linspace(-c0, c0, 5)[::-1]; ax_ = np.stack([m, np.full(5, b0)], 1); e = .05; Y = lambda q: surface(*_pied(q)); g = _u(np.cross(Y(ax_ + [e, 0]) - Y(ax_ - [e, 0]), Y(ax_ + [0, e]) - Y(ax_ - [0, e]))); g = g * np.sign(g @ M[-1].mean(0))[:, None]; V.append(pose(ax_, H_CREUX)); M.append(g); U.append(ax_); T = [int(num + t) for t in range(5)]; J = [int(t) for t in J] + [int(J[0])]
    for t in range(b): F.append([J[t], J[t + 1], T[0], -1]); F.append([J[b + 4 + t], J[b + 5 + t], T[4], -1])
    for t in range(4): F.append([J[b + t], J[b + t + 1], T[t + 1], T[t]]); F.append([J[2 * b + 4 + t], J[2 * b + 5 + t], T[3 - t], T[4 - t]])
    f = Maille(np.concatenate(V), np.concatenate(M), np.array(F), np.concatenate(U), MAT); return rim, S0, an, _oriente(f)


def _nappe(P, N):
    """anneau de rangs fermes, avec couture d'UV"""
    m, n = P.shape[:2]; P, N = np.concatenate([P, P[:, :1]], 1), np.concatenate([N, N[:, :1]], 1); lu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[4], axis=0), axis=1))] * IN; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))] * IN; U = np.stack([np.broadcast_to(lu, (m, n + 1)), np.broadcast_to(lv[:, None], (m, n + 1))], -1); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing="ij"); a = (i * (n + 1) + j).ravel(); return _oriente(Maille(P.reshape(-1, 3), N.reshape(-1, 3), np.stack([a, a + 1, a + n + 2, a + n + 1], 1), U.reshape(-1, 2), MAT))


def _oriente(m):
    """chaque face tournee du cote de ses normales ; UV a l'endroit"""
    F = m.F.copy(); V = m.V; g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); s = (g * (m.N[F[:, 0]] + m.N[F[:, 1]] + m.N[F[:, 2]])).sum(1) < 0; q = F[:, 3] >= 0; F[s & q] = F[s & q][:, [0, 3, 2, 1]]; F[s & ~q, :3] = F[s & ~q][:, [0, 2, 1]]; u = m.UV; t = u[F[:, 1]] - u[F[:, 0]], u[F[:, 2]] - u[F[:, 0]]
    return Maille(V, m.N, F, u * [1, 1 if (t[0][:, 0] * t[1][:, 1] - t[0][:, 1] * t[1][:, 0]).sum() > 0 else -1], m.T)


# ------------------------------------------------------------------ assemblage
def _colonnes(a, b):
    """abscisses de a a b, serrees ou la forme tourne (mesure sur la surface, a six hauteurs de la coupe) : ANGLE_C degres environ par segment, 9 mm au plus"""
    g = np.arange(a, b + .5, 1.0); g[-1] = b; w = np.full(len(g), 1 / 9.0)
    for v in (.05, .5, 1.0, 1.6, 2.4, 3.2): d = _u(np.gradient(surface(g, np.full(len(g), v)), g, axis=0)); w = np.maximum(w, np.linalg.norm(np.gradient(d, g, axis=0), axis=1) / math.radians(ANGLE_C))
    w = np.convolve(np.pad(w, 3, mode="edge"), np.ones(7) / 7, "valid"); s = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(g))]; return np.interp(np.linspace(0, s[-1], int(math.ceil(s[-1])) + 1), s, g)


def _couture(A, B, a, b, sens):
    """bande de triangles entre deux files de points (numeros A, B ; abscisses a, b croissantes)"""
    p = q = 0; F = []
    while p < len(A) - 1 or q < len(B) - 1:
        if q == len(B) - 1 or (p < len(A) - 1 and a[p + 1] + a[p] <= b[q + 1] + b[q]): t = [A[p], B[q], A[p + 1]]; p += 1
        else: t = [A[p], B[q], B[q + 1]]; q += 1
        F.append([int(k) for k in (t if sens > 0 else t[::-1])] + [-1])
    return F


def ebrasement():
    m, l, x, n = _ordinaire(); G, NG, UG = m.V.reshape(12, n + 1, 3), m.N.reshape(12, n + 1, 3), m.UV.reshape(12, n + 1, 2); Z = np.flatnonzero((x >= ZONE[0] - 26) & (x <= ZONE[1] + 26)); ia, ib = Z[0], Z[-1]; assert x[ia] <= ZONE[0] and x[ib] >= ZONE[1]
    V_RANGS, jf, jb = _rangs(); R = len(V_RANGS); xz = _colonnes(x[ia], x[ib]); nz = len(xz); lz = np.interp(xz, x[Z], l[Z]); uv = np.array(V_RANGS) / 4; ut = np.linspace(0, 1, 12) ** 1.25
    V, N, U, F = [G.reshape(-1, 3)], [NG.reshape(-1, 3)], [UG.reshape(-1, 2)], []; tot = 12 * (n + 1); st = lambda j, i: j * (n + 1) + i
    for i in range(n):
        if not (ia - 1 <= i <= ib): F += [[st(j, i), st(j, i + 1), st(j + 1, i + 1), st(j + 1, i)] for j in range(11)]
    P = np.stack([surface(xz, np.full(nz, v)) for v in V_RANGS]); M = np.stack([normale(xz, np.full(nz, v)) for v in V_RANGS]); s = np.r_[np.zeros((1, nz)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)] * IN
    V.append(P[1:].reshape(-1, 3)); N.append(M[1:].reshape(-1, 3)); U.append(np.stack([np.broadcast_to(lz, (R - 1, nz)), s[1:]], -1).reshape(-1, 2)); tot2 = tot + (R - 1) * nz; z = lambda j, i: tot + (j - 1) * nz + i          # rang 0 : les points du panneau, pas ceux-ci
    F += _couture([st(0, i) for i in Z], [z(1, i) for i in range(nz)], x[Z], xz, 1)
    for a, c, b, f in ((ia - 1, ia, 0, 1), (ib + 1, ib, nz - 1, -1)): F += _couture([st(j, a) for j in range(12)], [st(0, c)] + [z(j, b) for j in range(1, R)], ut, uv, f)          # colonne ordinaire de 12 points et colonne de R points
    rim, S0, anneau, fond, *_ = creux(); c = R0 + (LONG - LARG) / 2 + 2 + COLLET; i0, i1 = np.flatnonzero(xz < XC - c)[-1], np.flatnonzero(xz > XC + c)[0]
    for j in range(1, R - 1):
        for i in range(nz - 1):
            if not (jf <= j < jb and i0 <= i < i1): F.append([z(j, i), z(j, i + 1), z(j + 1, i + 1), z(j + 1, i)])
    bl = [z(jf, i) for i in range(i0, i1 + 1)] + [z(j, i1) for j in range(jf + 1, jb)] + [z(jb, i) for i in range(i1, i0 - 1, -1)] + [z(j, i0) for j in range(jb - 1, jf, -1)]; Vt = np.concatenate(V); B = _ab(Vt[bl])[:, :2]; S1 = _stade(R0 + COLLET, N_C); X, T = K.remplit([B / IN, S1 / IN], (5.0, 5.0)); X = X * IN; nb = len(bl); xs, vs = _pied(S1); Y = X[nb + len(S1):]
    if len(Y): xy, vy = _pied(Y); xs, vs = np.r_[xs, xy], np.r_[vs, vy]
    k = len(S1); xs, vs = np.r_[xs, rim[0]], np.r_[vs, rim[1]]; Pp = surface(xs, vs); num = np.r_[bl, tot2 + np.arange(len(Pp))]; a = tot2 + np.arange(k); b = tot2 + len(Pp) - k + np.arange(k); F += [[int(a[q]), int(a[(q + 1) % k]), int(b[(q + 1) % k]), int(b[q])] for q in range(k)]; ju = np.array([np.interp(v, V_RANGS, [np.interp(xx, xz, s[j]) for j in range(R)]) for xx, v in zip(xs, vs)]); V.append(Pp); N.append(normale(xs, vs)); U.append(np.stack([np.interp(xs, xz, lz), ju], 1)); F += [[int(num[k]) if k >= 0 else -1 for k in t] for t in T]
    m = Maille(np.concatenate(V), np.concatenate(N), F, np.concatenate(U), MAT); m = _oriente(m); import pieces6_fente as PF; m0, l0_, x0_, _ = _ordinaire(); m = PF.assemble(m, n, PF.perce(1, m0, l0_, x0_)); return K.detend(m) + K.detend(anneau).etiquette(PF.HAUT) + K.detend(fond).etiquette(PF.HAUT)


# ------------------------------------------------------------------ etiquette
L_ET, H_PL, H_PT = 60.0, 44.0, 9.0                                                    # plaque, et pointe tournee vers le creux (mm). Le montant n'a que 69 mm de large ici : 60 mm est la plus grande plaque qui y tienne a plat
X_ET = 482.0                                                                          # milieu de l'image le long du montant : la pointe a 17 mm du creux, le haut a 5 mm de la bague du repere de verrouillage


def _branche():
    """dans Blender : atlas.pose_decor, que tous les assemblages appellent, passe par decolle() pour cette etiquette-ci et par pieces6_porte.deroule() pour la plaque des limites (les autres ne changent pas)"""
    try: import bpy, atlas
    except ImportError: return False
    f = atlas.pose_decor
    if getattr(f, "prise", False): return True

    def pose_decor(o, d, M, *a, **k):
        r = f(o, d, M, *a, **k)
        if d["nom"] == "pp_etiquette_prise": bpy.context.view_layer.update(); decolle(r, o)
        if d["nom"] in ("pp_limites_h", "pp_limites_b"): import pieces6_porte; pieces6_porte.deroule(r, d)
        return r
    pose_decor.prise = True; pose_decor.__doc__ = f.__doc__; atlas.pose_decor = pose_decor; return True


def etiquette_prise():
    """HANDLE HERE : a plat sur la face CABINE du montant, tournee vers le pilote, au-dessus de la joue ; haut des lettres vers le haut du montant, pointe vers le creux"""
    _branche(); c = K.C("vitre_porte"); po = K.C("porte_pilote"); f = lambda x, d: K.point(c.a(np.array([x])) + c.normale(np.array([x])) * (d / IN))[0]
    t = np.arange(20., 110.); la = float(t[int(np.argmax(po.proche(c.a(np.array([X_ET])) + c.normale(np.array([X_ET])) * (t[:, None] / IN))[1] > -2.0))]); d = 2.6 + L_ET / 2 + max(0.0, (la - 4.0 - 2.6 - L_ET) / 2); o = f(X_ET, d); haut = _u(f(X_ET + 25, d) - f(X_ET - 25, d)); z = K.normale(c.a(np.array([X_ET])) + c.normale(np.array([X_ET])) * (d / IN))[0]; z = z * np.sign(z @ (np.array([.32, .566, -3.62]) / .0254 - o)); z = _u(z - (z @ haut) * haut); xx = _u(np.cross(haut, z))
    return dict(nom="pp_etiquette_prise", sur="PP_GARNITURE_HAUT", o=tuple(o), n=tuple(z), x=tuple(xx), l=L_ET / IN, h=(H_PL + H_PT) / IN, forme="rect", libelle="Étiquette HANDLE HERE : prise de main du montant, face au pilote", ref="Retour de l'utilisateur du 26/12 sur la copie 6, dessin à nous")


def decolle(etiquette, garniture, mm=.36, mini=.32):
    """a appeler dans Blender apres pose_decor, qui pose tout a 0,25 mm suivant l'axe de l'image (0,11 au plus pres sur la paroi courbe) : chaque sommet a mm de la garniture suivant sa normale, puis releve la ou le milieu d'un triangle passerait a moins de mini"""
    from mathutils.bvhtree import BVHTree
    e, g = etiquette, garniture; W = e.matrix_world; b = BVHTree.FromPolygons([g.matrix_world @ v.co for v in g.data.vertices], [tuple(p.vertices) for p in g.data.polygons]); e.data.calc_loop_triangles(); T = [tuple(t.vertices) for t in e.data.loop_triangles]; ax = sum((W.to_3x3() @ p.normal for p in e.data.polygons), (W @ e.data.vertices[0].co) * 0).normalized(); P = [W @ v.co for v in e.data.vertices]

    def pied(p): q, n, _, _ = b.find_nearest(p); return q, n if n.dot(ax) > 0 else -n
    for i, p in enumerate(P): q, n = pied(p); P[i] = q + n * (mm / 1000)
    for _ in range(12):
        lev = [0.0] * len(P)
        for t in T:
            for a in range(7):
                for c in range(7 - a): w = (1 - (a + c) / 6, a / 6, c / 6); p = P[t[0]] * w[0] + P[t[1]] * w[1] + P[t[2]] * w[2]; q, n = pied(p); m = mini - (p - q).dot(n) * 1000; [lev.__setitem__(k, max(lev[k], m * .6)) for k, u in zip(t, w) if m > 0 and u > .15]
        if max(lev) <= 0: break
        P = [p + ax * (d / 1000) for p, d in zip(P, lev)]
    i = W.inverted()
    for v, p in zip(e.data.vertices, P): v.co = i @ p
    e.data.update()


def dessine(dossier):
    """pp_etiquette_prise.png, 500 points par pouce : plaque noire a coins ronds, deux lignes de capitales claires, pointe en bas"""
    import os
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dossier, exist_ok=True); q = 500 / IN * 4; w, h = L_ET, H_PL + H_PT; im = Image.new("RGBA", (round(w * q), round(h * q)), (20, 20, 22, 0)); d = ImageDraw.Draw(im); no, bl = (20, 20, 22, 255), (232, 232, 227, 255); P = lambda *v: [round(k * q) for k in v]
    d.rounded_rectangle(P(0, 0, w, H_PL), round(1.8 * q), fill=no); d.polygon(P(w / 2 - 9.5, H_PL - .1, w / 2 + 9.5, H_PL - .1, w / 2, h - .15), fill=no); pol = r"C:\Windows\Fonts\arial.ttf"
    b = ImageFont.truetype(pol, 1000).getbbox("H", anchor="ls")
    for t, y, cap, larg in (("HANDLE", 20.6, 13.4, 52.0), ("HERE", 38.6, 13.4, 34.5)):
        f = ImageFont.truetype(pol, round(cap * q * 1000 / (b[3] - b[1]))); e = round(.22 * q); g = Image.new("L", (round(f.getlength(t)) + 80, round(cap * q * 1.3)), 0); ImageDraw.Draw(g).text((40, round(cap * q * 1.15)), t, font=f, fill=255, anchor="ls", stroke_width=e, stroke_fill=255); g = g.crop(g.getbbox()); g = g.resize((round(larg * q), g.size[1]), Image.LANCZOS); im.paste(Image.new("RGBA", g.size, bl), (round(w / 2 * q - g.size[0] / 2), round(y * q - g.size[1])), g)
    im = im.resize((round(w / IN * 500), round(h / IN * 500)), Image.LANCZOS); im.save(os.path.join(dossier, "pp_etiquette_prise.png")); return im


def _dist(A, B):
    """plus petite distance, mm, des points A aux points B"""
    return float(min(np.sqrt(((A[k:k + 400, None] - B[None]) ** 2).sum(2)).min() for k in range(0, len(A), 400)) * IN)


def mesures():
    """chiffres de controle de la joue et du creux, en mm"""
    A = _axes(); r = {}; rim, S0, an, fo, *_ = creux(); W = np.r_[an.V, fo.V]; q, h = K.vers_carte(W); X = np.linspace(XC - 60, XC + 60, 61); J = surface(np.tile(X, 81), np.repeat(np.linspace(0, 4, 81), 61)); o = np.array([.32, .566, -3.62]) / .0254; v = _u(o - A["o"])
    r["recul de l'arete"] = float(recul(np.arange(170., 606.)).max()); r["profondeur du creux sous la joue"] = float((-(W - A["o"]) @ A["nf"]).max() * IN); r["creux sous la face cabine : du plus pres au plus loin"] = (float((-h).min()), float((-h).max())); r["creux a la glace"] = _dist(W, K.exterieur(K.verre("vitre_porte").a(np.arange(0, 1400., 4.)), 9.2)); g = _ab(W)[:, 2] > 5; r["paroi la plus mince entre creux et joue"] = _dist(W[g], J)
    r["joue vue par le pilote sous"] = float(np.degrees(np.arcsin(v @ A["nf"]))); r["largeur de la joue"] = float(np.linalg.norm(np.diff(surface(np.full(200, XC), np.linspace(0, 4, 200)), axis=0), axis=1).sum() * IN); return r
