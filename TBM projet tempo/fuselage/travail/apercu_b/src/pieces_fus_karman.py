# -*- coding: utf-8 -*-
"""Raccords d'aile (karman) du TBM 960 : carenages gauche et droit, coin porte par la porte de cabine, porte a oxygene, emplanture nue avec ses ferrures, nervure de fermeture, trappes du ventre.

La surface du carenage est une nappe unique qui fait le tour du raccord, decrite a gauche (x > 0) ; la droite est son miroir.
  t = station le long de la nappe : du bec arriere (t = -232.7) vers l'avant par le HAUT (t = a jusqu'a A_NEZ), puis l'eventail du nez, puis vers l'arriere par le DESSOUS (t = T_BAS - a).
  s = position dans la section, de 0 (bord pose sur la peau) a 5 (bord du cote de l'aile, ou pli derriere le bord de fuite).
Chaque section est une ligne brisee de sept sommets A A2 B V3 V4 P E adoucie par une moyenne glissante de largeur variable :
  A..B : bride posee sur la peau (rang de vis) ; V3 V4 : epaules (gorge du conge en haut, bossage en dessous) ; P : bord de l'aile ; E : prolongement.
Cotes : bord superieur F.KARMAN_HAUT ; sections triangulees sur N330KT et N2PD (vis, ecart .01 a .05 po), pli arriere et bec sur N90KJ et F-HAHF, contour cote aile sur N330KT, N960DH et un TBM 980."""
import math
import numpy as np
import cotes_fuselage as F, surface_fuselage as S, tolerie as T
try:
    import geo, formes
    from geo import tessellate_polygon, Vector
except Exception:                                 # hors de Blender : seulement les calculs
    geo = formes = None
PI = math.pi
EP, D_EXT = .06, .07                              # epaisseur vue du carenage ; hauteur de sa face sur la peau
A_NEZ, A_BF, A_BEC = -134.0, -196.0, -232.7       # debut de l'eventail du nez, bord de fuite a l'emplanture, pointe du bec
A_JOINT1 = -175.45                                # joint transversal de la bande superieure (bras 5,55) [M]
A_JOINT_NEZ = -131.0                              # joint transversal sous le nez [R]
X_BORD = F.X_NERVURE                              # bord du cote de l'aile
CREUX = .035                                      # demi-largeur des joints entre carenages


def tab(*P):
    """table (x, y) dans n'importe quel ordre -> fonction lisse."""
    P = np.array(sorted(P), float); return S.pchip(P[:, 0], P[:, 1])


# ------------------------------------------------------------------ lignes maitresses, cote gauche
_H = [p for p in F.KARMAN_HAUT if -227 < p[0] < -130]
Y_HAUT = tab(*_H, (-229.3, -16.40), (-231.2, -17.02), (-232.1, -17.48), (-232.5, -17.78), (-232.7, -18.04))                    # bord superieur sur le flanc
AILE_HAUT = tab((-134, -14.0), (-138.5, -13.45), (-142, -13.3), (-145.5, -13.35), (-149, -13.75), (-153, -14.35), (-157.5, -15.1), (-162, -15.85), (-166, -16.5), (-170, -17.2), (-174, -17.95), (-178, -18.95), (-182, -20.0), (-186, -21.1), (-190, -22.25), (-193.5, -23.2), (-196, -23.9))      # extrados a l'emplanture
AILE_BAS = tab((-134, -23.85), (-138, -24.25), (-144.4, -24.7), (-152, -25.15), (-160, -25.45), (-168, -25.55), (-176, -25.4), (-184, -25.05), (-190, -24.65), (-196, -24.05))      # intrados
Y_PLI = S.lisse(*np.array([(-240, -17.4), (-236, -17.75), (-232.7, -18.10), (-231, -18.3), (-228, -18.6), (-224.5, -18.95), (-221, -19.35), (-217.5, -19.8), (-214, -20.4), (-210.7, -20.95), (-207.5, -21.5), (-204.3, -22.15), (-201.3, -22.65), (-199.25, -23.05), (-196, -23.95), (-192, -25.05)], float).T, pas=.5, sigma=1.2)      # pli derriere le bord de fuite
PENTE = S.lisse(*np.array([(-240, .28), (-232.7, .30), (-226, .35), (-220, .38), (-214, .405), (-207, .43), (-201, .447), (-196, .43), (-190, .42), (-185, .39), (-180, .365), (-175, .335), (-168, .28), (-160, .21), (-150, .13), (-142, .08), (-134, .05), (-126, .04)], float).T, pas=1., sigma=2.5)      # inclinaison du flanc du carenage vers l'exterieur (dx / dy)
BRIDE = tab((-232.7, .06), (-231.8, .3), (-230, .75), (-226, 1.3), (-220, 1.75), (-212, 1.9), (-175, 1.9), (-150, 1.85), (-134, 1.7))
W_GORGE = tab((-232.7, .4), (-228, 1.5), (-215, 3.0), (-200, 3.0), (-197.0, .5), (-196, .15), (-193, .6), (-190, 1.0), (-185, 1.55), (-175, 2.1), (-168, 3.2), (-160, 4.4), (-150, 5.0), (-134, 5.0))      # largeur de l'adouci au creux du conge
W_PLI = tab((-232.7, .25), (-230, .6), (-224, 1.0), (-215, .8), (-207, .4), (-200, .14), (-196, .08))                                                     # arrondi du pli
# bord interieur sur le ventre : (x, a) a l'avant, (y, a) derriere
_BX = np.array([(15.1, -134.0), (13.7, -137.7), (12.5, -141.3), (10.7, -146.9), (9.45, -154.5), (9.1, -158.4), (9.3, -162.5), (9.95, -168.7), (11.1, -174.0), (12.3, -179.4), (13.5, -185.7), (14.6, -192.1), (15.5, -198.6)])
_BY = np.array([(-24.0, -204.5), (-22.95, -209.8), (-22.4, -213.0), (-21.95, -216.3), (-21.45, -219.6), (-20.85, -222.9), (-20.05, -226.1), (-19.3, -229.0), (-18.95, -230.6), (-18.6, -231.8), (-18.32, -232.5), (-18.13, -232.7)])
BRIDE_BAS = tab((-232.7, .06), (-231.8, .3), (-230, .7), (-226, 1.2), (-220, 1.6), (-210, 1.8), (-150, 1.9), (-140, 1.8), (-134, 1.5))
Y_BOSSE = tab((-134, -24.85), (-136, -25.35), (-138, -26.0), (-140, -26.6), (-142, -27.0), (-145, -27.2), (-150, -27.12), (-154, -27.08), (-158, -27.3), (-162, -27.62), (-166, -27.82), (-170, -27.75), (-174, -27.5), (-180, -26.95), (-186, -26.3), (-192, -25.6), (-196, -25.05))      # bossage du dessous, au droit de la roue
# eventail du nez : bord sur la peau (a, y), bord cote aile (a, y a |x| = X_BORD), recul de la gorge, sens de la course finale (y, a), bride
_NEZ = [((-131.0, -11.60), (-131.6, -14.60), 4.0, (.114, -.01), 1.5), ((-128.3, -12.90), (-129.4, -15.50), 4.0, (.114, -.03), 1.3), ((-126.1, -14.60), (-127.55, -16.75), 4.0, (.114, -.05), 1.1), ((-124.60, -16.60), (-126.25, -18.15), 4.1, (.11, -.07), .95), ((-123.85, -18.40), (-125.72, -19.25), 4.2, (.11, -.08), .85),
        ((-123.60, -20.00), (-125.55, -20.10), 4.2, (.11, -.08), .8), ((-123.80, -21.35), (-125.75, -20.92), 4.4, (.12, -.08), .85), ((-124.75, -22.55), (-126.45, -21.65), 4.7, (.14, -.07), .95), ((-126.90, -23.64), (-127.90, -22.42), 5.0, (.16, -.04), 1.1), ((-130.40, -24.66), (-130.70, -23.28), 5.0, (.19, -.01), 1.3)]


def _peau(P, d=D_EXT):
    """projette des points voisins sur la peau (rayon de la section), a la hauteur d."""
    P = np.asarray(P, float); return S.point(np.arctan2(P[:, 0], P[:, 1] - S.YC(P[:, 2])), P[:, 2], d)


_TAB = None


def _table():
    """sommets des sections (n, 7, 3) et largeurs d'adouci (n, 7) sur une grille fine de stations."""
    global _TAB
    if _TAB is not None:
        return _TAB
    # stations de construction : haut (t = a), nez, dessous
    ah = np.r_[-232.7, -232.58, -232.35, -232.0, -231.4, -230.5, -229, np.linspace(-227.5, A_BF, 22), np.linspace(A_BF, A_NEZ, 42)[1:]]; ab = ah[::-1]
    n0 = np.array([[p[0][0], p[0][1]] for p in _NEZ]); n1 = np.array([[p[1][0], p[1][1]] for p in _NEZ])
    lm = .5 * (np.linalg.norm(np.diff(np.r_[[(A_NEZ, float(Y_HAUT(A_NEZ)))], n0, [(A_NEZ, -25.33)]], axis=0), axis=1) + np.linalg.norm(np.diff(np.r_[[(A_NEZ, -14.0)], n1, [(A_NEZ, -23.85)]], axis=0), axis=1))
    tn = A_NEZ + np.cumsum(lm); T_BAS = float(tn[-1] + A_NEZ); t = np.r_[ah, tn[:-1], T_BAS - ab]; nh, nn, nb = len(ah), len(n0), len(ab)
    # bord sur la peau : angle et bras
    th_b = np.r_[S.theta_x(_BX[:, 0], _BX[:, 1], True), S.theta_y(_BY[:, 0], _BY[:, 1], 1)]; ab_ = np.r_[_BX[:, 1], _BY[:, 1]]; fb = S.lisse(ab_[::-1], th_b[::-1], pas=.5, sigma=.8)
    th = np.r_[S.theta_y(Y_HAUT(ah), ah, 1), S.theta_y(n0[:, 1], n0[:, 0], 1), fb(ab)]; a0 = np.r_[ah, n0[:, 0], ab]; A = S.point(th, a0, D_EXT); N = S.normale(th, a0)
    # bord cote aile, ou pli
    y0 = Y_HAUT(ah); f = BRIDE(ah); xB = S.flanc(y0 - f, ah, 1, D_EXT)[:, 0]; m = PENTE(ah); pl = ah <= A_BF
    yP = np.where(pl, Y_PLI(ah), AILE_HAUT(ah)); xf = xB + m * (y0 - f - yP); xf = xf + np.where(pl, (X_BORD - np.interp(A_BF, ah, xf)) * np.clip(1 - (A_BF - ah) / 6, 0, 1), 0); P_h = np.stack([np.where(pl, xf, X_BORD), yP, ah], 1)
    ro = np.maximum(X_BORD - xf, 0.02); BP = np.stack([xB, y0 - f, ah], 1) - P_h; lBP = np.linalg.norm(BP, axis=1); kt = np.clip((A_BF - ah) / 9, 0, 1); rt = .02 + (.5 * lBP - .02) * kt * kt * (3 - 2 * kt); V4h = np.where(pl[:, None], P_h + BP / np.maximum(lBP, 1e-9)[:, None] * rt[:, None], np.stack([X_BORD - ro, yP - .114 * ro, ah], 1)); xf_bf = float(np.interp(A_BF, ah, xf))
    P_n = np.stack([np.full(nn, X_BORD), n1[:, 1], n1[:, 0]], 1); rn = np.array([p[2] for p in _NEZ]); en = np.array([(1, p[3][0], p[3][1]) for p in _NEZ]); en /= np.linalg.norm(en, axis=1, keepdims=True); V4n = P_n - rn[:, None] * en
    P_b = P_h[::-1].copy(); q = ab > A_BF; P_b[q] = np.stack([np.full(q.sum(), X_BORD), AILE_BAS(ab[q]), ab[q]], 1); P = np.r_[P_h, P_n, P_b]
    fl = np.r_[f, [p[4] for p in _NEZ], BRIDE_BAS(ab)]
    # bride : sur la peau, vers le bord de l'aile
    D = P - A; E1 = D - (D * N).sum(1, keepdims=True) * N; E1[nh:nh + nn, 0] *= np.linspace(.2, 1, nn); E1 /= np.linalg.norm(E1, axis=1, keepdims=True); E1[:nh] = (0, -1, 0); E1[:nh] -= (E1[:nh] * N[:nh]).sum(1, keepdims=True) * N[:nh]; E1[:nh, 2] = 0; E1 /= np.linalg.norm(E1, axis=1, keepdims=True)
    A2 = _peau(A + .5 * fl[:, None] * E1); B = _peau(A + fl[:, None] * E1)
    # epaules
    Bb = B[nh + nn:]; Pb = P_b; dx = Pb[:, 0] - Bb[:, 0]; k1, k2 = .36, .74; yb = np.where(q, Y_BOSSE(np.maximum(ab, A_BF)), 0); c = np.clip((A_BF - ab) / 36.7, 0, 1); lin = lambda k: Bb[:, 1] + k * (Pb[:, 1] - Bb[:, 1])
    sag = np.where(q, 0, .42 * (1 - c) ** 1.5); y1 = np.where(q, np.minimum(yb + .12, lin(k1)), lin(k1) - sag * .9); y2 = np.where(q, np.minimum(yb, lin(k2)), lin(k2) - sag)
    V3b, V4b = np.stack([Bb[:, 0] + k1 * dx, y1, ab], 1), np.stack([Bb[:, 0] + k2 * dx, y2, ab], 1)
    V4 = np.r_[V4h, V4n, V4b]; V3 = .5 * (B + V4); V3[nh + nn:] = V3b
    u = np.linspace(0, 1, nn + 2)[1:-1]; V3[nh:nh + nn] += (u ** 2)[:, None] * 0
    # prolongement au-dela du bord : droit devant l'aile, ou retour de l'autre cote du pli
    E = np.empty_like(P); g = np.r_[~pl, np.ones(nn, bool), q]; ed = P - V4; ed[:nh, 0] = np.where(pl, ed[:nh, 0], 1); ed[:nh, 1] = np.where(pl, ed[:nh, 1], .114); ed[:nh, 2] = np.where(pl, ed[:nh, 2], 0); ed[nh:nh + nn] = en; ed[nh + nn:][q] = (1, .114, 0)
    E = P + 6 * ed / np.maximum(np.linalg.norm(ed, axis=1, keepdims=True), 1e-9)
    ih = np.nonzero(pl)[0]; ib = nh + nn + (nb - 1 - ih); vh, vb = V4[ih] - P[ih], V4[ib] - P[ib]; E[ih] = P[ih] + 6 * vb / np.linalg.norm(vb, axis=1, keepdims=True); E[ib] = P[ib] + 6 * vh / np.linalg.norm(vh, axis=1, keepdims=True)
    # largeurs d'adouci a chaque sommet
    wB = np.r_[np.minimum(2.2, 1.6 * f), np.interp(u, [0, .5, 1], [2.0, 1.4, 2.4]), np.minimum(3.2, 1.7 * BRIDE_BAS(ab))]; w4 = np.r_[np.where(pl, np.minimum(W_GORGE(ah), 1.8 * rt), W_GORGE(ah)), np.interp(u, [0, .5, 1], [5.0, 4.6, 5.5]), np.where(q, np.interp(ab, [-196, -190, -180, -150, -140, -134], [3.0, 5.0, 6.0, 6.0, 5.5, 5.5]), np.interp(ab, [-232.7, -228, -215, -196], [.4, 1.5, 3.0, 3.0]))]
    w3 = np.r_[.5 * (wB[:nh] + w4[:nh]), .5 * (wB[nh:nh + nn] + w4[nh:nh + nn]), np.minimum(5.0, w4[nh + nn:])]; wp = np.r_[np.where(pl, W_PLI(np.minimum(ah, A_BF)), .0), np.zeros(nn), np.where(q, 0, W_PLI(np.minimum(ab, A_BF)))]
    W = np.stack([np.zeros(len(t)), wB * .5, wB, w3, w4, wp, wp], 1); V = np.stack([A, A2, B, V3, V4, P, E], 1)
    # grille fine, reguliere ; le pli du bord de fuite reste franc : on interpole par morceaux
    pas = .25; bornes = [t[0], A_BF, T_BAS - A_BF, t[-1]]; tt, VV, WW = [], [], []
    for i, (p, q_) in enumerate(zip(bornes[:-1], bornes[1:])):
        k = max(2, int(round((q_ - p) / pas))); g_ = np.linspace(p, q_, k + 1); j = np.nonzero((t >= p - 1e-6) & (t <= q_ + 1e-6))[0]
        tj, Vj, Wj = t[j], V[j], W[j]
        if i == 1:                                # cote aile, au bord de fuite : le prolongement est droit
            Vj = Vj.copy(); Wj = Wj.copy(); Wj[[0, -1], 5:] = 0; Wj[0, 4] = .15; Vj[0, 6] = Vj[0, 5] + (6, .68, 0); Vj[-1, 5] = (X_BORD, float(AILE_BAS(A_BF)), A_BF); Vj[-1, 6] = Vj[-1, 5] + (6, .68, 0); Vj[0, 4] = Vj[0, 5] - .02 * np.array([1, .114, 0])
        tt.append(g_); VV.append(np.stack([S.pchip(tj, Vj[:, a_, b_])(g_) for a_ in range(7) for b_ in range(3)], 1).reshape(-1, 7, 3)); WW.append(np.stack([S.pchip(tj, Wj[:, a_])(g_) for a_ in range(7)], 1))
    for i in range(3):                            # adoucit les epaules le long de la nappe (pas les bords)
        n = len(tt[i]); g_ = tt[i][1] - tt[i][0]; k = np.arange(-int(4 / g_), int(4 / g_) + 1) * g_; ke = np.exp(-.5 * (k / 1.4) ** 2); ke /= ke.sum(); h = len(k) // 2
        if n > 2 * h:
            for v in (3, 4):
                X = VV[i][:, v]; Y = np.r_[2 * X[0] - X[h:0:-1], X, 2 * X[-1] - X[-2:-h - 2:-1]]; po = np.clip(np.linalg.norm(VV[i][:, 5] - X, axis=1) / 2 - .15, 0, 1)[:, None]; VV[i][:, v] = X + po * (np.stack([np.convolve(Y[:, c_], ke, "valid") for c_ in range(3)], 1) - X)
    _TAB = dict(t=tt, V=VV, W=WW, T_BAS=T_BAS); return _TAB


def t_bas(a):
    """station du dessous au bras a."""
    return _table()["T_BAS"] - np.asarray(a, float)


def _sections(t, cote=0):
    """sommets et largeurs interpoles aux stations t (cubique). cote : au bord de fuite exact, 1 prend le cote de l'aile."""
    K = _table(); t = np.asarray(t, float); V = np.empty(t.shape + (7, 3)); W = np.empty(t.shape + (7,)); b = [K["t"][0][-1], K["t"][1][-1]]; z = np.where(t < b[0] - (1e-9 if cote else -1e-9), 0, np.where(t <= b[1] + (1e-9 if cote else -1e-9), 1, 2))
    for i in range(3):
        m = z == i
        if not m.any(): continue
        g = K["t"][i]; u = np.clip((t[m] - g[0]) / (g[1] - g[0]), 0, len(g) - 1.000001); j = u.astype(int); r = u - j; n = len(g); w = [-.5 * r + r * r - .5 * r ** 3, 1 - 2.5 * r * r + 1.5 * r ** 3, .5 * r + 2 * r * r - 1.5 * r ** 3, -.5 * r * r + .5 * r ** 3]
        for D, X in ((V, K["V"][i]), (W, K["W"][i])):
            g0, g1 = 2 * X[0] - X[1], 2 * X[-1] - X[-2]; Y = np.concatenate([g0[None], X, g1[None]]); D[m] = sum(w[c].reshape((-1,) + (1,) * (X.ndim - 1)) * Y[j + c] for c in range(4))
    return V, np.maximum(W, 0)


def nappe(t, s, cote=0):
    """points de la face exterieure, cote gauche : t et s de meme forme."""
    t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float)); fo = t.shape; t = t.ravel(); s = s.ravel(); V, W = _sections(t, cote); n = len(t); r = np.arange(n); L = np.maximum(np.linalg.norm(np.diff(V, axis=1), axis=2), 1e-6); C = np.concatenate([np.zeros((n, 1)), np.cumsum(L, 1)], 1)
    j = np.clip(s.astype(int), 0, 5); u = s - j; x = C[r, j] + u * L[r, j]; v = u * u * (3 - 2 * u); w = W[r, j] * (1 - v) + W[r, np.minimum(j + 1, 6)] * v; w = np.minimum(np.maximum(w, 1e-4), np.maximum(2 * x, 1e-4))
    I = np.concatenate([np.zeros((n, 1, 3)), np.cumsum(L[..., None] * (V[:, :-1] + V[:, 1:]) / 2, 1)], 1)
    def prim(y):
        k = np.clip((C[:, 1:] < y[:, None]).sum(1), 0, 5); d = y - C[r, k]; return I[r, k] + d[:, None] * V[r, k] + (d ** 2 / (2 * L[r, k]))[:, None] * (V[r, k + 1] - V[r, k])
    return ((prim(x + w / 2) - prim(x - w / 2)) / w[:, None]).reshape(fo + (3,))


def longueurs(t, cote=0):
    """abscisses curvilignes des sommets de la section (n, 7)."""
    V, _ = _sections(t, cote); L = np.linalg.norm(np.diff(V, axis=1), axis=2); return np.concatenate([np.zeros((len(V), 1)), np.cumsum(L, 1)], 1)


def normale(t, s, cote=0, dt=.04, ds=.004):
    """normale sortante (differences centrees, decentrees aux bouts)."""
    t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float)); K = _table(); z = [K["t"][0][-1], K["t"][1][-1]]; lo, hi = np.full(t.shape, K["t"][0][0]), np.full(t.shape, K["t"][2][-1])
    m0 = (t < z[0] - 1e-9) | ((np.abs(t - z[0]) <= 1e-9) & (not cote)); m2 = (t > z[1] + 1e-9) | ((np.abs(t - z[1]) <= 1e-9) & (not cote)); hi = np.where(m0, z[0], hi); lo = np.where(m2, z[1], lo); mi = ~m0 & ~m2; lo = np.where(mi, z[0], lo); hi = np.where(mi, z[1], hi)
    U = nappe(np.minimum(t + dt, hi), s, cote) - nappe(np.maximum(t - dt, lo), s, cote); Vv = nappe(t, np.minimum(s + ds, 5.0), cote) - nappe(t, np.maximum(s - ds, 0.0), cote); n = np.cross(U, Vv); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)


# ------------------------------------------------------------------ outils de maillage
def _regulier(X, n):
    """n + 1 abscisses qui partagent en parts egales la fonction croissante X (valeurs aux abscisses entieres)."""
    return np.interp(np.linspace(X[0], X[-1], n + 1), X, np.arange(len(X)))


def noeuds(t, n, s0=0.0, s1=5.0, angle=1.6, cote=0, fixes=()):
    """n + 1 positions s par station, serrees la ou la section tourne : (len(t), n + 1). angle : pouces valant un radian. fixes : positions s imposees (le noeud le plus proche y va)."""
    t = np.atleast_1d(np.asarray(t, float)); m = 241; f = np.linspace(0, 1, m); s0, s1 = np.broadcast_to(s0, t.shape), np.broadcast_to(s1, t.shape); S_ = s0[:, None] + f * (s1 - s0)[:, None]; T_ = np.broadcast_to(t[:, None], S_.shape); P = nappe(T_, S_, cote); N = normale(T_, S_, cote)
    d = np.linalg.norm(np.diff(P, axis=1), axis=2) + angle * np.arccos(np.clip((N[:, 1:] * N[:, :-1]).sum(2), -1, 1)); d = d / d.sum(1, keepdims=True) + .15 / m
    if len(t) > 3:                                # suite reguliere d'une station a l'autre
        for _ in range(3): d = np.concatenate([d[:1], (d[:-2] + 2 * d[1:-1] + d[2:]) / 4, d[-1:]])
    X = np.concatenate([np.zeros((len(t), 1)), np.cumsum(d, 1)], 1); g = np.stack([_regulier(x, n) for x in X]) / (m - 1); r = s0[:, None] + g * (s1 - s0)[:, None]
    for q in fixes:
        j = int(np.abs(r.mean(0) - q).argmin()); r[:, j] = q
    return r


def s_de_y(t, y, s0=0.0, s1=5.0, cote=0):
    """position s du point de hauteur y dans la section du haut a la station t (tableaux de meme taille)."""
    t, y = np.broadcast_arrays(np.atleast_1d(np.asarray(t, float)), np.atleast_1d(np.asarray(y, float))); g = np.linspace(s0, s1, 401); P = nappe(np.broadcast_to(t[:, None], (len(t), 401)), np.broadcast_to(g, (len(t), 401)), cote)[..., 1]
    return np.array([np.interp(-b, -np.minimum.accumulate(p), g) for p, b in zip(P, y)])


def _facettes(ni, nj, o=0):
    I, J = np.meshgrid(np.arange(ni - 1), np.arange(nj - 1), indexing="ij"); k = lambda i, j: (o + i * nj + j).ravel(); return [tuple(q) for q in np.stack([k(I, J), k(I + 1, J), k(I + 1, J + 1), k(I, J + 1)], 1).tolist()]


def pan(t, s, cote=0, fin="fuselage_ext", P=None):
    """morceau de nappe : grille (stations, positions) -> points, normales, facettes, UV en pouces. P : points deja donnes (normales tirees de la grille)."""
    if P is None:
        t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float)); P = nappe(t, s, cote); N = normale(t, s, cote)
    else:
        P = np.asarray(P, float); U, Vv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(U, Vv); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    ni, nj = P.shape[:2]; dv = np.linalg.norm(np.diff(P, axis=1), axis=2); v = np.concatenate([np.zeros((ni, 1)), np.cumsum(dv, 1)], 1); du = np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1); u = np.r_[0, np.cumsum(du)]
    F_ = _facettes(ni, nj); fins = [fin] * len(F_) if isinstance(fin, str) else [fin[f[0] % nj] for f in F_]; return dict(P=P.reshape(-1, 3), N=N.reshape(-1, 3), F=F_, UV=np.stack([np.repeat(u, nj), v.ravel()], 1), fin=fins)


def _soude(L, tol=.006):
    """met bout a bout des morceaux et soude leurs bords : points communs, coins (normale, UV) gardes par morceau."""
    o = 0; P, N, UV, F_, M = [], [], [], [], []
    for i, b in enumerate(L):
        P.append(b["P"]); N.append(b["N"]); UV.append(b["UV"] + (i * 300.0, 0)); F_ += [tuple(k + o for k in f) for f in b["F"]]; M += b["fin"]; o += len(b["P"])
    assert all(np.isfinite(p).all() and np.isfinite(q).all() for p, q in zip(P, N)), [i for i, p in enumerate(P) if not np.isfinite(p).all()]
    P, N, UV = np.concatenate(P), np.concatenate(N), np.concatenate(UV); id_ = np.arange(len(P)); q = np.floor(P / .5).astype(int); cases = {}
    for k, c in enumerate(map(tuple, q)): cases.setdefault(c, []).append(k)
    for c, l in cases.items():
        v = [k for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for k in cases.get((c[0] + dx, c[1] + dy, c[2] + dz), ())]
        if len(v) > 1:
            v = np.array(sorted(v)); D = np.linalg.norm(P[np.array(l)][:, None] - P[v][None], axis=2) < tol
            for k, r in zip(l, D): id_[k] = min(id_[k], v[r].min())
    for _ in range(4): id_ = id_[id_]
    G, C, M2 = [], [], []
    for f, m in zip(F_, M):
        g, c = [], []
        for k in f:
            if not g or (id_[k] != g[-1]): g.append(int(id_[k])); c.append(k)
        if len(g) > 2 and g[0] == g[-1]: g, c = g[:-1], c[:-1]
        if len(set(g)) > 2 and len(set(g)) == len(g): G.append(tuple(g)); C.append(tuple(c)); M2.append(m)
    return P, N, UV, G, C, M2


def _allege(Q, N, G, bord, tol=.03, tours=8):
    """reduit le dos d'une coque : retire des points interieurs tant que l'ecart a la surface reste sous tol ; les points du bord et les positions ne bougent pas. Rend des triangles."""
    tr = []
    for g in G:
        if len(g) == 4: tr += [(g[0], g[1], g[2]), (g[0], g[2], g[3])] if np.linalg.norm(Q[g[0]] - Q[g[2]]) <= np.linalg.norm(Q[g[1]] - Q[g[3]]) else [(g[1], g[2], g[3]), (g[1], g[3], g[0])]
        else: tr += [(g[0], g[i], g[i + 1]) for i in range(1, len(g) - 1)]
    vit = dict(enumerate(tr)); etoile = {}; suiv = len(tr); err = np.zeros(len(Q)); bord = set(int(i) for i in bord)
    for i, t in vit.items():
        for v in t: etoile.setdefault(v, set()).add(i)
    for tour in range(tours):
        pris = set(); n0 = suiv
        for v in sorted(etoile, key=lambda k: (err[k], len(etoile[k]))):
            if v in bord or v in pris or len(etoile[v]) < 3: continue
            d = {}                                # couronne des voisins, dans l'ordre
            for i in etoile[v]:
                t = vit[i]; k = t.index(v); d[t[(k + 1) % 3]] = t[(k + 2) % 3]
            r = [next(iter(d))]
            while d.get(r[-1]) is not None and d[r[-1]] != r[0] and len(r) <= len(d): r.append(d[r[-1]])
            m = len(r)
            if m != len(d) or m < 3 or m > 9: continue
            R_, n_ = Q[r], N[v]; mieux = None
            for o in range(m):                    # eventails possibles
                T3 = [(r[o], r[(o + i) % m], r[(o + i + 1) % m]) for i in range(1, m - 1)]; A_, B_, C_ = (Q[[t[k] for t in T3]] for k in range(3)); X = np.cross(B_ - A_, C_ - A_); l = np.linalg.norm(X, axis=1); w = X @ n_
                if (w <= .5 * l).any() or l.min() < 1e-6: continue
                e = np.sqrt(np.maximum.reduce([((B_ - A_) ** 2).sum(1), ((C_ - B_) ** 2).sum(1), ((A_ - C_) ** 2).sum(1)])); fin_ = (l / e ** 2).min(); U = X / l[:, None]; h = np.abs(((Q[v] - A_) * U).sum(1)); dd = np.maximum(h, 0)
                # ecart : au triangle qui recouvre le point
                g0 = np.einsum("ij,ij->i", np.cross(B_ - A_, Q[v] - A_), U); g1 = np.einsum("ij,ij->i", np.cross(C_ - B_, Q[v] - B_), U); g2 = np.einsum("ij,ij->i", np.cross(A_ - C_, Q[v] - C_), U); k = np.minimum(np.minimum(g0, g1), g2).argmax(); q = float(dd[k])
                if q + err[v] < tol and fin_ > .12 and (mieux is None or q - .05 * fin_ < mieux[0]): mieux = (q - .05 * fin_, q, T3)
            if mieux is None: continue
            if any(len({a_ for i in etoile[r[0]] for a_ in vit[i]}) < 3 for _ in (0,)): continue
            for i in list(etoile[v]):
                for w_ in vit[i]: etoile[w_].discard(i)
                del vit[i]
            del etoile[v]; pris |= set(r)
            for w_ in r: err[w_] = max(err[w_], err[v] + mieux[1])
            for t in mieux[2]:
                vit[suiv] = t
                for w_ in t: etoile[w_].add(suiv)
                suiv += 1
        if suiv == n0: break
    return list(vit.values())


def coque(nom, L, sg=1, ep=EP, b=.02, fin_dos="composite_blanc", fin_chant="fuselage_ext", dos=None, tol=.03, vif=False):
    """panneau mince ferme : face exterieure donnee par des morceaux de nappe soudes, dos a l'epaisseur ep (allege a tol pres), chants, petit biseau du cote visible (vif : sans biseau). sg = -1 : miroir a droite."""
    P, N, UV, G, C, M = _soude(L); us = np.unique(np.concatenate([np.array(g) for g in G])); re_ = -np.ones(len(P), int); re_[us] = np.arange(len(us)); G = [tuple(int(re_[k]) for k in g) for g in G]; Q = P[us]; n = len(us)
    Nm = np.zeros((n, 3)); np.add.at(Nm, np.concatenate([np.array(g) for g in G]), N[np.concatenate([np.array(c) for c in C])]); nu = np.maximum(np.linalg.norm(Nm, axis=1, keepdims=True), 1e-9); Nm /= nu
    ar = {(g[k], g[(k + 1) % len(g)]) for g in G for k in range(len(g))}; bo = [e for e in ar if (e[1], e[0]) not in ar]; suiv = {}
    for a_, b_ in bo: suiv.setdefault(a_, []).append(b_)
    boucles = []; reste = set(bo)
    while reste:
        a_, b_ = next(iter(reste)); B = [a_]; reste.discard((a_, b_))
        while b_ != B[0]:
            B.append(b_); c_ = next(x for x in suiv[b_] if (b_, x) in reste); reste.discard((b_, c_)); b_ = c_
        boucles.append(np.array(B))
    dep = np.zeros((n, 3)); inf = []
    for B in boucles:
        X = Q[B]; Nb = Nm[B]; d = np.roll(X, -1, 0) - X; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); o1 = np.cross(d, Nb); o1 /= np.maximum(np.linalg.norm(o1, axis=1, keepdims=True), 1e-9); o0 = np.cross(np.roll(d, 1, 0), Nb); o0 /= np.maximum(np.linalg.norm(o0, axis=1, keepdims=True), 1e-9); m = o0 + o1; m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9); k = np.maximum((m * o1).sum(1), .5); dep[B] = -b * m / k[:, None]; inf.append((B, X, Nb, o0, o1))
    if vif: dep[:] = 0
    V = [Q + dep, Q - ep * Nm]; F_ = list(G); K = np.concatenate([np.array(c) for c in C]); NN = [N[K]]; UU = [UV[K]]; MM = list(M); uvm = np.zeros((n, 2)); uvm[np.concatenate([np.array(g) for g in G])] = UV[K]; D_ = _allege(Q, Nm, G, np.concatenate(boucles), tol); ile = {}
    for g, c in zip(G, C):                        # chaque morceau de nappe garde son ilot d'UV au dos
        for k, q in zip(g, c): ile.setdefault(k, {})[int(UV[q, 0] // 300)] = UV[q]
    for t in D_:
        com = set.intersection(*[set(ile[k]) for k in t]); z = min(com) if com else None; F_.append((t[2] + n, t[1] + n, t[0] + n)); t = t[::-1]; NN.append(-Nm[list(t)])
        if z is not None: UU.append(np.array([ile[k][z] for k in t]) * (-1, 1) + (-50, 200))
        else:                                     # triangle a cheval sur deux morceaux : projete a plat, a part
            X = Q[list(t)]; e1 = X[1] - X[0]; l1 = np.linalg.norm(e1); e1 /= l1; w = X[2] - X[0]; h1 = float(w @ e1); UU.append(np.array([(0, 0), (l1, 0), (h1, math.sqrt(max(float(w @ w) - h1 * h1, 1e-9)))]) + (-9000 - 8 * len(F_) % 4000, 900))
        MM.append(dos or fin_dos)
    o = 2 * n; nq, uq = [], []
    for h, (B, X, Nb, o0, o1) in enumerate(inf):
        k = len(B); lg = np.r_[0, np.cumsum(np.linalg.norm(np.roll(X, -1, 0) - X, axis=1))]; r1 = B if vif else o + np.arange(k)
        if not vif: V.append(X - b * Nb); o += k
        for i in range(k):
            j = (i + 1) % k; e0, e1 = o1[i], o1[i]
            if (o0[j] * o1[j]).sum() > .8: e1 = o0[j] + o1[j]
            if (o0[i] * o1[i]).sum() > .8: e0 = o0[i] + o1[i]
            e0 = e0 / np.linalg.norm(e0); e1 = e1 / np.linalg.norm(e1); w = math.floor(lg[i] / 90) * 100.0; u0, u1 = lg[i] + w, lg[i + 1] + w; z = 500.0 + 10 * h
            for (A_, B_, C_, D2), (na, nb_, nc, nd), (y0, y1), fi in ([] if vif else [((B[j], B[i], r1[i], r1[j]), (Nb[j], Nb[i], e0, e1), (0, b), fin_chant)]) + [((r1[j], r1[i], B[i] + n, B[j] + n), (e1, e0, e0, e1), (b, ep), fin_chant)]:
                F_.append((int(A_), int(B_), int(C_), int(D2))); nq += [na, nb_, nc, nd]; uq += [(u1, z + y0), (u0, z + y0), (u0, z + y1), (u1, z + y1)]; MM.append(fi)
    V, NN, UU = np.concatenate(V), np.concatenate(NN + [np.array(nq)]), np.concatenate(UU + [np.array(uq)]); us = np.unique(np.concatenate([np.array(f) for f in F_])); re_ = -np.ones(len(V), int); re_[us] = np.arange(len(us)); V = V[us]; F_ = [tuple(int(re_[k]) for k in f) for f in F_]
    return _pose(nom, V, F_, NN, UU, MM, sg)


def _pose(nom, V, F_, N, UV, M, sg=1):
    """cree l'objet ; a droite, miroir des points, des normales et du sens des faces."""
    if sg < 0:
        V = V * (-1, 1, 1); N = N * (-1, 1, 1); k = 0; ordre = []
        for f in F_: ordre += list(range(k + len(f) - 1, k - 1, -1)); k += len(f)
        N, UV = N[ordre], UV[ordre]; F_ = [f[::-1] for f in F_]
    return T._objet(nom, V, F_, N, UV, M)


# ------------------------------------------------------------------ lignes de coupe
# coupe entre la partie fixe et le coin porte par la porte (cote gauche) : elle suit le bord avant de la porte, puis descend droit au pli [M]
def _ligne_coupe():
    P = np.array([(-195.90, -6.0), (-195.88, -9.0), (-195.83, -12.0), (-195.80, -14.0), (-195.84, -15.2), (-195.98, -16.2), (-196.24, -17.05), (-196.62, -17.62), (-197.15, -18.02), (-197.85, -18.30), (-199.0, -18.50)]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.linspace(0, L[-1], 120); Q = np.stack([S.lisse(L, P[:, k], pas=.05, sigma=.35)(g) for k in (0, 1)], 1); Q[0], Q[-1] = P[0], P[-1]
    return np.concatenate([Q, [(-199.0, -27.0)]])


Y_COUPE = (-12.6, -13.3, -14.3, -15.3, -16.1, -16.8, -17.3, -17.7, -18.0, -18.24, -18.38, -18.50, -20.2)      # hauteurs des colonnes du maillage sur la coupe
A_COUPE = -199.0
LEVRE = tab((-199, 2.70), (-201, 2.45), (-204, 2.15), (-207, 1.9), (-210.5, 1.6), (-212, 1.35), (-214, 1.12), (-215.7, 1.02), (-222, .95), (-226.8, .95), (-228.4, 1.55), (-229.4, 2.35), (-229.5, 2.45))      # largeur du retour du coin sous le pli [M]
A_FIN_FIXE = -229.3                               # bout de la partie fixe sous le coin


def coupe(e):
    """ligne de coupe decalee de e (e > 0 : cote coin) : fonction y -> a."""
    Q = T.decale(_ligne_coupe(), e, False); return lambda y: np.interp(-np.asarray(y, float), -Q[:, 1], Q[:, 0])


def arcs(t, s, cote=0):
    """longueur developpee depuis le bord pose sur la peau, et longueur totale."""
    t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float)); C = longueurs(t.ravel(), cote); s_ = s.ravel(); j = np.clip(s_.astype(int), 0, 5); r = np.arange(len(s_)); return (C[r, j] + (s_ - j) * (C[r, j + 1] - C[r, j])).reshape(t.shape), C[:, 5].reshape(t.shape)


def s_de_arc(t, l, cote=0):
    """inverse de arcs."""
    t, l = np.broadcast_arrays(np.asarray(t, float), np.asarray(l, float)); C = longueurs(t.ravel(), cote); return np.array([np.interp(b, c[:6], np.arange(6.0)) for c, b in zip(C, l.ravel())]).reshape(t.shape)


_ZIG = [(0, -1.3), (.12, -1.05), (.35, -.8), (.5, -.8), (.65, -3.2), (.8, -5.2), (.9, -2.4), (1, 0)]          # joint en zigzag du dessous : fraction de largeur depuis le bord interieur, recul [R]
G_ZIG = (0, .05, .11, .18, .27, .35, .5, .575, .65, .73, .8, .9, .96, 1.0)


def zigzag(e):
    """stations du joint en zigzag (e > 0 : vers l'arriere) aux colonnes G_ZIG."""
    Z = np.array(_ZIG); d = np.interp(G_ZIG, Z[:, 0], Z[:, 1]); p = np.gradient(d, np.array(G_ZIG) * 18.0); return -175.4 + d - e * np.sqrt(1 + np.minimum(p ** 2, 1.2))


def bas_de_g(a, g):
    """station et position s sur le dessous : bras a, fraction de largeur g (0 bord interieur, 1 bord de l'aile)."""
    t = t_bas(a); g = np.broadcast_to(g, np.shape(t)); L = longueurs(np.ravel(t))[:, 5].reshape(np.shape(t)); return t, s_de_arc(t, L * g)


def s_levre(a, e=0.0):
    """position s du bord du retour du coin, sous le pli ; e : jeu vers l'interieur."""
    t = t_bas(a); L = longueurs(np.ravel(t))[:, 5].reshape(np.shape(t)); return s_de_arc(t, np.maximum(L - LEVRE(np.maximum(a, -229.5)) - e, 0))


# ------------------------------------------------------------------ carenages
def _haut(A_, n, **k):
    A_ = np.asarray(A_, float); return np.repeat(A_[:, None], n + 1, 1), noeuds(A_, n, **k)


def _colle(H, b):
    """raccorde une grille (t, s) au bord donne (t, s) : la derniere rangee devient b, fondu sur les rangees donnees en poids."""
    return H


def carenage_avant(sg):
    """bande superieure en avant du joint, nez et retour dessous, d'un seul tenant."""
    n = 14; K = _table(); T1 = K["T_BAS"]; tj = np.linspace(T1 + 128.5, T1 + 134, 45); sj = np.linspace(0, 5, n + 1)
    aj = nappe(np.repeat(tj[:, None], n + 1, 1), np.broadcast_to(sj, (45, n + 1)))[..., 2]; t1 = np.array([np.interp(-(A_JOINT_NEZ + CREUX), -c, tj) for c in aj.T])      # station ou chaque colonne passe au joint du nez
    th = np.r_[np.array([A_JOINT1 + CREUX, -173.5, -171, -168, -165, -162, -159, -156, -153, -150, -147, -144.5, -142, -139.5, -137.5, -135.7, -134.0]), np.linspace(-134, T1 + 128, 30)[1:]]; sh = noeuds(th, n, angle=2.2)
    tn = np.repeat(th[:, None], n + 1, 1); r = np.clip((th - (T1 + 120)) / 8.0, 0, 1)[:, None]; tn = np.concatenate([tn, t1[None] * .5 + .5 * (T1 + 128) * np.ones((1, n + 1)), t1[None]]); sh = np.concatenate([sh, sh[-1:], sh[-1:]])
    return coque("KARMAN_CARENAGE_AV_" + "GD"[sg < 0], [pan(tn, sh)], sg)


def carenage_dessous(sg):
    """panneau du dessous, du joint du nez au joint en zigzag."""
    n = len(G_ZIG) - 1; K = _table(); T1 = K["T_BAS"]; tj = np.linspace(T1 + 128, T1 + 134.5, 45); g = np.array(G_ZIG); L = longueurs(tj)[:, 5]; S0 = s_de_arc(np.repeat(tj[:, None], n + 1, 1), L[:, None] * g); aj = nappe(np.repeat(tj[:, None], n + 1, 1), S0)[..., 2]; t0 = np.array([np.interp(-(A_JOINT_NEZ - CREUX), -c, tj) for c in aj.T]); s0 = np.array([np.interp(t, tj, c) for t, c in zip(t0, S0.T)]); z = zigzag(-CREUX)
    A_ = [-134.0, -136, -138, -140, -142.2, -145, -148.5, -152, -156, -160, -164, -168.5]; R = np.array([0, .02, .04, .07, .1, .15, .2, .28, .38, .5, .65, .82]); A2 = np.array([a + r * (z - (-175.4)) for a, r in zip(A_, R)] + [z]); G2 = np.repeat(g[None], len(A2), 0)
    t, s_ = bas_de_g(A2, G2); return coque("KARMAN_CARENAGE_DESSOUS_" + "GD"[sg < 0], [pan(np.concatenate([t0[None], t]), np.concatenate([s0[None], s_]))], sg)


RHO = np.array([0, .17, .34, .51, 6 / 8.965, .8, .92, 1.0]); A_PLI_G = -190 - 8.965 * RHO[4:]                   # rangees du fondu vers la coupe ; bras correspondants sur le pli


def _pli(t):
    """largeur de la colonne qui borde l'arete (pli ou bord de l'aile) a la station t."""
    t = np.asarray(t, float); a = np.where(t < -170, t, _table()["T_BAS"] - t); return np.where((t < A_BF + .001) | (a < A_BF + .001), .62 * np.maximum(W_PLI(np.clip(a, -232.7, -196)), .07), .05)


def _ext(t):
    """largeur du conge (cote aile) ou de l'arrondi (pli) le long de l'arete, face du haut."""
    t = np.asarray(t, float); V, W = _sections(t.ravel()); L = longueurs(t.ravel())[:, 5]; a = t.ravel(); e = np.where(a < A_BF + 1e-6, .62 * np.maximum(W_PLI(np.minimum(a, A_BF)), .07), np.linalg.norm(V[:, 5] - V[:, 4], axis=1) + .55 * W[:, 4]); return np.minimum(e, .34 * L).reshape(t.shape)


def rangees(t, H, haut=True):
    """positions s d'une grille : t (rangees, colonnes), H fraction de la longueur developpee entre le bord interieur et le depart de l'arrondi de l'arete ; puis les colonnes de l'arrondi, la derniere sur l'arete."""
    t = np.asarray(t, float); L = longueurs(t.ravel())[:, 5].reshape(t.shape); e = _ext(t) if haut else np.minimum(_pli(t), .3 * L); k = H.shape[1]; f = np.array([.62, .3, 0])[k - t.shape[1]:]; return s_de_arc(t, np.concatenate([H * (L - e)[:, :k], L[:, k:] - f * e[:, k:] if haut else L[:, k:]], 1))


def fractions(t, n, angle=1.6):
    """fractions H (n colonnes, 0 a 1) serrees la ou la section tourne, face du haut."""
    t = np.asarray(t, float); e = longueurs(t)[:, 5] - _ext(t); s_ = noeuds(t, n - 1, 0, s_de_arc(t, e), angle=angle); return arcs(np.repeat(t[:, None], n, 1), s_)[0] / e[:, None]


def _bas_arriere(z, ab):
    """dessous derriere le joint en zigzag : stations et fractions, du zigzag au bord de fuite puis aux bras ab."""
    A2 = np.concatenate([np.array([z + r * (A_BF - z) for r in (0, .12, .26, .42, .6, .8, 1.0)]), np.repeat(np.asarray(ab, float)[:, None], len(G_ZIG), 1)]); A2 = np.concatenate([A2, A2[:, -1:]], 1); return t_bas(A2), np.repeat(np.array(G_ZIG)[None], len(A2), 0)


def section_mur(a):
    """partie fixe derriere la coupe, cote gauche : (K0 haut de la bande noire sur la peau, W1 arete haute du mur, W3 bord bas du mur) a chaque bras a."""
    a = np.asarray(a, float); y0 = np.interp(a, [-236.7, -195.75], [-17.7, -17.0]) - .42; K0 = S.flanc(y0, a, 1, .03); s3 = s_levre(a, .09); W3 = nappe(t_bas(a), s3)
    x1 = np.interp(a, [-229.3, -226, -220.5, -213, -206, -199.0], [20.0, 20.95, 22.45, 23.95, 25.0, 25.55]); y1 = np.interp(a, [-229.3, -226, -220.5, -213, -206, -199.0], [-18.62, -18.62, -18.75, -19.05, -19.45, -19.8]); W1 = np.stack([np.minimum(x1, W3[:, 0] - .12), np.maximum(y1, W3[:, 1] + .05), a], 1); return K0, W1, W3, s3


def _coin2(P, Q, R_, r, m):
    """arrondi (Bezier) au sommet Q de la ligne P Q R : m + 1 points par station."""
    u = P - Q; v = R_ - Q; lu, lv = np.linalg.norm(u, axis=1, keepdims=True), np.linalg.norm(v, axis=1, keepdims=True); r = np.minimum(r, .45 * np.minimum(lu, lv)); A_ = Q + u / lu * r; B_ = Q + v / lv * r; t = np.linspace(0, 1, m + 1)[None, :, None]; return (1 - t) ** 2 * A_[:, None] + 2 * t * (1 - t) * Q[:, None] + t ** 2 * B_[:, None]


def _haut_coupe(e, y0):
    """derniere rangee du haut, sur la ligne de coupe decalee de e : stations et fractions."""
    c = coupe(e); y = np.array(Y_COUPE); y[-2] = T.decale(_ligne_coupe(), e, False)[-2, 1]; a1 = np.r_[float(c(y0)), c(y), np.full(4, A_COUPE - e)]; s1 = s_de_y(a1[1:-4], y); l = arcs(a1[1:-4], s1)[0]; L = (longueurs(a1)[:, 5] - _ext(a1)); return a1, np.r_[0, l / L[1:-4], 1.0]


def _couture(U, L, tol=.02):
    """recale le bord d'un morceau sur celui du voisin (points communs a mieux que tol)."""
    D = np.linalg.norm(L["P"][:, None] - U["P"][None], axis=2); k = D.argmin(1); m = D[np.arange(len(k)), k] < tol; L["P"][m] = U["P"][k[m]]; return L


def carenage_arriere_g():
    """gauche, derriere le joint : bande jusqu'a la coupe du coin, dessous jusqu'a la queue, et mur fixe sous le seuil."""
    a1, H1 = _haut_coupe(-CREUX, -10.9); n = len(H1); A0 = np.array([A_JOINT1 - CREUX, -177.5, -180.5, -184, -187, -190.0]); H0 = fractions(A0, n); r = RHO[1:, None]; t = np.concatenate([np.repeat(A0[:, None], n + 3, 1), -190 + r * (a1 + 190)[None]]); H = np.concatenate([H0, H0[-1:] + r * (H1 - H0[-1])[None]]); U = pan(t[::-1], rangees(t, H)[::-1])
    # dessous, jusqu'a la coupe : la colonne ml tombe au depart de l'arrondi du pied du mur
    a3 = A_PLI_G[1:]; a4 = np.array([-198.965, -200.5, -202.5, -205, -208, -211, -214, -217, -220, -223, -225.5, -227.4, -228.6, A_FIN_FIXE]); K0, W1, W3, s3 = section_mur(a4); r3 = np.minimum(.34, .25 * np.linalg.norm(W1 - W3, axis=1)); C3 = arcs(t_bas(a4), s3)[0]; se = s_de_arc(t_bas(a4), np.maximum(C3 - r3, .5 * C3))
    m = len(G_ZIG); ml = m - 3; t2, G2 = _bas_arriere(zigzag(CREUX), a3); L_ = longueurs(t2[-1])[:, 5]; le = arcs(t_bas(a4[:1]), se[:1])[0][0]; s4 = np.stack([noeuds(t_bas(a), ml, 0, e)[0] for a, e in zip(a4, se)]); g4 = arcs(np.full(ml + 1, t_bas(a4[0])), s4[0])[0] / (L_[0] - _pli(t2[-1, :1])[0]); gf = np.r_[g4, g4[-1] + (1 - g4[-1]) * np.array([.5, 1.0])]
    q = ((A_BF - a3) / 2.965)[:, None]; G2[7:] = G2[6] + q * (gf - G2[6]); L1 = _couture(U, pan(t2, rangees(t2, G2, False)))
    # derriere la coupe : dessous, arrondi, mur, bande noire
    P4 = nappe(np.repeat(t_bas(a4)[:, None], ml + 1, 1), s4); B3 = _coin2(P4[:, -1], W3, W1, r3[:, None], 4); B1 = _coin2(W3, W1, K0, .22, 3); mi = .5 * (B3[:, -1] + B1[:, 0]); fi = B1[:, -1][:, None] + np.array([.5, 1.0])[None, :, None] * (K0 - B1[:, -1])[:, None]; Pm = np.concatenate([P4[:, -1:], B3[:, 1:], mi[:, None], B1, fi], 1); k = Pm.shape[1]
    L2 = pan(np.repeat(t_bas(a4)[:, None], ml + 1, 1), s4); L3 = pan(None, None, P=Pm, fin=["fuselage_ext"] * 6 + ["joint_caoutchouc"] * (k - 7)); L3["N"].reshape(len(a4), k, 3)[:, 0] = L2["N"].reshape(len(a4), ml + 1, 3)[:, -1]
    return coque("KARMAN_CARENAGE_AR_G", [U, L1, _couture(L1, L2), L3], 1)


def carenage_coin():
    """coin porte par la porte de cabine : face exterieure et retour sous le pli."""
    a1, H1 = _haut_coupe(CREUX, -10.95); n = len(H1); A3 = np.array([-206.0, -208, -211, -214, -217, -220, -223, -225.5, -227.5, -229.4, -230.6, -231.6, -232.2, -232.58]); H3 = fractions(A3, n); q = np.array([0, .14, .3, .5, .75]); t = np.concatenate([a1 + q[:, None] * (A3[0] - a1)[None], np.repeat(A3[:, None], n + 3, 1)]); H = np.concatenate([H1 + q[:, None] * (H3[0] - H1)[None], H3]); U = pan(t[::-1], rangees(t, H)[::-1])
    ap = np.r_[-199.035 + q * (A3[0] + 199.035), A3]; tb = np.repeat(t_bas(ap)[:, None], 7, 1); L = longueurs(tb[:, 0])[:, 5]; l0 = np.where(ap > -229.45, np.maximum(L - LEVRE(np.maximum(ap, -229.5)), 0), 0.0); f = np.array([0, .3, .6, .82, 1.0]); e = np.minimum(_pli(tb[:, 0]), .3 * L); l = np.concatenate([l0[:, None] + f * (L - e - l0)[:, None], (L - .5 * e)[:, None], L[:, None]], 1); return coque("KARMAN_COIN_CARENAGE", [U, _couture(U, pan(tb, s_de_arc(tb, l)))], 1, fin_dos="interieur_noir")


# ------------------------------------------------------------------ droite : queue fixe et porte a oxygene
OXY = [(-200.70, -15.85), (-206.70, -16.05), (-206.70, -20.72), (-200.70, -21.20)]      # contour de la porte (a, y), cotes gauche en miroir [M]
OXY_BANDE = (-199.0, -208.6)                      # bande de la nappe maillee autour de la porte


def plan_haut(P):
    """(a, y) du flanc du carenage -> plan (v, a), v = longueur depuis le pli."""
    P = np.asarray(P, float); s_ = s_de_y(P[:, 0], P[:, 1]); C, L = arcs(P[:, 0], s_); return np.stack([L - C, P[:, 0]], 1)


def du_plan(Q):
    """plan (v, a) -> (station, s)."""
    Q = np.asarray(Q, float); L = longueurs(Q[:, 1])[:, 5]; return Q[:, 1], s_de_arc(Q[:, 1], np.clip(L - Q[:, 0], 0, L))


def contour_oxy(e=0.0):
    """contour arrondi de la porte a oxygene dans le plan (v, a), decale de e."""
    P = T.serre(np.array(OXY), 1.5, 1.5); Q = plan_haut(P); k = [int(np.linalg.norm(P - p, axis=1).argmin()) for p in np.array(OXY)]; R = np.zeros(len(P)); R[k] = .38; C = T.direct(T.arrondi(Q, R, .12)); return T.decale(C, e) if e else C


def pan_plan(C, trous, maille, fin="fuselage_ext"):
    """morceau de nappe borne par un contour quelconque du plan (v, a)."""
    V, F_, b, _ = T.triangule(C, trous, (maille, maille)); t, s_ = du_plan(V); P, N = nappe(t, s_), normale(t, s_); return dict(P=P, N=N, F=[tuple(int(i) for i in f) for f in F_], UV=V.copy(), fin=[fin] * len(F_))


def carenage_arriere_d():
    """droite, derriere le joint : queue entiere, percee pour la porte a oxygene."""
    n = 13; y1, y2 = (lambda a: np.interp(a, [-206.7, -200.7], [-15.62, -15.42])), (lambda a: np.interp(a, [-206.7, -200.7], [-21.05, -21.62]))
    def rang(A_):                                 # colonnes d'une rangee de la bande : 7 au-dessus de la porte, 4 au droit, 1 au-dessous, puis l'arrondi du pli
        A_ = np.asarray(A_, float); L = longueurs(A_)[:, 5]; e = L - _ext(A_); s1, s2 = s_de_y(A_, y1(A_)), np.minimum(s_de_y(A_, y2(A_)), 4.97); l1, l2 = arcs(A_, s1)[0], np.minimum(arcs(A_, s2)[0], .97 * e); h = arcs(np.repeat(A_[:, None], 8, 1), noeuds(A_, 7, 0, s1, angle=2.5))[0]; return np.concatenate([h, l1[:, None] + (l2 - l1)[:, None] * np.array([.25, .5, .75, 1.0]), e[:, None]], 1) / e[:, None]
    A0 = np.array([A_JOINT1 - CREUX, -178, -181, -184, -186.5, -189, -191, -192.8, -194.5, -196, -197.5, OXY_BANDE[0]]); H0 = fractions(A0, n); w = np.array([0, 0, 0, 0, 0, 0, 0, .1, .2, .4, .7, 1])[:, None]; q = w[:, 0] > 0; H0[q] = H0[q] * (1 - w[q]) + w[q] * rang(A0[q]); t0 = np.repeat(A0[:, None], n + 3, 1)
    A3 = np.array([OXY_BANDE[1], -210, -212, -214.5, -217, -220, -223, -225.5, -227.5, -229.4, -230.6, -231.6, -232.2, -232.58]); H3 = fractions(A3, n); w = np.array([1, .7, .35, .1] + [0] * 10)[:, None]; q = w[:, 0] > 0; H3[q] = H3[q] * (1 - w[q]) + w[q] * rang(A3[q]); t3 = np.repeat(A3[:, None], n + 3, 1)
    ai = np.linspace(OXY_BANDE[0], OXY_BANDE[1], 6); ti = np.repeat(ai[:, None], n + 3, 1); si = rangees(ti, rang(ai)); hb = lambda t, s_: np.stack([arcs(t, s_)[1] - arcs(t, s_)[0], t], 1); C = np.concatenate([hb(np.full(4, ai[0]), si[0, 7:11]), hb(ai[:-1], si[:-1, 11]), hb(np.full(5, ai[-1]), si[-1, 7:12])[::-1], hb(ai[1:-1], si[1:-1, 7])[::-1]]); Q = pan_plan(C, [contour_oxy(CREUX)], 1.1); ti, si = ti[::-1], si[::-1]
    t2, G2 = _bas_arriere(zigzag(CREUX), np.r_[-197.5, ai, A3[1:]]); U0, U1, U2, U3 = pan(t0[::-1], rangees(t0, H0)[::-1]), pan(ti[:, :8], si[:, :8]), pan(ti[:, 11:], si[:, 11:]), pan(t3[::-1], rangees(t3, H3)[::-1]); B = pan(t2, rangees(t2, G2, False))
    for u in (U0, U2, U3): B = _couture(u, B)
    return coque("KARMAN_CARENAGE_AR_D", [U0, _couture(U0, U1), _couture(U0, U2), Q, _couture(U2, _couture(U1, U3)), B], -1)


# ------------------------------------------------------------------ vis
MIR = np.diag([-1.0, 1, 1, 1])


def pied(X):
    """station et position s des points de la nappe les plus proches de X (n, 3), cote gauche."""
    X = np.atleast_2d(np.asarray(X, float)); K = _table(); tt = np.concatenate([K["t"][0][::4], K["t"][1][::4], K["t"][2][::4]]); ss = np.linspace(0, 5, 81); A_, B_ = np.meshgrid(tt, ss, indexing="ij"); P = nappe(A_, B_).reshape(-1, 3); k = np.array([np.linalg.norm(P - x, axis=1).argmin() for x in X]); t, s_ = A_.ravel()[k], B_.ravel()[k]; dt, ds = .6, .06
    for _ in range(7):
        g = np.linspace(-1, 1, 7); U, V = np.meshgrid(g, g, indexing="ij"); T2, S2 = t[:, None] + dt * U.ravel(), np.clip(s_[:, None] + ds * V.ravel(), 0, 5); D = np.linalg.norm(nappe(T2, S2) - X[:, None], axis=2); j = D.argmin(1); r = np.arange(len(t)); t, s_ = T2[r, j], S2[r, j]; dt *= .4; ds *= .4
    return t, s_


def reperes(t, s_, sg=1, h=0.0, angle=None):
    """reperes 4x4 sur la nappe : Z = normale sortante, X tourne d'un angle quelconque (empreinte des vis)."""
    P, N = nappe(t, s_), normale(t, s_); n = len(P); an = (np.arange(n) * 137.5 + 20) % 90 if angle is None else np.full(n, angle); L = []
    for p, q, a in zip(P, N, an):
        M = formes.repere(p + h * q, q, (0, 0, 1)) @ geo.rot("Z", float(a)); L.append(MIR @ M if sg < 0 else M)
    return L


def vis_cuvette(r=.25, rt=.152, n=12):
    """vis a tete fraisee dans sa rondelle cuvette, comme sur les photos : rondelle bombee de 0,5 in, tete de 0,3 in a empreinte cruciforme."""
    c = np.linspace(0, 2 * PI, n, endpoint=False); C = np.stack([np.cos(c), np.sin(c)], 1); l, w = .60 * rt, .17 * rt; E = np.array([(l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w), (-w, -l), (w, -l), (w, -w)])[::-1]; V = [(x * r, y * r, -.012) for x, y in C] + [(x * r * .95, y * r * .95, .013) for x, y in C] + [(x * rt, y * rt, -.006) for x, y in C] + [(x, y, -.006) for x, y in E] + [(x * .75, y * .75, -.055) for x, y in E]; F_, U, M = [], [], []
    for k in range(2):
        for i in range(n):
            j = (i + 1) % n; f = (k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i); F_.append(f); U.append([V[q][:2] for q in f]); M.append("visserie")
    pl = [Vector((*V[2 * n + i][:2], 0)) for i in range(n)]; tr = tessellate_polygon([pl, [Vector((x, y, 0)) for x, y in E]]); o = 2 * n
    for f in tr:
        a, b, c_ = (V[o + i] for i in f); s_ = (b[0] - a[0]) * (c_[1] - a[1]) - (b[1] - a[1]) * (c_[0] - a[0])
        if abs(s_) > 1e-12: f = f if s_ > 0 else f[::-1]; F_.append(tuple(o + i for i in f)); U.append([(V[o + i][0] + 1, V[o + i][1]) for i in f]); M.append("visserie")
    e, g = 3 * n, 3 * n + 12
    for i in range(12):
        j = (i + 1) % 12; F_.append((e + i, e + j, g + j, g + i)); U.append([(2 + i * .05, 0), (2.05 + i * .05, 0), (2.05 + i * .05, .05), (2 + i * .05, .05)]); M.append("fond_vis")
    tr = tessellate_polygon([[Vector((*V[g + i][:2], 0)) for i in range(12)]])
    for f in tr:
        a, b, c_ = (V[g + i] for i in f); s_ = (b[0] - a[0]) * (c_[1] - a[1]) - (b[1] - a[1]) * (c_[0] - a[0])
        if abs(s_) > 1e-12: f = f if s_ > 0 else f[::-1]; F_.append(tuple(g + i for i in f)); U.append([(V[g + i][0] + 3, V[g + i][1]) for i in f]); M.append("fond_vis")
    return geo.Piece().ajoute(V, F_, U, M)


def vis_ras(r=.15, n=9, h=.005):
    """petite vis a tete fraisee affleurante, empreinte cruciforme."""
    c = np.linspace(0, 2 * PI, n, endpoint=False); l, w = .60 * r, .17 * r; E = np.array([(l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w), (-w, -l), (w, -l), (w, -w)])[::-1]; V = [(x * r, y * r, h) for x, y in np.stack([np.cos(c), np.sin(c)], 1)] + [(x, y, h) for x, y in E] + [(x * .75, y * .75, h - .05) for x, y in E]; F_, U, M = [], [], []
    for lot, o, fin in (([[Vector((*V[i][:2], 0)) for i in range(n)], [Vector((x, y, 0)) for x, y in E]], 0, "visserie"), ([[Vector((*V[n + 12 + i][:2], 0)) for i in range(12)]], n + 12, "fond_vis")):
        for f in tessellate_polygon(lot):
            a, b, c_ = (V[o + i] for i in f); s_ = (b[0] - a[0]) * (c_[1] - a[1]) - (b[1] - a[1]) * (c_[0] - a[0])
            if abs(s_) > 1e-12: f = f if s_ > 0 else f[::-1]; F_.append(tuple(o + i for i in f)); U.append([(V[o + i][0] + (3 if o else 0), V[o + i][1]) for i in f]); M.append(fin)
    for i in range(12):
        j = (i + 1) % 12; F_.append((n + i, n + j, n + 12 + j, n + 12 + i)); U.append([(2 + i * .05, 0), (2.05 + i * .05, 0), (2.05 + i * .05, .05), (2 + i * .05, .05)]); M.append("fond_vis")
    return geo.Piece().ajoute(V, F_, U, M)


def _rang_haut(A_):
    """position (a, y) de la rangee de vis de la bande superieure, relevee sur N330KT."""
    A_ = np.asarray(A_, float); return np.interp(A_, [-227.3, -220.7, -214.1, -207.25, -200.4, -193.23, -187.45, -181.68, -175.5, -168.2, -161.7, -155.1, -148.63, -142.04, -135.14], [-17.55, -16.2, -14.98, -14.08, -13.32, -12.75, -12.37, -12.1, -11.84, -11.62, -11.5, -11.47, -11.53, -11.69, -12.04])


VIS_NEZ = [(22.62, -19.10, -124.60), (24.65, -14.45, -128.76)]                                                   # releve [M]
VIS_HAUT_G = [-135.14, -142.04, -148.63, -155.1, -161.7, -168.2, -175.08, -175.9, -181.68, -187.45, -193.23]; VIS_COUPE = [(25.30, -13.10, -195.35), (26.70, -16.90, -195.55), (28.05, -19.60, -198.35), (28.68, -21.25, -198.35)]
VIS_HAUT_D = [-135.14, -142.04, -148.63, -155.1, -161.7, -168.2, -175.08, -175.9, -181.3, -186.2, -191.8, -194.0, -200.4, -207.25, -214.1, -220.7, -227.3]
VIS_JOINT1 = [(25.74, -13.63, -175.03), (25.75, -13.65, -175.87), (26.98, -17.30, -174.95), (26.99, -17.36, -175.80)]          # colonnes de part et d'autre du joint, au-dessous de la rangee
VIS_COIN = [(-196.9, -12.62), (-202.3, -13.32), (-207.1, -13.98), (-211.9, -14.72), (-216.7, -15.5), (-223.9, -16.75), (-197.6, -16.9), (-200.1, -17.2), (-209.4, -17.45), (-221.0, -17.72), (-199.6, -21.1)]      # (a, y) [M] [R]


def vis_bande(sg):
    """vis apparentes de la bande superieure, du nez et des joints."""
    X = np.array(VIS_NEZ); t, s_ = pied(X); A_ = np.array(VIS_HAUT_G if sg > 0 else VIS_HAUT_D); y = _rang_haut(A_); t2, s2 = A_, s_de_y(A_, y); Y = np.array(VIS_JOINT1 + (VIS_COUPE if sg > 0 else [])); Y[:, 2] = np.where(np.abs(Y[:, 2] + 175.45) < .6, -175.45 + .42 * np.sign(Y[:, 2] + 175.45), Y[:, 2]); t3, s3 = Y[:, 2], s_de_y(Y[:, 2], Y[:, 1]); return T.seme(vis_cuvette(), reperes(np.r_[t, t2, t3], np.r_[s_, s2, s3], sg))


# rangees du dessous : bord interieur, bord de l'aile, de part et d'autre du joint du nez et du zigzag, queue (bras, fraction de largeur) [R], places arrondies [E]
_DB = [(-133.2, .10), (-136.8, .085), (-141.2, .08), (-148.2, .075), (-154.6, .075), (-160.7, .075), (-166.8, .075), (-171.9, .075), (-180.5, .08), (-186.0, .085), (-191.7, .09), (-198.4, .09)]; _DA = [(-138.4, .955), (-144.8, .955), (-150.9, .955), (-157.0, .955), (-162.8, .955), (-168.6, .955), (-181.5, .95), (-187.5, .945)]
_DQ = [(-205.5, .11), (-212.0, .13), (-218.5, .16), (-224.5, .22)]


def vis_dessous(sg):
    """petites vis affleurantes du dessous."""
    P = list(_DB) + list(_DA) + list(_DQ) + ([(-198.2, .93)] if sg < 0 else []); A_, g = np.array(P).T; t, s_ = bas_de_g(A_, g); Z = np.array(_ZIG); G = np.array([.07, .235, .425, .60, .72, .85, .945]); d = np.interp(G, Z[:, 0], Z[:, 1]); pe = np.interp(G + .02, Z[:, 0], Z[:, 1]) - np.interp(G - .02, Z[:, 0], Z[:, 1])
    k = .42 * np.sqrt(1 + np.minimum((pe / (.04 * 18)) ** 2, 1.5)); za = np.r_[-175.4 + d + k, -175.4 + d - k]; t2, s2 = bas_de_g(za, np.r_[G, G]); K = _table(); tn = np.linspace(K["T_BAS"] + 128, K["T_BAS"] + 134.5, 60); G3 = np.array([.12, .32, .55, .78, .93]); tj, sj = [], []
    for g in G3:                                  # deux rangees qui bordent le joint du nez
        s3 = s_de_arc(tn, longueurs(tn)[:, 5] * g); a3 = nappe(tn, s3)[:, 2]
        for e in (.42, -.42): t0 = float(np.interp(-(A_JOINT_NEZ + e), -a3, tn)); tj.append(t0); sj.append(float(np.interp(t0, tn, s3)))
    return T.seme(vis_ras(), reperes(np.r_[t, t2, tj], np.r_[s_, s2, sj], sg))


# ------------------------------------------------------------------ toles minces
def feuille(G, ep=.05, fin="cadre_porte_gris", dos=None):
    """tole mince fermee portee par une grille de points (ni, nj, 3) ; l'epaisseur va a l'oppose de la normale (rangees x colonnes)."""
    G = np.asarray(G, float); ni, nj = G.shape[:2]; U, V = np.gradient(G, axis=0), np.gradient(G, axis=1); N = np.cross(U, V); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); Q = G - ep * N; P = np.concatenate([G.reshape(-1, 3), Q.reshape(-1, 3)]); n = ni * nj; F_ = _facettes(ni, nj); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))]; v = np.concatenate([np.zeros((ni, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)], 1); UV = np.stack([np.repeat(u, nj), v.ravel()], 1)
    Fa, Ua, M = list(F_), [[tuple(UV[k]) for k in f] for f in F_], [fin] * len(F_); Fa += [tuple(k + n for k in f[::-1]) for f in F_]; Ua += [[(UV[k][0] + 60, UV[k][1]) for k in f[::-1]] for f in F_]; M += [dos or fin] * len(F_); bord = [(i, 0) for i in range(ni)][::-1] + [(0, j) for j in range(1, nj)] + [(i, nj - 1) for i in range(1, ni)] + [(ni - 1, j) for j in range(nj - 2, 0, -1)]; k = [i * nj + j for i, j in bord]; l = 0.0
    for a, b in zip(k, k[1:] + k[:1]):
        d = float(np.linalg.norm(P[a] - P[b])); Fa.append((b, a, a + n, b + n)); Ua.append([(120 + l + d, 0), (120 + l, 0), (120 + l, ep), (120 + l + d, ep)]); M.append(fin); l += d
    return geo.Piece().ajoute(P, Fa, Ua, M)


def ligne_coupe_vis(e, y):
    """points (station, s) de la ligne de coupe decalee de e aux hauteurs y."""
    y = np.asarray(y, float); a = coupe(e)(y); return a, s_de_y(a, y)


def _interieur(t, s_, d=EP + .015):
    """points juste sous la face interieure du carenage."""
    return nappe(t, s_) - d * normale(t, s_)


Y_BAS_PORTE = lambda a: np.interp(a, [-236.7, -195.75], [-17.7, -17.0])                                          # bord bas de la porte de cabine
PLAQUE_D = lambda a: np.stack([np.interp(a, [-231, -226, -220.5, -213, -206, -199.2], [20.35, 21.55, 22.85, 24.25, 25.2, 25.9]), np.interp(a, [-231, -226, -220.5, -213, -206, -199.2], [-18.05, -18.12, -18.2, -18.5, -18.9, -19.3])], 1)      # arete basse de la plaque sous la porte [M]


def _x_plaque(y, a):
    """x de la plaque inclinee qui part du bord bas de la porte."""
    a = np.asarray(a, float); D = PLAQUE_D(a); y0 = Y_BAS_PORTE(a) + .16; x0 = S.flanc(y0, a, 1, .045)[:, 0]; k = np.clip((np.asarray(y, float) - y0) / (D[:, 1] - y0), 0, 1); return x0 + k * (D[:, 0] - x0)


def coin_interieur():
    """dessous du coin : retour le long de la coupe, plaque inclinee, nervures avant et milieu, fermeture de la pointe."""
    L = []; y = np.array([-12.9, -13.8, -14.8, -15.7, -16.4, -16.95, -17.4, -17.75, -18.02, -18.22, -18.34, -18.42]); a, s_ = ligne_coupe_vis(CREUX + .13, y); P = _interieur(a, s_); xp = np.maximum(S.flanc(y, a, 1, .03)[:, 0], np.where(y < Y_BAS_PORTE(a) + .16, _x_plaque(y, a), 0)); Q = np.stack([np.minimum(xp, P[:, 0] - .02), P[:, 1], P[:, 2]], 1); L.append(feuille(np.stack([Q, P], 1), .05))      # retour avant
    A_ = np.array([-199.22, -202, -205, -208, -211.5, -215, -218, -220.5, -223.5, -226.5, -229]); D = PLAQUE_D(A_); y0 = Y_BAS_PORTE(A_) + .16; H0 = S.flanc(y0, A_, 1, .045); H1 = np.stack([D[:, 0], D[:, 1], A_], 1); L.append(feuille(np.stack([H0, H0 + .5 * (H1 - H0), H1], 1), .05))                        # plaque
    for ar in (-199.22, -220.5):                  # nervures : de la face interieure a la plaque
        yt = float(_plafond(ar)) if ar < -200 else -18.62; w = float(LEVRE(ar)); t = np.full(9, ar); L0 = float(longueurs(np.array([ar]))[0, 5]); s0 = float(s_de_y(np.array([ar]), np.array([yt]))[0]); s1 = np.linspace(s0, float(s_de_arc(np.array([ar]), np.array([L0 - .12]))[0]), 9); R1 = _interieur(t, s1); tb = np.full(4, float(t_bas(ar))); Lb = float(longueurs(tb[:1])[0, 5]); R2 = _interieur(tb, s_de_arc(tb, Lb - np.linspace(.15, w - .04, 4)))
        d = PLAQUE_D(np.array([ar]))[0]; C = [tuple(q[:2]) for q in np.r_[R1, R2]] + [(d[0] + .02, d[1] - .02), (float(_x_plaque(np.array([yt]), np.array([ar]))[0]) + .03, max(yt, d[1] + .02) if yt > d[1] else yt)]; C = [q for i, q in enumerate(C) if math.dist(q, C[i - 1]) > .03]; L.append(geo.extrusion(C, ar - .05, ar, fin="cadre_porte_gris"))
    A_ = np.array([-220.56, -223, -225.5, -227.4, -228.9]); D = PLAQUE_D(A_); tb = t_bas(A_); Lb = longueurs(tb)[:, 5]; W = _interieur(tb, s_de_arc(tb, np.maximum(Lb - LEVRE(A_) + .05, .05))); H1 = np.stack([D[:, 0] - .01, D[:, 1] - .03, A_], 1); L.append(feuille(np.stack([H1, W], 1), .04))      # fermeture derriere la deuxieme nervure
    return geo.somme(L)


def _plafond(a):
    """hauteur ou la plaque rejoint la face interieure, pour la nervure du milieu."""
    return PLAQUE_D(np.array([a]))[0, 1] + .05


def vis_coin():
    A_, y = np.array(VIS_COIN).T; A_ = np.maximum(A_, -231.0); p1 = T.seme(vis_cuvette(), reperes(A_, s_de_y(A_, y))); a = np.array([-200.1, -202.8, -208.6, -213.8, -222.7, -227.6]); t = t_bas(a); L = longueurs(t)[:, 5]; return p1 + T.seme(vis_cuvette(.21, .135), reperes(t, s_de_arc(t, L - .52 * LEVRE(a))))


def cloison_g():
    """fermeture de la partie fixe derriere la coupe : retour jusqu'a la peau, puis cloison au droit du mur."""
    y = np.array([-12.9, -13.8, -14.8, -15.7, -16.4, -16.95, -17.4, -17.75, -18.02, -18.22, -18.34, -18.44]); a, s_ = ligne_coupe_vis(-CREUX - .10, y); a = np.maximum(a, -198.9); P = _interieur(a, s_); Q = np.stack([np.minimum(S.flanc(y, a, 1, .02)[:, 0], P[:, 0] - .02), P[:, 1], P[:, 2]], 1); p1 = feuille(np.stack([P, Q], 1), .05, "interieur_noir")
    ar = -198.86; t = np.full(10, ar); L0 = float(longueurs(np.array([ar]))[0, 5]); s0 = float(s_de_y(np.array([ar]), np.array([-18.50]))[0]); R1 = _interieur(t, np.linspace(s0, float(s_de_arc(np.array([ar]), np.array([L0 - .12]))[0]), 10)); K0, W1, W3, s3 = section_mur(np.array([ar])); tb = np.full(5, float(t_bas(ar))); Lb = float(longueurs(tb[:1])[0, 5]); R2 = _interieur(tb, s_de_arc(tb, np.linspace(Lb - .15, float(arcs(tb[:1], s3)[0][0]) - .3, 5))); ys = np.linspace(-17.55, -18.50, 3); E = [(float(W1[0, 0]) - .12, float(W1[0, 1]) - .1), (float(K0[0, 0]) + .02, float(K0[0, 1]) - .08), (float(S.flanc(np.array([-18.5]), np.array([ar]), 1, .02)[0, 0]), -18.50)]
    C = [tuple(q[:2]) for q in np.r_[R1, R2]] + [E[0], E[2]]; return p1 + geo.extrusion(C, ar, ar + .05, fin="interieur_noir")


def vis_joint_mur():
    """petites vis de la bande noire sur laquelle s'appuie le coin."""
    a = np.array([-201.2, -207.0, -213.5, -220.1, -222.6, -224.9]); K0, W1, W3, _ = section_mur(a); P = .55 * K0 + .45 * W1; d = W1 - K0; d /= np.linalg.norm(d, axis=1, keepdims=True); N = np.cross((0, 0, 1.0), d); N = N * np.sign(N[:, :1]); return T.seme(vis_ras(.12), [formes.repere(p + .004 * n, n, (0, 0, 1)) for p, n in zip(P, N)])


# ------------------------------------------------------------------ nervure de fermeture, cote aile
A_AV, A_AR = (43.25 - F.LONGERONS[k] / .0254 for k in ("avant", "arriere"))          # plans moyens des ferrures : -144,62 et -168,25
X_TOLE = 29.20                                    # ame de la nervure, en retrait de .4 dans le bord du carenage
# decoupes de l'ame (a, y) : passages des ferrures, trous d'allegement (a, y, rayon)
FENETRES = [(A_AV, -14.75, -23.25, 4.9), (A_AR, -18.15, -24.15, 4.9)]
ALLEGE = [(-131.2, -18.95, 1.35), (-137.35, -18.95, 2.15), (-152.1, -20.35, 2.35), (-160.35, -21.05, 2.2), (-176.0, -22.0, 1.75), (-181.6, -22.65, 1.3), (-186.2, -23.1, .8)]


def _anneau(C, prof, x0=X_TOLE, plat=True):
    """collerette d'un trou de l'ame : C contour (a, y) du trou fini, prof [(ecart vers l'exterieur du trou, enfoncement)]."""
    C = T.direct(np.asarray(C, float)); C = np.r_[C, C[:1]]; L = []
    for e, d in prof:
        Q = T.decale(C[:-1], e) if e else C[:-1]; Q = np.r_[Q, Q[:1]]; L.append(np.stack([np.full(len(Q), x0 - d), Q[:, 1], Q[:, 0]], 1))
    P = np.stack(L, 1); b = pan(None, None, P=P); k = b["N"].reshape(P.shape)
    if k[:, 0, 0].mean() < 0: b = pan(None, None, P=P[::-1]); k = b["N"].reshape(P.shape)
    k[0] = k[-1] = (k[0] + k[-1]) / np.linalg.norm(k[0] + k[-1], axis=1, keepdims=True)
    if plat: k[:, 0] = (1, 0, 0)
    b["N"] = k.reshape(-1, 3); return b


def _fenetre(ac, y1, y2, l, r=.85):
    return T.arrondi(np.array([(ac - l / 2, y2), (ac + l / 2, y2), (ac + l / 2, y1), (ac - l / 2, y1)]), r, .28)


def nervure(sg):
    """tole au profil d'emplanture, bord tombe vers le fuselage, passages des ferrures et trous d'allegement a bord roule."""
    T1 = _table()["T_BAS"]; th = np.r_[-195.2, -192.5, -189, -185, -181, -177, -173, -169, -165, -161, -157, -153, -149, -145, -141, -137.5, np.linspace(-134, T1 + 134, 13), T1 + np.array([138.0, 143, 149, 155, 161, 167, 173, 179, 184.5, 189, 192.5, 195.2])]; n = len(th); L = longueurs(th)[:, 5]; je = EP + .03
    def dedans(k): s_ = s_de_arc(th, L - k); return nappe(th, s_) - je * normale(th, s_)
    Q1 = dedans(1.25); g = np.linspace(0, 1.2, 25); G = np.stack([dedans(k) for k in g], 1); Q0 = np.stack([[np.interp(-X_TOLE, -c[:, 0], c[:, j]) for j in range(3)] for c in G]); tg = np.gradient(Q0, axis=0); w = np.cross(tg, (1.0, 0, 0)); w /= np.linalg.norm(w, axis=1, keepdims=True); c_ = np.array([X_TOLE, -19.5, -150.0]); m = Q0 + .3 * w; w = np.where(((m - Q0) * w).sum(1, keepdims=True) > 0, w, w)
    if ((c_ - Q0[n // 2]) @ w[n // 2]) < 0: w = -w
    h = np.interp(np.abs(np.where(th > T1 + 100, T1 - th, th)), [189, 195.2], [.17, .07]); D = Q1 - Q0; D /= np.linalg.norm(D, axis=1, keepdims=True); B0, B1 = Q0 + h[:, None] * D, Q0 + h[:, None] * w; mi = .25 * B0 + .5 * Q0 + .25 * B1; bord = pan(None, None, P=np.stack([Q1, B0, mi, B1], 1)); bord["N"].reshape(n, 4, 3)[:, 3] = (1, 0, 0)
    trous = [T.direct(_fenetre(*f)) for f in FENETRES] + [T.direct(np.array(geo.cercle(a, y, r, 18))) for a, y, r in ALLEGE]; bords = [T.decale(t, .10 if i < 2 else .20) for i, t in enumerate(trous)]
    V, F_, _, _ = T.triangule(B1[:, 1:][:, ::-1], bords, (5.0, 5.0)); P = np.stack([np.full(len(V), X_TOLE), V[:, 1], V[:, 0]], 1); F_ = [tuple(int(k) for k in f) for f in F_]; f0 = F_[0]; x = np.cross(P[f0[1]] - P[f0[0]], P[f0[2]] - P[f0[0]])[0]; F_ = F_ if x > 0 else [f[::-1] for f in F_]
    ame = dict(P=P, N=np.tile((1.0, 0, 0), (len(P), 1)), F=F_, UV=V.copy(), fin=["primaire_vert"] * len(F_)); L_ = [bord, ame] + [_anneau(t, [(.10, 0), (0, .10), (0, .55)] if i < 2 else [(.20, 0), (0, .17)]) for i, t in enumerate(trous)]
    for b in L_: b["fin"] = ["primaire_vert"] * len(b["F"])
    return coque("KARMAN_CARENAGE_NERVURE_" + "GD"[sg < 0], L_, sg, ep=.05, fin_dos="primaire_vert", fin_chant="alu_brosse", tol=.02, vif=True)


def _rivet(r=.085, h=.05, n=6):
    """rivet a tete bombee, base en z = 0."""
    return geo.revolution([(0, r), (h * .62, r * .82), (h, 0)], n, "alu_brosse", seuil=80)


def nervure_ferrage(sg):
    """raidisseurs, cadres des passages, rivets et raccords de tuyauterie portes par la nervure."""
    L = []; M = lambda a, y, x=X_TOLE: formes.repere((x, y, a), (1, 0, 0), (0, 1, 0))
    for a, y1, y2 in ((-140.75, -14.6, -23.6), (-148.55, -15.0, -24.1), (-156.25, -16.3, -24.35), (-164.35, -17.6, -24.5), (-172.15, -18.9, -24.4)):      # cornieres verticales
        C = [(0, 0), (.055, 0), (.055, .055), (.62, .055), (.62, 0), (.62, 0)]; q = geo.extrusion([(0, .012), (.60, .012), (.60, .065), (.055, .065), (.055, .37), (0, .37)], 0, y1 - y2, fin="primaire_vert"); R = np.eye(4); R[:3, 0], R[:3, 1], R[:3, 2], R[:3, 3] = (0, 0, -1), (1, 0, 0), (0, 1, 0), (X_TOLE, y2, a); d = np.linalg.det(R[:3, :3]); R[:3, 0] *= np.sign(d); L.append(q.T(R)); s_ = -np.sign(d)
        for y in np.linspace(y1 - .6, y2 + .6, 5): L.append(_rivet().T(M(a + s_ * .34, y, X_TOLE + .062)))
    for f in FENETRES:                            # cadres rapportes autour des passages
        C1 = T.decale(T.direct(_fenetre(*f)), .16); C2 = T.decale(T.direct(_fenetre(*f)), .62); q = geo.extrusion([(-a, y) for a, y in C2], .012, .075, [[(-a, y) for a, y in C1]], "alu_brosse"); L.append(q.T(formes.repere((X_TOLE, 0, 0), (1, 0, 0), (0, 0, -1)))); C = T.decale(T.direct(_fenetre(*f)), .39); l = np.r_[0, np.cumsum(np.linalg.norm(np.roll(C, -1, 0) - C, axis=1))]; X = np.r_[C, C[:1]]
        for d in np.linspace(0, l[-1], 15)[:-1]: L.append(_rivet().T(M(np.interp(d, l, X[:, 0]), np.interp(d, l, X[:, 1]), X_TOLE + .072)))
    p = geo.somme(L); return p if sg > 0 else p.T(MIR)


# ------------------------------------------------------------------ ferrures de longeron
OEILS = [((27.30, -15.75), (24.60, -25.55)), ((27.30, -18.25), (24.80, -26.12))]      # axes des chapes haute et basse (x, y) : avant, arriere ; place mesuree sous les housses de la photo d'usine [R], x et rayon [E]
PIED = [(-13.95, -24.45), (-16.35, -25.20)]       # hauteurs couvertes par la semelle sur la peau


def _bande(y0, y1, a, d0, d1, n=14):
    """bande de peau vue dans le plan (x, y) du bras a, entre deux hauteurs et deux epaisseurs."""
    y = np.linspace(y0, y1, n); return np.concatenate([S.flanc(y, np.full(n, a), 1, d1)[:, :2], S.flanc(y, np.full(n, a), 1, d0)[::-1, :2]])


def _contour(g, q0, n, boite=(14.0, 30.0, -28.5, -12.0), pas=.08, poids=.9):
    """ligne g = 0 qui entoure le point q0 (sinon la plus longue), dans le sens direct, rendue en n points serres dans les courbes : carres marchants, puis deux pas de Newton."""
    x, y = np.arange(boite[0], boite[1], pas), np.arange(boite[2], boite[3], pas); X_, Y_ = np.meshgrid(x, y, indexing="ij"); Z = g(np.stack([X_.ravel(), Y_.ravel()], 1)).reshape(X_.shape); de = Z < 0; m = de[:-1, :-1].astype(int) + de[1:, :-1] + de[1:, 1:] + de[:-1, 1:]; suiv = {}; pt = {}
    for a, b in zip(*np.nonzero((m > 0) & (m < 4))):
        c = [(a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1)]; e = [(0, a, b), (1, a + 1, b), (0, a, b + 1), (1, a, b)]; so, en = [], []
        for k in range(4):
            u, v = c[k], c[(k + 1) % 4]
            if de[u] != de[v]:
                r = Z[u] / (Z[u] - Z[v]); pt[e[k]] = (x[u[0]] + r * (x[v[0]] - x[u[0]]), y[u[1]] + r * (y[v[1]] - y[u[1]])); (so if de[u] else en).append((k, e[k]))
        for k, a_ in so: suiv[a_] = min(en, key=lambda t: (t[0] - k) % 4)[1]
    L, vus = [], set()
    for a_ in suiv:
        if a_ in vus: continue
        B, q = [], a_
        while q not in vus and q in suiv: vus.add(q); B.append(pt[q]); q = suiv[q]
        L.append(np.array(B))
    q0 = np.asarray(q0, float)[None]; D = [P for P in L if len(P) > 8 and T.aire(P) > 0 and T.dedans(q0, P)[0]] or [P for P in L if len(P) > 8]; P = max(D, key=len)
    for _ in range(3):
        k = len(P); h = 2e-3; v = g(np.concatenate([P, P + (h, 0), P - (h, 0), P + (0, h), P - (0, h)])).reshape(5, k); G = np.stack([v[1] - v[2], v[3] - v[4]], 1); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9); P = P - np.clip(v[0], -.04, .04)[:, None] * G
    d = np.roll(P, -1, 0) - P; l = np.hypot(*d.T); t = np.arctan2(d[:, 1], d[:, 0]); v = np.abs((t - np.roll(t, 1) + PI) % (2 * PI) - PI); k = np.array([.25, .5, .25]); v = sum(k[z + 1] * np.roll(v, z) for z in (-1, 0, 1)); X = np.r_[0, np.cumsum(l + poids * v)]; x = np.linspace(0, X[-1], n, endpoint=False); Q = np.r_[P, P[:1]]; return [tuple(q) for q in np.stack([np.interp(x, X, Q[:, c]) for c in (0, 1)], 1)]


def _flasque(C, oeils, poches, z0, z1, c=.06, creux=.15, fin="cadmium_jaune"):
    """flasque plein de z0 a z1 : contour C, oeils [(x, y, rayon d'alesage, rayon de la bague)], poches usinees [contour], chanfrein c sur la face z1."""
    p = geo.Piece(); n = len(C); Q = formes.rentre(C, c); u = np.r_[0, np.cumsum([math.dist(C[k], C[(k + 1) % n]) for k in range(n)])]
    def bande(A_, B_, za, zb, sens, fi, dec, h):
        m = len(A_); V = [(x, y, za) for x, y in A_] + [(x, y, zb) for x, y in B_]; l = np.r_[0, np.cumsum([math.dist(A_[k], A_[(k + 1) % m]) for k in range(m)])]; F_ = [(k, (k + 1) % m, m + (k + 1) % m, m + k)[::sens] for k in range(m)]; U = [[(dec + l[k], 0), (dec + l[k + 1], 0), (dec + l[k + 1], h), (dec + l[k], h)][::sens] for k in range(m)]; p.ajoute(V, F_, U, fi)
    def face(B, z, haut, fi, dec):
        X = [q for b in B for q in b]; F_, U = [], []
        for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in b] for b in B]):
            a, b_, e = (X[k] for k in t); s_ = (b_[0] - a[0]) * (e[1] - a[1]) - (b_[1] - a[1]) * (e[0] - a[0])
            if abs(s_) > 1e-10: t = t if (s_ > 0) == haut else t[::-1]; F_.append(tuple(t)); U.append([(dec + (X[k][0] if haut else -X[k][0]), X[k][1]) for k in t])
        p.ajoute([(x, y, z) for x, y in X], F_, U, fi)
    ale = [geo.cercle(x, y, r, 16) for x, y, r, _ in oeils]; bag = [geo.cercle(x, y, r, 16) for x, y, _, r in oeils]
    bande(C, C, z0, z1 - c, 1, fin, 3000, z1 - z0); bande(C, Q, z1 - c, z1, 1, fin, 3000 + 60, c * 1.4); face([C] + ale, z0, False, fin, 100); face([Q] + bag + list(poches), z1, True, fin, 0)
    for k, (a, b) in enumerate(zip(ale, bag)): face([b, a], z1, True, "bronze", 200 + 5 * k); bande(a, a, z0, z1, -1, "bronze", 3200 + 10 * k, z1 - z0)
    for k, q in enumerate(poches): b = formes.rentre(q, .05); bande(q, b, z1, z1 - creux, 1, fin, 3400 + 30 * k, creux); face([b], z1 - creux, True, fin, 0)
    return _fond(p)


def _fond(p, tol=1e-6):
    """soude les sommets confondus d'une piece faite de morceaux jointifs."""
    k = np.round(p.v / tol / 20).astype(np.int64); _, i, r = np.unique(k, axis=0, return_index=True, return_inverse=True); r = np.asarray(r).ravel(); q = geo.Piece(); q.v = p.v[i]; q.f = [tuple(int(r[a]) for a in f) for f in p.f]; q.uv = p.uv; q.m = p.m; return q


def ferrure(i, sg):
    """ferrure usinee : semelle cintree boulonnee sur la peau, deux flasques a chape haute et basse, ame mediane, oeils bagues."""
    if sg < 0: return ferrure(i, 1).T(MIR)
    import fonte as fo
    ac = (A_AV, A_AR)[i]; (hx, hy), (bx, by) = OEILS[i]; y0, y1 = PIED[i]; pol = fo._polygone; e1, e2 = np.array([hx, hy]), np.array([bx, by]); coq = lambda c, r, u, v: pol(formes.enveloppe([(*c, r)] + [(*q, .10) for q in S.flanc(np.linspace(u, v, 5), np.full(5, ac), 1, .30)[:, :2]]))
    Y = np.linspace(-11, -26.8, 26); dehors_ = pol(np.concatenate([S.flanc(Y, np.full(26, ac), 1, .27)[:, :2], [(0, -26.8), (0, -11)]])); gh, gb, gc = coq(e1, 1.05, y0 - .35, y0 - 4.0), coq(e2, .95, y1 + .35, y1 + 5.0), pol(_bande(y0 - .35, y1 + .35, ac, .1, 1.15)); d1, d2 = (lambda q: np.linalg.norm(q - e1, axis=1)), (lambda q: np.linalg.norm(q - e2, axis=1))
    corps = lambda q: np.maximum(fo._u2(fo._u2(gh(q), gb(q), 1.2), gc(q), 1.2), -dehors_(q)); poche = lambda q: np.maximum.reduce([corps(q) + .30, 1.12 - d1(q), 1.05 - d2(q), .55 - dehors_(q)]); ame = lambda q: np.maximum.reduce([corps(q) + .14, 1.70 - d1(q), 1.6 - d2(q)])
    ym = .5 * (y0 + y1); pm = S.flanc(np.array([ym, y0 - 2.0, y1 + 2.2]), np.full(3, ac), 1, .9)[:, :2]; C = _contour(corps, pm[0], 50); g1, g2 = e1 + .52 * (pm[1] - e1), e2 + .5 * (pm[2] - e2); po = [_contour(poche, g, 18) for g in (g1, g2) if poche(np.array([g]))[0] < -.05]
    if len(po) == 2 and math.dist(np.mean(po[0], 0), np.mean(po[1], 0)) < .3: po = [_contour(poche, g2, 28)]
    f = _flasque(C, [(hx, hy, .46, .70), (bx, by, .42, .64)], po, .56, 1.04); L = [f.T(geo.tra(0, 0, ac)), f.T(geo.tra(0, 0, ac) @ np.diag([1.0, 1, -1, 1]))]; L.append(geo.extrusion(_contour(ame, pm[0], 26), ac - .16, ac + .16, fin="cadmium_jaune"))
    n = 9; y = np.linspace(y0, y1, n); pr = [(-2.3, .012), (2.3, .012), (2.3, .27), (2.22, .34), (-2.22, .34), (-2.3, .27)]; V = np.stack([S.flanc(y, np.full(n, ac + e), 1, d) for e, d in pr], 1); m = len(pr); F_, U = [], []; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[:, 1], axis=0), axis=1))]; h = np.r_[0, np.cumsum([math.dist(pr[k], pr[(k + 1) % m]) for k in range(m)])]
    for a in range(n - 1):
        for k in range(m): b = (k + 1) % m; F_.append((a * m + k, (a + 1) * m + k, (a + 1) * m + b, a * m + b)); U.append([(l[a], h[k]), (l[a + 1], h[k]), (l[a + 1], h[k + 1]), (l[a], h[k + 1])])
    F_ += [tuple(range(m))[::1], tuple(range((n - 1) * m, n * m))[::-1]]; U += [[(40 + e, d) for e, d in pr], [(50 - e, d) for e, d in pr[::-1]]]; q = geo.Piece().ajoute(V.reshape(-1, 3), F_, U, "cadmium_jaune"); vol = sum(float(np.dot(q.v[f[0]], np.cross(q.v[f[k]] - q.v[f[0]], q.v[f[k + 1]] - q.v[f[0]]))) for f in q.f for k in range(1, len(f) - 1))
    if vol < 0: q.f = [t[::-1] for t in q.f]; q.uv = [t[::-1] for t in q.uv]
    return geo.somme(L + [q])


def ferrures_boulons(sg):
    """boulons des semelles, et tole triangulaire verte rivee devant la ferrure avant."""
    L = []; b = geo.six_pans(.44, .20, fin="visserie")
    for i, ac in enumerate((A_AV, A_AR)):
        y0, y1 = PIED[i]; y = np.linspace(y0 - .55, y1 + .55, 4)
        for s_ in (1, -1):
            a = np.full(4, ac + s_ * 1.78); P, Q = S.flanc(y, a, 1, .335), S.flanc(y, a, 1, .435); L += [b.T(formes.repere(p, q - p, (0, 0, 1)) @ geo.rot("Z", 17.0 * k)) for k, (p, q) in enumerate(zip(P, Q))]
    a = A_AV + 2.72; C = np.concatenate([_bande(-14.35, -24.1, a, .10, .2, 9)[9:][::-1], np.array([(23.15, -24.75), (23.75, -24.55), (24.1, -24.0), (26.75, -16.2), (26.75, -15.55), (26.3, -15.05)])]); tr = [geo.cercle(x, y, r, 14) for x, y, r in ((25.25, -16.75, .66), (24.05, -19.75, .92), (22.35, -22.75, 1.08))]; L.append(geo.extrusion([tuple(q) for q in C], a, a + .065, tr, "vert_vif"))
    n = 9; y = np.linspace(-14.45, -24.0, n); G = np.stack([S.flanc(y, np.full(n, a + e), 1, d) for e, d in ((.0, .085), (.85, .085))], 1); L.append(feuille(G[::-1], .065, "vert_vif")); y = np.linspace(-14.8, -23.7, 9); P, Q = S.flanc(y, np.full(9, a + .5), 1, .082), S.flanc(y, np.full(9, a + .5), 1, .2); L += [_rivet(.12, .07).T(formes.repere(p, q - p)) for p, q in zip(P, Q)]
    p = geo.somme(L); return p if sg > 0 else p.T(MIR)


def pieces():
    L = []
    def met(p, nom, os_, libelle, ref, eclate=(0, 0, 0), atlas="B", densite=1.0, niv=0, **k): L.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, atlas=atlas, densite=densite, niv=niv, **k))
    for sg, c, cote in ((1, "G", "gauche"), (-1, "D", "droit")):
        met(carenage_avant(sg), "KARMAN_CARENAGE_AV_" + c, "FUSELAGE", "Carénage %s de raccord d'aile : nez devant l'aile et bande supérieure" % cote, "[M] [R]", (14 * sg, 2, 6))
        met(carenage_dessous(sg), "KARMAN_CARENAGE_DESSOUS_" + c, "FUSELAGE", "Carénage %s de raccord d'aile : panneau du dessous, bombé au droit de la roue" % cote, "[M] [R]", (8 * sg, -14, 0), densite=.8)
    met(carenage_arriere_g(), "KARMAN_CARENAGE_AR_G", "FUSELAGE", "Carénage gauche de raccord d'aile : partie arrière fixe, jusque sous le seuil de la porte de cabine", "[M] [P]", (14, -2, -4))
    met(carenage_coin(), "KARMAN_COIN_CARENAGE", "PORTE_CABINE", "Coin arrière du carénage gauche, porté par la porte de cabine", "[M] [P]", (16, 0, -6))
    met(carenage_arriere_d(), "KARMAN_CARENAGE_AR_D", "FUSELAGE", "Carénage droit de raccord d'aile : queue fixe, percée pour la porte à oxygène", "[M] [R]", (-14, -2, -6))
    for sg, c, cote in ((1, "G", "gauche"), (-1, "D", "droit")):
        met(vis_bande(sg), "KARMAN_VIS_" + c, "FUSELAGE", "Vis à rondelle cuvette qui tiennent le carénage %s" % cote, "[M] [R]", (18 * sg, 3, 4), densite=1.3, niv=1, ouvert=1)
        met(vis_dessous(sg), "KARMAN_VIS_DESSOUS_" + c, "FUSELAGE", "Vis affleurantes du dessous du carénage %s" % cote, "[R] [E]", (10 * sg, -18, 0), densite=1.0, niv=1, ouvert=1)
    for sg, c, cote in ((1, "G", "gauche"), (-1, "D", "droit")):
        met(nervure(sg), "KARMAN_CARENAGE_NERVURE_" + c, "FUSELAGE", "Nervure de fermeture du carénage %s, au profil d'emplanture de l'aile (l'aile n'est pas montée)" % cote, "[R] [E]", (20 * sg, 0, 0), densite=1.1)
        met(nervure_ferrage(sg), "KARMAN_CARENAGE_RAIDISSEURS_" + c, "FUSELAGE", "Raidisseurs, cadres et rivets de la nervure de fermeture %s" % cote.replace("droit", "droite"), "[E]", (22 * sg, 0, 0), densite=1.1, niv=1, ouvert=1)
        for i, (n, lib) in enumerate((("AV", "avant"), ("AR", "arrière"))): met(ferrure(i, sg), "KARMAN_FERRURE_%s_%s" % (n, c), "FUSELAGE", "Ferrure d'attache %s de l'aile %s : chapes haute et basse du longeron" % (lib, cote), "[R] [E]", (8 * sg, 0, 0), atlas="D")
        met(ferrures_boulons(sg), "KARMAN_FERRURES_BOULONS_" + c, "FUSELAGE", "Boulons des ferrures d'aile et tôle triangulaire verte, côté %s" % cote, "[R] [E]", (10 * sg, 0, 2), atlas="D", niv=1, ouvert=1)
    met(coin_interieur(), "KARMAN_COIN_NERVURES", "PORTE_CABINE", "Intérieur du coin : plaque inclinée sous la porte, deux nervures et retour avant", "[P] [E]", (10, 2, -6), densite=.8)
    met(vis_coin(), "KARMAN_COIN_VIS", "PORTE_CABINE", "Vis du coin porté par la porte, et les six fixations claires de sa lèvre basse", "[M] [R]", (20, 0, -6), densite=1.3, niv=1, ouvert=1)
    met(cloison_g(), "KARMAN_CLOISON_G", "FUSELAGE", "Cloison qui ferme la partie fixe du carénage derrière la coupe de la porte", "[P] [E]", (8, 0, 0), densite=.6)
    met(vis_joint_mur(), "KARMAN_VIS_JOINT_SEUIL", "FUSELAGE", "Vis de la bande noire sur laquelle s'appuie le coin de la porte", "[P]", (18, 2, -4), densite=1.2, niv=1, ouvert=1)
    return L
