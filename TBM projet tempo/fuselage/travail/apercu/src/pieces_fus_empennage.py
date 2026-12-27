# -*- coding: utf-8 -*-
"""Empennage du TBM 960 : dérive et arête dorsale, direction, plan horizontal, profondeurs, tabs, cône de queue, quilles ventrales, antennes NAV, feu.

Repère H (x gauche, y haut, a vers le nez, pouces). Les lois de surface et les axes sont dans mouv_fus_empennage.py ; les pièces sont tressées en nappes (grilles de points) qui partagent
exactement leurs bords : chaque coque est fermée, chaque nappe porte ses UV en pouces. La moitié droite est le miroir de la gauche."""
import math
import numpy as np
import cotes_fuselage as F
import surface_fuselage as S
import tolerie as T
from mouv_fus_empennage import *
from geo import *
from formes import repere
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

EXT, NOIR = "fuselage_ext", "interieur_noir"; MIR = np.array([-1.0, 1, 1]); OBL = math.sqrt(1 + .6764 ** 2)      # OBL : allongement des sections horizontales de la direction (axe penché)
cs, sn = (lambda d: np.cos(np.radians(d))), (lambda d: np.sin(np.radians(d)))


# ================================================================== nappes
_DEC = [0]


def dec():
    """décalage d'UV propre à chaque nappe."""
    _DEC[0] += 1; return np.array([400.0 * (_DEC[0] % 200), 400.0 * (_DEC[0] // 200)])


def arc(P, axe=1):
    d = np.linalg.norm(np.diff(P, axis=axe), axis=-1); z = np.zeros_like(np.take(d, [0], axis=axe)); return np.concatenate([z, np.cumsum(d, axis=axe)], axis=axe)


def nappe(P, fin, UV=None, ref=0, U0=None, V=None):
    """grille (n, m, 3) -> Piece. UV par défaut : longueur d'arc le long de chaque rang, comptée depuis la colonne ref (d'abscisse U0), et V par rang."""
    P = np.asarray(P, float); n, m = P.shape[:2]
    if UV is None:
        L = arc(P, 1); u = L - L[:, ref:ref + 1] + (0 if U0 is None else np.asarray(U0, float).reshape(-1, 1)); v = arc(P[:, ref:ref + 1], 0)[:, :1] if V is None else np.asarray(V, float).reshape(n, -1); UV = np.stack(np.broadcast_arrays(u, v), -1)
    UV = UV + dec(); X = P.reshape(-1, 3); W = UV.reshape(-1, 2); Fa, U = [], []
    for i in range(n - 1):
        for j in range(m - 1):
            q = (i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1); r = [q[k] for k in range(4) if np.abs(X[q[k]] - X[q[k - 1]]).max() > 2e-5]
            if len(r) < 3 or (len(r) == 4 and np.linalg.norm(np.cross(X[r[2]] - X[r[0]], X[r[3]] - X[r[1]])) < 1e-9) or (len(r) == 3 and np.linalg.norm(np.cross(X[r[1]] - X[r[0]], X[r[2]] - X[r[0]])) < 1e-9): continue
            Fa.append(tuple(r)); U.append([W[k] for k in r])
    return Piece().ajoute(X, Fa, U, fin)


def paire(P, fin, **k):
    """nappe et son miroir droit, UV distinctes (la décoration n'est pas symétrique)."""
    return nappe(P, fin, **k) + nappe(np.asarray(P) * MIR, fin, **k)


def echelle(A, B, fin):
    """bande entre deux lignes de même nombre de points."""
    return nappe(np.stack([np.asarray(A, float), np.asarray(B, float)]), fin)


def bouche(P, fin):
    """remplit un contour fermé presque plan (sommets existants seulement)."""
    P = np.asarray(P, float); g = np.linalg.norm(P - np.roll(P, 1, 0), axis=1) > 2e-5; P = P[g]; c = P - P.mean(0); _, _, v = np.linalg.svd(c, full_matrices=False); q = c @ v[:2].T; t = tessellate_polygon([[Vector((float(a), float(b), 0)) for a, b in q]]); d = dec(); Fa = []
    for f in t:
        a, b, e = (q[i] for i in f)
        if abs((b[0] - a[0]) * (e[1] - a[1]) - (b[1] - a[1]) * (e[0] - a[0])) > 1e-9: Fa.append(tuple(f))
    return Piece().ajoute(P, Fa, [[q[i] + d for i in f] for f in Fa], fin)


def lie(*t): return np.concatenate([np.atleast_1d(np.asarray(x, float)) for x in t])


# ================================================================== dérive
A_JD = lambda y: -302.1 - .9453 * (np.asarray(y, float) - 30.5)                    # joint de l'arête dorsale [M]
BOUDIN_AR = lambda y: -314.2 - .9659 * (np.asarray(y, float) - 43.3)               # bord arrière du boudin de dérive [M]
BOUT_BAS = np.array([(43.3, -314.2), (45.6, -312.4), (47.2, float(ba_derive(47.2)))])      # bout inférieur du boudin (y, a) [M]
JEU_NEZ = .25                                                                      # jeu entre le nez de la direction et le creux de la dérive
A_SAUMON = lambda y: -369.25 - .5854 * (np.asarray(y, float) - 95.5)               # face arrière du saumon [M]
Y_TOIT3 = S.pchip(*np.array([(a, y) for a, y in zip(np.linspace(-372, -238, 45), S.toit(np.full(45, 3.0), np.linspace(-372, -238, 45))[:, 1])]).T)      # toit à |x| = 3
_SOM = S.pchip(*np.array([(-400.25, 103.65), (-392, 103.86), (-384, 103.95), (-375.5, 103.88), (-374.05, 103.72), (-372, 103.65), (-370.6, 103.45), (-369.7, 103.2), (-368.8, 102.8), (-368.35, 102.45)]).T)      # sommet (a, y) [M]
Y_SOMMET = lambda a: np.where(np.asarray(a, float) > -368.35, 102.45 - (np.asarray(a, float) + 368.35) / 1.0626, _SOM(a))


def x_haut(y, a):
    """demi-épaisseur avec le dessus arrondi en demi-cercle (saumon et haut de la direction)."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); t = Y_SOMMET(a); R = np.maximum(x_derive(t, a), .02)
    for _ in range(4): R = np.maximum(x_derive(t - R, a), .02)
    k = np.clip((y - (t - R)) / R, 0, 1); return x_derive(np.minimum(y, t - R), a) * np.sqrt(np.maximum(1 - k * k, 0))


def nez_dir(y):
    """rayon du nez de la direction autour de son axe, et angle (deg) dont le flanc fuit vers l'arrière."""
    a = axe_dir(y); e = .05; p = (x_derive(y, a + e) - x_derive(y, a - e)) / (2 * e); w = np.arctan(p / 1.0); return x_derive(y, a) * np.cos(w), np.degrees(w)


def rangs_derive():
    """rangs (y au départ, y à la lèvre arrière) du pied au-dessous du saumon."""
    return [(31.2, 28.2), (32.8, 29.5), (34.5, 30.6), (37.0, 33.6), (40.0, 37.2), (43.3, 41.0), (45.6, 43.6), (47.2, 45.8), (49.4, 48.2), (52.0, 51.2), (55.5, 55.2), (60.0, 60.0), (65.5, 65.5), (71.5, 71.5), (77.5, 77.5), (83.0, 83.0), (88.0, 88.0), (91.5, 91.5), (93.7, 93.7)]


def depart(y):
    """bord avant de la dérive : joint dorsal, bout du boudin, puis bord d'attaque. Rend a."""
    return np.where(y <= 43.3, A_JD(y), np.where(y < 47.2, np.interp(y, BOUT_BAS[:, 0], BOUT_BAS[:, 1]), ba_derive(y)))


FAV = np.array([0, .006, .026, .06, .11, .18, .29, .44, .61, .8, 1.0])             # colonnes du bord d'attaque au bord arrière du boudin


def derive():
    """partie fixe : peau gauche et droite, lèvres arrière, creux noir autour du nez de la direction, étagère sous la corne."""
    L = []; H = []
    for y0, y1 in rangs_derive():
        s = np.array([y0, float(depart(y0))]); r = np.array([y1, float(fente(y1))]); d = r - s
        if y0 <= 43.3: k0 = 0.0
        else:                                                                       # rencontre du rang avec le bord arrière du boudin
            g = lambda k: (s[1] + k * d[1]) - BOUDIN_AR(s[0] + k * d[0]); k0 = 0.0; k1 = .6
            for _ in range(50):
                m = (k0 + k1) / 2; (k0, k1) = (m, k1) if g(m) > 0 else (k0, m)
        k = np.r_[k0 * FAV, k0 + (1 - k0) * np.linspace(0, 1, 10)[1:]]; q = s + k[:, None] * d; x = x_derive(q[:, 0], q[:, 1])
        if y0 >= 47.2: x[0] = 0
        L.append(np.c_[x, q]); H.append(y1)
    b = L[0].copy(); b[:, 2] = np.linspace(b[0, 2] + .6, b[-1, 2] - .9, len(b)); b[:, 1] = Y_TOIT3(b[:, 2]) - .55; L.insert(0, b); H.insert(0, b[-1, 1])      # rang noyé sous la peau
    h = L[-1].copy(); n = len(h); y0 = 95.16; a0 = float(ba_derive(y0)); ab = float(BOUDIN_AR(y0)); a = np.r_[a0 + (ab - a0) * FAV, np.linspace(ab, -369.0, 5)[1:], np.linspace(-369.0, -384.9, 6)[1:]]; y = np.where(a > -369.05, y0, 95.08 - (-369.0 - a) * .030); h = np.c_[x_derive(y, a), y, a]; h[0, 0] = 0; L.append(h); H.append(h[-1, 1])
    P = np.array(L); q = paire(P, EXT, ref=12, U0=-P[:, 12, 2], V=P[:, :, 1])
    # lèvres et creux : anneau de treize points par rang, de la lèvre gauche à la lèvre droite
    A = []; fi = np.linspace(46, -46, 9)
    for p in P:
        x, y, a = p[-1]; g = [(x, y, a), (x - .07, y, a + .01)]
        if y >= 30.5:
            rn, _ = nez_dir(y); c = float(axe_dir(y)); g += [((rn + JEU_NEZ) * sn(f), y, c + OBL * (rn + JEU_NEZ) * cs(f)) for f in fi]
        else:
            pr = np.interp(y, [28.2, 29.5, 30.6], [.3, 1.0, 1.4]); g += [((x - .12) * sn(f) / sn(46), y, a + pr * (cs(f) - cs(46)) / (1 - cs(46)) + .02) for f in fi]
        g += [(-(x - .07), y, a + .01), (-x, y, a)]; A.append(g)
    A = np.array(A); q = q + nappe(A[:, :2], EXT) + nappe(A[:, 1:-1], NOIR, ref=5, V=A[:, 0, 1]) + nappe(A[:, -2:], EXT)
    m = [i for i, y in enumerate(P[:, 0, 1]) if i <= 8]; q = q + echelle(P[m, 0], P[m, 0] * MIR, NOIR)      # cloison avant, contre l'arête dorsale
    q = q + echelle(P[0], P[0] * MIR, NOIR) + bouche(A[0], NOIR)                    # dessous, noyé
    t = P[-1]; q = q + echelle(t[:-1], t[:-1] * MIR, EXT) + bouche(np.vstack([t[-2:-1], A[-1], t[-2:-1] * MIR]), EXT)
    return q


def saumon():
    """saumon de dérive, devant la corne : dessus arrondi, face arrière noire en retrait."""
    h = lie(0, .18, .36, .54, .70, .853, .853 + .147 * sn([18, 36, 54, 72, 90])); t = np.array([0, .010, .040, .09, .16, .26, .40, .56, .78, 1.0]); y0 = 95.20
    B = np.stack([np.full(len(t), y0), ba_derive(y0) + (A_SAUMON(y0) - ba_derive(y0)) * t], 1); at = -368.35 + (-374.05 + 368.35) * t ** .8; H = np.stack([Y_SOMMET(at), at], 1); yl = y0 + (102.45 - y0) * h; Lg = np.stack([yl, ba_derive(yl)], 1); yr = y0 + (float(Y_SOMMET(-374.05)) - y0) * h; R = np.stack([yr, A_SAUMON(yr)], 1); R[-1] = H[-1]
    u, w = t[None, :, None], h[:, None, None]; Q = (1 - w) * B[None] + w * H[None] + (1 - u) * Lg[:, None] + u * R[:, None] - ((1 - u) * (1 - w) * B[0] + u * (1 - w) * B[-1] + (1 - u) * w * H[0] + u * w * H[-1])
    X = x_haut(Q[..., 0], Q[..., 1]); X[1:-1, 1:] = np.maximum(X[1:-1, 1:], .012); X[:, 0] = 0; X[-1] = 0; P = np.concatenate([X[..., None], Q], -1); q = paire(P, EXT, ref=9, U0=-P[:, -1, 2], V=P[:, :, 1])
    e = P[:, -1]; g = np.vstack([e, [[-e[-2, 0], e[-2, 1], e[-2, 2]]]]); g = np.vstack([g[:1] - (g[1:2] - g[:1]), g]); g = (g[2:] - g[:-2])[:, :2]; g /= np.linalg.norm(g, axis=1)[:, None]; i = e.copy(); i[:, 0] -= .07 * g[:, 1]; i[:, 1] += .07 * g[:, 0]; i[-1, 0] = 0; i[0, 1] = y0 + .07; i[:, 2] = A_SAUMON(i[:, 1]); f = i.copy(); f[:, 2] += .22
    q = q + paire(np.stack([e, i]), EXT) + paire(np.stack([i, f]), NOIR) + echelle(f, f * MIR, NOIR)
    q = q + nappe(np.stack([np.stack([e[0], i[0]]), np.stack([e[0], i[0]]) * MIR]), EXT) + nappe(np.stack([np.stack([i[0], f[0]]), np.stack([i[0], f[0]]) * MIR]), NOIR)
    return q + echelle(P[0], P[0] * MIR, NOIR)


# ------------------------------------------------------------------ arête dorsale
_BA_DOR = S.pchip(*np.array([(47.2, float(ba_derive(47.2))), (45.0, -307.0), (43.3, -304.0), (41.7, -300.0), (40.4, -296.0), (39.3, -292.0), (37.8, -284.0), (36.75, -276.0), (36.0, -268.0), (35.55, -262.0), (35.1, -256.4), (34.45, -249.0), (33.75, -243.8), (33.33, -242.4)])[:, ::-1].T)      # bord supérieur (a -> y) [M]
_PIED_DOR = S.pchip([-302.1, -299, -286.5, -274, -261, -255, -248, -243.8, -242.4], [3.0, 2.9, 2.6, 2.3, 1.95, 1.7, 1.15, .45, 0.0])      # demi-largeur au toit [M]
_R_DOR = S.pchip([-310, -300, -285, -270, -242], [.83, .62, .42, .32, .25])        # rayon du bord supérieur [E]


def arete_dorsale():
    ap = lie(-242.4, -242.9, -243.8, -245.6, -248, -251, -254.5, -258.5, -263, -268, -273, -278, -282.5, -286.5, -290.2, -293.6, -296.6, -299.2, -301.4, -303.3, -305.0, -306.5, -308.1, float(ba_derive(47.2))); n = len(ap); yp = _BA_DOR(ap); pe = -(_BA_DOR(ap + .3) - _BA_DOR(ap - .3)) / .6      # montée vers l'arrière
    j = 17; aq = np.where(np.arange(n) <= j, ap - pe * (yp - Y_TOIT3(ap)) * .95, 0.0); aq[:j + 1] = ap[0] + (aq[:j + 1] - ap[0]) * (-302.1 - ap[0]) / (aq[j] - ap[0]); xq = np.where(np.arange(n) <= j, _PIED_DOR(aq), 0.0); yq = np.zeros(n); yq[:j + 1] = S.toit(xq[:j + 1], aq[:j + 1])[:, 1]; yq[j] = 30.5
    yq[j + 1:j + 5] = (33.8, 37.2, 40.4, 43.3); yq[j + 5:] = (45.6, 47.2); aq[j + 1:] = depart(yq[j + 1:]); xq[j:] = x_derive(yq[j:], aq[j:]); xq[-1] = 0
    t = np.array([0, .012, .05, .11, .20, .32, .48, .66, .84, 1.0]); Q0, Q1 = np.stack([yp, ap], 1), np.stack([yq, aq], 1); G = Q0[:, None] + (Q1 - Q0)[:, None] * t[None, :, None]; d = Q1 - Q0; l = np.linalg.norm(d, axis=1); tg = np.stack([pe, -np.ones(n)], 1); tg /= np.linalg.norm(tg, axis=1)[:, None]; si = np.abs(d[:, 0] * tg[:, 1] - d[:, 1] * tg[:, 0]) / np.maximum(l, 1e-9)
    A = np.minimum(2 * _R_DOR(ap) * si * l, 1.72 * xq ** 2); X = np.sqrt(np.maximum(A[:, None] * t + (xq ** 2 - A)[:, None] * t ** 2, 0)); X[:, 0] = 0; X[0] = 0; X[-1] = 0; P = np.concatenate([X[..., None], G], -1)
    b = P[:, -1].copy(); m = np.arange(n) < j; pt = (P[:, -1] - P[:, -2]); b[m, 1] -= .5; b[m, 0] += np.where(xq[m] > .3, .06, 0); b[j] = (3.03, 29.85, -301.45); b[j + 1:] = P[j + 1:, -1]; P = np.concatenate([P, b[:, None]], 1)      # jupe noyée sous la peau
    q = paire(P, EXT, ref=9, U0=-P[:, 9, 2], V=P[:, :, 1]); r = P[j:, -1]; return q + echelle(r, r * MIR, NOIR) + echelle(P[:j + 1, -1], P[:j + 1, -1] * MIR, NOIR)


# ================================================================== direction
Y_CORNE = lambda a: 95.47 + (np.maximum(np.asarray(a, float), -385) + 369.65) * .0326      # dessous de la corne [M]
A_CORNE = lambda y: A_SAUMON(y) - .42                                               # bord avant de la corne : fente de .42 [M]
Y_BAS_DIR = lambda a: 28.75 + (np.asarray(a, float) + 343.1) * np.where(np.asarray(a, float) > -343.1, .771, .0517)      # bas : biseau puis bord inférieur [M]
RANGS_DIR = [(0, 0), (.3, 35.5), (.6, 37.6), (.85, 40.2), (1, 43.4), (1, 47.5), (1, 51.8), (1, 55.80), (1, 60.5), (1, 66), (1, 72), (1, 78), (1, 84), (1, 89), (1, 92.6)]      # (poids, hauteur) des rangs sous la corne
K_TAB = 7                                                                          # rang du haut du tab
FI = np.linspace(90, -90, 15)


def rang_dir(w, Y): return lambda a: Y_BAS_DIR(a) * (1 - w) + w * Y


def fixe(fa, fy, n=14):
    """a = fa(y) avec y = fy(a), par itérations."""
    y = fy(np.asarray(-365.0));
    for _ in range(n): a = fa(y); y = fy(a)
    return a, y


def anneau_dir(fy):
    """nez rond de la direction dans le rang fy(a) : 15 points de gauche à droite."""
    P = []
    for f in FI:
        a = float(axe_dir(60)); y = float(fy(a))
        for _ in range(16):
            r, w = nez_dir(y); g = f + (w if f > 0 else -w) * abs(f) / 90; a = float(axe_dir(y) + OBL * r * cs(g)); y = float(fy(a))
        P.append((float(r * sn(g)), y, a))
    return np.array(P)


def direction():
    """gouverne de direction : nez rond, flancs, corne devant l'axe, logement du tab, dessous creux."""
    fr = [rang_dir(*r) for r in RANGS_DIR] + [Y_CORNE]; N = np.array([anneau_dir(f) for f in fr]); nr = len(fr); k1 = np.linspace(0, 1, 6)[1:]; k2 = np.linspace(0, 1, 6)[1:]
    def flanc_(fy, a0, a1, k, X=x_derive):
        a = a0 + (a1 - a0) * k; y = fy(a); return np.stack([X(y, a), y, a], -1)
    AV, AR = [], []
    for i, f in enumerate(fr):
        t = N[i][0]; at, _ = fixe(ligne_tab_dir, f); af, _ = fixe(bf_derive, f); AV.append(np.vstack([t, flanc_(f, t[2], float(at), k1)])); AR.append(np.vstack([AV[-1][-1:], flanc_(f, float(at), float(af), k2)]))
    # rangs de la corne, du dessous au sommet
    h = lie(0, .18, .36, .54, .70, .853, .853 + .147 * sn([18, 36, 54, 72, 90])); hc = [(lambda g: (lambda a: Y_CORNE(a) + g * (Y_SOMMET(a) - Y_CORNE(a))))(g) for g in h]; CA, CF, CH, CT = [], [], [], []; k0 = np.linspace(0, 1, 8)
    for i, f in enumerate(hc):
        ac, _ = fixe(A_CORNE, f); ac = float(ac); d = .95 * float(x_haut(f(ac - 1.2), ac - 1.2)) + .05; th = N[-1][0][2] if i == 0 else None
        if i: r_, w_ = nez_dir(float(f(np.array(-386.0)))); th = float(axe_dir(f(np.array(-386.0))) - OBL * r_ * sn(w_))
        at, _ = fixe(ligne_tab_dir, f); af, _ = fixe(bf_derive, f); s = flanc_(f, ac - d, th, k0, x_haut); CH.append(s); b = s[0]; e = np.array([(b[0] * sn(g), f(ac - d + d * cs(g)), ac - d + d * cs(g)) for g in FI]); e[0] = b; e[-1] = b * MIR; CF.append(e)
        CA.append(np.vstack([s[-1:], flanc_(f, th, float(at), k1, x_haut)])); CT.append(np.vstack([CA[-1][-1:], flanc_(f, float(at), float(af), k2, x_haut)]))
    CA[0], CT[0] = AV[-1], AR[-1]; CH[0][-1] = AV[-1][0]
    N, AV, AR, CA, CF, CH, CT = (np.array(z) for z in (N, AV, AR, CA, CF, CH, CT)); q = nappe(N, EXT, ref=7, V=N[:, 0, 1])
    M = np.concatenate([AV, CA[1:]]); q = q + paire(M, EXT, ref=0, U0=-M[:, 0, 2], V=M[:, :, 1]); M2 = np.concatenate([AR[K_TAB:], CT[1:]]); q = q + paire(M2, EXT, ref=0, U0=-M2[:, 0, 2], V=M2[:, :, 1])      # flancs, avant et arrière de la ligne du tab
    q = q + paire(CH, EXT, ref=7, U0=-CH[:, -1, 2], V=CH[:, :, 1]) + nappe(CF, EXT, ref=7, V=CF[:, 7, 1]); z = M2[:, -1]; q = q + echelle(z, z * MIR, EXT)      # corne, bord de fuite
    D = [CF[0]] + [np.stack([np.linspace(c[0], -c[0], 15), np.full(15, c[1]), np.full(15, c[2])], 1) for c in CH[0][1:-1]] + [N[-1]]; D = np.array(D); D[1:-1, :, 0] = np.array([c[0] * sn(FI) for c in CH[0][1:-1]]); q = q + nappe(D, EXT, ref=7, V=-D[:, 7, 2])      # dessous de la corne
    w = AR[K_TAB]; q = q + echelle(w, w * MIR, EXT); v = AV[:K_TAB + 1, -1]; q = q + echelle(v, v * MIR, NOIR)      # logement du tab
    # dessous : bord de tôle, puis creux noir
    o = np.vstack([N[0], AV[0, 1:] * MIR, AV[0, 1:][::-1]]); c = np.array([0, 0, -350.0]); i = o.copy(); i[:, 0] = np.sign(o[:, 0]) * np.maximum(np.abs(o[:, 0]) - .07, 0); i[:, 2] = np.clip(o[:, 2], AV[0, -1, 2] + .07, N[0][7, 2] - .08); i[:, 1] = Y_BAS_DIR(i[:, 2]); u = i.copy(); u[:, 1] += .8; u[:, 0] *= .97; u[:, 2] -= .33 + .27 * (i[:, 2] - i[:, 2].min()) / np.ptp(i[:, 2])      # le creux suit le dévers du nez
    cl = lambda Z: np.vstack([Z, Z[:1]]); q = q + nappe(np.stack([cl(o), cl(i)]), EXT) + nappe(np.stack([cl(i), cl(u)]), NOIR) + bouche(u, NOIR); return q


def tab_direction():
    """tab : face avant en biais, large rainure à gauche, charnière à piano au ras de la face droite."""
    R = [RANGS_DIR[i] for i in range(K_TAB)] + [(1, 55.68)]; Lg, Ld = [], []; k = np.linspace(0, 1, 7)
    for w, Y in R:
        f = rang_dir(w, Y); at, _ = fixe(ligne_tab_dir, f); af, _ = fixe(bf_derive, f); L = []
        for j in (.33, .05): a = float(at) - j + (float(af) - float(at) + j) * k; y = f(a); L.append(np.stack([x_derive(y, a), y, a], 1))
        Lg.append(L[0]); Ld.append(L[1] * MIR)
    Lg, Ld = np.array(Lg), np.array(Ld); q = nappe(Lg, EXT, ref=0, U0=-Lg[:, 0, 2], V=Lg[..., 1]) + nappe(Ld, EXT, ref=0, U0=-Ld[:, 0, 2], V=Ld[..., 1]) + echelle(Lg[:, 0], Ld[:, 0], EXT) + echelle(Lg[:, -1], Ld[:, -1], EXT) + echelle(Lg[0], Ld[0], EXT) + echelle(Lg[-1], Ld[-1], EXT); return q


# ================================================================== plan horizontal (moitié gauche, puis miroir)
C_BOUD = 3.07                                                                      # corde du boudin [M]
FN = np.array([1, .8, .6, .42, .27, .155, .075, .024, 0])                          # colonnes du nez, du bord du boudin au bord d'attaque
X_CLOI = 89.70; X_CORNE = 90.05; X_BAG = 96.0; X_SAU = 98.2                        # nervure du plan fixe, nervure de la corne, bout du boudin, bout du nez fixe [M]


def rayon_nez(x):
    """rayon du nez de la profondeur au-dessus et au-dessous de l'axe, et pentes (deg) des deux faces."""
    a = axe_prof(x); e = .05; pu, pb = ((y_plan(x, a + e, c) - y_plan(x, a - e, c)) / (2 * e) for c in (1, -1)); d = demi_plan(x, a); wu, wb = np.arctan(pu), np.arctan(-pb); return d * np.cos(wu), d * np.cos(wb), np.degrees(wu), np.degrees(wb)


def arc_nez(x, jeu=0.0, f0=90.0, f1=-90.0, n=15, pente=True):
    """arc autour de l'axe de la profondeur, du dessus (f = 90) au dessous (-90) par l'avant, pour chaque x."""
    x = np.atleast_1d(np.asarray(x, float)); ru, rb, wu, wb = rayon_nez(x); f = np.linspace(f0, f1, n)[None]; g = f + (np.where(f > 0, wu[:, None] * f / 90, wb[:, None] * f / 90) if pente else 0); r = np.where(f > 0, ru[:, None], rb[:, None]); r = rb[:, None] + (ru - rb)[:, None] * (f + 90) / 180 + jeu
    return np.stack([np.broadcast_to(x[:, None], g.shape), milieu_plan(x, axe_prof(x))[:, None] + r * sn(g), axe_prof(x)[:, None] + r * cs(g)], -1)


def nez_plan(x):
    """nez du plan (dessus et dessous jusqu'au bord du boudin) à l'abscisse x ; au-delà du boudin, l'ogive s'arrondit mais garde un bout plat. (17 points, du dessous au dessus)"""
    s = min(x, 95.9); a = ba_plan(s) - C_BOUD * np.r_[FN, FN[::-1][1:]]; c = np.r_[-np.ones(9), np.ones(8)]; y = np.where(c > 0, y_plan(s, a, 1), y_plan(s, a, -1)); y[8] = yba_plan(s); P = np.stack([np.full(17, x), y, a], 1)
    if x > 95.9: u = min(1, (x - 95.9) / (X_SAU - 95.9)); e = max(0, 1 - u ** 2.4) ** (1 / 2.4); t = max(0, 1 - u ** 5) ** .2; ar = float(ba_plan(95.9)) - C_BOUD; m0 = float(milieu_plan(95.9, ar)); P[:, 1] = m0 + .1 * (x - 95.9) + (y - m0) * t; P[:, 2] = ar + (a - ar) * e
    return P


X_PLAN = lie(2.0, 5, 8.0, 11.6, 16, 21, 27, 33, 40, 47, 54, 61, 68, 75, 82, 86.5, X_CLOI)


def plan_fixe():
    xs = lie(X_PLAN, 93, 95.9, 95.9 + 2.3 * np.array([.32, .58, .78, .91, .98, 1.0])); N = np.array([nez_plan(x) for x in xs]); m = len(X_PLAN); q = nappe(N, EXT, ref=8, V=xs)      # nez, d'un bord à l'autre du boudin
    lh = axe_prof(X_PLAN) + 1.05 * rayon_nez(X_PLAN)[0] / 2.15; lb = levre_bas(X_PLAN); k = np.linspace(0, 1, 11); aa = N[:m, 0, 2]; H, B = (np.stack([np.broadcast_to(X_PLAN[:, None], (m, 11)), y_plan(X_PLAN[:, None], aa[:, None] + (l - aa)[:, None] * k, c), aa[:, None] + (l - aa)[:, None] * k], -1) for l, c in ((lh, 1), (lb, -1)))
    q = q + nappe(H, EXT, ref=0, U0=-H[:, 0, 2], V=X_PLAN) + nappe(B, EXT, ref=0, U0=-B[:, 0, 2], V=X_PLAN)
    # fermeture arrière : lèvres et creux concentrique à l'axe
    ce = np.stack([milieu_plan(X_PLAN, axe_prof(X_PLAN)), axe_prof(X_PLAN)], 1); ru, rb, _, _ = rayon_nez(X_PLAN); li = lambda L, s: np.stack([L[:, -1, 0], L[:, -1, 1] - s * .06, L[:, -1, 2] + .01], 1); hi, bi = li(H, 1), li(B, -1); an = lambda p: np.degrees(np.arctan2(p[:, 1] - ce[:, 0], p[:, 2] - ce[:, 1])); fu, fb = an(hi) - 5, an(bi) + 6; f = fu[:, None] + (fb - fu)[:, None] * np.linspace(0, 1, 11); r = np.minimum(ru, rb)[:, None] * 0 + np.maximum(ru, rb)[:, None] + .22
    A = np.stack([np.broadcast_to(X_PLAN[:, None], f.shape), ce[:, :1] + r * sn(f), ce[:, 1:] + r * cs(f)], -1); C = np.concatenate([H[:, -1:], hi[:, None], A, bi[:, None], B[:, -1:]], 1); q = q + nappe(C[:, :2], EXT) + nappe(C[:, 1:-1], "peinture_blanche", ref=5, V=X_PLAN) + nappe(C[:, -2:], EXT)
    # nervures : au pied (noyée dans le cône), au bout ; face arrière du nez fixe
    for i in (0, m - 1):
        q = q + bouche(np.vstack([H[i], C[i, 1:-1], B[i][::-1], *( [N[i][1:-1]] if i == 0 else [])]), EXT if i else NOIR)
    t = N[m - 1:]; q = q + echelle(t[:, 0], t[:, -1], EXT); return q


# ------------------------------------------------------------------ profondeur
X_BOUT = lambda a: 98.1 - np.clip(-363.6 - np.asarray(a, float), 0, None) * .063      # bord marginal de la corne [M]
XT0, XT1 = 11.60, 64.70                                                            # bouts du logement du tab [M]
X_PROF = lie(6.6, XT0, 17, 23, 30, 37, 44, 51, 58, XT1, 70, 76, 82, 87, X_CORNE); K0, K1 = 2, 10      # rangs du logement (après le rang d'emplanture)


def rond_bout(x, a):
    """facteur d'épaisseur du bord marginal, arrondi en demi-cercle."""
    xt = X_BOUT(a); R = np.clip(demi_plan(xt - 1.6, a) * 1.12, .05, 2.3); k = np.clip((x - (xt - R)) / R, 0, 1); return np.sqrt(np.maximum(1 - k * k, 0))


def face_prof(x, a, c):
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); m = milieu_plan(x, a); return m + c * demi_plan(x, a) * rond_bout(x, a)


def levre_tab(x, c, jeu=.06):
    """a de la lèvre de la gouverne devant le tab (c = 1 dessus, -1 dessous) : là où le creux concentrique rejoint la peau."""
    Y, Z = centre_tab(x); R = demi_plan(x, Z) + jeu; t = np.full(np.shape(x), .3)
    for _ in range(20): t = np.sqrt(np.maximum(R ** 2 - (y_plan(x, Z + t, c) - Y) ** 2, .0025))
    return Z + t


def profondeur():
    """gouverne de profondeur gauche : nez rond, faces, logement du tab, corne et bord marginal."""
    nk = 5; k1 = np.linspace(0, 1, nk + 1); k2 = np.linspace(0, 1, nk + 1); at_ = {c: levre_tab(np.r_[3.4, X_PROF], c) for c in (1, -1)}; xe = lambda a, c: np.interp(-np.asarray(a, float), [383, 386, 400.2], [3.42, 3.35, 3.05 if c > 0 else 2.05])      # emplanture en biais
    A = arc_nez(np.r_[3.4, X_PROF]); A[0, :, 0] = 3.42; HA, HR, BA, BR = [], [], [], []
    for i, x in enumerate(np.r_[3.4, X_PROF]):
        for c, V, W, t in ((1, HA, HR, A[i, 0]), (-1, BA, BR, A[i, -1])):
            at = float(at_[c][i]); af = float(bf_plan(x)); a = t[2] + (at - t[2]) * k1; b = at + (af - at) * k2; bi = i in (K0 + 0, K1 + 0)
            if i == 0: af = float(bf_plan(2.5)); b = at + (af - at) * k2; xa, xb = xe(a, c), xe(b, c); xa[0] = t[0]
            else: xa, xb = np.full(len(a), x), np.full(len(b), x)
            if bi: xb = x + BIAIS_TAB * (at - b); b = at + (float(bf_plan(xb[-1])) - at) * k2; xb = x + BIAIS_TAB * (at - b)
            p = np.stack([xa, y_plan(xa, a, c), a], 1); p[0] = t; V.append(p); w = np.stack([xb, y_plan(xb, b, c), b], 1); w[0] = p[-1]; W.append(w)
    # corne : rangs du plan de la nervure au bord marginal
    w = lie(0, .24, .46, .62, .73, .73 + .27 * sn([18, 36, 54, 70, 82, 90])); xw = lambda g, a: X_CORNE + g * (X_BOUT(a) - X_CORNE); dp = 1.6; CF, CH, CB, DH, DB = [], [], [], [], []; k0 = np.linspace(0, 1, 7)
    for i, g in enumerate(w):
        xf = X_CORNE + g * (98.1 - X_CORNE); af = -361.5 - (2.1 - math.sqrt(max(0, 2.1 ** 2 - max(0, xf - 96.0) ** 2))); a0 = af - dp; ah = float(axe_prof(xf)); ab = float(bf_plan(xw(g, float(bf_plan(97)))))
        L = {}
        for c in (1, -1):
            at = float(ligne_tab_prof(xf)) + (1 - g) * (at_[c][-1] - float(ligne_tab_prof(X_CORNE))) + g * (.5 * (at_[1][-1] + at_[-1][-1]) - float(ligne_tab_prof(X_CORNE))); a = a0 + (ah - a0) * k0; x = xw(g, a); p = np.stack([x, face_prof(x, a, c), a], 1); b = ah + (at - ah) * k1; x = xw(g, b); r = np.stack([x, face_prof(x, b, c), b], 1); d = at + (ab - at) * k2; x = xw(g, d); s = np.stack([x, face_prof(x, d, c), d], 1)
            if i == 0: j = -1 if c < 0 else 0; p[-1] = A[-1, j]; r[0] = A[-1, j]; r = (HA if c > 0 else BA)[-1]; s = (HR if c > 0 else BR)[-1]
            L[c] = (p, r, s)
        CH.append(L[1][0]); CB.append(L[-1][0]); DH.append((L[1][1], L[1][2])); DB.append((L[-1][1], L[-1][2])); pu, pb = L[1][0][0], L[-1][0][0]; ym = .5 * (pu[1] + pb[1]); hy = .5 * (pu[1] - pb[1]); e = np.array([(xw(g, a0 + dp * cs(f)) if i else X_CORNE, ym + hy * sn(f), a0 + dp * cs(f)) for f in FI]); e[0], e[-1] = pu, pb; CF.append(e)
    HA, HR, BA, BR, CF, CH, CB = (np.array(z) for z in (HA, HR, BA, BR, CF, CH, CB)); q = nappe(A, EXT, ref=7, V=A[:, 7, 0]); n0 = len(HA)
    for V, W, D, C in ((HA, HR, DH, CH), (BA, BR, DB, CB)):
        M = np.concatenate([V, np.array([d[0] for d in D[1:]])]); q = q + nappe(M, EXT, ref=0, U0=-M[:, 0, 2], V=M[..., 0]); Q = np.concatenate([W, np.array([d[1] for d in D[1:]])])
        for s in (slice(0, K0 + 1), slice(K1, len(Q))): q = q + nappe(Q[s], EXT, ref=0, U0=-Q[s][:, 0, 2], V=Q[s][..., 0])
        q = q + nappe(C, EXT, ref=6, U0=-C[:, -1, 2], V=C[..., 0])
    zh, zb = np.concatenate([HR[:, -1], np.array([d[1][-1] for d in DH[1:]])]), np.concatenate([BR[:, -1], np.array([d[1][-1] for d in DB[1:]])])
    for s in (slice(0, K0 + 1), slice(K1, len(zh))): q = q + echelle(zh[s], zb[s], EXT)      # bord de fuite
    q = q + nappe(CF, EXT, ref=7, V=CF[:, 7, 0])
    s = slice(K0, K1 + 1); x = np.r_[3.4, X_PROF][s]; Y, Z = centre_tab(x); f = [np.degrees(np.arctan2(V[s, -1, 1] - Y, V[s, -1, 2] - Z)) for V in (HA, BA)]; r = [np.hypot(V[s, -1, 1] - Y, V[s, -1, 2] - Z) for V in (HA, BA)]; k = np.linspace(0, 1, 9)[None]; f = f[0][:, None] + (f[1] - f[0])[:, None] * k; r = r[0][:, None] + (r[1] - r[0])[:, None] * k
    A2 = np.stack([np.broadcast_to(x[:, None], f.shape), Y[:, None] + r * sn(f), Z[:, None] + r * cs(f)], -1); A2[:, 0] = HA[s, -1]; A2[:, -1] = BA[s, -1]; q = q + nappe(A2, NOIR, ref=4, V=x)      # logement du tab : creux concentrique, joues
    for i, j in ((K0, 0), (K1, -1)): q = q + bouche(np.vstack([HR[i], BR[i][::-1], A2[j][1:-1][::-1]]), EXT)
    q = q + bouche(np.vstack([CF[0], CB[0][1:-1], A[-1][::-1], CH[0][1:-1][::-1]]), EXT)      # nervure de la corne
    q = q + bouche(np.vstack([A[0], BA[0][1:], BR[0][1:], HR[0][1:][::-1], HA[0][1:][::-1]]), EXT)      # bout d'emplanture
    return q


def tab_profondeur():
    """tab de profondeur : nez rond autour de son axe, à mi-épaisseur."""
    x = lie(XT0 + .13, 17, 23, 30, 37, 44, 51, 58, XT1 - .13); y, a = centre_tab(x); r = demi_plan(x, a) * .985; f = np.linspace(98, -98, 11)[None]; N = np.stack([np.broadcast_to(x[:, None], (len(x), 11)), y[:, None] + r[:, None] * sn(f), a[:, None] + r[:, None] * cs(f)], -1); q = nappe(N, EXT, ref=5, V=x); k = np.linspace(0, 1, 7); af = bf_plan(x); C = []
    for c, t in ((1, N[:, 0]), (-1, N[:, -1])):
        g = lambda b: x[:, None] + BIAIS_TAB * (t[:, 2:3] - b); b = t[:, 2:3] + (af[:, None] - t[:, 2:3]) * k; b = t[:, 2:3] + (bf_plan(g(b)[:, -1:]) - t[:, 2:3]) * k; P = np.stack([g(b), y_plan(g(b), b, c), b], -1); P[:, 0] = t; C.append(P); q = q + nappe(P, EXT, ref=0, U0=-P[:, 0, 2], V=x)
    q = q + echelle(C[0][:, -1], C[1][:, -1], EXT)
    for i in (0, -1): q = q + bouche(np.vstack([N[i], C[1][i][1:], C[0][i][1:][::-1]]), EXT)
    return q


# ================================================================== boudins de dégivrage, rubans, vis
def normales(P):
    """normales d'une grille en U, tournées vers l'extérieur du U."""
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); n /= np.linalg.norm(n, axis=2)[..., None]; return np.where((((P - P.mean(1, keepdims=True)) * n).sum(2) < 0)[..., None], -n, n)


def boudin(P, fin="degivreur", h=.06, b=.03, e=.05):
    """boudin collé en U autour d'un bord d'attaque : grille (rangs le long du bord, colonnes d'une lèvre à l'autre) -> solide à bords arrondis, base noyée."""
    N = normales(P); I = P.copy(); u = lambda v: v / np.linalg.norm(v, axis=-1)[..., None]; n, m = P.shape[:2]
    for d, s in ((0, 1), (-1, -2)): I[d] += e * u(P[s] - P[d]); I[:, d] += e * u(P[:, s] - P[:, d])
    H = [P - b * N, P + .5 * h * N, I + h * N]; i, j = np.meshgrid(np.arange(n + 4), np.arange(m + 4), indexing="ij"); k = np.minimum(np.minimum(np.minimum(i, n + 3 - i), np.minimum(j, m + 3 - j)), 2); G = np.array(H)[k, np.clip(i - 2, 0, n - 1), np.clip(j - 2, 0, m - 1)]
    return nappe(G, fin, ref=(m + 4) // 2) + echelle(G[:, 0], G[:, -1], fin) + bouche(G[0], fin) + bouche(G[-1], fin)


def ruban(L, N, l=.09, h=.007, b=.02, fin="anodise_gris", ferme=False):
    """bande mince posée le long d'une ligne L de normales N : dessus à la hauteur h, base noyée de b."""
    L, N = np.asarray(L, float), np.asarray(N, float); t = np.roll(L, -1, 0) - np.roll(L, 1, 0) if ferme else np.gradient(L, axis=0); w = np.cross(N, t); w /= np.linalg.norm(w, axis=1)[:, None]; G = np.stack([L + w * l / 2 - b * N, L + w * (l / 2 - .012) + h * N, L - w * (l / 2 - .012) + h * N, L - w * l / 2 - b * N], 1); G = np.concatenate([G, G[:, :1]], 1)
    if ferme: return nappe(np.concatenate([G, G[:1]]), fin)
    return nappe(G, fin) + bouche(G[0, :4], fin) + bouche(G[-1, :4], fin)


def vis_q(d=.50, fin="visserie", n=14, cuvette=True):
    """vis cruciforme posée sur une tôle pleine : cuvette et tête en faible relief, empreinte sombre à fleur (base ouverte, noyée dans la tôle)."""
    r = d / 2; A = np.linspace(0, 2 * np.pi, n, endpoint=False); c = np.stack([np.cos(A), np.sin(A)], 1); R = [(r, -.02), (r - .012, .018)] + ([(.74 * r, .024), (.66 * r, .010)] if cuvette else []); V = [(x * q, y * q, z) for q, z in R for x, y in c]; Fa, U, M = [], [], []
    for k in range(len(R) - 1):
        for i in range(n): j = (i + 1) % n; Fa.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)); U.append([(V[q][0], V[q][1] + (3 if k == 0 else 0)) for q in Fa[-1]]); M.append("fond_vis" if k == 2 else fin)
    z = R[-1][1] + (.004 if cuvette else .003); q = R[-1][0]; l, w = .74 * q, .17 * q; E = [(l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w), (-w, -l), (w, -l), (w, -w)]; o = (len(R) - 1) * n; e = len(V); V += [(x, y, z) for x, y in E]
    for lots, fi, idx in (([[Vector((*V[o + i][:2], 0)) for i in range(n)], [Vector((x, y, 0)) for x, y in E[::-1]]], fin, [o + i for i in range(n)] + [e + 11 - i for i in range(12)]), ([[Vector((x, y, 0)) for x, y in E]], "fond_vis", [e + i for i in range(12)])):
        for f in tessellate_polygon(lots):
            g = [idx[i] for i in f]; s = (V[g[1]][0] - V[g[0]][0]) * (V[g[2]][1] - V[g[0]][1]) - (V[g[1]][1] - V[g[0]][1]) * (V[g[2]][0] - V[g[0]][0])
            if abs(s) > 1e-12: g = g if s > 0 else g[::-1]; Fa.append(tuple(g)); U.append([V[i][:2] for i in g]); M.append(fi)
    return Piece().ajoute(np.array(V), Fa, U, M)


def semis(v, P, N, X=(0, 0, 1)):
    """répète la vis v aux points P (n, 3) de normales N ; X : direction de l'empreinte."""
    return somme([v.T(repere(tuple(p), tuple(n), tuple(X))) for p, n in zip(np.atleast_2d(P), np.broadcast_to(N, np.atleast_2d(P).shape))])


def nor_derive(y, a, cote=1):
    e = .02; n = np.stack([np.ones(np.broadcast(y, a).shape), -(x_derive(np.asarray(y) + e, a) - x_derive(np.asarray(y) - e, a)) / (2 * e), -(x_derive(y, np.asarray(a) + e) - x_derive(y, np.asarray(a) - e)) / (2 * e)], -1); n /= np.linalg.norm(n, axis=-1)[..., None]; return n * [cote, 1, 1]


def nor_plan(x, a, c):
    e = .02; n = np.stack([-(y_plan(np.asarray(x) + e, a, c) - y_plan(np.asarray(x) - e, a, c)) / (2 * e), np.ones(np.broadcast(x, a).shape), -(y_plan(x, np.asarray(a) + e, c) - y_plan(x, np.asarray(a) - e, c)) / (2 * e)], -1) * c; return n / np.linalg.norm(n, axis=-1)[..., None]


def sur_derive(y, a, d=0.0, cote=1): y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); return np.stack([x_derive(y, a), y, a], -1) * [cote, 1, 1] + d * nor_derive(y, a, cote)
def sur_plan(x, a, c, d=0.0): x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); return np.stack([x, y_plan(x, a, c), a], -1) + d * nor_plan(x, a, c)


BOUD_BAS, BOUD_HAUT = (47.2, 43.3), (96.3, 94.6)                                   # hauteurs du bord d'attaque et du bord arrière du boudin de dérive, aux deux bouts [M]


def boudin_derive():
    """boudin de la dérive, avec son filet clair (limite des chambres)."""
    r = np.array([0, .035, .09, .17, .26, .36, .46, .56, .66, .76, .86, .95, 1.0]); L = []
    for k in r:
        yl, yk = BOUD_BAS[0] + k * (BOUD_HAUT[0] - BOUD_BAS[0]), BOUD_BAS[1] + k * (BOUD_HAUT[1] - BOUD_BAS[1]); p, q = np.array([yl, float(ba_derive(yl))]), np.array([yk, float(BOUDIN_AR(yk))]); s = p + FAV[:, None] * (q - p)
        if k == 0: t = BOUT_BAS[::-1]; g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(t, axis=0), axis=1))]; g /= g[-1]; s = np.stack([np.interp(FAV, g, t[:, 0]), np.interp(FAV, g, t[:, 1])], 1)
        x = x_derive(s[:, 0], s[:, 1]); x[0] = 0; h = np.c_[x, s]; L.append(np.vstack([(h * MIR)[::-1], h[1:]]))
    # filet : parallele au bout bas, droit le long du bord arriere, parallele au bout haut
    f = lambda y: BOUDIN_AR(y) + 3.3 - .0528 * (y - 47); yb, yh = 47.6, 93.9; pb = np.array([48.45, float(ba_derive(48.45))]); ph = np.array([95.75, float(ba_derive(95.75))]); kb, kh = np.array([yb, float(f(yb))]), np.array([yh, float(f(yh))]); t = np.array([0, .012, .05, .12, .24, .42, .65, .88, 1.0]); m = np.linspace(0, 1, 13)[1:-1, None]; s = np.vstack([pb + t[:, None] * (kb - pb), kb + m * (kh - kb), (ph + t[:, None] * (kh - ph))[::-1]])
    x = x_derive(s[:, 0], s[:, 1]); n = nor_derive(s[:, 0], s[:, 1]); d = np.array([0, 1.0, 1.0626]) / math.hypot(1, 1.0626); x[[0, -1]] = 0; n[[0, -1]] = d; g = np.c_[x, s]; W = np.vstack([g, (g * MIR)[1:-1][::-1]]); M = np.vstack([n, (n * MIR)[1:-1][::-1]])
    return boudin(np.array(L)) + ruban(W + .06 * M, M, ferme=True)


def grille_boudin(xi, xe, n):
    """grille du boudin du plan : xi(j) abscisse du bout intérieur par colonne, xe du bout extérieur."""
    c = np.r_[-np.ones(9), np.ones(8)]; t = np.r_[FN, FN[::-1][1:]]; k = np.linspace(0, 1, n)[:, None]; x = xi(t)[None] * (1 - k) + xe * k; a = ba_plan(x) - C_BOUD * t; y = np.where(c > 0, y_plan(x, a, 1), y_plan(x, a, -1)); y[:, 8] = yba_plan(x[:, 8]); return np.stack([x, y, a], -1)


X_IN = lambda t: 8.3 + 1.68 * t                                                     # bout intérieur du boudin, en biais le long du congé [M]


def boudin_plan(): return boudin(grille_boudin(X_IN, X_BAG, 11))


def boudin_corne():
    """petit boudin de la corne de profondeur."""
    x = lie(X_CORNE + .03, 92, 94, 95.93); a0 = -361.5 - 1.6; pu, pb = y_plan(x, a0, 1), y_plan(x, a0, -1); f = np.linspace(82, -82, 13); return boudin(np.stack([np.broadcast_to(x[:, None], (4, 13)), (.5 * (pu + pb))[:, None] + (.5 * (pu - pb))[:, None] * sn(f), np.broadcast_to(a0 + 1.6 * cs(f), (4, 13))], -1))


def vis_boudins():
    """vis des bords arrière des boudins : 13 par face de dérive, 26 par face et par demi-plan."""
    y = np.array([43.95, 47.6, 51.4, 55.35, 59.25, 63.2, 67.1, 71.8, 76.9, 81.7, 86.5, 90.7, 94.2]); a = BOUDIN_AR(y) + .52; v = vis_q(.42, "cadmium_jaune", 12, False); D = semis(v, sur_derive(y, a, .06), nor_derive(y, a)) + semis(v, sur_derive(y, a, .06, -1), nor_derive(y, a, -1))
    x = 10.45 + 3.38 * np.arange(26); a = ba_plan(x) - C_BOUD + .36; v = vis_q(.42, "visserie", 12, False); return D, semis(v, sur_plan(x, a, 1, .06), nor_plan(x, a, 1)) + semis(v, sur_plan(x, a, -1, .06), nor_plan(x, a, -1))


# ================================================================== cône de queue
A_CONE, A_CUL = F.A_QUEUE, -403.6                                                  # fin de la peau du fuselage ; facette du feu
_tab = lambda *p: S.pchip(*np.array(sorted(p), float).T)
_CT = _tab((-363.6, 26.54), (-372, 26.08), (-384, 25.4), (-392, 24.96), (-403.6, 24.0))      # dessus, dessous, demi-largeur, hauteur du plus large, exposant du haut [M]
_CB = _tab((-363.6, 9.3), (-371.5, 10.7), (-383, 14.0), (-391.2, 16.2), (-403.6, 19.17))
_CW = _tab((-363.6, 6.11), (-372, 4.72), (-378, 3.8), (-384, 3.0), (-390, 2.3), (-396, 1.72), (-400, 1.35), (-403.6, 1.08))
_CY = _tab((-363.6, 18.0), (-372, 18.7), (-384, 19.6), (-392, 20.0), (-403.6, 20.25))
_CN = _tab((-363.6, 2.5), (-372, 2.3), (-384, 1.9), (-394, 1.5), (-403.6, 1.12))


def _coque(th, a):
    c, s = np.cos(th), np.sin(th); n = np.where(c > 0, _CN(np.maximum(a, A_CUL)), 2.0 + .5 * np.clip((a + 384) / 20, 0, 1)); yc = _CY(a); y = np.where(c > 0, yc + (_CT(a) - yc) * np.abs(c) ** (2 / n), yc - (yc - _CB(a)) * np.abs(c) ** (2 / n))
    q = np.stack([_CW(a) * np.sign(s) * np.abs(s) ** (2 / n), y, a], -1); k = np.clip((A_CONE - a) / 7.0, 0, 1); k = (k * k * (3 - 2 * k))[..., None]; return np.where(k <= 0, S.point(th, a), np.where(k < 1, (1 - k) * S.point(th, a) + k * q, q))


_TA = np.r_[np.arange(-404.0, -372, 1.0), np.arange(-372.0, -335.9, .5)]; _TT = np.linspace(0, np.pi, 241); _TP = _coque(*np.broadcast_arrays(_TT[None], np.maximum(_TA, A_CUL)[:, None])); _TP[..., 2] = _TA[:, None]      # table de la moitié gauche


def coque(th, a, d=0.0):
    """surface du fuselage arrière (a < -336), prolongée par le cône de queue mesuré ; th = 0 en haut, + à gauche ; d : hauteur au-dessus de la peau."""
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); g = np.where(th < 0, -1.0, 1.0)

    def f(th, a):
        i = np.clip(np.searchsorted(_TA, a) - 1, 0, len(_TA) - 2); u = ((a - _TA[i]) / (_TA[i + 1] - _TA[i]))[..., None]; v = np.abs(th) / _TT[1]; j = np.clip(v.astype(int), 0, len(_TT) - 2); v = (v - j)[..., None]
        return ((1 - u) * ((1 - v) * _TP[i, j] + v * _TP[i, j + 1]) + u * ((1 - v) * _TP[i + 1, j] + v * _TP[i + 1, j + 1])) * np.stack([np.where(th < 0, -1.0, 1.0), np.ones(np.shape(a)), np.ones(np.shape(a))], -1)
    P = f(th, a)
    if np.any(d):
        n = np.cross(f(th, a + .3) - f(th, a - .3), f(th + .02, a) - f(th - .02, a)); n /= np.maximum(np.linalg.norm(n, axis=-1), 1e-12)[..., None]; n = np.where(((P - np.stack([0 * a, _CY(np.clip(a, A_CUL, A_CONE)), a], -1)) * n).sum(-1)[..., None] < 0, -n, n); P = P + np.broadcast_to(np.asarray(d, float), a.shape)[..., None] * n
    return P


def nor_coque(th, a): n = coque(th, a, 1.0) - coque(th, a); return n / np.linalg.norm(n, axis=-1)[..., None]


def _section(a):
    i = int(np.clip(np.searchsorted(_TA, a) - 1, 0, len(_TA) - 2)); u = (a - _TA[i]) / (_TA[i + 1] - _TA[i]); return (1 - u) * _TP[i] + u * _TP[i + 1]


def th_y(y, a, cote=1):
    """angle du point du flanc à la hauteur y."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); return cote * np.array([np.interp(q, *(lambda s: (s[::-1, 1], _TT[::-1]))(_section(b))) for q, b in zip(y.ravel(), a.ravel())]).reshape(y.shape)


def th_x(x, a, dessous=False):
    """angle du point du dessus (ou du dessous) à l'abscisse x."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); o = []
    for q, b in zip(x.ravel(), a.ravel()): s = _section(b); m = int(np.argmax(s[:, 0])); t = np.interp(abs(q), s[m:][::-1, 0], _TT[m:][::-1]) if dessous else np.interp(abs(q), s[:m + 1, 0], _TT[:m + 1]); o.append(math.copysign(t, q))
    return np.array(o).reshape(x.shape)


def cone():
    """coque en composite, du dernier cadre du fuselage à la facette du feu."""
    a = lie(A_CONE, -364.4, -365.2, -367, -369.5, -372.5, -376, -379.5, -383, -386.5, -390, -393.5, -396.5, -399, -401, -402.5, -403.54); th = np.linspace(-np.pi, np.pi, 57); th = th - .16 * np.sin(2 * th); P = coque(th[None], a[:, None]); P[:, -1] = P[:, 0]
    f = P[-1].copy(); m = np.array([0, float(_CY(A_CUL)), 0]); r = f - m; r[:, 2] = 0; f = f - .06 * r / np.linalg.norm(r, axis=1)[:, None]; f[:, 2] = A_CUL; f[-1] = f[0]; g = P[0].copy(); r = g - [0, 18.0, 0]; r[:, 2] = 0; g = g - .04 * r / np.linalg.norm(r, axis=1)[:, None]; g[:, 2] = A_CONE - .12; g[-1] = g[0]
    q = nappe(P, EXT, ref=28, U0=np.zeros(len(a)), V=-a); return q + nappe(np.stack([P[-1], f]), EXT) + bouche(f[:-1], EXT) + nappe(np.stack([g, P[0]]), NOIR) + bouche(g[:-1], NOIR)


# ================================================================== emplanture du plan horizontal
def crete(t, c):
    """ligne où la face c du plan (1 dessus, -1 dessous) rencontre la coque, à la distance t derrière le bord d'attaque : x, y, a."""
    t = np.asarray(t, float); x = np.full(t.shape, 7.0)
    for _ in range(40): a = ba_plan(x) - t; x = .5 * x + .5 * coque(th_y(y_plan(x, a, c), a), a)[..., 0]
    a = ba_plan(x) - t; return x, y_plan(x, a, c), a


def coin(u, wf, tf, tp, hf, hp, fond=.10):
    """repères du coin entre coque et plan le long de l'emplanture. u : distance derrière le bord d'attaque, comptée < 0 dessus et > 0 dessous.
    Rend f(w, d) -> point de la coque à la distance w de l'arête et à la hauteur d ; p(w, d) -> point du plan ; C, arête ; N, fond."""
    u = np.asarray(u, float); c = np.where(u < 0, 1, -1); X = [crete(np.abs(u), k) for k in (1, -1)]; x, y, a = (np.where(c > 0, X[0][i], X[1][i]) for i in range(3)); C = np.stack([x, y, a], 1); T_ = np.gradient(C, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; Nf = nor_coque(th_y(y, a), a); D = np.cross(Nf, T_); D /= np.linalg.norm(D, axis=1)[:, None]
    ac = np.minimum(a, ba_plan(x) - 3.0); G = np.stack([x, milieu_plan(x, ac), ac], 1); D = np.where(((C - G) * D).sum(1)[:, None] < 0, -D, D)

    def f(w, d): Q = C + D * np.broadcast_to(w, u.shape)[:, None]; return coque(th_y(Q[:, 1], Q[:, 2]), Q[:, 2], d)

    def p(w, d):
        xq = x + np.broadcast_to(w, u.shape); t = np.abs(u); aq = ba_plan(xq) - t; yq = np.where(c > 0, y_plan(xq, aq, 1), y_plan(xq, aq, -1)); m = np.maximum(t, .06); am = ba_plan(xq) - m; n = np.where((c > 0)[:, None], nor_plan(xq, am, 1), nor_plan(xq, am, -1)); k = np.clip(t / .25, 0, 1)[:, None]; n = n * k + np.array([0, 0, 1.0]) * (1 - k); n /= np.linalg.norm(n, axis=1)[:, None]; return np.stack([xq, yq, aq], 1) + n * np.broadcast_to(d, u.shape)[:, None]
    return f, p, C, Nf, D


def concave(A, C, B_, n):
    """n points d'un congé (Bézier) de A vers B_, tangent aux deux faces du coin C (extrémités exclues)."""
    k = np.linspace(0, 1, n + 2)[1:-1, None, None]; return list((1 - k) ** 2 * A + 2 * k * (1 - k) * C + k ** 2 * B_)


_UC = np.r_[-12.15, -11, -9.5, -8, -6.5, -5.2, -4.1, -3.1, -2.3, -1.6, -1.05, -.62, -.32, -.12, 0, .12, .32, .62, 1.05, 1.6, 2.3, 3.1, 4.1, 5.2, 6.5, 8, 9.5, 11, 12.15]      # rangs du collet, du dessus au dessous
_u = lambda *p: (lambda T_: lambda u: np.interp(u, T_[0], T_[1]))(np.array(p, float).T)
W_BRIDE = _u((-12.15, 1.85), (-8.3, 1.95), (-4.6, 2.15), (-2, 2.05), (-1, 2.1), (0, 2.5), (.4, 2.6), (1, 2.55), (2, 2.4), (4, 2.05), (8, 1.5), (12.15, 1.25))      # largeur de la bride sur la coque [M]
W_CONGE = _u((-12.15, .8), (-8.3, .85), (-4.6, 1.05), (-1, 1.15), (0, 1.55), (.4, 1.65), (2, 1.45), (4, 1.1), (8, .62), (12.15, .42))      # départ du congé [M]
W_LEVRE = _u((-12.15, 1.2), (-10.5, 1.6), (-8.5, 2.1), (-6.5, 2.7), (-4.7, 3.2), (-3.07, 3.4), (-2, 2.8), (-1, 1.95), (-.4, 1.2), (0, .75), (.4, .95), (1, 1.35), (2, 2.0), (3.07, 2.5), (4.7, 2.5), (6.5, 2.2), (8.5, 1.75), (10.5, 1.3), (12.15, 1.0))      # lèvre sur le plan [M dessous] [E dessus]


def collet():
    """congé d'emplanture gauche : bride vissée sur la coque, congé concave, lèvre arrondie sur le plan ; il contourne le bord d'attaque."""
    u = _UC; f, p, C, Nf, D = coin(u, 0, 0, 0, 0, 0); wf, tf, wl = W_BRIDE(u), W_CONGE(u), W_LEVRE(u); A, Bp = f(tf, .055), p(wl - .32, .10); K = C + .06 * Nf; L = [f(wf, -.03), f(wf - .005, .035), f(wf - .05, .055), f(.5 * (wf + tf), .055), A] + concave(A, K, Bp, 5) + [p(wl - .08, .10), p(wl - .012, .07), p(wl, -.03), C - .12 * Nf]
    G = np.stack(L + L[:1], 1); return nappe(G, EXT, ref=4) + bouche(G[0, :-1], EXT) + bouche(G[-1, :-1], EXT)


def conge_cone(s):
    """congé du cône contre le plan, derrière le collet (s = -1 dessus, 1 dessous) ; plus étroit derrière la lèvre du plan pour laisser passer la gouverne."""
    u = np.r_[12.22, 13.2, 14.5, 16.2, 18.2, 20.3, 22.4, 24.4, 26.3, 28, 29.1, 29.9, 30.6, 31.8, 33.0]; f, p, C, Nf, D = coin(s * u, 0, 0, 0, 0, 0); tf = np.interp(u, [12.2, 14, 19, 25, 28, 33], [.5, .42, .38, .8, .95, .9] if s > 0 else [.8, .7, .6, .75, .8, .75]); tp = np.interp(u, [12.2, 14, 27, 29.1, 30.2, 33], [1.0, 1.0, .85, .62, .30, .30]); A, Bp = f(tf, .02), p(tp - .10, .035); L = [f(tf + .25, -.03), f(tf + .12, .002), A] + concave(A, C + .05 * Nf, Bp, 4) + [p(tp, .02), p(tp + .012, -.05), C - .12 * Nf]
    G = np.stack(L + L[:1], 1); return nappe(G, EXT, ref=2) + bouche(G[0, :-1], EXT) + bouche(G[-1, :-1], EXT)


def fente_cone(s):
    """fente en croissant entre le cône et le plan, garnie de caoutchouc noir : au ras de la coque, sous le congé."""
    u = np.r_[13.1, 13.5, 14.3, 15.6, 17.2, 19, 20.8, 22.4, 23.8, 24.7, 25.2]; f, p, C, Nf, D = coin(s * u, 0, 0, 0, 0, 0); tf = np.interp(u, [12.2, 14, 19, 25, 28, 33], [.5, .42, .38, .8, .95, .9] if s > 0 else [.8, .7, .6, .75, .8, .75]) - .06; k = (u - u[0]) / (u[-1] - u[0]); w = .68 * np.sqrt(np.maximum(1 - np.abs(2 * k ** .92 - 1) ** 2.4, 0)) + .012; h = .075 * np.minimum(w / .3, 1)
    L = [f(tf, -.04), f(tf, .02 + h * .4), f(tf + .25 * w, .025 + h), f(tf + .75 * w, .025 + h), f(tf + w, .012), f(tf + w, -.04)]; G = np.stack(L + L[:1], 1); return nappe(G, "joint_caoutchouc", ref=2) + bouche(G[0, :-1], "joint_caoutchouc") + bouche(G[-1, :-1], "joint_caoutchouc")


# ================================================================== pied de dérive, tablier sous la direction
def pied_derive(a):
    """rencontre du flanc de la dérive et du toit : x, y."""
    a = np.asarray(a, float); y = np.full(a.shape, 29.0)
    for _ in range(12): x = x_derive(y, a); y = S.toit(x, a)[:, 1]
    return x, y


def joint_pied():
    """joint noir au pied de la dérive, à gauche."""
    a = np.linspace(-302.6, -343.6, 15); x, y = pied_derive(a); h = np.interp(-a, [302.6, 306, 335, 343.6], [.18, .46, .42, .22]); F1, F2, F3 = sur_derive(y + h, a, -.03), sur_derive(y + h - .02, a, .035), sur_derive(y + .35 * h, a, .10); R1, R2 = S.toit(x + .12 + .45 * h, a, .03), S.toit(x + .14 + .45 * h, a, -.03); G = np.stack([F1, F2, F3, R1, R2, F1], 1); return nappe(G, "joint_noir", ref=2) + bouche(G[0, :-1], "joint_noir") + bouche(G[-1, :-1], "joint_noir")


Y_TAB = lambda a: 28.5 + (np.asarray(a, float) + 345.5) * .0633                      # dessus du tablier [M]


def tablier():
    """tablier en relief sous la gouverne de direction : flancs droits, coins vifs, talon étroit qui dépasse derrière le tab."""
    a = lie(-344.95, -345.02, -348, -352, -356, -360, -364, -366.2, -367.9, -369.5, -371.5, -371.6); w = np.interp(-a, [345, 350, 356, 362, 366.2, 367.9, 371.6], [2.2, 2.1, 1.92, 1.72, 1.6, 1.02, 1.0]); y = Y_TAB(a); e = np.where((a > -345) | (a < -371.55), .07, 0); P = []
    for a_, w_, y_, e_ in zip(a, w, y, e):
        b = w_ + .16; yb = float(coque(th_x(b, a_), a_)[1]) - .12; g = np.array([(b, yb), (w_ + .03, y_ - .10 - e_), (w_ - .02 - e_ * .5, y_ - .02 - e_), (w_ - .11 - e_, y_ - e_), (w_ * .5, y_ + .02 - e_), (0, y_ + .03 - e_)]); P.append(np.array([(x, y2, a_) for x, y2 in g] + [(-x, y2, a_) for x, y2 in g[:-1][::-1]]))
    P = np.array(P); return nappe(P, EXT, ref=5, V=-P[:, 0, 2]) + echelle(P[:, 0], P[:, -1], NOIR) + bouche(P[0], EXT) + bouche(P[-1], EXT)


# ================================================================== feu de queue
def feu():
    """feu arrière blanc : bague de métal, plaquettes de diodes à secteurs jaunes, glace bombée."""
    M = repere((0, 20.25, A_CUL), (0, 0, -1), (0, 1, 0)); b = revolution([(-.05, 1.025), (.05, 1.025), (.10, .985), (.115, .93), (.10, .86), (.03, .80), (-.05, .80)], 40, "alu_brosse", ferme=True) + revolution([(-.045, 0), (.004, 0), (.004, .84), (-.045, .84)], 32, "noir_satin")
    q = b
    for s in (1, -1): q = q + boite(.30, 1.02, .05, "noir_satin", .015).T(tra(0, 0, .0) @ tra(s * .02, 0, 0) @ tra(-s * .02, 0, .025)) if s > 0 else q
    for s in (1, -1):
        q = q + boite(.20, .92, .05, "phare_diode", .012).T(tra(s * .44, 0, .03))
        for k in (-1, 0, 1): q = q + boite(.13, .20, .04, "phare_diode", .012).T(tra(s * .44, k * .29, .065))
    q = q + boite(.52, .13, .05, "phare_diode", .012).T(tra(0, 0, .055))
    for s in (1, -1): q = q + boite(.44, .28, .06, "noir_brillant", .015).T(tra(0, s * .36, .035))
    d = np.linspace(0, 1, 9); v = [(.17 + .16 * math.sqrt(1 - (r * .98) ** 2), .795 * r) for r in d]; g = revolution([(z, r) for z, r in v] + [(.03, .795), (.03, .74)] + [(z - .035, .74 * r) for (z, _), r in list(zip(v, d))[::-1]], 40, "verre_feu")
    return q.T(M), g.T(M)


# ================================================================== quilles ventrales
def quille():
    """quille gauche : plaque inclinée ; contour (y, a) du pied et du bas [M]."""
    ha, hr, ba, br = np.array([5.9, -14.6, -274.4]), np.array([6.6, 1.2, -331.2]), np.array([8.2, -22.1, -278.4]), np.array([8.2, -8.2, -326.9]); k = np.linspace(0, 1, 14)[:, None]; H, B = ha + (hr - ha) * k, ba + (br - ba) * k; n = np.array([.974, .22, .05]); e = .16; q = Piece()
    return nappe(np.stack([H + e * n, B + e * n], 1), EXT) + nappe(np.stack([H - e * n, B - e * n], 1), EXT) + echelle(H + e * n, H - e * n, EXT) + echelle(B + e * n, B - e * n, EXT) + nappe(np.stack([np.stack([H[0] + e * n, H[0] - e * n]), np.stack([B[0] + e * n, B[0] - e * n])]), EXT) + nappe(np.stack([np.stack([H[-1] + e * n, H[-1] - e * n]), np.stack([B[-1] + e * n, B[-1] - e * n])]), EXT)


def pieces():
    _DEC[0] = 0; L = []; M = np.diag([-1.0, 1, 1, 1]); d = lambda p, nom, os_, lib, ref, ecl, **k: L.append(dict(p=p, nom=nom, os_=os_, libelle=lib, ref=ref, eclate=ecl, atlas=k.pop("atlas", "Q"), **k))
    d(derive(), "QUEUE_DERIVE", "FUSELAGE", "Dérive : partie fixe, avec le creux où tourne le nez de la gouverne de direction", "[M] [R]", (0, 12, 0), niv=5)
    d(boudin_derive(), "QUEUE_BOUDIN_DERIVE", "FUSELAGE", "Boudin de dégivrage de la dérive : il gonfle pour casser la glace", "[M] relief .06 [R]", (0, 14, 10), niv=5)
    d(saumon(), "QUEUE_SAUMON", "FUSELAGE", "Saumon de dérive, devant la corne de la direction", "[M] [P]", (0, 20, 4), niv=5)
    d(arete_dorsale(), "QUEUE_ARETE_DORSALE", "FUSELAGE", "Arête dorsale : raccorde le toit au bord d'attaque de la dérive", "[M] [P]", (0, 10, 12), niv=5)
    d(direction(), "QUEUE_DIRECTION_GOUVERNE", "QUEUE_DIRECTION", "Gouverne de direction, avec sa corne d'équilibrage en haut", "[M] [R]", (0, 12, -20), niv=5)
    d(tab_direction(), "QUEUE_TAB_DIRECTION", "QUEUE_TAB_DIR", "Tab de direction : compense l'effort au palonnier", "[M] [P]", (0, 12, -28), niv=5)
    g = plan_fixe(); d(g, "QUEUE_PLAN_G", "FUSELAGE", "Plan horizontal gauche, partie fixe", "[M] [R]", (24, 2, 0), niv=5); d(g.T(M), "QUEUE_PLAN_D", "FUSELAGE", "Plan horizontal droit, partie fixe", "[M] [R]", (-24, 2, 0), niv=5)
    g = boudin_plan(); d(g, "QUEUE_BOUDIN_PLAN_G", "FUSELAGE", "Boudin de dégivrage du plan horizontal gauche", "[M] [R]", (24, 2, 10), niv=5); d(g.T(M), "QUEUE_BOUDIN_PLAN_D", "FUSELAGE", "Boudin de dégivrage du plan horizontal droit", "[M] [R]", (-24, 2, 10), niv=5)
    g = boudin_corne(); d(g, "QUEUE_BOUDIN_CORNE_G", "QUEUE_PROFONDEUR_G", "Petit boudin de dégivrage de la corne de profondeur gauche", "[M]", (28, 2, -10), niv=5); d(g.T(M), "QUEUE_BOUDIN_CORNE_D", "QUEUE_PROFONDEUR_D", "Petit boudin de dégivrage de la corne de profondeur droite", "[M]", (-28, 2, -10), niv=5)
    vd, vp = vis_boudins(); d(vd + vp + vp.T(M), "QUEUE_VIS_BOUDINS", "FUSELAGE", "Vis cruciformes du bord arrière des boudins de dégivrage", "[P] 13 par face de dérive, 26 par face de plan ; ouvert : base noyée dans la peau", (0, 6, 6), niv=1, ouvert=1)
    g = profondeur(); d(g, "QUEUE_PROFONDEUR_GAUCHE", "QUEUE_PROFONDEUR_G", "Gouverne de profondeur gauche, avec sa corne d'équilibrage", "[M] [R]", (24, 2, -16), niv=5); d(g.T(M), "QUEUE_PROFONDEUR_DROITE", "QUEUE_PROFONDEUR_D", "Gouverne de profondeur droite, avec sa corne d'équilibrage", "[M] [R]", (-24, 2, -16), niv=5)
    g = tab_profondeur(); d(g, "QUEUE_TAB_GAUCHE", "QUEUE_TAB_PROF_G", "Tab de profondeur gauche", "[M] [E] charnière", (24, 2, -24), niv=5); d(g.T(M), "QUEUE_TAB_DROITE", "QUEUE_TAB_PROF_D", "Tab de profondeur droit", "[M] [E] charnière", (-24, 2, -24), niv=5)
    q = conge_cone(1) + conge_cone(-1); d(cone() + q + q.T(M), "QUEUE_CONE", "FUSELAGE", "Cône de queue en composite, derrière le dernier cadre du fuselage", "[M]", (0, 0, -26), niv=5)
    g = collet(); d(g, "QUEUE_CONGE_G", "FUSELAGE", "Congé d'emplanture gauche : carénage vissé entre le fuselage et le plan horizontal", "[M] [P]", (14, 0, 6), niv=5); d(g.T(M), "QUEUE_CONGE_D", "FUSELAGE", "Congé d'emplanture droit : carénage vissé entre le fuselage et le plan horizontal", "[M] [P]", (-14, 0, 6), niv=5)
    q = fente_cone(1) + fente_cone(-1) + joint_pied(); d(q + q.T(M), "QUEUE_JOINTS", "FUSELAGE", "Joints en caoutchouc noir : pied de dérive et fentes du cône contre le plan", "[M] [P]", (0, 4, -6), niv=5)
    d(tablier(), "QUEUE_TABLIER", "FUSELAGE", "Tablier sous la gouverne de direction, avec son talon étroit", "[M] hauteurs [E] largeur", (0, 8, -8), niv=5)
    q, g = feu(); d(q, "QUEUE_FEU", "FUSELAGE", "Feu arrière blanc : bague de métal et diodes", "[P] [R] Ø 52 mm", (0, 0, -29), niv=5); d(g, "QUEUE_FEU_VERRE", "FUSELAGE", "Glace du feu arrière", "[P] [R] Ø 40 mm", (0, 0, -30), niv=5, atlas="V")
    g = quille(); d(g, "QUEUE_QUILLE_G", "FUSELAGE", "Quille ventrale gauche", "[M] [R]", (8, -14, 0), niv=5); d(g.T(M), "QUEUE_QUILLE_D", "FUSELAGE", "Quille ventrale droite", "[M] [R]", (-8, -14, 0), niv=5)
    return L
