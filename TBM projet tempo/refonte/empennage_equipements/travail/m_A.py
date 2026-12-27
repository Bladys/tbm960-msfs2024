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
from mathutils.bvhtree import BVHTree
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


def tresse(P, UV, R, fin, avant=None, bande=None):
    """grille de points (n, m, 3) dont chaque colonne j ne garde que ses rangs R[j] : deux colonnes de pas différents sont reliées par des triangles, sans sommet orphelin.
    avant : (points, UV) d'une ligne d'un autre pas, cousue au premier rang ; bande : (rang, rang suivant, finition) d'un trait dans la surface."""
    n, m = P.shape[:2]; X = P.reshape(-1, 3); D = dec(); W = (UV + D).reshape(-1, 2); Fa = []
    for j in range(m - 1):
        A, B = [i * m + j for i in R[j]], [i * m + j + 1 for i in R[j + 1]]; i = k = 0
        while i < len(A) - 1 or k < len(B) - 1:
            a, b = i < len(A) - 1, k < len(B) - 1
            if a and b and A[i] + 1 == B[k] and A[i + 1] + 1 == B[k + 1]: f = (A[i], A[i + 1], B[k + 1], B[k]); i += 1; k += 1
            elif a and (not b or np.linalg.norm(X[A[i + 1]] - X[B[k]]) < np.linalg.norm(X[A[i]] - X[B[k + 1]])): f = (A[i], A[i + 1], B[k]); i += 1
            else: f = (A[i], B[k + 1], B[k]); k += 1
            if np.linalg.norm(np.cross(X[f[1]] - X[f[0]], X[f[2]] - X[f[0]])) > 1e-9 or len(f) == 4: Fa.append(f)
    Mt = [bande[2] if bande and all(v // m in bande[:2] for v in f) else fin for f in Fa]
    if avant is not None:
        A, B = [len(X) + i for i in range(len(avant[0]))], [int(R[j][0]) * m + j for j in range(m)]; X, W = np.vstack([X, avant[0]]), np.vstack([W, avant[1] + D]); i = k = 0
        while i < len(A) - 1 or k < len(B) - 1:
            if k == len(B) - 1 or (i < len(A) - 1 and np.linalg.norm(X[A[i + 1]] - X[B[k]]) < np.linalg.norm(X[A[i]] - X[B[k + 1]])): Fa.append((A[i], B[k], A[i + 1])); i += 1
            else: Fa.append((A[i], B[k], B[k + 1])); k += 1
        Mt += [fin] * (len(Fa) - len(Mt))
    u = np.unique(np.concatenate([np.array(f) for f in Fa])); r = {int(v): i for i, v in enumerate(u)}; return Piece().ajoute(X[u], [tuple(r[int(v)] for v in f) for f in Fa], [[W[v] for v in f] for f in Fa], Mt)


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
BOUT_BAS = np.array([(43.3, -314.2), (45.25, .5 * (-314.2 + float(ba_derive(47.2)))), (47.2, float(ba_derive(47.2)))])      # bout inférieur du boudin (y, a), droit [M N14NX]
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
    return [(30.5, 28.2), (32.4, 29.3), (34.5, 30.4), (37.0, 33.6), (40.0, 37.2), (43.3, 41.0), (45.6, 43.6), (47.2, 45.8), (49.4, 48.2), (55.5, 55.2), (68.0, 68.0), (81.0, 81.0), (93.7, 93.7)]


def depart(y):
    """bord avant de la dérive : joint dorsal, bout du boudin, puis bord d'attaque. Rend a."""
    return np.where(y <= 43.3, A_JD(y), np.where(y < 47.2, np.interp(y, BOUT_BAS[:, 0], BOUT_BAS[:, 1]), ba_derive(y)))


FAV = np.array([0, .006, .026, .06, .11, .18, .29, .44, .61, .8, 1.0])             # colonnes du bord d'attaque au bord arrière du boudin


Y_JS = lambda a: np.interp(-np.asarray(a, float), [365.3, 366.25, 368.62], [95.6, 94.88, 94.71])      # joint du saumon, en ligne brisée [M N14NX]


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
    b = L[0].copy(); b[:, 2] += .6 - 1.5 * (b[:, 2] - b[0, 2]) / (b[-1, 2] - b[0, 2]); b[:, 1] = Y_TOIT3(b[:, 2]) - .55; b[:, 0] = x_derive(b[:, 1], b[:, 2]); L.insert(0, b); H.insert(0, b[-1, 1])      # rang noyé sous la peau
    h = L[-1].copy(); n = len(h); y0 = 95.6; a0 = float(ba_derive(y0)); ab = float(BOUDIN_AR(y0)); a = np.r_[a0 + (ab - a0) * FAV, -365.3, -366.25, -368.62, np.linspace(-369.0, -384.9, 6)]; y = np.where(a > -368.7, Y_JS(a), 95.08 - (-369.0 - a) * .030); h = np.c_[x_derive(y, a), y, a]; h[0, 0] = 0; L.append(h); H.append(h[-1, 1])
    P = np.array(L); q = paire(P, EXT, ref=12, U0=-P[:, 12, 2], V=P[:, :, 1])
    # lèvres et creux : anneau de treize points par rang, de la lèvre gauche à la lèvre droite
    A = []; fi = np.linspace(46, -46, 9)
    for p in P:                                                                     # sous 28 : le fond du creux, plat, juste au-dessus de la peau du toit
        x, y, a = p[-1]; h = max(y, 28.0); rn, _ = nez_dir(h); c = float(axe_dir(h)); A.append([(x, y, a), (x - .06, y, a + .01)] + [((rn + JEU_NEZ) * sn(f), h, c + OBL * (rn + JEU_NEZ) * cs(f)) for f in fi] + [(-(x - .06), y, a + .01), (-x, y, a)])      # la levre suit son rang : relevee avec le fond, elle vrillait la peau du pied
    A = np.array(A); q = q + nappe(A[:, :2], EXT) + nappe(A[:, 1:-1], NOIR, ref=5, V=A[:, 0, 1]) + nappe(A[:, -2:], EXT)
    m = [i for i, y in enumerate(P[:, 0, 1]) if i <= 8]; q = q + echelle(P[m, 0], P[m, 0] * MIR, NOIR)      # cloison avant, contre l'arête dorsale
    q = q + echelle(P[0], P[0] * MIR, NOIR) + bouche(A[0], NOIR)                    # dessous, noyé
    t = P[-1]; q = q + echelle(t[:-1], t[:-1] * MIR, EXT) + bouche(np.vstack([t[-2:-1], A[-1], t[-2:-1] * MIR]), EXT)
    return q


def saumon():
    """saumon de dérive, devant la corne : dessus arrondi, face arrière noire en retrait."""
    h = lie(0, .18, .36, .54, .70, .853, .853 + .147 * sn([12, 24, 36, 48, 60, 71, 81, 90])); y0, y1 = 95.64, float(Y_JS(-368.8)) + .04; a0, a1 = float(ba_derive(y0)), float(A_SAUMON(y1)); a = np.r_[a0 + (-365.3 - a0) * np.array([0, .018, .07, .16, .29, .47, .72, 1.0]), -366.25, -367.5, a1]; t = (a - a0) / (a1 - a0)
    B = np.stack([Y_JS(a) + .04, a], 1); at = -368.35 + (-374.05 + 368.35) * t ** .8; H = np.stack([Y_SOMMET(at), at], 1); yl = y0 + (102.45 - y0) * h; Lg = np.stack([yl, ba_derive(yl)], 1); yr = y1 + (float(Y_SOMMET(-374.05)) - y1) * h; R = np.stack([yr, A_SAUMON(yr)], 1); R[-1] = H[-1]
    u, w = t[None, :, None], h[:, None, None]; Q = (1 - w) * B[None] + w * H[None] + (1 - u) * Lg[:, None] + u * R[:, None] - ((1 - u) * (1 - w) * B[0] + u * (1 - w) * B[-1] + (1 - u) * w * H[0] + u * w * H[-1])
    k = np.clip(h / .54, 0, 1)[:, None]; k = k * k * (3 - 2 * k); X = x_haut(Q[..., 0], Q[..., 1]) * k + x_derive(Q[..., 0], Q[..., 1]) * (1 - k); X[1:-1, 1:] = np.maximum(X[1:-1, 1:], .012);      # à sa base le saumon suit le nez de la dérive : le boudin reste en relief
    X[:, 0] = 0; X[-1] = 0; P = np.concatenate([X[..., None], Q], -1); q = paire(P, EXT, ref=len(t) - 1, U0=-P[:, -1, 2], V=P[:, :, 1])
    e = P[:, -1]; g = np.vstack([e, [[-e[-2, 0], e[-2, 1], e[-2, 2]]]]); g = np.vstack([g[:1] - (g[1:2] - g[:1]), g]); g = (g[2:] - g[:-2])[:, :2]; g /= np.linalg.norm(g, axis=1)[:, None]; i = e.copy(); i[:, 0] -= .07 * g[:, 1]; i[:, 1] += .07 * g[:, 0]; i[-1, 0] = 0; i[0, 1] = y1 + .07; i[:, 2] = A_SAUMON(i[:, 1]); f = i.copy(); f[:, 2] += .22
    q = q + paire(np.stack([e, i]), EXT) + paire(np.stack([i, f]), NOIR) + echelle(f, f * MIR, NOIR)
    q = q + nappe(np.stack([np.stack([e[0], i[0]]), np.stack([e[0], i[0]]) * MIR]), EXT) + nappe(np.stack([np.stack([i[0], f[0]]), np.stack([i[0], f[0]]) * MIR]), NOIR)
    return q + echelle(P[0], P[0] * MIR, NOIR)


# ------------------------------------------------------------------ arête dorsale
_BA_DOR = S.pchip(*np.array([(47.2, float(ba_derive(47.2))), (45.0, -307.0), (43.3, -304.0), (41.7, -300.0), (40.4, -296.0), (39.3, -292.0), (37.8, -284.0), (36.75, -276.0), (36.0, -268.0), (35.55, -262.0), (35.1, -256.4), (34.45, -249.0), (33.75, -243.8), (33.33, -242.4)])[:, ::-1].T)      # bord supérieur (a -> y) [M]
_PIED_DOR = S.pchip([-302.1, -299, -286.5, -274, -261, -255, -248, -243.8, -242.4], [3.0, 2.9, 2.6, 2.3, 1.95, 1.7, 1.15, .45, 0.0])      # demi-largeur au toit [M]
_R_DOR = S.pchip([-310, -300, -285, -270, -242], [.83, .62, .42, .32, .25])        # rayon du bord supérieur [E]


def arete_dorsale():
    ap = lie(-242.4, -242.9, -243.8, -245.6, -248, -251, -254.5, -258.5, -263, -268, -273, -278, -282.5, -286.5, -290.2, -293.6, -296.6, -299.2, -301.4, -303.3, -305.0, -306.5, -308.1, float(ba_derive(47.2))); k = lie(np.arange(17), np.arange(17, 22, .5), 22, 22.35, 22.65, 22.85, 23); ap = S.pchip(np.arange(24.0), ap)(k); n = len(ap); yp = _BA_DOR(ap); pe = -(_BA_DOR(ap + .3) - _BA_DOR(ap - .3)) / .6      # montée vers l'arrière
    j = 17; aq = np.where(np.arange(n) <= j, ap - pe * (yp - Y_TOIT3(ap)) * .95, 0.0); aq[:j + 1] = ap[0] + (aq[:j + 1] - ap[0]) * (-302.1 - ap[0]) / (aq[j] - ap[0]); xq = np.where(np.arange(n) <= j, _PIED_DOR(aq), 0.0); yq = np.zeros(n); yq[:j + 1] = S.toit(xq[:j + 1], aq[:j + 1])[:, 1]; yq[j] = 30.5
    yq[j:] = S.pchip(np.arange(7.0), np.array([30.5, 33.8, 37.2, 40.4, 43.3, 45.6, 47.2]))(k[j:] - 17); aq[j + 1:] = depart(yq[j + 1:]); xq[j:] = x_derive(yq[j:], aq[j:]); xq[-1] = 0
    t = np.array([0, .012, .05, .11, .20, .32, .48, .66, .84, 1.0]); Q0, Q1 = np.stack([yp, ap], 1), np.stack([yq, aq], 1); G = Q0[:, None] + (Q1 - Q0)[:, None] * t[None, :, None]; d = Q1 - Q0; l = np.linalg.norm(d, axis=1); tg = np.stack([pe, -np.ones(n)], 1); tg /= np.linalg.norm(tg, axis=1)[:, None]; si = np.abs(d[:, 0] * tg[:, 1] - d[:, 1] * tg[:, 0]) / np.maximum(l, 1e-9)
    A = np.minimum(2 * _R_DOR(ap) * si * l, 1.72 * xq ** 2); X = np.sqrt(np.maximum(A[:, None] * t + (xq ** 2 - A)[:, None] * t ** 2, 0)); X[:, 0] = 0; X[0] = 0; X[-1] = 0; P = np.concatenate([X[..., None], G], -1)
    b = P[:, -1].copy(); m = np.arange(n) < j; pt = (P[:, -1] - P[:, -2]); b[m, 1] -= .5; b[m, 0] += np.where(xq[m] > .3, .06, 0); b[j] = (3.03, 29.85, -301.45); b[j + 1:] = P[j + 1:, -1]; P = np.concatenate([P, b[:, None]], 1)      # jupe noyée sous la peau
    q = paire(P, EXT, ref=9, U0=-P[:, 9, 2], V=P[:, :, 1]); r = P[j:, -1]; return q + echelle(r, r * MIR, NOIR) + echelle(P[:j + 1, -1], P[:j + 1, -1] * MIR, NOIR)


# ================================================================== direction
Y_CORNE = lambda a: 95.47 + (np.maximum(np.asarray(a, float), -385) + 369.65) * .0326      # dessous de la corne [M]
A_CORNE = lambda y: A_SAUMON(y) - .42                                               # bord avant de la corne : fente de .42 [M]
Y_BAS_DIR = lambda a: 28.75 + (np.asarray(a, float) + 343.3) * np.where(np.asarray(a, float) > -343.3, .578, .0517)      # bas : biseau puis bord inférieur [M]
RANGS_DIR = [(0, 0), (.3, 35.5), (.6, 37.6), (.85, 40.2), (1, 43.4), (1, 47.0), (1, 50.0), (1, 52.16, -357.35, 99, .6764), (1, 52.91, -357.85, 99, .6764), (1, 55.80), (1, 66), (1, 87.30, -393.55, 2.4), (1, 87.36, -393.55, 2.4), (1, 91.6), (1, 92.80, -385.2, 99, .6764)]      # (poids, hauteur) des rangs sous la corne ; un troisième nombre : rang en biais devant ce a, bord d'une encoche de charnière (à mi-hauteur, et sous la corne), d'équerre avec l'axe : .90 in de large [M N14NX] ; à 87,3 : la marche du bord de fuite, plus épais sur la coiffe du haut, au joint [M N2PD]
K_ENC, K_TAB = 7, 9                                                                # rangs du bas de l'encoche du milieu et du haut du tab
FI = np.linspace(90, -90, 15); FD = np.r_[90, 77, 76.5, 64, 51, 38.5, 25.5, 12.5]; FD = np.r_[FD, 0, -FD[::-1]]      # FD : nez de la direction, où la tôle du flanc recouvre celle du nez (marche de .035 à 77°) [M N14NX]


def rang_dir(w, Y, a1=None, m=99.0, p=.6): return (lambda a: Y_BAS_DIR(a) * (1 - w) + w * Y) if a1 is None else (lambda a: Y + p * np.clip(np.asarray(a, float) - a1, 0, m))


def fixe(fa, fy, n=14):
    """a = fa(y) avec y = fy(a), par itérations."""
    y = fy(np.asarray(-365.0));
    for _ in range(n): a = fa(y); y = fy(a)
    return a, y


def anneau_dir(fy, FI=FD):
    """nez rond de la direction dans le rang fy(a) : points de gauche à droite."""
    P = []
    for f in FI:
        a = float(axe_dir(60)); y = float(fy(a))
        for _ in range(16):
            r, w = nez_dir(y); r = r - (.035 if abs(f) < 76.8 and FI is FD else 0); g = f + (w if f > 0 else -w) * abs(f) / 90; a = float(axe_dir(y) + OBL * r * cs(g)); y = float(fy(a))
        P.append((float(r * sn(g)), y, a))
    return np.array(P)


def direction():
    """gouverne de direction : nez rond, flancs, corne devant l'axe, logement du tab, dessous creux."""
    fr = [rang_dir(*r) for r in RANGS_DIR] + [Y_CORNE]; N = [anneau_dir(f) for f in fr[:-1]] + [anneau_dir(fr[-1], FI)]; nr = len(fr); fond = lambda y: float(np.interp(y, [55, 92.9], [.08, .19])); k2 = np.array([.25, .5, .73, .89, 1])      # fond : distance du fond des encoches derrière le nez [M N14NX]
    def flanc_(fy, a0, a1, k, X=x_derive):
        a = a0 + (a1 - a0) * k; y = fy(a); return np.stack([X(y, a), y, a], -1)
    AV, AR = [], []
    for i, f in enumerate(fr):
        t = N[i][0]; at, _ = fixe(ligne_tab_dir, f); af, _ = fixe(bf_derive, f); c = fond(t[1]); c += (N[0][0][2] + 343.3 - c) * max(0, 1 - i / 5); k1 = np.r_[c / (t[2] - float(at)), np.linspace(0, 1, 6)[1:]]      # tout en bas, un sommet au coin vif du bord, a -343.3 [M N14NX]
        AV.append(np.vstack([t, flanc_(f, t[2], float(at), k1)])); AR.append(np.vstack([AV[-1][-1:], flanc_(f, float(at), float(af), k2)]))
    # rangs de la corne, du dessous au sommet
    h = lie(0, .18, .36, .54, .70, .853, .853 + .147 * sn([12, 24, 36, 48, 60, 71, 81, 90])); hc = [(lambda g: (lambda a: Y_CORNE(a) + g * (Y_SOMMET(a) - Y_CORNE(a))))(g) for g in h]; CA, CF, CH, CT = [], [], [], []; k0 = np.linspace(0, 1, 8)
    for i, f in enumerate(hc):
        ac, _ = fixe(A_CORNE, f); ac = float(ac); d = .95 * float(x_haut(f(ac - 1.2), ac - 1.2)) + .05; th = N[-1][0][2] if i == 0 else None
        if i: r_, w_ = nez_dir(float(f(np.array(-386.0)))); th = float(axe_dir(f(np.array(-386.0))) - OBL * r_ * sn(w_))
        at, _ = fixe(ligne_tab_dir, f); af, _ = fixe(bf_derive, f); s = flanc_(f, ac - d, th, k0, x_haut); CH.append(s); b = s[0]; e = np.array([(b[0] * sn(g), f(ac - d + d * cs(g)), ac - d + d * cs(g)) for g in FI]); e[0] = b; e[-1] = b * MIR; CF.append(e)
        k1 = np.r_[fond(95) / (th - float(at)), np.linspace(0, 1, 6)[1:]]; CA.append(np.vstack([s[-1:], flanc_(f, th, float(at), k1, x_haut)])); CT.append(np.vstack([CA[-1][-1:], flanc_(f, float(at), float(af), k2, x_haut)]))
    CA[0], CT[0] = AV[-1], AR[-1]; CH[0][-1] = AV[-1][0]
    AV, AR, CA, CF, CH, CT = (np.array(z) for z in (AV, AR, CA, CF, CH, CT)); e = K_ENC + 1; h = nr - 1; q = somme([nappe(z, EXT, ref=8, V=z[:, 0, 1]) for z in (np.array(N[:e]), np.array(N[e:h]))])      # h : dessous de la corne ; le nez s'arrête avant, encoche du haut
    M = np.concatenate([AV, CA[1:]])
    for m in (M[:e], M[e:h], M[h:], M[e - 1:e + 1, 1:], M[h - 1:h + 1, 1:]): q = q + paire(m, EXT, ref=0, U0=-m[:, 0, 2], V=m[:, :, 1])
    for i in (e - 1, e, h - 1, h): q = q + bouche(np.vstack([AV[i][1:2], N[i], AV[i][1:2] * MIR]), NOIR)      # encoches de charnière : joues et fond
    for i in (e, h): q = q + echelle(AV[i - 1:i + 1, 1], AV[i - 1:i + 1, 1] * MIR, NOIR)
    c, z = AV[h, 1], AV[h - 1, 1]; y, a = np.array([Y_CORNE(-385.0) + .01, 94.86, 94.71, 94.55, 94.41, c[1] + .01]), np.array([-385.02, -385.24, -385.47, -385.72, 0, c[2] - .01]); a[4] = c[2] + (z[2] - c[2]) * (c[1] - 94.41) / (c[1] - z[1]) - .01      # coin du haut de l'encoche de la corne : coupé en biais, un peu rond [M N14NX]
    G = np.stack([x_haut(y, a) - [.003, 0, 0, 0, .003, .003], y, a], 1); q = q + echelle(G[:5], G[:5] * MIR, NOIR) + echelle(G[[4, 5, 0]], G[[4, 5, 0]] * MIR, NOIR) + bouche(G, EXT) + bouche(G * MIR, EXT)
    M2 = np.concatenate([AR[K_TAB:], CT[1:]]); q = q + paire(M2, EXT, ref=0, U0=-M2[:, 0, 2], V=M2[:, :, 1])      # flancs, avant et arrière de la ligne du tab
    q = q + paire(CH, EXT, ref=7, U0=-CH[:, -1, 2], V=CH[:, :, 1]) + nappe(CF, EXT, ref=7, V=CF[:, 7, 1]); z = M2[:, -1]; q = q + echelle(z, z * MIR, EXT)      # corne, bord de fuite
    D = [CF[0]] + [np.stack([np.linspace(c[0], -c[0], 15), np.full(15, c[1]), np.full(15, c[2])], 1) for c in CH[0][1:-1]] + [N[-1]]; D = np.array(D); D[1:-1, :, 0] = np.array([c[0] * sn(FI) for c in CH[0][1:-1]]); q = q + nappe(D, EXT, ref=7, V=-D[:, 7, 2])      # dessous de la corne
    w = AR[K_TAB]; q = q + echelle(w, w * MIR, EXT); v = AV[:K_TAB + 1, -1]; q = q + echelle(v, v * MIR, NOIR)      # logement du tab
    # dessous : bord de tôle, puis creux noir
    o = np.vstack([N[0], AV[0, 1:] * MIR, AV[0, 1:][::-1]]); c = np.array([0, 0, -350.0]); i = o.copy(); i[:, 0] = np.sign(o[:, 0]) * np.maximum(np.abs(o[:, 0]) - .07, 0); i[:, 2] = np.clip(o[:, 2], AV[0, -1, 2] + .07, N[0][8, 2] - .08); i[:, 1] = Y_BAS_DIR(i[:, 2]); u = i.copy(); u[:, 1] += .8; u[:, 0] *= .97; u[:, 2] -= .33 + .27 * (i[:, 2] - i[:, 2].min()) / np.ptp(i[:, 2])      # le creux suit le dévers du nez
    cl = lambda Z: np.vstack([Z, Z[:1]]); q = q + nappe(np.stack([cl(o), cl(i)]), EXT) + nappe(np.stack([cl(i), cl(u)]), NOIR) + bouche(u, NOIR); return q + ferrures_tab()


def ferrures_tab():
    """ferrures blanches du tab : patte arrondie au-dessus de son coin haut droit [M N961PG] ; embout à rotule sous le bord inférieur de la gouverne, juste devant lui [M N14NX]."""
    q = plaque(T.arrondi([(-373.45, -.08), (-373.8, .45), (-374.3, .64), (-374.85, .55), (-375.45, -.08)], [0, .2, .3, .2, 0], .08), 55.83, 56.10, lambda u, v, w: np.stack([-(x_derive(w, u) - .02 + v), w, u], -1), "peinture_blanche", r=.05)
    y = lambda a: float(Y_BAS_DIR(a)); q = q + boite((-.16, .16), (y(-360.2) - .30, y(-360.2) + .12), (-360.32, -360.08), "peinture_blanche", .05); return q + revolution([(-.02, 0), (-.02, .09), (.10, .09), (.13, .115), (.21, .115), (.24, .085), (.42, .085), (.46, .05), (.46, 0)], 14, "visserie", seuil=40, fins=["noir_satin"] * 5 + ["cuivre"] * 3).T(repere((0, y(-360.3) - .185, -360.30), (0, -.05, -1), (1, 0, 0)))


def tab_direction():
    """tab : face avant en biais, large rainure à gauche, charnière à piano au ras de la face droite."""
    R = [r for r in RANGS_DIR[:K_TAB] if len(r) == 2] + [(1, 55.68)]; Lg, Ld = [], []; k = np.linspace(0, 1, 7)
    for w, Y in R:
        f = rang_dir(w, Y); at, _ = fixe(ligne_tab_dir, f); af, _ = fixe(bf_derive, f); L = []
        for j in (.33, .05): a = float(at) - j + (float(af) - float(at) + j) * k; y = f(a); L.append(np.stack([x_derive(y, a), y, a], 1))
        Lg.append(L[0]); Ld.append(L[1] * MIR)
    Lg, Ld = np.array(Lg), np.array(Ld); q = nappe(Lg, EXT, ref=0, U0=-Lg[:, 0, 2], V=Lg[..., 1]) + nappe(Ld, EXT, ref=0, U0=-Ld[:, 0, 2], V=Ld[..., 1]) + echelle(Lg[:, 0], Ld[:, 0], EXT) + echelle(Lg[:, -1], Ld[:, -1], EXT) + echelle(Lg[0], Ld[0], EXT) + echelle(Lg[-1], Ld[-1], EXT); return q


# ================================================================== plan horizontal (moitié gauche, puis miroir)
C_BOUD = 3.07                                                                      # corde du nez du plan, sous le boudin [M]
corde_boudin = lambda x: np.interp(x, [9, 33, 55, 80, 89.3, 90.8], [3.75, 3.4, 3.1, 2.9, 2.84, 2.69])      # boudin, dessous : il se rétrécit de la racine vers le bout [M N14NX, F-HAHF, N960DH] ; le long de la corne, un filet de tôle reste nu derrière lui [M N14NX]
corde_haut = lambda x: 3.05 - .0118 * np.asarray(x, float)                         # sur le dessus, il se rétrécit vers le bout [M 960 vu de dessus et de l'avant, guide Daher p. 6 et 26, à .3 in près]
FN = np.array([1, .8, .6, .42, .27, .155, .075, .024, 0])                          # colonnes du nez, du bord du boudin au bord d'attaque
AV_NEZ = .85                                                                       # le nez de la profondeur avance d'une demi-épaisseur de plus que son demi-cercle [M fente vue de dessous, RIAT et D-FBNV ; de dessus, 960] [E ellipse]
X_CLOI = 89.70; X_CORNE = 90.05; X_BAG = 96.0; X_SAU = 97.65                       # nervure du plan fixe, nervure de la corne, bout du boudin, bout du nez fixe [M]


def rayon_nez(x):
    """rayon du nez de la profondeur au-dessus et au-dessous de l'axe, et pentes (deg) des deux faces."""
    a = axe_prof(x); e = .05; pu, pb = ((y_plan(x, a + e, c) - y_plan(x, a - e, c)) / (2 * e) for c in (1, -1)); d = demi_plan(x, a); wu, wb = np.arctan(pu), np.arctan(-pb); return d * np.cos(wu), d * np.cos(wb), np.degrees(wu), np.degrees(wb)


def arc_nez(x):
    """nez de la profondeur autour de son axe, demi-ellipse du dessus (f = 90) au dessous (-90) par l'avant, pour chaque x."""
    x = np.atleast_1d(np.asarray(x, float)); ru, rb, wu, wb = rayon_nez(x); f = np.r_[90, 70, np.linspace(64.29, -51.43, 10), -68, -79, -90][None]; g = f + np.where(f > 0, wu[:, None] * f / 90, wb[:, None] * f / 90); r = rb[:, None] + (ru - rb)[:, None] * (f + 90) / 180
    return np.stack([np.broadcast_to(x[:, None], g.shape), milieu_plan(x, axe_prof(x))[:, None] + r * sn(g), axe_prof(x)[:, None] + r * cs(g) + AV_NEZ * .5 * (ru + rb)[:, None] * cs(f)], -1)


def nez_plan(x):
    """nez du plan (dessus et dessous jusqu'au bord du boudin) à l'abscisse x ; au-delà du boudin, l'ogive s'arrondit mais garde un bout plat. (17 points, du dessous au dessus)"""
    s = min(x, 95.9); a = ba_plan(s) - C_BOUD * np.r_[FN, FN[::-1][1:]]; c = np.r_[-np.ones(9), np.ones(8)]; y = np.where(c > 0, y_plan(s, a, 1), y_plan(s, a, -1)); y[8] = yba_plan(s); P = np.stack([np.full(17, x), y, a], 1)
    if x > 95.9: u = min(1, (x - 95.9) / (X_SAU - 95.9)); e = max(0, 1 - u ** 2.4) ** (1 / 2.4); t = max(0, 1 - u ** 2.9) ** (1 / 2.9); ar = float(ba_plan(95.9)) - C_BOUD; m0 = float(milieu_plan(95.9, ar)); P[:, 1] = m0 + .1 * (x - 95.9) + (y - m0) * t; P[:, 2] = ar + (a - ar) * e
    return P


X_PLAN = lie(2.0, 8.0, 20, 36, 52, 68, 82, X_CLOI)                                # peu de rangs : toutes les lois sont droites en envergure


def plan_fixe():
    xs = lie(X_PLAN, 93, 95.9, 95.9 + (X_SAU - 95.9) * np.array([.30, .55, .74, .87, .95, .988, 1.0])); N = np.array([nez_plan(x) for x in xs]); m = len(X_PLAN); q = nappe(N, EXT, ref=8, V=xs)      # nez, d'un bord à l'autre du boudin
    lh = levre_haut(X_PLAN); lb = levre_bas(X_PLAN); k = np.linspace(0, 1, 11); aa = N[:m, 0, 2]; H, B = (np.stack([np.broadcast_to(X_PLAN[:, None], (m, 11)), y_plan(X_PLAN[:, None], aa[:, None] + (l - aa)[:, None] * k, c), aa[:, None] + (l - aa)[:, None] * k], -1) for l, c in ((lh, 1), (lb, -1)))
    q = q + nappe(H, EXT, ref=0, U0=-H[:, 0, 2], V=X_PLAN) + nappe(B, EXT, ref=0, U0=-B[:, 0, 2], V=X_PLAN)
    # fermeture arrière : les deux tôles débordent l'âme du longeron, celle du dessus jusque sur le nez de la gouverne [M N2PD]
    z = longeron(X_PLAN); g = lambda a, c, d: np.stack([X_PLAN, y_plan(X_PLAN, a, c) - c * d, a], 1); C = np.stack([H[:, -1], g(lh + .01, 1, .06), g(z, 1, .09), g(z, -1, .09), B[:, -1] + [0, .06, .01], B[:, -1]], 1); q = q + nappe(C[:, :2], EXT) + nappe(C[:, 1:-1], "peinture_blanche", ref=2, V=X_PLAN) + nappe(C[:, -2:], EXT)
    # nervures : au pied (noyée dans le cône), au bout ; face arrière du nez fixe, avec l'encoche d'où sort le tuyau de la corne [M N2PD de profil]
    t = N[m - 1:]; x0, x1, y1, y2 = X_CLOI, 90.32, 29.36, 30.44; af = lambda x: float(ba_plan(x)) - C_BOUD; e = np.array([(x0, y1, af(x0)), (x0, y2, af(x0)), (x1, y2, af(x1)), (x1, y1, af(x1))]); f = e + [0, 0, .5]
    for i in (0, m - 1): q = q + bouche(np.vstack([H[i], C[i, 1:-1], B[i][::-1], N[i][1:-1] if i == 0 else e[:2]]), EXT if i else NOIR)
    q = q + echelle(t[1:, 0], t[1:, -1], EXT) + bouche(np.vstack([t[0, 0], t[1, 0], t[1, -1], t[0, -1], e[[1, 2, 3, 0]]]), EXT) + echelle(np.vstack([e, e[:1]]), np.vstack([f, f[:1]]), NOIR) + bouche(f, NOIR)
    for x, y in ((92.85, 30.32), (96.25, 31.74)): q = q + revolution([(-.05, 0), (-.05, .10), (.02, .09), (.02, 0)], 8, "noir_satin").T(repere((x, y, af(min(x, 95.9))), (0, 0, -1), (0, 1, 0)))
    return q + tube([(90.02, 29.90, -360.2), (89.97, 29.97, -360.8), (89.75, 30.12, -361.25), (89.55, 30.25, -361.9), (89.55, 30.34, -363.2), (89.55, 30.34, -364.6), (89.55, 30.26, -366.0), (89.55, 30.05, -367.4), (89.38, 29.85, -368.6)], .21, 8, "peinture_blanche", 1.38) + boite((89.60, 89.775), (29.99, 30.67), (-364.58, -364.25), "noir_satin", .03) + boite((89.65, 89.78), (29.0, 30.1), (-364.55, -364.28), "peinture_blanche", .02)      # à demi noyé dans la nervure : la corne balaie jusqu'à x 89,77


def tube(P, r, n=8, fin="gris_boitier", h=1.0):
    """tuyau souple le long d'une ligne, bouts fermés ; h : section plus haute que large (tuyau à demi noyé dans la nervure)."""
    P = np.asarray(P, float); t = unit(np.gradient(P, axis=0)); u = unit(np.cross(t, [1.0, 0, 0])); w = np.cross(t, u); f = np.linspace(0, 360, n + 1)[None, :, None]; G = P[:, None] + r * (h * cs(f) * u[:, None] + sn(f) * w[:, None]); G[:, -1] = G[:, 0]; return nappe(G, fin) + bouche(G[0, :-1], fin) + bouche(G[-1, :-1], fin)


# ------------------------------------------------------------------ profondeur
X_BOUT = lambda a: 98.15 - np.clip(-363.6 - np.asarray(a, float), 0, None) * .065      # bord marginal de la corne [M]
XT0, XT1 = 13.10, 66.10                                                            # bouts du logement du tab [M vue arrière N2PD, des deux côtés]
X_CHM, X_CHE = 44.5, 89.225                                                         # charnières du milieu et du bout [M N2PD de derrière, RIAT, D-FBNV ; N14NX]
ENC, FEN = (40.4, 43.4, 45.5), (88.90, 89.45)                                       # encoche du nez : passage du câble du tab, puis charnière du milieu [M 960 vu de dessus, des deux côtés ; RIAT et D-FBNV pour la partie ouverte dessous] ; fente de la charnière extérieure, contre la corne [M N14NX]
X_PROF = lie(6.6, XT0, 26, ENC, 55, XT1, 78, FEN, X_CORNE); K0, K1, KE, KF = 2, 8, 4, 10     # rangs (après celui de l'emplanture) : logement du tab, encoche, fente


def rep_axe(x):
    """repère de charnière de la profondeur gauche à l'abscisse x : X vers l'avant, Y vers le bas, Z le long de l'axe."""
    c = lambda t: np.array([t, float(milieu_plan(t, axe_prof(t))), float(axe_prof(t))]); return repere(c(x), unit(c(90.0) - c(40.0)), (0, 0, 1))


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
    nk = 5; k1 = np.array([0, .19, .39, .59, .79, 1.0]); k2 = np.array([0, .25, .5, .73, .89, 1]); at_ = {c: levre_tab(np.r_[3.4, X_PROF], c, .035 if c > 0 else .06) for c in (1, -1)}; xe = lambda a, c: np.interp(-np.asarray(a, float), *(([381.5, 382.1, 383, 386, 392, 396, 398, 400.2], [3.46, 3.37, 3.25, 2.87, 2.38, 2.08, 2.01, 1.95]) if c > 0 else ([381.5, 382.1, 383, 386, 399.3], [3.53, 3.47, 3.42, 3.35, 1.97])))      # emplanture en biais : flanc plat, puis un pan retourné vers le bas [M N2PD de derrière, des deux côtés]
    A = arc_nez(np.r_[3.4, X_PROF]); t = A[0]; h = (t[:, 1] - t[-1, 1]) / (t[0, 1] - t[-1, 1]); t[:, 0] = xe(t[:, 2], 1) + (xe(t[:, 2], -1) - xe(t[:, 2], 1)) * np.clip(1 - h / h[9], 0, 1); HA, HR, BA, BR = [], [], [], []
    for i, x in enumerate(np.r_[3.4, X_PROF]):
        for c, V, W, t in ((1, HA, HR, A[i, 0]), (-1, BA, BR, A[i, -1])):
            at = float(at_[c][i]); af = float(bf_plan(x)); a = t[2] + (at - t[2]) * k1; b = at + (af - at) * k2; bi = i in (K0 + 0, K1 + 0)
            if i == 0: af = float(bf_plan(2.0)); b = at + (af - at) * k2; xa, xb = xe(a, c), xe(b, c); xa[0] = t[0]
            else: xa, xb = np.full(len(a), x), np.full(len(b), x)
            if bi: xb = x + BIAIS_TAB * (at - b); b = at + (float(bf_plan(xb[-1])) - at) * k2; xb = x + BIAIS_TAB * (at - b)
            p = np.stack([xa, y_plan(xa, a, c), a], 1); p[0] = t; V.append(p); w = np.stack([xb, y_plan(xb, b, c), b], 1); w[0] = p[-1]; W.append(w)
    # corne : rangs du plan de la nervure au bord marginal
    w = lie(0, .24, .48, .73, .73 + .27 * sn([12, 24, 36, 47, 58, 68, 77, 84, 90])); xw = lambda g, a: X_CORNE + g * (X_BOUT(a) - X_CORNE); dp = 1.6; CF, CH, CB, DH, DB = [], [], [], [], []; k0 = np.linspace(0, 1, 7)
    for i, g in enumerate(w):
        xf = X_CORNE + g * (98.1 - X_CORNE); af = -361.5 - (2.1 - math.sqrt(max(0, 2.1 ** 2 - max(0, xf - 96.0) ** 2))); a0 = af - dp; ah = float(axe_prof(xf)); ab = float(bf_plan(xw(g, float(bf_plan(97)))))
        L = {}
        for c in (1, -1):
            at = float(ligne_tab_prof(xf)) + (1 - g) * (at_[c][-1] - float(ligne_tab_prof(X_CORNE))) + g * (.5 * (at_[1][-1] + at_[-1][-1]) - float(ligne_tab_prof(X_CORNE))); a = a0 + (ah - a0) * k0; x = xw(g, a); p = np.stack([x, face_prof(x, a, c), a], 1); b = ah + (at - ah) * k1; x = xw(g, b); r = np.stack([x, face_prof(x, b, c), b], 1); d = at + (ab - at) * k2; x = xw(g, d); s = np.stack([x, face_prof(x, d, c), d], 1)
            if i == 0: j = -1 if c < 0 else 0; p[-1] = A[-1, j]; r[0] = A[-1, j]; r = (HA if c > 0 else BA)[-1]; s = (HR if c > 0 else BR)[-1]
            L[c] = (p, r, s)
        CH.append(L[1][0]); CB.append(L[-1][0]); DH.append((L[1][1], L[1][2])); DB.append((L[-1][1], L[-1][2])); pu, pb = L[1][0][0], L[-1][0][0]; ym = .5 * (pu[1] + pb[1]); hy = .5 * (pu[1] - pb[1]); e = np.array([(xw(g, a0 + dp * cs(f)) if i else X_CORNE, ym + hy * sn(f), a0 + dp * cs(f)) for f in FI]); e[0], e[-1] = pu, pb; CF.append(e)
    HA, HR, BA, BR, CF, CH, CB = (np.array(z) for z in (HA, HR, BA, BR, CF, CH, CB)); q = somme([nappe(z, EXT, ref=7, V=z[:, 7, 0]) for z in (A[:KE + 1], A[KE + 2:KF + 1], A[KF + 1:])]) + somme([nappe(A[i:j, m:n], EXT, V=A[i:j, 7, 0]) for i, j, m, n in ((KE, KE + 3, 0, 2), (KE, KE + 2, 8, 15), (KE + 1, KE + 3, 12, 15))]) + poches(A, BA)
    for V, W, D, C in ((HA, HR, DH, CH), (BA, BR, DB, CB)):
        M = np.concatenate([V, np.array([d[0] for d in D[1:]])]); q = q + somme([nappe(z, EXT, ref=0, U0=-z[:, 0, 2], V=z[..., 0]) for z in ((M,) if V is HA else (M[:KF + 1], M[KF:KF + 2, 1:], M[KF + 1:]))]); Q = np.concatenate([W, np.array([d[1] for d in D[1:]])])
        for s in (slice(0, K0 + 1), slice(K1, len(Q))): q = q + nappe(Q[s], EXT, ref=0, U0=-Q[s][:, 0, 2], V=Q[s][..., 0])
        q = q + nappe(C, EXT, ref=6, U0=-C[:, -1, 2], V=C[..., 0])
    zh, zb = np.concatenate([HR[:, -1], np.array([d[1][-1] for d in DH[1:]])]), np.concatenate([BR[:, -1], np.array([d[1][-1] for d in DB[1:]])])
    for s in (slice(0, K0 + 1), slice(K1, len(zh))): q = q + echelle(zh[s], zb[s], EXT)      # bord de fuite
    q = q + nappe(CF, EXT, ref=7, V=CF[:, 7, 0])
    s = slice(K0, K1 + 1); x = np.r_[3.4, X_PROF][s]; Y, Z = centre_tab(x); f = [np.degrees(np.arctan2(V[s, -1, 1] - Y, V[s, -1, 2] - Z)) for V in (HA, BA)]; r = [np.hypot(V[s, -1, 1] - Y, V[s, -1, 2] - Z) for V in (HA, BA)]; k = np.array([0, .133, .267, .4, .533, .667, .8, .9, 1])[None]; f = f[0][:, None] + (f[1] - f[0])[:, None] * k; r = r[0][:, None] + (r[1] - r[0])[:, None] * k
    A2 = np.stack([np.broadcast_to(x[:, None], f.shape), Y[:, None] + r * sn(f), Z[:, None] + r * cs(f)], -1); A2[:, 0] = HA[s, -1]; A2[:, -1] = BA[s, -1]; q = q + nappe(A2, NOIR, ref=4, V=x)      # logement du tab : creux concentrique, joues
    for i, j in ((K0, 0), (K1, -1)): q = q + bouche(np.vstack([HR[i], BR[i][::-1], A2[j][1:-1][::-1]]), EXT)
    q = q + bouche(np.vstack([CF[0], CB[0][1:-1], A[-1][::-1], CH[0][1:-1][::-1]]), EXT)      # nervure de la corne
    B = np.vstack([A[0][-1:], BA[0][1:], BR[0][1:]]); K = B.copy(); K[:, 0] = xe(B[:, 2], 1); K[:, 1] += .26 * (y_plan(K[:, 0], B[:, 2], 1) - B[:, 1]); K[-1] = B[-1]      # bout d'emplanture : le pli, au quart de la hauteur [M]
    q = q + bouche(np.vstack([A[0][:10], K, HR[0][1:][::-1], HA[0][1:][::-1]]), EXT) + echelle(K, B, EXT) + nappe(np.stack([np.tile(K[0], (6, 1)), A[0][9:]]), EXT)
    return q


def poches(A, BA):
    """dans le nez de la profondeur : encoche noire de la charnière du milieu, du dessus au bas du nez, avec les deux pattes de la gouverne et leurs écrous ; à côté, fermé dessous, le passage du câble du tab ; fente étroite de la charnière extérieure, ouverte dessous jusque derrière l'axe."""
    q = Piece(); e = lambda i, w: np.array([(A[i][0, 0], (A[i][0, 1] if h else .5 * (A[i][0, 1] + A[i][14, 1])) + v, A[i][0, 2] + u) for u, h, v in w])      # profil : (devant l'axe, hauteur comptée du dessus ou du centre)
    I = (KE, KE + 1, KE + 2); W = [np.vstack([A[i][1:2], e(i, [(.87, 1, -.17), (-.10, 1, -.30), (-.62, 1, -.70), (-.62, 0, -.50)])]) for i in I]; P = [np.vstack([w[-1:], A[i][8:9] - [0, .10, .10], A[i][8:9]]) for i, w in zip(I, W)]; L = [np.vstack([w[-1:], e(i, [(-.62, 0, -.75), (-.25, 0, -1.10)]), A[i][12:13] + [0, .07, -.02], A[i][12:13]]) for i, w in zip(I, W)]      # fond, plancher du passage, bas de l'encoche
    q = q + nappe(np.array(W), NOIR) + nappe(np.array(P[:2]), NOIR) + nappe(np.array(L[1:]), NOIR) + bouche(np.vstack([A[I[0]][1:9], P[0][1:2], W[0][1:][::-1]]), NOIR) + bouche(np.vstack([A[I[1]][8:13], L[1][:-1][::-1], P[1][1:2]]), NOIR) + bouche(np.vstack([A[I[2]][1:13], L[2][1:-1][::-1], W[2][1:][::-1]]), NOIR); L = []
    for i in (KF, KF + 1): a = A[i]; b = BA[i, 1]; p = np.vstack([a[:1], e(i, [(-.02, 1, -.07), (-.70, 1, -.30), (-1.20, 1, -.80), (-1.40, 0, -.45)]), [b + [0, .07, .02], b]]); L.append(p); q = q + bouche(np.vstack([a, p[1:][::-1]]), NOIR)
    q = q + nappe(np.array(L), NOIR)
    p = T.arrondi([(-.70, -.62), (.34, -.34), (.34, .34), (-.70, .62)], [0, .33, .33, 0], .14); return q + somme([plaque(p, s - .09, s + .09, lambda u, v, w: np.stack([u, v, w], -1), "acier_phosphate", r=.03, n=1) + tige(*sorted((s + .08 * np.sign(s), s + .21 * np.sign(s))), .16, 6, "visserie") for s in (-.57, .57)]).T(rep_axe(X_CHM))


def tab_profondeur():
    """tab de profondeur : nez rond autour de son axe, à mi-épaisseur."""
    x = lie(XT0 + .10, 26, 40, 53, XT1 - .10); y, a = centre_tab(x); r = demi_plan(x, a) * .985; f = np.linspace(98, -98, 11)[None]; N = np.stack([np.broadcast_to(x[:, None], (len(x), 11)), y[:, None] + r[:, None] * sn(f), a[:, None] + r[:, None] * cs(f)], -1); q = nappe(N, EXT, ref=5, V=x); k = np.array([0, .22, .43, .62, .79, .91, 1]); af = bf_plan(x); C = []
    for c, t in ((1, N[:, 0]), (-1, N[:, -1])):
        g = lambda b: x[:, None] + BIAIS_TAB * (t[:, 2:3] - b); b = t[:, 2:3] + (af[:, None] - t[:, 2:3]) * k; b = t[:, 2:3] + (bf_plan(g(b)[:, -1:]) - t[:, 2:3]) * k; P = np.stack([g(b), y_plan(g(b), b, c, True), b], -1); P[:, 0] = t; C.append(P); q = q + nappe(P, EXT, ref=0, U0=-P[:, 0, 2], V=x)
    q = q + echelle(C[0][:, -1], C[1][:, -1], EXT)
    for i in (0, -1): q = q + bouche(np.vstack([N[i], C[1][i][1:], C[0][i][1:][::-1]]), EXT)
    return q


# ================================================================== boudins de dégivrage, rubans, vis
def normales(P):
    """normales d'une grille en U, tournées vers l'extérieur du U."""
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); n /= np.linalg.norm(n, axis=2)[..., None]; return np.where((((P - P.mean(1, keepdims=True)) * n).sum(2) < 0)[..., None], -n, n)


def boudin(P, fin="degivreur", h=.06, b=.03, e=.05, retour=0):
    """boudin collé en U autour d'un bord d'attaque : grille (rangs le long du bord, colonnes d'une lèvre à l'autre) -> solide à bords arrondis, base noyée ; retour : la bande qui le ferme rentre d'autant dans le nez."""
    N = normales(P); I = P.copy(); u = lambda v: v / np.linalg.norm(v, axis=-1)[..., None]; n, m = P.shape[:2]
    for d, s in ((0, 1), (-1, -2)): I[d] += e * u(P[s] - P[d]); I[:, d] += e * u(P[:, s] - P[:, d])
    H = [P - b * N, P + .5 * h * N, I + h * N]; i, j = np.meshgrid(np.arange(n + 4), np.arange(m + 4), indexing="ij"); k = np.minimum(np.minimum(np.minimum(i, n + 3 - i), np.minimum(j, m + 3 - j)), 2); G = np.array(H)[k, np.clip(i - 2, 0, n - 1), np.clip(j - 2, 0, m - 1)]
    if retour: f = lambda i, j: (G[:, i] + retour * u(P[:, j] - P[:, i])[np.clip(np.arange(n + 4) - 2, 0, n - 1)] - .06 * N[np.clip(np.arange(n + 4) - 2, 0, n - 1), i])[:, None]; G = np.concatenate([f(0, 1), G, f(-1, -2)], 1)
    return nappe(G, fin, ref=G.shape[1] // 2) + echelle(G[:, 0], G[:, -1], fin) + bouche(G[0], fin) + bouche(G[-1], fin)


def ruban(L, N, l=.09, h=.007, b=.02, fin="anodise_gris", ferme=False):
    """bande mince posée le long d'une ligne L de normales N : dessus à la hauteur h, base noyée de b."""
    L, N = np.asarray(L, float), np.asarray(N, float); t = np.roll(L, -1, 0) - np.roll(L, 1, 0) if ferme else np.gradient(L, axis=0); w = np.cross(N, t); w /= np.linalg.norm(w, axis=1)[:, None]; G = np.stack([L + w * l / 2 - b * N, L + w * (l / 2 - .012) + h * N, L - w * (l / 2 - .012) + h * N, L - w * l / 2 - b * N], 1); G = np.concatenate([G, G[:, :1]], 1)
    if ferme: return nappe(np.concatenate([G, G[:1]]), fin)
    return nappe(G, fin) + bouche(G[0, :4], fin) + bouche(G[-1, :4], fin)


def nor_derive(y, a, cote=1):
    e = .02; n = np.stack([np.ones(np.broadcast(y, a).shape), -(x_derive(np.asarray(y) + e, a) - x_derive(np.asarray(y) - e, a)) / (2 * e), -(x_derive(y, np.asarray(a) + e) - x_derive(y, np.asarray(a) - e)) / (2 * e)], -1); n /= np.linalg.norm(n, axis=-1)[..., None]; return n * [cote, 1, 1]


def nor_plan(x, a, c):
    e = .02; n = np.stack([-(y_plan(np.asarray(x) + e, a, c) - y_plan(np.asarray(x) - e, a, c)) / (2 * e), np.ones(np.broadcast(x, a).shape), -(y_plan(x, np.asarray(a) + e, c) - y_plan(x, np.asarray(a) - e, c)) / (2 * e)], -1) * c; return n / np.linalg.norm(n, axis=-1)[..., None]


def sur_derive(y, a, d=0.0, cote=1): y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); return np.stack([x_derive(y, a), y, a], -1) * [cote, 1, 1] + np.broadcast_to(np.asarray(d, float), y.shape)[..., None] * nor_derive(y, a, cote)
def sur_plan(x, a, c, d=0.0): x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); return np.stack([x, y_plan(x, a, c), a], -1) + np.broadcast_to(np.asarray(d, float), x.shape)[..., None] * nor_plan(x, a, c)


BOUD_BAS, BOUD_HAUT = (47.2, 43.3), (96.3, 94.6)                                   # hauteurs du bord d'attaque et du bord arrière du boudin de dérive, aux deux bouts [M]


def boudin_derive():
    """boudin de la dérive, avec son filet clair (limite des chambres)."""
    r = np.array([0, .035, .12, .34, .56, .78, 1.0]); L = []
    for k in r:
        yl, yk = BOUD_BAS[0] + k * (BOUD_HAUT[0] - BOUD_BAS[0]), BOUD_BAS[1] + k * (BOUD_HAUT[1] - BOUD_BAS[1]); p, q = np.array([yl, float(ba_derive(yl))]), np.array([yk, float(BOUDIN_AR(yk))]); s = p + FAV[:, None] * (q - p)
        if k == 0: t = BOUT_BAS[::-1]; g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(t, axis=0), axis=1))]; g /= g[-1]; s = np.stack([np.interp(FAV, g, t[:, 0]), np.interp(FAV, g, t[:, 1])], 1)
        x = x_derive(s[:, 0], s[:, 1]); x[0] = 0; h = np.c_[x, s]; L.append(np.vstack([(h * MIR)[::-1], h[1:]]))
    # filet : parallele au bout bas, droit le long du bord arriere, parallele au bout haut
    f = lambda y: ba_derive(y) - 4.6 + .0345 * (y - 47); yb, yh = 45.95, 93.9; pb = np.array([48.0, float(ba_derive(48.0))]); ph = np.array([95.75, float(ba_derive(95.75))]); kb, kh = np.array([yb, float(f(yb))]), np.array([yh, float(f(yh))]); t = np.array([0, .012, .05, .12, .24, .42, .65, .88, 1.0]); m = np.linspace(0, 1, 13)[1:-1, None]; s = np.vstack([pb + t[:, None] * (kb - pb), kb + m * (kh - kb), (ph + t[:, None] * (kh - ph))[::-1]])
    x = x_derive(s[:, 0], s[:, 1]); n = nor_derive(s[:, 0], s[:, 1]); d = np.array([0, 1.0, 1.0626]) / math.hypot(1, 1.0626); x[[0, -1]] = 0; n[[0, -1]] = d; g = np.c_[x, s]; W = np.vstack([g, (g * MIR)[1:-1][::-1]]); M = np.vstack([n, (n * MIR)[1:-1][::-1]])
    q = boudin(np.array(L)) + ruban(W + .06 * M, M, h=.020, fin="anodise_brun", ferme=True); return q      # uni, comme sur F-HAHF, dont la livree est reproduite ; le raccord d'air et les pieces de collage des deux bouts n'existent que sur d'autres avions (N14NX, N330KT)


def grille_boudin(xi, xe, k):
    """grille du boudin du plan : xi(j) abscisse du bout intérieur par colonne, xe du bout extérieur, k place des rangs entre les deux."""
    c = np.r_[-np.ones(9), np.ones(8)]; t = np.r_[FN, FN[::-1][1:]]; k = np.asarray(k, float)[:, None]; x = xi(t)[None] * (1 - k) + xe * k; a = ba_plan(x) - np.where(c > 0, corde_haut(x), corde_boudin(x)) * t; y = np.where(c > 0, y_plan(x, a, 1), y_plan(x, a, -1)); y[:, 8] = yba_plan(x[:, 8]); return np.stack([x, y, a], -1)


X_IN = lambda t: 8.3 + 1.68 * t                                                     # bout intérieur du boudin, dessus : en biais le long du congé [M]


def bout_boudin(t):
    """abscisse du bout intérieur du boudin, par colonne : dessous, il longe la lèvre du congé, tout près du fuselage [M N14NX, F-HAHF, N961PG, N960DH]."""
    d = corde_boudin(8.5) * t[:9]; return np.r_[crete(d, -1)[0] + W_LEVRE(d) - .05, X_IN(t[9:])]


def boudin_plan(): return boudin(grille_boudin(bout_boudin, X_BAG, [0, .27, .526, .815, .9236, .9407, 1]), retour=.35)


def boudin_corne():
    """petit boudin de la corne de profondeur : 4,5 in de corde dessus [M 960 vu de dessus, des deux côtés, guide Daher p. 6], 5,8 dessous [M N14NX, N961PG, F-HAHF, N960DH]."""
    x = lie(X_CORNE + .03, 92, 94, 95.93)[:, None]; a0 = -361.5 - 1.6; pu, pb = face_prof(x, a0, 1), face_prof(x, a0, -1); f = np.linspace(90, -90, 15); au, ab = a0 - np.array([2.9, 1.9, .95]), a0 - np.array([1.4, 2.8, 4.2]); y = np.concatenate([face_prof(x, au, 1), .5 * (pu + pb) + .5 * (pu - pb) * sn(f), face_prof(x, ab, -1)], 1); a = np.r_[au, a0 + 1.6 * cs(f), ab]
    return boudin(np.stack([np.broadcast_to(x, y.shape), y, np.broadcast_to(a, y.shape)], -1))


def vis_boudins():
    """vis des boudins : 13 le long du bord arrière et une au bout du bas par face de dérive, 26 par face et par demi-plan. Rend celles de la dérive, puis celles du plan gauche."""
    y = np.array([43.65, 47.6, 51.4, 55.35, 59.25, 63.2, 67.1, 71.8, 76.9, 81.7, 86.5, 90.7, 94.2]); a = BOUDIN_AR(y) + np.r_[.30, np.full(12, .52)]; y, a = np.r_[y, 45.96], np.r_[a, -311.73]; D = [tetes(flanc_d(y, a, c, .06), "vis_doree", .37) for c in (1, -1)]
    x = 10.45 + 3.365 * np.arange(26); a, b = (ba_plan(x) - l(x) + .36 for l in (corde_haut, corde_boudin)); k = x < 99; return decal(*D), decal(rondes(face_p(x[k], a[k], 1, .06), .52, .30), rondes(face_p(x[k], b[k], -1, .06), .52, .30))


# ================================================================== cône de queue
A_CONE, A_CUL = F.A_QUEUE, -403.6                                                  # fin de la peau du fuselage ; bout du cône, en haut
A_BOUT = lambda y: A_CUL + .36 * (23.7 - np.asarray(y, float))                       # plan du bout, en biais : le bas plus en avant [M N2PD de profil]
_tab = lambda *p: S.pchip(*np.array(sorted(p), float).T)
_CT = _tab((-363.6, 26.54), (-372, 26.2), (-376, 25.95), (-380, 25.7), (-384, 25.43), (-388, 25.13), (-392, 24.82), (-396, 24.48), (-400, 24.13), (-403.6, 23.82))      # dessus, dessous, demi-largeur, hauteur du plus large, exposant du haut [M]
_CB = _tab((-363.6, 9.3), (-371.5, 10.7), (-383, 14.0), (-391.2, 16.2), (-402, 19.06), (-403.6, 19.48))
_CW = _tab((-363.6, 6.11), (-372, 4.72), (-378, 3.8), (-384, 3.0), (-390, 2.3), (-396, 1.72), (-400, 1.35), (-403.6, 1.08))
_CY = _tab((-363.6, 18.0), (-372, 18.7), (-384, 19.6), (-392, 20.0), (-403.6, 20.25))
_CN = _tab((-363.6, 2.5), (-372, 2.3), (-384, 1.92), (-394, 1.58), (-403.6, 1.3))
A_FIN = -386.3                                                                     # joint du bout de cône [M N2PD, deux photos]


def renflement(a):
    """0 à 1 : autour du joint du bout, le bas du cône s'aplatit et s'élargit, presque carré, puis s'arrondit de nouveau [M N2PD de derrière, RIAT, D-FBNV]."""
    a = np.asarray(a, float); k = np.clip(np.where(a > A_FIN, (a + 377.5) / (A_FIN + 377.5), (a + 394) / (A_FIN + 394)), 0, 1); return k * k * (1.6 - .6 * k)


def _coque(th, a):
    c, s = np.cos(th), np.sin(th); b, m = renflement(a), np.interp(-a, [363.6, 371.5, 384, 396, 404], [2.5, 2.3, 2.3, 2.2, 2.0]); n = np.where(c > 0, _CN(np.maximum(a, A_CUL)), m + (5 - m) * b); yc, yt = _CY(a), _CT(a); k = np.clip((-388 - a) / 12, 0, 1); k = k * k * (3 - 2 * k); y = np.where(c > 0, yc + (yt + .38 * k - yc) * np.abs(c) ** (2 / n), yc - (yc - _CB(a)) * np.abs(c) ** (2 / n))
    r = np.maximum(.25 * k, 1e-9); y = np.where(y > yt - r, yt - r * np.exp(-np.maximum(y - yt + r, 0) / r), y)      # derrière, le haut s'émousse : 0,7 de large au bout [M N2PD de derrière]
    q = np.stack([(_CW(a) + .3 * b * np.sqrt(np.maximum(-c, 0))) * np.sign(s) * np.abs(s) ** (2 / n), y, a], -1); k = np.clip((A_CONE - a) / 7.0, 0, 1); k = (k * k * (3 - 2 * k))[..., None]; return np.where(k <= 0, S.point(th, a), np.where(k < 1, (1 - k) * S.point(th, a) + k * q, q))


_TA = np.unique(np.r_[np.arange(-404.0, -396, 1.0), np.arange(-396.0, -335.9, .5), A_FIN]); _TT = np.linspace(0, np.pi, 241); _TP = _coque(*np.broadcast_arrays(_TT[None], np.maximum(_TA, A_CUL)[:, None])); _TP[..., 2] = _TA[:, None]      # table de la moitié gauche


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


CREUX = np.array([(-380.62, 17.6), (-380.66, 17.0), (-380.76, 16.5), (-381.05, 16.05), (-381.7, 15.75), (-382.6, 15.56), (-383.65, 15.52), (-384.7, 15.6), (-385.45, 15.78), (-385.9, 16.15), (-386.1, 16.7), (-386.12, 19.5)])      # bord de la cuvette emboutie autour des trois dernières vis du bas (a, y) [M N14NX, N2PD de derrière]


def prof_creux(y, a):
    """profondeur de la cuvette : .15 [E], aux parois douces, plus raides devant le joint du bout ; elle s'efface en haut, derrière l'emplanture de la profondeur."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); P = np.stack([a, y], -1)[..., None, :]; A, d = CREUX[:-1], np.diff(CREUX, axis=0); t = np.clip(((P - A) * d).sum(-1) / (d * d).sum(-1), 0, 1); r = np.linalg.norm(P - A - t[..., None] * d, axis=-1).min(-1)
    m = (a < CREUX[0, 0]) & (a > CREUX[-1, 0]) & (y > np.interp(-a, -CREUX[:-1, 0], CREUX[:-1, 1])); f = lambda k: (lambda q: q * q * (3 - 2 * q))(np.clip(k, 0, 1)); return np.where(m, .15 * f(r / np.interp(-a, [380.6, 382.2, 384.9, 385.7, 386.12], [.62, .75, .55, .24, .22])) * f((19.0 - y) / .6), 0)


def anneau_peau():
    """angles des sommets du bord arrière de la peau du fuselage (même loi que bord_transversal, dans pieces_fus_peau.py) : le cône part exactement de ces points, sans fissure."""
    j = float(S.theta_y(F.JOINT_BAS["AR"][-1][1], A_CONE, 1)); r = float(T.demi(A_CONE)) / math.pi; t = [np.linspace(p, q, max(1, math.ceil((q - p) * r * 1.25 / .9)) + 1) for p, q in ((0, j), (j, math.pi))]; t = np.r_[t[0], t[1][1:]]; return np.r_[-t[::-1], t[1:]]


def cone():
    """coque en composite, du dernier cadre du fuselage au bout coupé en biais, aux bords arrondis ; cuvette autour des vis, sous l'emplanture ; joint avant : un trait gris foncé de .09 in [M N14NX]."""
    a, z = np.array([(A_CONE, 3), (-364.4, 3), (-365.255, 3), (-365.345, 3), (-367, 3), (-369.5, 3), (-372.5, 3), (-376, 3), (-378, 2), (-379.5, 2), (-380.35, 1), (-380.62, 3), (-380.85, 1), (-381.15, 1), (-381.6, 2), (-382.3, 1), (-383.2, 3), (-384.1, 1), (-384.8, 2), (-385.3, 1), (-385.65, 2), (-385.9, 1), (-386.12, 1), (A_FIN, 3), (-386.9, 2), (-388.0, 3), (-389.6, 2), (-391.6, 3), (-394, 3)]).T      # rangs, et leur portée : 1, la cuvette seule ; 2, le dessous aussi ; 3, le tour complet
    yb = np.interp(-a, [376, 380.6, 381.5, 383.5, 385, 386.2], [16.2, 16.1, 15.78, 15.50, 15.62, 15.95]); c = np.stack([th_y(yb + e, a) for e in (1.32, .98, .70, .45, .22, 0)], 1); c[a < A_FIN - .1] = c[a > A_FIN - .1][-1]      # six colonnes serrées dans la cuvette
    k = np.linspace(0, 1, 13); h = np.concatenate([c[:, :1] * (k - .10 * np.sin(np.pi * k)), c[:, 1:], c[:, 5:] + (np.pi - c[:, 5:]) * np.linspace(0, 1, 13)[1:]], 1); th = np.concatenate([-h[:, ::-1], h[:, 1:]], 1); P = coque(th, a[:, None]); P = coque(th, a[:, None], -prof_creux(P[..., 1], P[..., 2])); n = th.shape[1] // 2; e, C, r = th[-1], np.array([0, 20.25]), .24

    def bout(z):
        """points de la coque à la distance z devant le plan du bout."""
        u = np.full(len(e), -402.5)
        for _ in range(30): u = .5 * u + .5 * (A_BOUT(coque(e, u)[:, 1]) + z)
        return coque(e, u)

    def rentre(q, z, d): v = q[:, :2] - C; q = q.copy(); q[:, :2] -= v * (d / np.linalg.norm(v, axis=1))[:, None]; q[:, 2] = A_BOUT(q[:, 1]) + z; return q
    q = bout(r); L = [coque(e, a[-1] + (q[:, 2] - a[-1]) * t) for t in (.28, .54, .78)] + [q] + [rentre(bout(r * (1 - sn(f))), r * (1 - sn(f)), r * (1 - cs(f))) for f in (30, 60, 90)] + [rentre(bout(0), 0, r + .05)]; P = np.concatenate([P, np.array(L)]); P[:, -1] = P[:, 0]; Z = S.point(anneau_peau(), A_CONE); Z[-1] = Z[0]; s = arc(Z[None], 1)[0]; s -= s[len(Z) // 2]; g = Z.copy(); v = g - [0, 18.0, 0]; v[:, 2] = 0; g = g - .04 * v / np.linalg.norm(v, axis=1)[:, None]; g[:, 2] = A_CONE - .12; g[-1] = g[0]
    z = np.r_[z, np.full(len(P) - len(z), 3)]; j = np.abs(np.arange(2 * n + 1) - n); k = np.where(j < 12, 3, np.where(j < 19, 1, 2)); L = arc(P, 1); L -= L[:, n:n + 1]
    return tresse(P, np.stack([L, -P[..., 2]], -1), [np.where(z[1:] >= i)[0] + 1 for i in k], EXT, (Z, np.c_[s, -Z[:, 2]]), (2, 3, "gris_boitier")) + bouche(P[-1, :-1], EXT) + nappe(np.stack([g, Z]), EXT) + bouche(g[:-1], NOIR)


# ================================================================== emplanture du plan horizontal
def crete(t, c):
    """ligne où la face c du plan (1 dessus, -1 dessous) rencontre la coque, à la distance t derrière le bord d'attaque : x, y, a."""
    t = np.asarray(t, float); x = np.full(t.shape, 7.0)
    for _ in range(40): a = ba_plan(x) - t; x = .5 * x + .5 * coque(th_y(y_plan(x, a, c), a), a)[..., 0]
    a = ba_plan(x) - t; return x, y_plan(x, a, c), a


def arete_coin(u):
    """arête du coin entre coque et plan, à la distance u derrière le bord d'attaque, comptée < 0 dessus et > 0 dessous."""
    u = np.asarray(u, float); X = [np.stack(crete(np.abs(u), k), 1) for k in (1, -1)]; return np.where(u[:, None] < 0, *X)


def coin(u, wf, tf, tp, hf, hp, fond=.10):
    """repères du coin entre coque et plan le long de l'emplanture. u : distance derrière le bord d'attaque, comptée < 0 dessus et > 0 dessous.
    Rend f(w, d) -> point de la coque à la distance w de l'arête et à la hauteur d ; p(w, d) -> point du plan ; C, arête ; N, fond.
    Tangentes et normales sont prises suivant r, racine de la distance : le profil y est lisse, même au bord d'attaque."""
    u = np.asarray(u, float); r = np.sign(u) * np.sqrt(np.abs(u)); q = lambda r: r * np.abs(r); C = arete_coin(u); x, y, a = C.T; T_ = arete_coin(q(r + .08)) - arete_coin(q(r - .08)); T_ /= np.linalg.norm(T_, axis=1)[:, None]; Nf = nor_coque(th_y(y, a), a); D = np.cross(Nf, T_); D /= np.linalg.norm(D, axis=1)[:, None]
    ac = np.minimum(a, ba_plan(x) - 3.0); G = np.stack([x, milieu_plan(x, ac), ac], 1); D = np.where(((C - G) * D).sum(1)[:, None] < 0, -D, D)

    def f(w, d): Q = C + D * np.broadcast_to(w, u.shape)[:, None]; return coque(th_y(Q[:, 1], Q[:, 2]), Q[:, 2], d)

    def p(w, d):
        xq = x + np.broadcast_to(w, u.shape); g = lambda r, x: np.stack([x, np.where(r < 0, y_plan(x, ba_plan(x) - r * r, 1), y_plan(x, ba_plan(x) - r * r, -1)), ba_plan(x) - r * r], 1); n = np.cross(g(r + .03, xq) - g(r - .03, xq), g(r, xq + .05) - g(r, xq - .05)); return g(r, xq) + n / np.linalg.norm(n, axis=1)[:, None] * np.broadcast_to(d, u.shape)[:, None]
    return f, p, C, Nf, D


def concave(A, C, B_, n):
    """n points d'un congé (Bézier) de A vers B_, tangent aux deux faces du coin C (extrémités exclues)."""
    k = np.linspace(0, 1, n + 2)[1:-1, None, None]; return list((1 - k) ** 2 * A + 2 * k * (1 - k) * C + k ** 2 * B_)


A_JOINT = -365.3                                                                   # joint entre le fuselage et le cône [M N14NX]
_UC = np.r_[-12.4, -11.5, -10.84, -9.74, -8.12, -6.5, -4.9, -3.55, -3.04, -2.84, -2.47, -1.82, -1.21, -.88, -.63, -.42, -.32, -.25, -.17, -.13, -.10, -.07, -.05, -.03, -.013, -.005, 0, .006, .02, .05, .09, .15, .23, .33, .46, .72, 1.13, 1.77, 3.1, 4.75, 6.4, 8, 9.6, 11.26, 12.4]      # rangs du collet, du dessus au dessous : serrés au nez, où il tourne de 10° au plus d'un rang à l'autre
_u = lambda *p: S.pchip(*np.array(p, float).T)                                     # courbe lisse par ces points
W_BRIDE = _u((-12.4, 1.85), (-8.3, 1.95), (-4.6, 2.15), (-2, 2.05), (-1, 2.1), (0, 2.5), (.4, 2.6), (1, 2.6), (2, 2.5), (4, 2.35), (8, 1.95), (12.4, 1.55))      # largeur de la bride sur la coque [M]
W_CONGE = _u((-12.4, .3), (-10.7, .75), (-8.3, .85), (-4.6, 1.05), (-1, 1.15), (0, 1.3), (.4, 1.25), (1, 1.0), (2, .8), (4, .6), (8, .48), (10.7, .42), (12.4, .2))      # départ du congé [M]
W_LEVRE = _u((-12.4, .42), (-10.7, 1.5), (-8.5, 2.1), (-6.5, 2.7), (-4.7, 3.2), (-3.07, 3.4), (-2, 2.8), (-1, 1.95), (-.4, 1.2), (0, .80), (.4, .78), (1, .75), (2, .70), (3.07, .66), (4.7, .62), (6.5, .56), (8.5, .50), (10.7, .42), (12.4, .30))      # lèvre sur le plan : dessous, elle serre le fuselage, presque droite [M N14NX, F-HAHF, N961PG, N960DH] ; [E dessus]


def collet():
    """congé d'emplanture gauche : bride vissée sur la coque, congé concave, lèvre arrondie sur le plan ; il contourne le bord d'attaque."""
    u = _UC; f, p, C, Nf, D = coin(u, 0, 0, 0, 0, 0); wf, tf, wl = W_BRIDE(u), W_CONGE(u), W_LEVRE(u); A, Bp = f(tf, .055), p(np.maximum(wl - .32, .45 * wl), .10); K = C + .06 * Nf; L = [f(wf, -.03), f(wf - .005, .035), f(wf - .05, .055), f(.5 * (wf + tf), .055), A] + concave(A, K, Bp, 5) + [p(wl - .08, .10), p(wl - .012, .07), p(wl, -.03), C - .12 * Nf]
    G = np.stack(L + L[:1], 1)
    for i in (0, -1): e = A_JOINT + .02 - G[i, :, 2]; G[i, :, 2] += e; G[i, :, 0] += .165 * e      # bouts droits, contre le joint avant du cône
    return nappe(G, EXT, ref=4) + bouche(G[0, :-1], NOIR) + bouche(G[-1, :-1], NOIR)      # les bouts, sombres, sont la fente du joint [M N2PD]


H_JOINT = {1: ([12.4, 13.42, 13.65, 13.87, 15, 17, 19, 21, 23, 25, 26.4], [.15, .16, .28, .385, .41, .44, .465, .455, .445, .43, .385]), -1: ([13.8, 14.5, 15.3, 16.5, 18, 21, 24, 25.5, 26.6], [.05, .14, .28, .37, .42, .44, .44, .41, .36])}      # hauteur du joint noir entre le cône et le plan, dessous (1) et dessus (-1) [M N2PD de derrière et de profil]


def joint_cone(s):
    """joint de caoutchouc entre le cône et le plan, derrière le congé d'emplanture (s = -1 dessus, 1 dessous) : bande noire un peu bombée, aux deux bouts coupés ; devant, dessous, un filet mince rejoint le congé."""
    u = lie(12.46, 13.42, 13.65, 13.87, 14.7, 15.9, 17.3, 19, 21, 23, 24.8, 26, 26.4) if s > 0 else lie(13.8, 14.4, 15.0, 15.8, 17, 18.5, 20.5, 22.5, 24.3, 25.6, 26.4); f, p, C, Nf, D = coin(s * u, 0, 0, 0, 0, 0); g = np.interp(u, *H_JOINT[s]); lo, hi = np.zeros(len(u)), np.full(len(u), 1.6)
    for _ in range(30): w = .5 * (lo + hi); Q = f(w, 0); m = -s * (Q[:, 1] - y_plan(Q[:, 0], Q[:, 2], -s)) < g; lo, hi = np.where(m, w, lo), np.where(m, hi, w)
    L = [f(w, -.03), f(w - .015, .03), f(.86 * w, .065), f(.56 * w, .085), f(.26 * w, .08), p(.085, 0), p(.075, -.05), C - .12 * Nf]; G = np.stack(L + L[:1], 1); return nappe(G, "joint_caoutchouc", ref=3) + bouche(G[0, :-1], "joint_caoutchouc") + bouche(G[-1, :-1], "joint_caoutchouc")


# ================================================================== pied de dérive, tablier sous la direction
def pied_derive(a):
    """rencontre du flanc de la dérive et du toit : x, y."""
    a = np.asarray(a, float); y = np.full(a.shape, 29.0)
    for _ in range(12): x = x_derive(y, a); y = S.toit(x, a)[:, 1]
    return x, y


def joint_pied():
    """joint noir au pied de la dérive, à gauche."""
    a = np.r_[-302.15, np.linspace(-304, -341, 13), -343.6]; x, y = pied_derive(a); h = np.interp(-a, [302.1, 306, 335, 343.8], [.22, .46, .42, .24]); F1, F2, F3 = sur_derive(y + h, a, -.03), sur_derive(y + h - .02, a, .035), sur_derive(y + .35 * h, a, .10); R1, R2 = S.toit(x + .12 + .45 * h, a, .03), S.toit(x + .14 + .45 * h, a, -.03); G = np.stack([F1, F2, F3, R1, R2, F1], 1); return nappe(G, "joint_noir", ref=2) + bouche(G[0, :-1], "joint_noir") + bouche(G[-1, :-1], "joint_noir")


def bouchons_pied():
    """obturateur rond et petit trou de purge au pied de la dérive, à gauche [M N14NX]."""
    return somme([revolution([(-.05, 0), (-.05, r), (.012, r), (.03, r - .03), (.03, .72 * r), (.015, .66 * r), (.015, 0)], n, "caoutchouc_noir").T(repere(tuple(sur_derive(y, a)), tuple(nor_derive(y, a)), (0, 0, 1))) for y, a, r, n in ((31.32, -339.9, .44, 24), (29.35, -341.08, .09, 10))])


Y_TAB = lambda a: 28.20 + (np.asarray(a, float) + 343.3) * .0517                    # dessus du tablier : droit d'un bout à l'autre, un demi-pouce de jour sous le bord de la gouverne [M N14NX, F-HAHF]


def tablier():
    """tablier en relief sous la gouverne de direction : flancs droits, effilé vers l'arrière, bout étroit aux coins arrondis."""
    a = lie(-344.25, -344.32, -348, -352, -356, -360, -364, -367.0, -367.45, -367.75, -367.93, -368.0); w = np.interp(-a, [345, 350, 356, 362, 367, 367.45, 367.75, 367.93, 368.0], [2.3, 2.1, 1.68, 1.27, .93, .89, .80, .69, .62]); y = Y_TAB(a) - np.where(a > -344.4, .14, 0); e = np.where((a > -344.3) | (a < -367.97), .07, 0); P = []      # bout à a = -368 et largeurs [M cinq photos] ; devant, contre le pied de la dérive, le dessus s'abaisse un peu : passage du bas de la gouverne braquée à fond [M N14NX]
    for a_, w_, y_, e_ in zip(a, w, y, e):
        b = w_ + .16; yb = float(coque(th_x(b, a_), a_)[1]) - .12; g = np.array([(b, yb), (w_ + .03, y_ - .10 - e_), (w_ - .02 - e_ * .5, y_ - .02 - e_), (w_ - .11 - e_, y_ - e_), (w_ * .5, y_ + .02 - e_), (0, y_ + .03 - e_)]); P.append(np.array([(x, y2, a_) for x, y2 in g] + [(-x, y2, a_) for x, y2 in g[:-1][::-1]]))
    P = np.array(P); return nappe(P, EXT, ref=5, V=-P[:, 0, 2]) + echelle(P[:, 0], P[:, -1], NOIR) + bouche(P[0], EXT) + bouche(P[-1], EXT)


# ================================================================== feu de queue
C_FEU = np.array([0, 20.2, -402.4]); N_FEU = np.array([0, -.17, -1.0]) / math.hypot(1, .17)      # centre de la bague et axe du feu [M N2PD de profil]


def feu():
    """feu arrière blanc, au bout biais du cône : bague de métal large et plate, à deux encoches de démontage, réflecteur clair, deux rangées de petites diodes de part et d'autre d'un bloc central, glace en dôme [M 960 vu de derrière, guide Daher p. 45 ; N2PD]."""
    M = repere(tuple(C_FEU), tuple(N_FEU), (0, 1, 0)); q = revolution([(-.40, .985), (.105, .985), (.143, .968), (.156, .935), (.156, .845), (.143, .812), (.105, .795), (-.40, .795)], 40, "alu_brosse", ferme=True) + revolution([(0, 0), (0, .56), (.03, .72), (.03, .84), (-.10, .84), (-.10, 0)], 32, "peinture_blanche", seuil=40)
    pv = lambda x, y, lx, ly, z0, z1, fin, c=.012: boite((x - lx / 2, x + lx / 2), (y - ly / 2, y + ly / 2), (z0, z1), fin, c)      # x vers le haut, y en travers
    e = pv(0, 0, .36, .27, -.02, .52, "diode_blanche", .02)                         # e : ce qui s'allume, bloc central et petites diodes
    for s in (1, -1): q = q + pv(0, s * .40, .19, .36, -.02, .44, "noir_brillant") + pv(0, s * .845, .11, .085, .06, .160, "noir_satin", 0)
    for x, n in ((.45, 6), (-.41, 5)):
        l = .128 * n; q = q + pv(x, 0, .33, l + .04, -.02, .42, "peinture_blanche")
        for i in (-.5, .5):
            for k in range(n): e = e + pv(x + i * .150, (k - (n - 1) / 2) * l / n, .125, .104, .41, .47, "diode_blanche", 0)
    t = np.array([75, 58, 42, 26, 10]); g = revolution([(1.155, 0)] + [(.38 + .775 * sn(a), .775 * cs(a)) for a in t] + [(.30, .775), (.04, .775), (.04, .735), (.30, .735)] + [(.38 + .735 * sn(a), .735 * cs(a)) for a in t[::-1]] + [(1.115, 0)], 36, "verre_feu")
    return q.T(M), g.T(M), e.T(M)


# ================================================================== petites pièces : outils
class Sur:
    """maillage visé par des rayons : place et normale exactes des vis, des ferrures et des joints peints."""

    def __init__(self, *p): p = somme(p); self.b = BVHTree.FromPolygons([Vector(v) for v in p.v], p.f)

    def vise(self, O, D):
        O = np.atleast_2d(np.asarray(O, float)); D = np.broadcast_to(np.asarray(D, float), O.shape); P, N = [], []
        for o, d in zip(O, D):
            r = self.b.ray_cast(Vector(o), Vector(d)); assert r[0] is not None, ("rayon perdu", tuple(o), tuple(d)); n = np.array(r[1]); P.append(np.array(r[0])); N.append(n if n @ d < 0 else -n)
        return np.array(P), np.array(N)

    def flanc(self, y, a, cote=1): y, a = np.broadcast_arrays(np.atleast_1d(np.asarray(y, float)), np.asarray(a, float)); return self.vise(np.stack([np.full(y.shape, 60.0 * cote), y, a], 1), (-cote, 0, 0))
    def haut(self, x, a, s=1): x, a = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.asarray(a, float)); return self.vise(np.stack([x, np.full(x.shape, 160.0 * s), a], 1), (0, -s, 0))      # s = 1 : vu de dessus ; -1 : vu de dessous


def plaque(C, w0, w1, f, fin, r=.04, n=2, dos=True, fin_haut=None, appui=0):
    """plaque à bord arrondi : contour C dans (u, v), entre les hauteurs w0 et w1 ; f(u, v, w) -> points de H ; dos=False : dessous à arête vive, noyé ; appui : bande plate le long du bord, qui garde le lissage de la face."""
    C = np.asarray(C, float); s = (C[:, 0] * np.roll(C[:, 1], -1) - C[:, 1] * np.roll(C[:, 0], -1)).sum(); C = C if s > 0 else C[::-1]; e = np.roll(C, -1, 0) - C; e /= np.linalg.norm(e, axis=1)[:, None]; q = np.stack([e[:, 1], -e[:, 0]], 1); p = np.roll(q, 1, 0); m = (p + q) / np.maximum(1 + (p * q).sum(1), .4)[:, None]; t = np.linspace(0, 90, n + 1)
    A = ([(r * (1 - sn(a)), w0 + r * (1 - cs(a))) for a in t] if dos else [(0, w0)]) + [(r * (1 - cs(a)), w1 - r * (1 - sn(a))) for a in t]
    if appui: A = ([(r + appui, w0)] if dos else []) + A + [(r + appui, w1)]
    G = np.stack([f(*(C - d * m).T, np.full(len(C), w)) for d, w in A]); G = np.concatenate([G, G[:, :1]], 1); return nappe(G, fin) + bouche(G[-1, :-1], fin_haut or fin) + bouche(G[0, :-1], fin)


def cordon(L, A, B, NA, NB, s, fin=EXT, bombe=False, h=.010, noie=.03):
    """congé le long du coin L entre deux faces : A et B, directions unitaires le long des faces en s'éloignant du coin ; NA, NB, leurs normales ; s, largeur (par point) ; h, hauteur de la lèvre sur la face A ; noie, profondeur de la base sous les deux faces ; bouts fermés."""
    L, A, B, NA, NB = (np.broadcast_to(np.asarray(q, float), np.shape(L)) for q in (L, A, B, NA, NB)); k = np.linspace(0, 1, 5)[1:-1, None, None]; s = np.broadcast_to(np.asarray(s, float).reshape(-1, 1), (len(L), 1)); a, b = L + s * A, L + s * B
    m = [L + s * (cs(t) * A + sn(t) * B) for t in (0, 22, 45, 68, 90)] if bombe else [a + h * NA] + [(1 - q) ** 2 * (a + h * NA) + 2 * q * (1 - q) * (L + .04 * s * (A + B)) + q ** 2 * (b + .010 * NB) for q in k] + [b + .010 * NB]
    G = np.stack([a - noie * NA] + m + [b - noie * NB, L - (noie + .01) * (NA + NB), a - noie * NA], 1); return nappe(G, fin, ref=3) + bouche(G[0, :-1], fin) + bouche(G[-1, :-1], fin)


def repete(v, PN, X=(0, 0, 1), h=0.0, tourne=37.0):
    """répète la pièce v aux points PN = (P, N), chaque fois tournée un peu plus : les empreintes des vraies vis n'ont pas toutes la même orientation."""
    return somme([v.T(repere(tuple(p + h * n), tuple(n), tuple(X)) @ rot("Z", tourne * i)) for i, (p, n) in enumerate(zip(*PN))])


unit = lambda v: v / np.linalg.norm(v, axis=-1)[..., None]


# ================================================================== bandes et pastilles : joints, vis et rivets (planches TBM960_TOLE, lettres H et N, et TBM960_COUTURES, lettre U)
import rubans as RB


TETE_MM = dict(vis_doree=6.5, vis_inox=6.5, vis_peinte_4=4.5, vis_peinte_8=8.5)      # diamètre de la tête dessinée sur la planche


def decal(*ps):
    """réunit des décalcomanies : chaque face garde le sens que la pose lui a donné."""
    q = somme(ps); q.sens = True; return q


def miroir(p): return decal(p.T(np.diag([-1.0, 1, 1, 1])))


def filet(PN, bande="joint_tole", k=1.0, ferme=False, leve=.006):
    """bande de tôlerie le long de la ligne PN = (points, normales) ; k agrandit ou affine le motif, en long comme en travers."""
    P, N = (np.asarray(q, float) for q in PN); q = RB.ruban(P / k, N, bande, ferme=ferme, leve=leve / k); q.v = q.v * k; return decal(q)


def tetes(PN, bande="vis_doree", d=None, leve=.004, tour=0.0):
    """têtes de vis en décalcomanies, deux triangles pièce, aux points PN = (points, normales) ; d : diamètre de la tête, en pouces (celui de la planche par défaut). Comme sur l'avion, deux empreintes voisines n'ont pas la même orientation."""
    P, N = (np.atleast_2d(np.asarray(q, float)) for q in PN); N = unit(np.broadcast_to(N, P.shape)); b = RB.B[bande]; k = 1.0 if d is None else d * 25.4 / TETE_MM[bande]; c = .5 * b["haut_mm"] / 25.4 * k; du = .5 * b["haut_mm"] / b["tuile_mm"]; V, Fa, UV = [], [], []
    for i, (p, n) in enumerate(zip(P, N)):
        x = np.array([0, 0, 1.0]) if abs(n[2]) < .9 else np.array([1.0, 0, 0]); x = unit(x - (x @ n) * n); y = np.cross(n, x); t = math.radians(tour + i * 137.5); x, y = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t); u = (i % b["motifs"] + .5) / b["motifs"]; o = len(V); q = p + leve * n
        V += [q - (x + y) * c, q + (x - y) * c, q + (x + y) * c, q - (x - y) * c]; Fa.append((o, o + 1, o + 2, o + 3)); UV.append([(u - du, b["v0"]), (u + du, b["v0"]), (u + du, b["v1"]), (u - du, b["v1"])])
    return decal(Piece().ajoute(np.array(V), Fa, UV, RB.FIN.get(b.get("lettre")) or "couture"))


def rondes(PN, d=.60, tete=.36, bande="vis_doree"):
    """vis à tête fraisée dans sa rondelle cuvette claire : la rondelle est une tête d'inox agrandie, dont la tête posée dessus cache l'empreinte [P N14NX]."""
    return decal(tetes(PN, "vis_inox", d, .004), tetes(PN, bande, tete, .0085, 20.0))


def sur_coque(th, a): return coque(th, a), nor_coque(th, a)


def sur_toit(x, a): P = S.toit(x, a); return P, unit(S.toit(x, a, 1.0) - P)


def sur_ventre(x, a): P = S.ventre(x, a); return P, unit(S.ventre(x, a, 1.0) - P)


def flanc_d(y, a, cote=1, d=0.0): return sur_derive(y, a, d, cote), nor_derive(*np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)), cote)


def face_p(x, a, c, d=0.0): return sur_plan(x, a, c, d), nor_plan(*np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)), c)


# ================================================================== quilles ventrales, porte de visite arrière
N_QUI = np.array([1, .231, .0661]) / math.sqrt(1 + .231 ** 2 + .0661 ** 2); E_QUI = .12                    # normale du plan, demi-épaisseur [M]
YB_QUI = lambda a: -22.0 - .2860 * (np.asarray(a, float) + 278.2)                  # bord inférieur [M]
X_QUI = lambda y, a: 8.2 - .231 * (np.asarray(y, float) - YB_QUI(a))                 # plan incliné de 13° [M] [R]
AV_QUI = lambda y: -274.3 + .709 * (np.asarray(y, float) + 16.5)                     # bord avant, bord arrière, joint de la partie démontable [M]
AR_QUI = lambda y: -331.0 + .5 * (.3 - np.asarray(y, float))
AJ_QUI = lambda y: -313.8 + .325 * (np.asarray(y, float) + 5.05)


def sur_quille(y, a, w=0.0): y, a, w = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float), np.asarray(w, float)); return np.stack([X_QUI(y, a), y, a], -1) + w[..., None] * N_QUI


def pied_quille(fa, w=0.0):
    """rencontre d'une face de la quille (à w du plan moyen) et du ventre ; fa : liste de a, ou de fonctions a(y). Rend y, a."""
    fa = list(fa); y = np.full(len(fa), -6.0)
    for _ in range(7): a = np.array([float(f(v)) if callable(f) else f for f, v in zip(fa, y)]); y = S.ventre(sur_quille(y, a, w)[:, 0], a)[:, 1]
    return y, np.array([float(f(v)) if callable(f) else f for f, v in zip(fa, y)])


Y_PLAT = lambda a: -13.33 - .2925 * (np.asarray(a, float) + 284.7)                  # haut de la partie plane, dehors [M N14NX, F-HAHF]
H_TRAIT = lambda a: np.interp(-np.asarray(a, float), [300, 314.4, 320, 325, 329.3], [.12, .21, .31, .40, .46])      # trait clair (petite marche) au-dessus d'elle : il s'en écarte vers l'arrière [M N14NX]
VIS_QUILLE = np.array([(-3.55, -315.7), (-2.43, -318.6), (-1.73, -321.3), (-.99, -323.9), (-.29, -326.6), (.35, -329.3)])      # six vis de la porte de visite sur le raccord de chaque quille (y, a) [M N14NX ; nombre et place : N2PD de derrière]


def raccord_quille():
    """raccord de pied, dehors : pan oblique du ventre au haut de la partie plane, coupé d'une petite marche ; il porte les vis de la porte de visite, une par rang [M N14NX, F-HAHF, N2PD de derrière] [E largeur sur le ventre]."""
    q = Piece()
    for a0, a1 in ((-273.95, -313.74), (-313.84, -330.9)):
        a = np.r_[a0, a0 - 1.4, np.linspace(a0, a1, 11)[1:-1], a1 + .25, a1] if a0 > -300 else np.r_[a0, a0 - .25, VIS_QUILLE[:, 1], a1 + .7, a1]; k = np.interp(-a, [273.95, 275.35], [.10, 1]); y, _ = pied_quille(a, E_QUI); h = au_dela(np.where(a < -330.8, -331.45, a), .9 * np.interp(-a, [273.95, 275.35, 326, 330.9], [.10, 1, 1, .15])); b = sur_quille(y - k * (y - Y_PLAT(a)), a, E_QUI); C = sur_quille(y, a, E_QUI)
        d = h - b; N = np.cross(np.gradient(b, axis=0), d); N /= np.linalg.norm(N, axis=1)[:, None]; N = np.where(((b + .5 * d - C) * N).sum(1)[:, None] < 0, -N, N); u = (H_TRAIT(a) / (y + .25 - Y_PLAT(a)))[:, None]; m = .045 * k[:, None]
        G = np.stack([h + [0, .06, 0], h + .012 * N, b + u * d + m * N, b + (u - .02) * d + .004 * N, b + .010 * N_QUI, b - .03 * N_QUI, C + [-.05, .07, 0], h + [0, .06, 0]], 1); q = q + nappe(G, EXT, ref=2) + bouche(G[0, :-1], EXT) + bouche(G[-1, :-1], EXT)
    return q


def quille():
    """quille gauche, en deux parties : l'arrière se démonte avec la porte de visite ; pan de raccord dehors, bourrelet à encoches dedans."""
    f = lambda a, y, w: sur_quille(y, a, w); k0 = np.linspace(0, 1, 9)[1:-1]; k1 = np.linspace(0, 1, 5)[1:-1]; y, a = pied_quille([AV_QUI] + list(-273.4 - 40.4 * k0) + [AJ_QUI] + list(-313.8 - 17.9 * k1) + [AR_QUI]); y = y + .15; j = 8; yb = -11.25; aj = lambda q: AJ_QUI(q)
    C1 = [(float(AV_QUI(y[0])), y[0])] + list(zip(a[1:j], y[1:j])) + [(float(aj(y[j])) + .035, y[j]), (float(aj(yb)) + .035, yb), (-278.2, -22.0)]; C2 = [(float(aj(y[j])) - .035, y[j])] + list(zip(a[j + 1:-1], y[j + 1:-1])) + [(float(AR_QUI(y[-1])), y[-1]), (-326.8, -8.1), (float(aj(yb)) - .035, yb)]
    q = raccord_quille()
    for C, R in ((C1, {len(C1) - 1: .18}), (C2, {len(C2) - 2: .18})): q = q + plaque(T.arrondi(C, [R.get(i, 0) for i in range(len(C))], .06), -E_QUI, E_QUI, f, EXT, r=.045, appui=.03)
    for w, s0, bombe, seg in ((-1, .24, True, ((-273.95, -313.25), (-314.35, -325.2), (-325.8, -330.9))),):
        for a0, a1 in seg:
            a = np.linspace(a0, a1, max(4, int(abs(a1 - a0) / 4) + 1)); a = np.r_[a[0], a[0] - .25, a[1:-1], a[-1] + .25, a[-1]]; s = np.interp(-a, [273.95, 274.6, 330.2, 330.9], [.10, 1, 1, .10]) * s0; y, a = pied_quille(a, w * E_QUI); L = sur_quille(y, a, w * E_QUI); L[:, 2] = a; g = S.ventre(L[:, 0] + w * .3, a); A = unit(g - np.stack([L[:, 0], y, a], 1)); t = np.gradient(L, axis=0); NB = np.broadcast_to(w * N_QUI, L.shape); B = np.cross(NB, unit(t)); B = np.where(B[:, 1:2] > 0, -B, B); NA = np.cross(A, unit(t)); NA = np.where(NA[:, 1:2] > 0, -NA, NA); q = q + cordon(L, A, B, NA, NB, s, EXT, bombe, .035, .05)
    return q


A_OUIES = (-331.9, -325.2, -318.6)                                                  # lèvre arrière des trois rangs d'ouïes [M vue arrière N2PD]


def ouies():
    """ouïes d'aération de la porte de visite arrière : six groupes de trois écopes emboîtées, ouvertes vers l'arrière, peintes aussi à l'intérieur, fond noir [M N2PD]."""
    u = np.array([-1, -.96, -.85, -.6, 0, .6, .85, .96, 1]); h = .07 + .30 * (1 - np.abs(u) ** 4.5) ** .9; v = np.array([0, .18, .50, 1.0]); g = 1 - (1 - v) ** 2; m = len(u); D = np.stack([np.full(m, -.03)] + [.05 + (h - .05) * q for q in g] + [.05 + .88 * (h - .05), .05 + .52 * (h - .05), np.full(m, .05), np.full(m, .05), np.full(m, -.03)], 1); A = np.array([.845] + list(.845 * (1 - v)) + [.012, .34, .34, .012, .012]); P = []
    for a0 in A_OUIES:
        for k in range(3):
            for x0 in (2.75, -2.75): P.append((x0 + 2.05 * u[:, None] * np.ones(len(A)), a0 + .85 * k + A[None] * np.ones((m, 1)), D))
    X, Aa, Dd = (np.array([p[i] for p in P]) for i in range(3)); Dd = np.minimum(Dd, .5); G = S.ventre(X, Aa, Dd); q = Piece(); fv = "ventre_ext"
    for p in G: q = q + nappe(p[:, :6], fv) + nappe(p[:, 5:9], fv) + nappe(np.concatenate([p[:, 8:], p[:, :1]], 1), NOIR) + bouche(p[0], fv) + bouche(p[-1], fv)
    return q


def au_dela(a, w, cote=1):
    """points de la peau à la distance w au-delà du pied de la quille (vers l'extérieur)."""
    a = np.asarray(a, float); y, _ = pied_quille(np.clip(a, -331.6, -273.6), E_QUI); x = X_QUI(y, np.clip(a, -331.6, -273.6)) + E_QUI; p, q = S.ventre(x, a), S.ventre(x + .3, a); c = .3 / np.linalg.norm(q - p, axis=1); return S.ventre(x + np.asarray(w, float) * c, a, .0) * [cote, 1, 1]


def vis_ventre(ql):
    """dessous arrière : vis peintes de la porte de visite (colonne du milieu, coutures avant et arrière, raccords des quilles) ; deux vis claires du dessous du cône ; deux trous de purge."""
    x = np.array([0, 0, 0, 0, 2.85, -2.85, 5.5, -5.5, 4.1, -4.1]); a = np.array([-328.9, -322.3, -316.0, -314.75, -314.75, -314.75, -314.75, -314.75, -333.3, -333.3]); v = tetes(Sur(ql).flanc(*VIS_QUILLE.T, 1), "vis_peinte_8"); q = decal(tetes(sur_ventre(x, a), "vis_peinte_8"), v, miroir(v))
    a = np.array([-365.98, A_FIN + .44]); c = rondes(sur_coque(np.full(2, np.pi), a), .44, .26, "vis_inox"); return q, c, repete(revolution([(-.03, 0), (-.03, .19), (.012, .17), (.012, 0)], 12, NOIR), sur_ventre(np.array([.42, -.42]), np.array([-307.7, -307.7])))


# ================================================================== sur la dérive : antennes NAV, détecteur de givre
Y_NAV = 73.70                                                                      # plan de la lame, horizontal [M cinq photos, écart .3 in]


def antenne_nav():
    """demi-antenne NAV gauche : lame en flèche au nez renflé, bride en escalier vissée sur le flanc de la dérive, dessus et dessous. Rend la pièce, puis ses quatre vis."""
    ph = np.array([0, 30, 60, 84.0]); s = np.r_[-.03, .02, .06, .12, .20, .34, .54, .77, 1 - .027 * (1 - sn(ph))][:, None]; e = np.r_[np.ones(8), cs(ph)][:, None]; t = np.array([0, .008, .025, .055, .095, .15, .26, .5, .75, .92, .965, .988, 1.0])[None]; af, ar = -349.25 - 2.6 * s, -361.9 - 1.4 * s; a = af + (ar - af) * t; c = np.abs(ar - af)
    xr = x_derive(Y_NAV, a); x = xr + (8.14 + .009 * (-351.8 - a) - xr) * s; e0 = .30 + .30 * np.exp(-(np.maximum(s, 0) / .055) ** 2) * np.exp(-(t * c / 1.0) ** 2); w = np.minimum(np.minimum(t, 1 - t) * c / (.5 * e0), 1); h = .5 * e0 * np.sqrt(1 - (1 - w) ** 2) * e; H, B = (np.stack([x, Y_NAV + k * h, a], -1) for k in (1, -1)); G = np.concatenate([H, B[:, ::-1][:, 1:]], 1)
    fin = "antenne_blanche"; q = nappe(G, fin, ref=0, V=s) + echelle(H[0], B[0], fin) + echelle(H[-1], B[-1], fin); f = lambda u, v, w: sur_derive(v, u, w)
    for k, C, R in ((-1, [(-349.55, 0), (-349.85, .40), (-351.95, .50), (-352.35, 1.30), (-358.75, 1.38), (-358.95, .62), (-362.95, .55), (-362.95, 0)], [0, .20, .22, .25, .22, .12, .24, 0]), (1, [(-352.1, 0), (-352.45, .86), (-358.95, .86), (-359.15, .42), (-361.6, .40), (-361.6, 0)], [0, .26, .20, .10, .18, 0])): q = q + plaque(T.arrondi([(u, Y_NAV + k * v) for u, v in C], R, .12), -.05, .33 if k < 0 else .26, f, fin, r=.06, dos=False, appui=.03)
    a = np.linspace(-352.6, -358.6, 5)
    for k, d in ((1, .26), (-1, .33)): y = np.full(5, Y_NAV + k * .148); L = sur_derive(y, a, d); q = q + cordon(L, np.array([1.0, 0, 0]), np.array([0, k, 0.0]), np.array([0, k, 0.0]), np.array([1.0, 0, 0]), .17, fin)
    a = np.array([-353.8, -357.0]); y = np.r_[Y_NAV - .78, Y_NAV - .80, Y_NAV + .53, Y_NAV + .53]; a = np.r_[a, a]; return q, tetes(flanc_d(y, a, 1, np.array([.33, .33, .26, .26])), "vis_inox", .32)


GIVRE = (90.6, -368.1)                                                               # centre du détecteur de givre, à droite [M]


def detecteur_givre():
    """détecteur de givre, à droite de la dérive : embase ronde, mât profilé et sonde vibrante, tout noir [M F-HAHF, N961PG]. Rend la pièce, puis ses dix vis."""
    y, a = GIVRE; M = repere(sur_derive(y, a, 0, -1), nor_derive(y, a, -1), (0, 0, 1)); f = lambda u, v, w: np.stack([u, v, w], -1); k = np.linspace(0, 1, 12); s = k ** 1.7; h = .355 * np.sqrt(np.clip(s / .3, 0, 1) * (2 - np.clip(s / .3, 0, 1))) * np.where(s > .3, 1 - (np.maximum(s - .3, 0) / .7) ** 1.7 * .93, 1); X = 1.05 - 2.5 * s; C = np.r_[np.c_[X, h], np.c_[X, -h][::-1][:-1]]
    C2 = T.decale(T.direct(C), .10); q = revolution([(-.03, 0), (-.03, 1.38), (.05, 1.38), (.085, 1.345), (.07, 1.30), (.07, 0)], 40, "noir_satin") + plaque(C2, .03, .19, f, "noir_satin", r=.09, dos=False) + plaque(C, .10, 2.05, f, "noir_satin", r=.02, dos=False)
    q = q + revolution([(2.03, 0), (2.03, .18), (2.09, .18), (2.115, .155), (2.115, .12), (2.87, .12), (2.96, .10), (3.01, .055), (3.03, 0)], 16, "acier_sombre", seuil=50); t = np.array([*range(15, 375, 60), 45, 135, 225, 315]); r = np.r_[np.full(6, 2.95), np.full(4, 2.05)]; P = np.array([(M @ np.array([u, v, 0, 1.0]))[1:3] for u, v in zip(r * cs(t), r * sn(t))]); g = lambda i: flanc_d(P[i, 0], P[i, 1], -1)
    return q.T(M), decal(tetes(g(slice(0, 6)), "vis_doree", .36), tetes(g(slice(6, 10)), "vis_doree", .27))


# ================================================================== perditances
def perditance(p, n, d):
    """déperditeur statique de 240 mm : embase collée sur la tôle (point p sous le bout avant, normale n), corps gris fuselé, manchon, tige de carbone dirigée suivant d, bague de laiton, pointe noire [M N2PD, points triangulés ; N14NX]."""
    n, d = (np.asarray(v, float) / np.linalg.norm(v) for v in (n, d)); d = d - (d @ n) * n; d /= np.linalg.norm(d); M = repere(p, n, d)
    q = boite((.04, 2.28), (-.11, .11), (-.05, .30), "gris_boitier", .03)
    b = revolution([(0, 0), (0, .10), (.12, .16), (.75, .225), (1.6, .24), (2.75, .235), (3.5, .165), (4.15, .10), (4.15, .118), (4.52, .10), (4.56, .062), (8.85, .058), (8.85, .078), (9.15, .078), (9.15, .056), (9.40, .048), (9.45, 0)], 10, "gris_boitier", seuil=40, fins=["gris_boitier"] * 7 + ["caoutchouc_noir"] * 3 + ["composite_noir"] + ["cadmium_jaune"] * 3 + ["composite_noir"] * 2)
    return (q + b.T(repere((-.10, 0, .31), (cs(4.5), 0, sn(4.5)), (0, 1, 0)))).T(M)


# ================================================================== carénages, guignols et biellettes des tabs de profondeur
X_CAR = 42.18; _CAR = {k: S.pchip((0, .5, 1, 1.5, 2, 2.5, 3, 3.4, 3.8, 4.1, 4.3, 4.42, 4.5), v) for k, v in dict(T=(1.78, 1.82, 1.83, 1.82, 1.76, 1.63, 1.42, 1.20, .95, .72, .52, .36, .20), BO=(1.62, 1.60, 1.56, 1.50, 1.42, 1.28, 1.08, .90, .70, .51, .35, .22, .10), CO=(1.64, 1.62, 1.59, 1.54, 1.46, 1.35, 1.20, 1.06, .87, .68, .49, .30, .14), D=(1.68, 1.66, 1.63, 1.60, 1.55, 1.48, 1.36, 1.22, 1.00, .79, .57, .36, .18), BI=(1.17, 1.10, 1.02, .90, .74, .58, .43, .34, .26, .19, .14, .10, .05), CI=(1.66, 1.62, 1.57, 1.49, 1.38, 1.24, 1.07, .89, .66, .47, .34, .23, .12)).items()}      # demi-largeur à la peau, coin bas extérieur (écart, profondeur), fond, coin bas intérieur, par distance en avant de la ligne du tab [M : bouche et vis triangulées sur six photos ; arête et dessous sur les 960 N14NX et F-HAHF]


def sous(x, t, d, tab=False):
    """point à la profondeur d sous la profondeur gauche, à t en avant de la ligne du tab."""
    x, t, d = np.broadcast_arrays(np.asarray(x, float), np.asarray(t, float), np.asarray(d, float)); a = ligne_tab_prof(x) + t; return np.stack([x, y_plan(x, a, -1, tab) - d, a], -1)


def section_car(t, e=0.0, haut=-.03):
    """section du carénage à t, rentrée de e : 17 points du dehors vers le fuselage ; flanc extérieur presque d'aplomb, flanc intérieur penché, coins arrondis, fond bombé ; le bas de la bouche est un peu plus en arrière que le haut."""
    h, bo, co, m, bi, ci = (float(_CAR[k](t)) for k in ("T", "BO", "CO", "D", "BI", "CI")); r = .32; P2 = np.array([.5 * (bo - bi), m - e]); Q = []
    for s, b, c in ((1, bo, co), (-1, bi, ci)):
        P0, P1 = np.array([s * (h - e - (h - b) * (haut + .03) / (c + .03)), haut]), np.array([s * (b - .9 * e), c - e]); l1, l2 = np.linalg.norm(P0 - P1), np.linalg.norm(P2 - P1); k = min(r, .65 * l1, .75 * l2); f, g = P1 + k * (P0 - P1) / l1, P1 + k * (P2 - P1) / l2; Q.append(np.array([P0, .5 * (P0 + f), f] + [(1 - u) ** 2 * f + 2 * u * (1 - u) * P1 + u ** 2 * g for u in (.25, .5, .75)] + [g, .5 * (g + P2) + [0, .25 * (P2[1] - g[1])], P2]))
    q = np.vstack([Q[0], Q[1][:-1][::-1]]); w = float(np.interp(t, [0, 2], [1, 0])); g = sous(X_CAR + q[:, 0], t + w * (.12 - (.125 + .047 * q[:, 0]) * np.maximum(q[:, 1], 0)), q[:, 1]); return np.vstack([g, g[:1]])


def guignol():
    """carénage de biellettes sous la profondeur gauche : écope en goutte ouverte vers l'arrière, noire dedans, sa bride à trois oreilles et trois vis noires [M] et la vis du vérin de tab [E]."""
    R = [section_car(t) for t in (4.5, 4.46, 4.36, 4.2, 3.9, 3.5, 3.0, 2.4, 1.6, .8, 0)]; I = [section_car(t, e, .075) for t, e in ((0, .055), (.8, .10), (1.8, .13), (3.1, .16))]; q = nappe(np.array(R), EXT, ref=8) + nappe(np.array([R[-1], I[0]]), EXT) + nappe(np.array(I), NOIR, ref=8) + bouche(R[0][:-1], EXT) + bouche(I[-1][:-1], NOIR)
    V = [(44.33, 1.32), (40.03, 1.32), (42.17, 5.27)]; t = np.array([2.1, 2.5, 2.95, 3.4, 3.85, 4.25, 4.6]); b = _CAR["T"](np.minimum(t, 4.45)) + .28; o = lambda c, K: [(c[0] + .40 * sn(k), c[1] + .40 * cs(k)) for k in K]; g = np.vstack([[(X_CAR + 1.80, .13), (X_CAR + 1.95, .55)], o(V[0], (150, 115, 80, 50, 22)), np.stack([X_CAR + b, t], 1)]); C = np.vstack([g, o(V[2], (80, 48, 16, -16, -48, -80)), (g * [-1, 1] + [2 * X_CAR, 0])[::-1]])
    f = lambda x, t, d: sur_plan(x, ligne_tab_prof(x) + t, -1, d); q = q + plaque(C, -.045, .05, f, EXT, r=.02, n=1, dos=False)
    b = revolution([(-.02, 0), (-.02, .215), (.03, .215), (.035, .18), (.14, .175), (.17, .14), (.17, .08), (.11, .065), (.11, 0)], 12, "acier_phosphate"); x, t = np.array(V).T; P = f(x, t, .05); q = q + repete(b, (P, unit(f(x, t, .3) - P)))
    o, e = sous(42.3, 3.14, .80), sous(42.3, 1.45, .80); l = float(np.linalg.norm(e - o)); return q + revolution([(0, 0), (0, .26), (.14, .26), (.20, .075), (l - .03, .075), (l, .05), (l, 0)], 10, "acier_sombre", seuil=40, fins=["acier_sombre"] * 3 + ["visserie"] * 3).T(repere(o, e - o, (1, 0, 0)))      # vérin [E] : à peine visible au fond


def biellettes_prof():
    """les deux biellettes d'un tab de profondeur, de la traverse poussée par l'écrou du vérin aux boulons des guignols [E] : on n'en voit que les œils au fond de la bouche [M vue arrière N2PD]."""
    q = Piece()
    for A, B in BIELLES_PROF: A, B = np.array(A), np.array(B); l = float(np.linalg.norm(B - A)); q = q + revolution([(0, 0), (0, .085), (l - .30, .085), (l - .22, .062), (l - .10, .062), (l - .10, 0)], 10, "acier_sombre", seuil=40).T(repere(A, B - A, (1, 0, 0))) + tige(-.075, .075, .135, 12, "acier_sombre", .02).T(repere(B, (1, 0, 0)))
    a, b = (np.array(k[0]) for k in BIELLES_PROF[::-1]); u = unit(b - a); l = float(np.linalg.norm(b - a)); c = a + u * (42.3 - a[0]) / u[0]; return q + tige(-.12, l + .12, .10, 10, "acier_sombre", .02).T(repere(a, u)) + revolution([(-.22, .078), (-.22, .15), (-.19, .17), (.19, .17), (.22, .15), (.22, .078)], 12, "cuivre", ferme=True).T(repere(c, GLISSE_PROF, (1, 0, 0)))


def guignols_tab():
    """les deux guignols triangulaires sous le tab de profondeur gauche, leurs boulons, et le petit bloc noir qui pend sous celui du dehors [M six photos ; bloc : P N14NX, rôle inconnu]."""
    q = Piece(); C = T.arrondi([(-2.50, -.06), (-2.50, .20), (.02, 1.355), (-.28, -.06)], [0, .12, .16, 0], .05); f = lambda t, d, x: sous(x, t, d, True)
    for x, s in GUIGNOLS:
        q = q + plaque(C, x - .11, x + .11, f, "soute_gris", r=.025, n=1); P = sous(x, *PIVOT_GUIGNOL, True); N = (s, 0, 0)
        q = q + revolution([(.09, 0), (.09, .155), (.135, .155), (.14, .115), (.21, .11), (.23, .08), (.23, 0)], 10, "soute_gris", seuil=30).T(repere(P, N)) + revolution([(-.42, 0), (-.42, .09), (-.40, .105), (-.325, .105), (-.325, .055), (-.09, .055), (-.09, 0)], 8, "acier_phosphate", seuil=30).T(repere(P, N))
    return q + plaque([(-1.05, .78), (-1.05, 1.09), (-.77, 1.09), (-.77, .78)], 43.0, 43.29, f, "noir_satin", r=.02, n=1)


def bosse(p, n, u, lu, lv, h, fin=EXT, m=16):
    """demi-ellipsoïde posé sur une face : centre p, normale n, grand axe u ; base noyée."""
    t = np.linspace(0, 90, 5); f = np.linspace(0, 360, m + 1); G = np.stack([np.stack([lu * cs(f) * cs(a), lv * sn(f) * cs(a), np.full(m + 1, h * sn(a) - (.05 if a == 0 else 0))], 1) for a in t]); G[:, -1] = G[:, 0]; q = nappe(G, fin) + bouche(G[0, :-1], fin); return q.T(repere(p, n, u))


# ================================================================== vis des gouvernes, de l'arête dorsale, de l'emplanture
TRAPPE_DIR, TRAPPES_PROF = (54.3, -362.9, 2.265, 1.97), ((48.0, -385.0, 2.60, 2.25, 6, 0), (93.5, -380.71, 2.55, 2.22, 6, .5))      # trappes rondes : centre, rayon du joint, rayon des vis, nombre et calage [M N961PG] [M RIAT, joint vu sur N2PD]
VIS_DIR = np.array([(93.24, -385.71), (92.2, -387.28), (91.1, -388.77), (90.0, -390.3), (89.0, -391.56), (51.6, -357.6), (49.23, -356.03), (46.87, -354.45)])      # joint oblique du haut, plaque de charnière (y, a) [M N14NX, recalé sur la fente]
VIS_CORNE = np.array([(89.84, -380.9), (90.04, -383.0), (90.19, -385.3), (90.37, -387.6)])      # joint de la corne de profondeur (x, a) [M N2PD des deux côtés]
VIS_RACINE = np.array([(21.9, -351.1), (23.9, -354.1), (24.95, -357.8), (24.9, -361.5), (24.4, -364.5), (18.96, -353.6), (17.65, -357.2), (17.09, -361.15), (16.8, -364.72), (15.87, -365.72), (11.97, -365.75), (16.88, -380.1), (17.08, -382.25), (17.35, -384.6), (17.6, -385.35), (23.02, -380.25), (22.42, -383.3)])      # congé d'emplanture et cône (y, a) [M moyenne de N14NX, F-HAHF, N961PG et N960DH ; N2PD de profil et de derrière]


def dome(d=.36, h=.10, fin="vis_peinte"):
    """rivet à tête ronde, peint (base ouverte, noyée)."""
    r = d / 2; return revolution([(h, 0), (.72 * h, .66 * r), (-.03, r)], 9, fin, seuil=80)


def vis_direction():
    """vis de la gouverne de direction : joint oblique du haut et plaque de charnière des deux côtés, avant du tab à droite (rondelle claire) ; trappe ronde à droite (peintes)."""
    y0, a0, _, r = TRAPPE_DIR; t = 10 + 60 * np.arange(6); y = np.array([46.25, 42.5]); return decal(*[rondes(flanc_d(*VIS_DIR.T, c), .60, .35) for c in (1, -1)], rondes(flanc_d(y, ligne_tab_dir(y) + .5, -1), .50, .30)), tetes(flanc_d(y0 + r * sn(t), a0 + r * cs(t), -1), "vis_peinte_8")


def vis_profondeur():
    """vis peintes de la profondeur gauche : devant la fente du tab, joint de la corne, trappes rondes du dessous."""
    x = np.array([2.78, 5.16, 7.53, 9.90, 12.23]); q = [tetes(face_p(np.r_[x, VIS_CORNE[:, 0]], np.r_[ligne_tab_prof(x) + e, VIS_CORNE[:, 1]], c), "vis_peinte_8") for c, e in ((1, .05), (-1, -.57))]
    for x0, a0, _, r, n, d in TRAPPES_PROF: t = 360 * (np.arange(n) + d) / n; q.append(tetes(face_p(x0 + r * cs(t), a0 + r * sn(t), -1), "vis_peinte_8"))
    return decal(*q)


def vis_arete(ad, dv):
    """arête dorsale : onze vis à rondelle claire par côté ; pied de dérive : huit rivets à tête ronde par côté, en relief [M N14NX]."""
    A, D = Sur(ad), Sur(dv); y = np.array([45.45, 43.08, 40.3, 37.5, 34.65, 31.72]); a = np.r_[-311.26, -313.74, A_JD(y[2:]) + .66]; b = np.array([-298.8, -286.5, -274.0, -261.2, -255.0]); y, a = np.r_[y, S.toit(_PIED_DOR(b), b)[:, 1] + np.array([.55, .61, .70, .70, .70])], np.r_[a, b]; k = np.linspace(0, 1, 5); yr, ar = np.r_[33.16, 32.26, 31.37, 32.93 - 4.0 * k], np.r_[-305.68, -304.79, -303.90, -338.44 + 3.0 * k]
    return decal(*[rondes(A.flanc(y, a, c), .66, .36) for c in (1, -1)]), somme([repete(dome(), D.flanc(yr, ar, c)) for c in (1, -1)])


def vis_longeron():
    """âme du longeron arrière du plan : ligne de rivets et deux gros boulons au pied (décalcomanies) ; trous d'allègement et de passage, joint entre ses deux tronçons (solides sombres) [M N2PD]."""
    x = 6.93 + 1.211 * np.arange(27); xb = np.array([4.46, 5.95]); n = unit(np.array([.0395, 0, -1.0])); f = lambda x, h: (np.stack([x, y_plan(x, levre_bas(x), -1) + h, longeron(x)], 1), np.broadcast_to(n, (len(x), 3))); q = Piece()
    for x0, h, r, k in ((51.9, 2.07, .95, 18), (72.05, 1.94, .95, 18), (34.6, 1.36, .28, 10), (8.1, 1.52, .23, 8)): q = q + repete(revolution([(-.03, 0), (-.03, r), (.012, r - .01), (.012, 0)], k, NOIR), f(np.array([x0]), h), (0, 1, 0))
    for x0, l in ((66.9, .04), (40.4, .05), (3.52, .24)): a = float(longeron(x0)); q = q + boite((x0 - l, x0 + l), tuple(float(y_plan(x0, a, c)) - .10 * c for c in (-1, 1)), (a - .012 - .04 * l, a + .03), "gris_boitier" if x0 == 40.4 else NOIR, 0)
    return filet(f(x[[0, 9, 18, 26]], .40), "rivets_peau_28", 1.1), tetes(f(xb, .63), "vis_inox", .43), q


def vis_racine(tb, *p):
    """vis claires du congé d'emplanture et du cône, à gauche ; petite vis peinte au flanc du tablier."""
    return rondes(Sur(*p).flanc(*VIS_RACINE.T, 1), .48, .28, "vis_inox"), tetes(Sur(tb).flanc(26.92, -360.6, 1), "vis_peinte_8")      # tablier : tête entière au-dessus du toit (y 26,55) [M F-HAHF]


# ================================================================== ferrures
def ferrures():
    """ferrures fixes : chapes de charnière dans les deux encoches de la direction, bras des charnières des profondeurs, du longeron à l'axe."""
    e1 = np.array([0, .6764, 1.0]) / OBL; n = np.array([0, 1.0, -.6764]) / OBL; q = Piece(); g = Piece()
    for y, l, b, h, fin in ((52.68, .95, .46, .16, "acier_phosphate"), (93.44, .55, .32, .09, "peinture_blanche")):      # au milieu, et sous la corne, où elle est claire [P N14NX, F-HAHF]
        M = repere((0, y, float(axe_dir(y))), n, e1); u = nez_dir(y)[0] + JEU_NEZ + .15; C = T.arrondi([(u, -l), (u, l), (.75 * u - .5, b), (-.24, .26), (-.24, -.26), (.75 * u - .5, -b)], [0, 0, .5 * b, .24, .24, .5 * b], .10); q = q + plaque(C, -h, h, lambda u, v, w: np.stack([u, v, w], -1), fin, r=.03, n=1).T(M) + (tige(-h - .14, h + .14, .14, 12, "visserie", .03) + tige(-h - .08, h + .08, .21, 12, "acier_sombre", .03)).T(M)
    for x, t, h, b, k in ((X_CHM, .15, .42, .43, ((4.52, -1.25), (4.52, 2.24), (2.9, 2.06), (.15, .44))), (X_CHE, .085, .36, .12, ((3.62, -1.0), (3.62, 1.93), (2.3, 1.78), (1.85, 1.25), (.12, .38)))): M = rep_axe(x); M = M if x < 80 else repere(np.array([x, float(milieu_plan(x, axe_prof(x))), float(axe_prof(x))]), (1, 0, 0), (0, 0, 1)); g = g + (plaque(T.arrondi([(-h, -h), *k, (-h, h)], [.97 * h, *([0, 0, .3, .5, 0] if len(k) == 5 else [0, 0, .3, 0]), .97 * h], .15), -t, t, lambda u, v, w: np.stack([u, v, w], -1), "peinture_blanche", r=.02, n=1) + tige(-b, b, .16, 12, "visserie") + (boite((4.38, 4.62), (-2.2, 2.28), (-1.2, .70), "plenum_beige", .04) if x < 80 else Piece())).T(M)      # bras blancs, du longeron à l'axe ; axes ; embase grise de la charnière du milieu [M N2PD]
    P = [(42.2, .10, -.35), (42.2, .32, .90), (41.9, .45, 2.0), (41.5, .48, 2.9), (41.35, .30, 3.35), (41.1, -.15, 3.62), (40.7, -.70, 3.70), (40.37, -1.29, 3.70), (40.1, -1.72, 3.70), (39.7, -1.97, 3.72), (39.15, -2.08, 3.80), (38.5, -2.12, 4.0), (37.9, -2.14, 4.35), (37.4, -2.12, 4.76)]; g = g + tube([(x, float(milieu_plan(x, axe_prof(x))) + y, float(axe_prof(x)) + a) for x, y, a in P], .045, 5, "noir_satin")      # câble du vérin de tab, du pied du longeron à l'axe de la gouverne, avec son mou [M sa partie visible, N2PD de profil] [E le reste]
    return q, g


# ================================================================== joints de tôle, mastic et rivets affleurants : bandes posées sur les vraies faces
def toles():
    """rend {(os, planche): bande} : joints et rangs de rivets de l'empennage, dans l'os de la pièce qui les porte. Les traits peints de la 0.7.0 (LIGNES) sont devenus ces bandes, au même endroit."""
    H, N = "joint_tole", "joint_noir"; R = {}; met = lambda os_, l, *p: R.setdefault((os_, l), []).extend(p)
    # direction : joint oblique du haut, plaque de charnière ; à droite, trappe ronde et rivets de la charnière du tab [M N14NX, N961PG]
    for c in (1, -1): met("QUEUE_DIRECTION", "H", filet(flanc_d(*fil([(92.85, -385.4), (87.42, -392.78)], 1.1), c)), filet(flanc_d(*fil([(51.75, -358.33), (46.25, -354.67), (47.05, -353.42)], 1.1), c)))
    y0, a0, r0, _ = TRAPPE_DIR; y = np.linspace(54.6, 29.4, 13); met("QUEUE_DIRECTION", "H", filet(flanc_d(*(q[:-1] for q in cercle(y0, a0, r0, 36)), -1), ferme=True), filet(flanc_d(y, ligne_tab_dir(y) + .30, -1), "rivets_peau_28")); met("QUEUE_TAB_DIR", "H", filet(flanc_d(y, ligne_tab_dir(y) - .42, -1), "rivets_peau_28"), filet(flanc_d(np.full(4, 55.25), np.linspace(-374.6, -379.2, 4)), "rivets_peau_28"))
    # dérive : joint et pied de l'arête dorsale, bord du détecteur de givre
    y = np.linspace(43.2, 30.7, 11); a = np.linspace(-301.6, -243.9, 40); P, n = sur_toit(_PIED_DOR(a) + .13, a)
    for c in (1, -1): met("FUSELAGE", "H", filet(flanc_d(y, A_JD(y), c)), filet((P * [c, 1, 1], n * [c, 1, 1]), "mastic_peint"))
    met("FUSELAGE", "H", filet(flanc_d(*(q[:-1] for q in cercle(*GIVRE, 3.48, 40)), -1), ferme=True))
    # profondeurs : joint de la corne, trappes rondes du dessous, rivets de la nervure d'emplanture [M N2PD]
    x, a = fil([(89.78, -380.2), (89.97, -389.55)], 1.3); q = [filet(face_p(x, a, s)) for s in (1, -1)] + [filet(face_p(*(q[:-1] for q in cercle(x0, a0, r0, 36)), -1), ferme=True) for x0, a0, r0, *_ in TRAPPES_PROF] + [filet(face_p(np.full(6, x0), np.linspace(-385.6, -392.6, 6), s), "rivets_peau_19") for x0 in (3.95, 4.60) for s in (1, -1)]
    met("QUEUE_PROFONDEUR_G", "H", *q); met("QUEUE_PROFONDEUR_D", "H", *[miroir(k) for k in q])
    # cône : joint avant, noir ; joint du bout, par-dessous d'une emplanture à l'autre ; trappe rectangulaire d'emplanture, à droite [M N14NX, N2PD] [R plan du guide 900]
    f = coin(np.array([-12.6, -12.5, -12.4]), 0, 0, 0, 0, 0)[0]; t0 = float(th_y(17.5, A_JOINT)); t = np.linspace(t0, 2 * np.pi - t0, 40); t = np.where(t > np.pi, t - 2 * np.pi, t); met("FUSELAGE", "N", filet(sur_coque(t, np.full(40, A_JOINT)), N, .55)); t = np.linspace(float(th_x(1.24, A_JOINT)), float(th_y(f(.12, 0)[1, 1], A_JOINT)), 11)
    for c in (1, -1): met("FUSELAGE", "N", filet(sur_coque(c * t, np.full(11, A_JOINT)), N, .55))
    t0 = float(th_y(17.9, A_FIN + .1)); t = np.linspace(t0, 2 * np.pi - t0, 36); t = np.where(t > np.pi, t - 2 * np.pi, t); met("FUSELAGE", "H", filet(sur_coque(t, np.full(36, A_FIN + .1))))
    tb = Sur(tablier()); y = np.linspace(26.45, 26.92, 3); x = np.linspace(.86, -.86, 3); a = np.full(3, A_JOINT); met("FUSELAGE", "N", *[filet(q, N, .55) for q in (tb.flanc(y, a, 1), tb.haut(x, a), tb.flanc(y[::-1], a, -1))])      # il traverse le tablier [M N14NX]
    a = np.linspace(A_JOINT - .12, -375.4, 9); u, v = th_x(np.full(9, 2.45), a), th_y(np.interp(-a, [365, 376], [24.35, 23.3]), a); m = np.linspace(u[-1], v[-1], 5)[1:-1]; met("FUSELAGE", "H", filet(sur_coque(-np.r_[u, m, v[::-1]], np.r_[a, np.full(3, a[-1]), a[::-1]])))
    # emplanture : mastic au bord de la bride, sur le fuselage ; joint noir au bord de la lèvre, sur le plan (devant, dessous, le boudin touche la lèvre) [M N14NX, F-HAHF]
    f, p, *_ = coin(_UC, 0, 0, 0, 0, 0); q = [filet((f(W_BRIDE(_UC) + .05, 0), unit(f(W_BRIDE(_UC) + .05, 1.0) - f(W_BRIDE(_UC) + .05, 0))), "mastic_peint")]; w = []
    for k in (_UC < -.0001, _UC > 3.9): u = _UC[k]; f, p, *_ = coin(u, 0, 0, 0, 0, 0); g = W_LEVRE(u) + .035; w.append(filet((p(g, 0), unit(p(g, 1.0) - p(g, 0))), N, .5))
    met("FUSELAGE", "H", *q, *[miroir(k) for k in q]); met("FUSELAGE", "N", *w, *[miroir(k) for k in w])
    # porte de visite arrière, entre et autour des quilles [M N2PD]
    a = np.linspace(-315.2, -333.1, 12); P = au_dela(a, .92); x = float(P[0, 0]), float(P[-1, 0]); a = np.r_[-315.2, -314.75, -314.42, -314.3]; C = np.stack([x[0] - .9 * (1 - np.sqrt(1 - ((a + 315.2) / .9) ** 2)), a]); D = np.stack([x[1] - .9 * (1 - np.sqrt(1 - np.clip((a + 315.2) / .9, 0, 1) ** 2)), -333.1 - (a + 315.2)])
    m = np.linspace(1, -1, 9)[1:-1]; X = np.r_[C[0, ::-1][:-1], P[:, 0], D[0, 1:]]; Aa = np.r_[C[1, ::-1][:-1], P[:, 2], D[1, 1:]]; X, Aa = np.r_[X, D[0, -1] * m, -X[::-1], -C[0, -1] * m], np.r_[Aa, np.full(7, D[1, -1]), Aa[::-1], np.full(7, C[1, -1])]; met("FUSELAGE", "H", filet(sur_ventre(X, Aa), ferme=True))
    return {k: decal(*v) for k, v in R.items()}


def pieces():
    _DEC[0] = 0; L = []; M = np.diag([-1.0, 1, 1, 1]); d = lambda p, nom, os_, lib, ref, ecl, **k: L.append(dict(p=p, nom=nom, os_=os_, libelle=lib, ref=ref, eclate=ecl, atlas=k.pop("atlas", "Q"), **k))

    def deux(g, nom, os_, lib, ref, ecl, **k):
        """pièce gauche, puis son miroir : dans nom, os_ et lib, {} devient G ou D, ou gauche ou droit ou droite."""
        for c, s in (("G", 1), ("D", -1)):
            q = g if s > 0 else miroir(g) if getattr(g, "sens", False) else g.T(M); d(q, nom.format(c), os_.format(c), lib.format(*(("gauche", "gauche") if s > 0 else ("droit", "droite"))), ref, (ecl[0] * s, ecl[1], ecl[2]), **k)
    # dérive et direction
    dv, ad = derive(), arete_dorsale(); d(dv, "QUEUE_DERIVE", "FUSELAGE", "Dérive : partie fixe, avec le creux où tourne le nez de la gouverne de direction", "[M] [R]", (0, 12, 0), niv=5)
    d(boudin_derive(), "QUEUE_BOUDIN_DERIVE", "FUSELAGE", "Boudin de dégivrage de la dérive : il gonfle pour casser la glace", "[M] relief .06 [R]", (0, 14, 10), niv=5)
    d(saumon(), "QUEUE_SAUMON", "FUSELAGE", "Saumon de dérive, devant la corne de la direction", "[M] [P]", (0, 20, 4), niv=5)
    d(ad, "QUEUE_ARETE_DORSALE", "FUSELAGE", "Arête dorsale : raccorde le toit au bord d'attaque de la dérive", "[M] [P]", (0, 10, 12), niv=5)
    dr = direction(); d(dr, "QUEUE_DIRECTION_GOUVERNE", "QUEUE_DIRECTION", "Gouverne de direction, avec sa corne d'équilibrage en haut", "[M] [R]", (0, 12, -20), niv=5)
    d(tab_direction(), "QUEUE_TAB_DIRECTION", "QUEUE_TAB_DIR", "Tab de direction : compense l'effort au palonnier", "[M] [P]", (0, 12, -28), niv=5)
    d(perditance(sur_derive(102.8, -396.4, 0, -1), nor_derive(102.8, -396.4, -1), (0, -.087, -1)), "QUEUE_PERDITANCE_DIRECTION", "QUEUE_DIRECTION", "Déperditeur statique de la direction, à droite du sommet : il évacue l'électricité de l'air", "[M] place, longueur [E] embase", (-6, 14, -26), niv=5)
    # plan horizontal, profondeurs, tabs
    deux(plan_fixe(), "QUEUE_PLAN_{}", "FUSELAGE", "Plan horizontal {0}, partie fixe", "[M] [R]", (24, 2, 0), niv=5)
    deux(boudin_plan(), "QUEUE_BOUDIN_PLAN_{}", "FUSELAGE", "Boudin de dégivrage du plan horizontal {0}", "[M] [R]", (24, 2, 10), niv=5)
    pr = profondeur(); d(pr, "QUEUE_PROFONDEUR_GAUCHE", "QUEUE_PROFONDEUR_G", "Gouverne de profondeur gauche, avec sa corne d'équilibrage", "[M] [R]", (24, 2, -16), niv=5); d(pr.T(M), "QUEUE_PROFONDEUR_DROITE", "QUEUE_PROFONDEUR_D", "Gouverne de profondeur droite, avec sa corne d'équilibrage", "[M] [R]", (-24, 2, -16), niv=5)
    deux(boudin_corne(), "QUEUE_BOUDIN_CORNE_{}", "QUEUE_PROFONDEUR_{}", "Petit boudin de dégivrage de la corne de profondeur {1}", "[M]", (28, 2, -10), niv=5)
    g = tab_profondeur() + guignols_tab(); d(g, "QUEUE_TAB_GAUCHE", "QUEUE_TAB_PROF_G", "Tab de profondeur gauche, avec ses deux guignols triangulaires", "[M] [E] charnière", (24, 2, -24), niv=5); d(g.T(M), "QUEUE_TAB_DROITE", "QUEUE_TAB_PROF_D", "Tab de profondeur droit, avec ses deux guignols triangulaires", "[M] [E] charnière", (-24, 2, -24), niv=5)
    deux(guignol(), "QUEUE_GUIGNOL_{}", "QUEUE_PROFONDEUR_{}", "Carénage des biellettes du tab, sous la profondeur {1}, avec le vérin du tab", "[M] six photos [E] vérin", (24, -6, -16), niv=5)
    deux(biellettes_prof(), "QUEUE_BIELLETTES_{}", "QUEUE_BIELLES_PROF_{}", "Biellettes et traverse du tab de profondeur {0}, dans le carénage", "[E] : seuls les œils se voient au fond de la bouche", (24, -8, -20), niv=5)
    deux(perditance(sur_plan(95.1, -386.5, 1), nor_plan(95.1, -386.5, 1), (.054, 0, -1)), "QUEUE_PERDITANCE_{}", "QUEUE_PROFONDEUR_{}", "Déperditeur statique de la corne de profondeur {1}", "[M] place, longueur [E] embase", (28, 8, -20), niv=5)
    # cône, emplantures, feu
    cn = cone(); d(cn, "QUEUE_CONE", "FUSELAGE", "Cône de queue en composite, derrière le dernier cadre du fuselage", "[M]", (0, 0, -26), niv=5)
    cl = collet(); deux(cl, "QUEUE_CONGE_{}", "FUSELAGE", "Congé d'emplanture {0} : carénage vissé entre le fuselage et le plan horizontal", "[M] [P]", (14, 0, 6), niv=5)
    q = joint_cone(1) + joint_cone(-1) + joint_pied() + bouchons_pied(); d(q + q.T(M), "QUEUE_JOINTS", "FUSELAGE", "Joints en caoutchouc noir : pied de dérive, cône contre le plan, obturateurs ronds", "[M] [P]", (0, 4, -6), niv=5)
    tb = tablier(); d(tb, "QUEUE_TABLIER", "FUSELAGE", "Tablier sous la gouverne de direction", "[M] longueur, hauteurs, largeur arrière [E] largeur avant", (0, 8, -8), niv=5)
    q, g, e = feu(); d(q, "QUEUE_FEU", "FUSELAGE", "Feu arrière blanc : grosse bague de métal, deux rangées de diodes et leur réflecteur", "[M] 960 vu de derrière [R] Ø 50 mm [E] profondeurs", (0, 0, -29), niv=5); d(e, "QUEUE_FEU_DIODES", "FUSELAGE", "Diodes du feu arrière : feu de position et éclats blancs", "[M] 960 vu de derrière", (0, 0, -29.5), niv=5, atlas="L"); d(g, "QUEUE_FEU_VERRE", "FUSELAGE", "Glace du feu arrière", "[P] [R] Ø 40 mm", (0, 0, -30), niv=5, atlas="V")
    # dessous, antennes, ferrures
    ql = quille(); deux(ql, "QUEUE_QUILLE_{}", "FUSELAGE", "Quille ventrale {1}, en deux parties : l'arrière se démonte avec la porte de visite", "[M] [R]", (8, -14, 0), niv=5)
    hv, vc, pu = vis_ventre(ql); d(ouies() + pu, "QUEUE_OUIES", "FUSELAGE", "Ouïes d'aération de la porte de visite arrière, entre les quilles, et trous de purge", "[M] vue arrière N2PD, redressée [E] 960", (0, -16, 0), niv=5)
    q, vn = antenne_nav(); d(q + q.T(M), "QUEUE_ANTENNES_NAV", "FUSELAGE", "Antennes NAV : deux lames de part et d'autre de la dérive", "[M] [P] N2PD, N980D", (0, 16, 8), niv=5)
    r, vg = detecteur_givre(); d(r, "QUEUE_DETECTEUR_GIVRE", "FUSELAGE", "Détecteur de givre, à droite de la dérive : sa sonde vibre et sent la glace", "[M] [P] [E] profil du mât", (-14, 12, 0), niv=5)
    hl, vl, gl = vis_longeron(); q, g = ferrures(); g = g + gl; d(q + g + g.T(M), "QUEUE_CHARNIERES", "FUSELAGE", "Charnières des gouvernes, trous du longeron du plan", "[E] formes, [M] places", (0, 5, -12), niv=5)
    # vis et rivets à fleur : décalcomanies ; rivets à tête ronde : en relief
    vd, vp = vis_boudins(); va, rv = vis_arete(ad, dv); vr, ht = vis_racine(tb, cl, cn); vq, hq = vis_direction(); hp = vis_profondeur()
    d(rv, "QUEUE_RIVETS_DERIVE", "FUSELAGE", "Rivets à tête ronde du pied de dérive", "[M] N14NX ; ouvert : base noyée dans la tôle", (0, 15, 9), niv=1, ouvert=1)
    d(decal(vd, va, vn, miroir(vn), vg, vc), "QUEUE_VIS_DERIVE", "FUSELAGE", "Vis de la dérive : boudin, arête dorsale, antennes NAV, détecteur de givre ; vis du dessous du cône", "[M] [P] N14NX", (0, 15, 9), niv=2, ouvert=1, atlas="U")
    deux(decal(vp, vl, vr), "QUEUE_VIS_PLAN_{}", "FUSELAGE", "Vis du plan horizontal {0} : boudin, longeron, congé d'emplanture, cône", "[M] [P] N14NX, N2PD", (20, 2, 8), niv=2, ouvert=1, atlas="U")
    d(vq, "QUEUE_VIS_DIRECTION", "QUEUE_DIRECTION", "Vis de la gouverne de direction : joint du haut, plaque de charnière, avant du tab", "[M] [P] N14NX, N961PG", (0, 12, -21), niv=2, ouvert=1, atlas="U")
    deux(hp, "QUEUE_VIS_PROFONDEUR_{}", "QUEUE_PROFONDEUR_{}", "Vis noyées dans la peinture de la profondeur {1} : fente du tab, corne, trappes rondes du dessous", "[M] [P] N2PD", (24, 2, -17), niv=2, ouvert=1, atlas="H")
    d(decal(hv, ht, miroir(ht), hl, miroir(hl)), "QUEUE_VIS_VENTRE", "FUSELAGE", "Vis noyées dans la peinture : porte de visite arrière, tablier, rivets du longeron du plan", "[M] [P]", (0, -17, 0), niv=2, ouvert=1, atlas="H")
    # joints de tôle, mastic, rangs de rivets affleurants
    t = toles(); t[("QUEUE_DIRECTION", "H")] = decal(t[("QUEUE_DIRECTION", "H")], hq); de = {"FUSELAGE": "de la partie fixe de l'empennage et de la porte de visite arrière", "QUEUE_DIRECTION": "de la gouverne de direction", "QUEUE_TAB_DIR": "du tab de direction", "QUEUE_PROFONDEUR_G": "de la profondeur gauche", "QUEUE_PROFONDEUR_D": "de la profondeur droite"}
    for (os_, l), q in t.items(): d(q, "QUEUE_TOLE" + ("_NOIRE" if l == "N" else "") + ("" if os_ == "FUSELAGE" else os_[5:]), os_, ("Joints noirs " if l == "N" else "Joints de tôle, mastic et rivets affleurants ") + de[os_], "[M] N14NX, N961PG, N2PD", (0, 0, 0), niv=2, ouvert=1, atlas=l)
    return L


# ================================================================== lignes peintes et feu
def fil(C, pas=1.5, ferme=False):
    """polyligne à deux coordonnées, redécoupée au pas voulu."""
    C = np.asarray(C, float); C = np.vstack([C, C[:1]]) if ferme else C; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; t = np.unique(np.round(np.r_[s, np.linspace(0, s[-1], int(np.ceil(s[-1] / pas)) + 1)], 6)); return np.stack([np.interp(t, s, C[:, i]) for i in (0, 1)])


def cercle(c0, c1, r, n=40): t = np.linspace(0, 360, n + 1); return c0 + r * cs(t), c1 + r * sn(t)


def LIGNES():
    """plus rien n'est peint : les joints et les rivets sont des bandes (voir toles), nettes de près et de la couleur de n'importe quelle livrée."""
    return []


FEUX = [dict(nom=n, genre=g, p=tuple(np.round(C_FEU + 1.2 * N_FEU, 3).tolist()), dir=(0, 0, -1), piece="QUEUE_FEU_DIODES") for n, g in (("FEU_QUEUE", "nav"), ("FEU_ECLATS_QUEUE", "strobe"))]      # blancs, vers l'arrière : position et éclats, dans le même boîtier
