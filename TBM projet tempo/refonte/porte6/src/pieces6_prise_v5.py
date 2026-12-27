# -*- coding: utf-8 -*-
"""Prise de main du montant oblique de la porte pilote, VERSION 5 (26/12, 17 h) : coussin fondu, 16,4 mm de saillie au plus, creux de 100 x 21 mm tourne de 32 degres vers la glace. L'utilisateur, 13 h 40 : « Adouci et largement moin volumineux ». Versions d'avant : pieces6_prise_v1.py, _v2.py, _v3.py, _v4.py.
LE CREUX S'OUVRE VERS LA VITRE ; la face cabine et son bord filent tout droit, le bossage nait sur l'ebrasement, a plus de 10 mm derriere la face cabine.
  ebrasement()      -> Maille : remplace K.ebrasement("vitre_porte6", 12, bord_mm=9, rangs=11, pas_mm=24) sur tout le tour de la glace. Hors du bossage, c'est lui, point pour point ; memes stations que le panneau, donc bord a bord.
  etiquette_prise() -> dict de DECORS (pose_decor), image pp_etiquette_prise : « HANDLE HERE ».      dessine(dossier) ecrit l'image (Pillow, hors de Blender).
  decolle(etiquette, garniture) : ecarte l'etiquette de 0,32 mm au moins de la garniture. APPLIQUE TOUT SEUL : etiquette_prise() branche _branche() sur atlas.pose_decor. A appeler a la main seulement si l'etiquette est posee dans un Blender ou ce module n'a pas construit la porte (construire_fus.py avec des modules repris).
  mesures()         -> chiffres de controle.      coupe() -> la coupe type, (t, z) en mm depuis le bord de S.
Forme : S(x, v) = ebrasement ordinaire + D(x, s), ecart en mm (_ecart). Au droit du creux, D est la coupe type (coupe()) ; bout haut, silhouette e(x) (_forme) ; bout bas, plaque souple (NAPPE, _plaque).
Coupe type, du siege vers la glace : conge depuis l'ebrasement, bord libre arrondi, facette tournee vers la glace qui porte le creux, puis creux doux jusqu'au bord de la glace. Courbure continue partout.
Bout haut : la coupe passe peu a peu a une coupe lissee (LISSE, FOND). Bout bas : l'oeil du pilote ne voit l'ebrasement qu'a 17-21 degres d'incidence, une pente plus raide que cela le long de x passe derriere son propre contour et dessine un nez (defaut de la version 4) ; d'ou la descente longue (NAPPE) et le dos un peu bombe pres de la glace (CHARGE), qui ramene ce contour sur le bord de la glace. La longueur vraie se lit avec mesures().
Le creux reste cache de la cabine jusqu'a 30 degres environ vers la glace. Avant de changer FACETTE, L5 (long = pli doux au bord de la glace, mais le bord du creux se releve et se voit), LONG, T_BORD, NAPPE, CHARGE, HAUT_, LISSE ou FOND : $PY travail_prise/v5/run.py travail_prise/v5/vu.py "[dict(L5=20.)]" (creux vu ; essaie src/ de v5, ou celui de V5SRC) et v5/oeil.py <image> "dict(...)".
Reperes : x = abscisse mm le long de la courbe commune vitre_porte (croit vers le haut et l'arriere du montant) ; v = rang de la coupe : 0-1 ebrasement ordinaire, 1-2 conge jusqu au bord libre, 2-3 facette, 3-4 fin sur la glace."""
import math
import numpy as np
import peau as K
from peau import Maille, IN

XC = 387.0                                                                            # milieu du creux
XB = 390.0                                                                            # repere de la silhouette du bossage
Z_NAIT = 10.2                                                                         # mm : le bossage nait a cette profondeur derriere la face cabine
T_BORD, Z_BORD = -8.7, 21.0                                                           # bord libre : mm devant le bord de la glace (vers la vitre), et profondeur derriere la face cabine
BAS, HAUT_ = (-106.0, -40.0), (31.0, 154.0)                              # silhouette le long de x - XB : montee du bout bas, puis longue pente du bout haut
QUEUE = .75                                                                           # < 1 : la pente du bout haut s'etire vers le haut
FONDU = (XC - 165.0 - 8, 0, 0, XB + HAUT_[1] + 2)                                    # x : hors de ces bornes, ebrasement ordinaire
L1, L5, FACE, FACETTE, RAMPE = 12.0, 17.0, math.radians(8), math.radians(122.0), .2          # developpes : conge de depart, fin sur la glace ; pente de la face avant et de la facette (90 = de cote, 180 = droit vers la glace) ; part des arcs ou la courbure monte
LONG, LARG, DEPOUILLE, R_BORD, H_CREUX = 98.5, 19.3, 6.0, 1.8, 16.2                  # creux : longueur, largeur, depouille (degres), arrondi du bord, enfoncement suivant l'axe du creux
B0 = 6.0                                                                              # levre : du bord libre au bord du creux
INCL = math.radians(24)                                                               # l'axe du creux : du plan de S, incline d'autant vers la cabine
LISSE = 10.0                                                                          # mm : aux deux bouts, la coupe est lissee sur cette longueur a mesure que le bossage s'efface, sinon ses plis se prolongent en pincements
NAPPE = ((-165.0, -46.0), None)                                                       # x - XC : bouts bas et haut tendus comme une plaque souple entre le coussin et l'ebrasement
RAIDE = .3                                                                            # < 1 : les traits de la coupe s'effacent plus lentement le long de x
TENSION = 40.0                                                                        # mm : la pente du bout s'installe sur cette longueur, puis reste presque constante (petit = plus droit)
PIED = (1.4, 1.0)                                                                     # > 1 : le bout descend tot, puis son pied s'etire
CHARGE = ((3.0, -95.0, 28.0, .8, .16), None)                                      # poussee sur la plaque : fleche (mm), place et largeur le long de x, place et largeur sur la coupe
FOND = (3, 2)                                                                         # vitesse du lissage, bout bas et bout haut : plus grand = la coupe s'arrondit plus tot (en haut, trop tot, le creux se verrait de l'oeil du pilote)
ANGLE_R, ANGLE_C, PAS_R = 7.0, 3.0, 2.8                                                             # maillage : degres au plus entre deux rangs, entre deux colonnes, et mm au plus entre deux rangs
MAT = "z_sable"
_M = {}


def _s(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * t * (10 - 15 * t + 6 * t * t)
def _u(v): return K._unit(np.asarray(v, float))


def _forme(x): d = np.asarray(x, float) - XB; return _s(d, *BAS) * (1 - _s(np.clip((d - HAUT_[0]) / (HAUT_[1] - HAUT_[0]), 0, 1) ** QUEUE, 0, 1))


# ------------------------------------------------------------------ surface
def _ordinaire():
    """la nappe de K.ebrasement sans detente, et ses stations (memes calculs que lui)"""
    if "ord" not in _M:
        import pieces6_porte as M
        c = M.vitre_poignee(); m = K.ebrasement("vitre_porte6", 12.0, bord_mm=9.0, rangs=11, pas_mm=24, tendre=False); l = c.stations(24); x = K.C("vitre_porte").proche(c.a(l))[0]; _M["ord"] = (m, l, x, len(l))
    return _M["ord"]


def _table():
    """grandeurs lisses le long de x, au pas de 1 mm : point du bord de S, normale de vitre_porte, bout sur la glace, sens"""
    if "t" in _M: return _M["t"]
    m, l, x, n = _ordinaire(); c0 = K.C("vitre_porte"); v = K.verre("vitre_porte"); X = np.arange(170, 606.0); G = m.V.reshape(12, n + 1, 3); w = np.exp(-.5 * (np.arange(-12, 13) / 4.) ** 2); w /= w.sum()
    li = lambda A: np.stack([np.convolve(np.r_[2 * a[0] - a[12:0:-1], a, 2 * a[-1] - a[-2:-14:-1]], w, "valid") for a in A.T], 1)          # bruit d'echantillonnage des courbes
    i = np.argsort(x); kv = np.interp(X, x[i], v.proche(K.vers_carte(G[-1, :n][i], "X")[0])[0]); qv = li(v.a(kv)); T = dict(X=X, qc=li(c0.a(X)), n0=li(c0.normale(X)), P1=K.exterieur(qv, 12.0), X1=-K.normale(qv, K._CX), e=_forme(X)); _M["t"] = T; return T


def _repere(T):
    """bord de S, sens vers la glace (dans S), normale vers la cabine"""
    q = T["qc"]; P, M = K.point(q), K.normale(q); W = -(K._ev(K._CS, q, 1, 0) * T["n0"][:, :1] + K._ev(K._CS, q, 0, 1) * T["n0"][:, 1:]); return P, _u(W - (W * M).sum(1)[:, None] * M), M


def _hermite(T, u, r=None):
    """ebrasement ordinaire : le Hermite de K.ebrasement"""
    P, W, _ = r or _repere(T); u = np.asarray(u, float)[:, None]; d = np.linalg.norm(T["P1"] - P, axis=1); h0, h1 = np.minimum(9.0 * 3 / IN, 1.6 * d)[:, None], (.9 * d)[:, None]; return (1 + 2 * u) * (1 - u) ** 2 * P + u * (1 - u) ** 2 * h0 * W + u * u * (3 - 2 * u) * T["P1"] + u * u * (u - 1) * h1 * _u(T["X1"])


def coupe():
    """coupe type en x = XC, plan (w vers la glace, z sous S), mm. Donne u_A (depart), la table v -> (u ordinaire, dw, dz), et les points nus et du bossage"""
    if "cp" in _M: return _M["cp"]
    n = 4001; T = {k: np.repeat(a, n, 0) for k, a in _lit(np.array([XC])).items()}; r = _repere(T); u = np.linspace(0, 1, n); f = lambda uu: (lambda D: np.stack([(D * r[1]).sum(1), -(D * r[2]).sum(1)], 1) * IN)(_hermite(T, uu, r) - r[0]); H = f(u)
    iA = int(np.searchsorted(H[:, 1], Z_NAIT)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]; an = np.unwrap(np.arctan2(np.gradient(H[:, 1], s), np.gradient(H[:, 0], s))); fA = an[iA]; kA = np.gradient(an, s)[iA]; A, B = H[iA], H[-1]; W1 = B[0]                 # w du bord de la glace
    m = 600; t = (np.arange(m) + .5) / m; ct = np.cumsum(_s(t, 0, RAMPE) * _s(1 - t, 0, RAMPE)); ct = ct / ct[-1]          # ct : courbure etalee, donc coussin rond et non coin

    def trace(p):
        l3, l, fin, g = p; fB, fF = FACE, FACETTE; a = [(fA + kA * L1 * t) * (1 - ct) + fB * ct, np.full(m, fB), fB + (fF - fB) * ct, np.full(m, fF), fF + (fin - fF) * ct]; L = [L1, l, l3, g, L5]; d = np.concatenate([np.stack([np.cos(x), np.sin(x)], 1) * (k / m) for x, k in zip(a, L)]); return np.r_[[A], A + np.cumsum(d, 0)], np.r_[0, np.cumsum(np.repeat(np.array(L) / m, m))], L

    def ecart(p): C = trace(p)[0]; i = int(np.argmax(C[:, 0])); j = np.arange(i - 40, i + 41); k = np.polyfit(j - i, C[j, 0], 2); d = -k[1] / 2 / k[0]; return np.r_[C[-1] - B, np.polyval(k, d) - (W1 - T_BORD), np.interp(i + d, np.arange(len(C)), C[:, 1]) - Z_BORD]
    p = np.array([20.0, 5.0, math.radians(75), 16.0]); h = np.array([1e-2, 1e-2, 1e-4, 1e-2])
    for _ in range(60): e = ecart(p); J = np.stack([(ecart(p + np.eye(4)[k] * h[k]) - ecart(p - np.eye(4)[k] * h[k])) / 2 / h[k] for k in range(4)], 1); d = np.linalg.solve(J, -e); p = p + d * min(1, .3 / abs(d / [10, 10, .5, 10]).max())
    assert abs(ecart(p)).max() < 1e-3 and p[1] > 0 and p[3] > 5 and p[0] > 5, ("coupe du bossage", p, ecart(p)); C, sc, L = trace(p); q = sc / sc[-1]; R = sc[-1] / (s[-1] - s[iA]); sg = (s[-1] - s[iA]) * (q * q * (3 - 2 * q) + R * q * (1 - q) ** 2 - R * q * q * (1 - q)); ug = np.interp(s[iA] + sg, s, u); N = f(ug[np.minimum(np.arange(len(ug)), len(ug) - 1)]) if len(ug) == n else np.stack([np.interp(ug, u, H[:, k]) for k in (0, 1)], 1); D = C - N; D[-1] = 0
    vn = np.interp(sc, [0, sc[int(np.argmax(C[:, 0]))] + .3, L1 + L[1] + L[2] + L[3], sc[-1]], [1, 2, 3, 4]); g = np.linspace(0, sc[-1], 1201); D0 = np.stack([np.interp(g, sc, D[:, k]) for k in (0, 1)], 1)
    k = np.linspace(0, sc[-1], 401); b = np.stack([np.interp(k, sc, D[:, j]) for j in (0, 1)], 1); h_ = k[1]; A2 = (np.eye(401)[:-2] - 2 * np.eye(401)[1:-1] + np.eye(401)[2:]) / h_ ** 2; li = np.arange(3, 400); y = np.zeros((401, 2)); y[li] = np.linalg.solve((np.eye(401) + LISSE ** 4 * A2.T @ A2)[np.ix_(li, li)], b[li])          # le plus proche de D qui ne plie pas plus court que LISSE ; nul, tangent et sans courbure au depart, nul sur la glace
    D1 = _cub(k, y, g); vk = [sc[int(np.argmax(C[:, 0]))] + .3, L1 + L[1] + L[2] + L[3]]; _M["cp"] = dict(an_nu=an, uA=u[iA], v=vn, u=ug, D=D, C=C, N=N, nu=H, w1=W1, p=p, L=L, g=g, ug=np.interp(g, sc, ug), D0=D0, D1=D1, kv=[1, 2, 3, 4], ks=[0, *vk, sc[-1]], sc=sc, an=np.unwrap(np.arctan2(np.gradient(C[:, 1], sc), np.gradient(C[:, 0], sc)))); return _M["cp"]


def _plaque(xa, xb, charge=None, pas=(2.0, 1.5)):
    """ecart D(x, s) entre xa (nul) et xb (la coupe type), le plus lisse possible : energie de courbure la plus variable minimale ; raccords en position, pente et courbure a xa, xb et au depart ; nul mais libre de pente au bord de la glace"""
    c = coupe(); S = c["ks"][-1]; nx, ns = int(round(abs(xb - xa) / pas[0])) + 5, int(round(S / pas[1])) + 1; hx, hs = abs(xb - xa) / (nx - 5), S / (ns - 1); g = np.linspace(0, S, ns); F = np.zeros((nx, ns, 2)); lib = np.zeros((nx, ns), bool); lib[3:-3, 3:-1] = True; F[-3:] = np.stack([np.interp(g, c["g"], c["D0"][:, k]) for k in (0, 1)], 1)
    d = lambda n, k: np.array(np.diff(np.eye(n), k, axis=0)); A = []
    for i in range(4):
        X = d(nx, i) / hx ** i if i else np.eye(nx); Y = d(ns, 3 - i) / hs ** (3 - i) if i < 3 else np.eye(ns); A.append((X.T @ X, Y.T @ Y, (1, 3, 3, 1)[i] * RAIDE ** (2 * (3 - i))))
    A.append((d(nx, 1).T @ d(nx, 1) / hx ** 2, np.eye(ns), TENSION ** -4.0)); li = lib.ravel(); H = sum(w * np.kron(X, Y) for X, Y, w in A); f = F.reshape(-1, 2); b = -H[np.ix_(li, ~li)] @ f[~li]
    if charge:
        q, x0, lx, s0, ls = charge; X = xa + np.sign(xb - xa) * hx * (np.arange(nx) - 2) - XC; p = np.exp(-.5 * ((X - x0) / lx) ** 2)[:, None] * np.exp(-.5 * ((g / S - s0) / ls) ** 2)[None]; b = np.c_[b, p.ravel()[li]]
    y = np.linalg.solve(H[np.ix_(li, li)], b); f[li] = y[:, :2]
    if charge: z = y[:, 2] / y[:, 2].max() * q; un = np.interp(np.interp(g, c["g"], c["ug"]), np.linspace(0, 1, len(c["an_nu"])), c["an_nu"]); un = np.broadcast_to(un, (nx, ns)).ravel()[li]; f[li] += z[:, None] * np.stack([np.sin(un), -np.cos(un)], 1)          # poussee suivant la normale de l'ebrasement
    return xa - 2 * hx * np.sign(xb - xa), hx * np.sign(xb - xa), hs, f.reshape(nx, ns, 2)


def _lit_plaque(P, x, s):
    x0, hx, hs, F = P; a, b = np.clip((x - x0) / hx, 0, F.shape[0] - 1), np.clip(s / hs, 0, F.shape[1] - 1); i, j = np.clip(a.astype(int), 1, F.shape[0] - 3), np.clip(b.astype(int), 1, F.shape[1] - 3); r = 0
    w = lambda t: np.stack([-t * (1 - t) * (2 - t) / 6, (1 - t * t) * (2 - t) / 2, t * (1 + t) * (2 - t) / 2, -t * (1 - t * t) / 6], 1); wa, wb = w(a - i), w(b - j)
    for p in range(4):
        for q in range(4): r = r + F[i + p - 1, j + q - 1] * (wa[:, p] * wb[:, q])[:, None]
    return r


def _ecart(x, s):
    """D(x, s), mm : coupe type au droit du creux ; aux bouts, plaque souple, ou silhouette _forme() et coupe lissee"""
    c = coupe(); d0 = _cub(c["g"], c["D0"], s); e = _forme(x); w = (1 - e ** np.where(x < XB, *FOND))[:, None]; D = (d0 * (1 - w) + _cub(c["g"], c["D1"], s) * w) * e[:, None]
    for k, n in enumerate(NAPPE):
        if not n: continue
        if ("pl", k) not in _M: _M["pl", k] = _plaque(XC + n[0], XC + n[1], CHARGE[k])
        t = (x - XC - n[1]) * np.sign(n[0] - n[1]); g = (x < XB) if k == 0 else (x >= XB); D[g & (t <= 0)] = d0[g & (t <= 0)]; h = g & (t > 0); L = abs(n[0] - n[1]); D[h] = _lit_plaque(_M["pl", k], XC + n[1] + (n[0] - n[1]) * (1 - np.clip(1 - t[h] / L, 0, 1) ** PIED[k]), s[h]) if h.any() else 0; D[g & ((x - XC - n[0]) * np.sign(n[0] - n[1]) >= 0)] = 0
    return D


def _cub(X, A, x):
    """lecture cubique d'une table a pas constant"""
    h = X[1] - X[0]; i = np.clip(np.floor((x - X[0]) / h).astype(int), 1, len(X) - 3); t = (x - X[i]) / h; w = np.stack([-t * (1 - t) * (2 - t) / 6, (1 - t * t) * (2 - t) / 2, t * (1 + t) * (2 - t) / 2, -t * (1 - t * t) / 6], 1); return (A[i[:, None] + np.arange(-1, 3)] * (w if A.ndim == 1 else w[..., None])).sum(1)


def _rangs():
    """rangs de la coupe : ANGLE_R degres et PAS_R mm au plus entre deux ; et les deux rangs qui encadrent le creux"""
    if "rg" in _M: return _M["rg"]
    c = coupe(); s, a = c["sc"], np.degrees(c["an"]); w = np.maximum(np.abs(np.gradient(a, s)) / ANGLE_R, 1 / PAS_R); q = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(s))]; vs = lambda x: np.interp(x, c["ks"], c["kv"]); T = _lit(np.array([XC]))
    x, v = _pied(_stade(R0, 46)); cr = np.interp([v.min(), v.max()], c["kv"], c["ks"]) + np.array([-1, 1]) * (COLLET + 1.2); K_ = [0, *cr, s[-1]]; R = [0.0]
    for a_, b_ in zip(K_[:-1], K_[1:]): qa, qb = np.interp([a_, b_], s, q); n = max(1, int(math.ceil(qb - qa - .05))); R += list(np.interp(np.linspace(qa, qb, n + 1)[1:], q, s))
    v_ = np.r_[0, .4, .7, vs(np.array(R))]; _M["rg"] = (v_, 3 + int(np.argmin(abs(np.array(R) - cr[0]))), 3 + int(np.argmin(abs(np.array(R) - cr[1])))); return _M["rg"]


def _lit(x):
    """table lue en x (cubique)"""
    T = _table(); x = np.asarray(x, float); X = T["X"]; i = np.clip(np.floor(x - X[0]).astype(int), 1, len(X) - 3); t = x - X[i]; w = np.stack([-t * (1 - t) ** 2 / 2, 1 + t * t * (3 * t - 5) / 2, t * (1 + t * (4 - 3 * t)) / 2, t * t * (t - 1) / 2], 1); return {k: (A[i[:, None] + np.arange(-1, 3)] * (w if A.ndim == 1 else w[..., None])).sum(1) for k, A in T.items()}


def surface(x, v):
    """points (n, 3) en pouces H de l'ebrasement avec son bossage, sans le creux"""
    x, v = np.broadcast_arrays(np.asarray(x, float), np.asarray(v, float)); x, v = x.ravel(), v.ravel(); T = _lit(x); r = _repere(T); c = coupe(); s = np.interp(v, c["kv"], c["ks"]); u = np.where(v < 1, v * c["uA"], _cub(c["g"], c["ug"], s)); D = _ecart(x, s) * (v > 1)[:, None]
    return _hermite(T, u, r) + (D[:, :1] * r[1] - D[:, 1:] * r[2]) / IN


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
    for v in (1.35, 1.75, 2.0, 2.4, 3.0, 3.4): d = _u(np.gradient(surface(g, np.full(len(g), v)), g, axis=0)); w = np.maximum(w, np.linalg.norm(np.gradient(d, g, axis=0), axis=1) / math.radians(ANGLE_C))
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
    m, l, x, n = _ordinaire(); G, NG, UG = m.V.reshape(12, n + 1, 3), m.N.reshape(12, n + 1, 3), m.UV.reshape(12, n + 1, 2); Z = np.flatnonzero((x >= FONDU[0] - 26) & (x <= FONDU[3] + 26) & (l > 150) & (l < 700)); ia, ib = Z[0], Z[-1]; assert x[ia] <= FONDU[0] and x[ib] >= FONDU[3]
    V_RANGS, jf, jb = _rangs(); R = len(V_RANGS); xz = _colonnes(x[ia], x[ib]); nz = len(xz); lz = np.interp(xz, x[Z], l[Z]); uA = coupe()["uA"]; uv = np.array([v * uA if v <= 1 else np.interp(v, coupe()["v"], coupe()["u"]) for v in V_RANGS]); ut = np.linspace(0, 1, 12) ** 1.25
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
    m = Maille(np.concatenate(V), np.concatenate(N), F, np.concatenate(U), MAT); m = _oriente(m._extrait(np.ones(len(m.F), bool))); return K.detend(m) + K.detend(anneau) + K.detend(fond)


# ------------------------------------------------------------------ etiquette
L_ET, H_PL, H_PT = 43.0, 26.0, 6.5                                                    # plaque, et pointe tournee vers le creux (mm)
X_ET = 515.0                                                                          # milieu de l'image le long du montant


def _branche():
    """dans Blender : atlas.pose_decor, que tous les assemblages appellent, passe par decolle() pour cette etiquette-ci (les autres ne changent pas)"""
    try: import bpy, atlas
    except ImportError: return False
    f = atlas.pose_decor
    if getattr(f, "prise", False): return True

    def pose_decor(o, d, M, *a, **k):
        r = f(o, d, M, *a, **k)
        if d["nom"] == "pp_etiquette_prise": bpy.context.view_layer.update(); decolle(r, o)
        return r
    pose_decor.prise = True; pose_decor.__doc__ = f.__doc__; atlas.pose_decor = pose_decor; return True


def etiquette_prise():
    """HANDLE HERE : sur la face tournee vers la vitre, au-dessus du creux ; haut des lettres vers le haut du montant, pointe vers le creux ; a l'endroit pour qui regarde le montant d'en dessous, glace a gauche"""
    _branche(); m, l, x, n = _ordinaire(); G = m.V.reshape(12, n + 1, 3)[:, :n]; i = np.argsort(x); g = i[(x[i] > X_ET - 50) & (x[i] < X_ET + 70)]; C = np.stack([np.stack([np.interp(X_ET + d, x[g], G[j, g, w]) for w in range(3)], 1) for j in range(12) for d in [np.array([-16., 0, 16.])]])          # (rang, 3 places, xyz)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C[:, 1], axis=0), axis=1))] * IN; p = lambda u, k=1: np.array([np.interp(u, s, C[:, k, w]) for w in range(3)]); um = s[-1] - 8.0 - L_ET / 2; a, b = p(um - L_ET / 2), p(um + L_ET / 2); xx = _u(a - b); haut = _u(p(um, 2) - p(um, 0)); z = _u(np.cross(xx, haut)); haut = _u(np.cross(z, xx)); o = p(um); return dict(nom="pp_etiquette_prise", sur="PP_GARNITURE_HAUT", o=tuple(o), n=tuple(z), x=tuple(xx), l=L_ET / IN, h=(H_PL + H_PT) / IN, forme="rect", libelle="Étiquette HANDLE HERE : prise de main du montant, côté vitre", ref="Demande de l'utilisateur du 26/12, dessin à nous")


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
    """pp_etiquette_prise.png, 600 points par pouce : plaque noire a coins ronds, filet clair, deux lignes de capitales blanches, pointe en bas"""
    import os
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(dossier, exist_ok=True); q = 600 / IN * 4; w, h = L_ET, H_PL + H_PT; im = Image.new("RGBA", (round(w * q), round(h * q)), (20, 20, 22, 0)); d = ImageDraw.Draw(im); no, bl = (20, 20, 22, 255), (238, 238, 234, 255); P = lambda *v: [round(k * q) for k in v]
    d.rounded_rectangle(P(0, 0, w, H_PL), round(1.6 * q), fill=no); d.polygon(P(w / 2 - 6.2, H_PL - .1, w / 2 + 6.2, H_PL - .1, w / 2, h - .15), fill=no)
    f0 = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 1000); b = f0.getbbox("H", anchor="ls")
    for t, y, cap, larg in (("HANDLE", 11.6, 8.0, 35.5), ("HERE", 22.6, 8.0, 23.0)):
        f = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", round(cap * q * 1000 / (b[3] - b[1]))); g = Image.new("L", (round(f.getlength(t)) + 40, round(cap * q * 1.3)), 0); ImageDraw.Draw(g).text((20, round(cap * q * 1.15)), t, font=f, fill=255, anchor="ls"); g = g.crop(g.getbbox()); g = g.resize((round(larg * q), g.size[1]), Image.LANCZOS); im.paste(Image.new("RGBA", g.size, bl), (round(w / 2 * q - g.size[0] / 2), round(y * q - g.size[1])), g)
    im = im.resize((round(w / IN * 600), round(h / IN * 600)), Image.LANCZOS); im.save(os.path.join(dossier, "pp_etiquette_prise.png")); return im


def _mesh_dist(A, B):
    """plus petite distance, mm, des points A aux points B"""
    return float(min(np.sqrt(((A[k:k + 400, None] - B[None]) ** 2).sum(2)).min() for k in range(0, len(A), 400)) * IN)


def volume(surf, x, v):
    """volume plein (creux bouche) entre surf(x, v) et l'ebrasement a bord droit, en cm3, et epaisseur maximale ajoutee, en mm"""
    T = _lit(x); r = _repere(T); n = 400; I = np.repeat(np.arange(len(x)), n); Ti = {k: a[I] for k, a in T.items()}; ri = tuple(a[I] for a in r); pr = lambda P, k: np.stack([((P - ri[0][::n][k]) @ ri[1][::n][k]), -((P - ri[0][::n][k]) @ ri[2][::n][k])], 1) * IN; H = _hermite(Ti, np.tile(np.linspace(0, 1, n), len(x)), ri).reshape(len(x), n, 3); S = surf(np.repeat(x, len(v)), np.tile(v, len(x))).reshape(len(x), len(v), 3); a, e = [], []
    for k in range(len(x)): h, s = pr(H[k], k), pr(S[k], k); q = np.r_[s, h[::-1]]; a.append(-.5 * (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum()); e.append(np.sqrt(((s[:, None] - h[None]) ** 2).sum(2)).min(1).max())
    return float(abs(np.trapezoid(a, x)) / 1000), float(max(e))


def _saillie(x):
    """plus grand ecart (mm) entre la coupe du bossage et l'ebrasement ordinaire, a chaque abscisse"""
    c = coupe(); x = np.asarray(x, float); g = c["g"][::12]; N = np.stack([np.interp(g, c["sc"], c["N"][:, k]) for k in (0, 1)], 1); S = N + _ecart(np.repeat(x, len(g)), np.tile(g, len(x))).reshape(len(x), len(g), 2); return np.sqrt(((S[:, :, None] - c["nu"][None, None, ::25]) ** 2).sum(3)).min(2).max(1)


def mesures():
    """chiffres du bossage et du creux, en mm"""
    c = coupe(); A = _axes(); r = {}; X = np.linspace(FONDU[0], FONDU[3], 95); V = np.linspace(0, 4, 241); r["volume plein cm3"], r["epaisseur ajoutee max"] = volume(surface, X, V)
    e = _saillie(np.arange(FONDU[0], FONDU[3], .5)); e = e / e.max(); r["longueur totale, a 5 %"] = float((e > .05).sum() / 2); r["longueur a mi-hauteur"] = float((e > .5).sum() / 2); r["bord libre devant le bord de la glace"] = float(c["C"][:, 0].max() - c["w1"]); r["naissance derriere la face cabine"] = Z_NAIT
    rim, S0, an, fo, *_ = creux(); W = np.r_[an.V, fo.V]; Y = surface(*np.meshgrid(np.linspace(XC - 60, XC + 60, 121), np.linspace(0, 4, 400), indexing="ij")); r["profondeur du creux sous la facette"] = float((-(W - surface(*_pied(np.array([[0., B0 + LARG / 2]])))) @ A["nf"]).max() * IN); r["matiere sous la face cabine"] = float(-K.vers_carte(W)[1].max()); r["creux a la face interieure de la glace"] = float((np.abs(K.vers_carte(W, "X")[1]) - 9.2).min()); g = (_ab(W)[:, 2] > 5); r["paroi la plus mince entre creux et face vue"] = _mesh_dist(W[g], Y)
    x, v = rim; bl = []; vb = np.linspace(1, 2, 400)
    for xx, vv in zip(x, v):          # seulement la ou le bossage est a plus de 80 % : plus haut, la levre se fond dans le montant
        if _ab(surface([xx], [vv]))[0, 1] > B0 + 3 or _forme(xx) < .8: continue
        s = surface(np.full(400, xx), vb); w = int(np.argmin((s - s[0]) @ -A["R"][:, 2] * -1)); t = np.linspace(vb[w], vv, 60); q = surface(np.full(60, xx), t); bl.append(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() * IN)
    r["levre, du bord libre au milieu de l'arrondi"] = float(np.min(bl) + R_BORD / 2); r["pente facette (90 = parallele a la normale de S)"] = float(np.degrees(FACETTE)); r["pente au bord de la glace"] = float(np.degrees(c["p"][2])); r["pente face avant"] = float(np.degrees(FACE)); r["developpes"] = [round(float(k), 1) for k in c["L"]]; return r
