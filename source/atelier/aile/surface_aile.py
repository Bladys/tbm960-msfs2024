# -*- coding: utf-8 -*-
"""Surface exterieure de l'aile gauche du TBM 960, de la nervure d'emplanture (x = 29,6 in) au sommet du winglet. numpy seul (marche dans Blender et hors de Blender).

Aile : trapeze officiel (corde 1,765 m a 0,650 m, 1,120 m au bout, fleche nulle a 25 % de corde, diedre 6,5 deg, vrillage nul), profil NACA 43016 -> 43013,3 (les coordonnees des profils RA 16-43 / RA 13,3-43 ne sont pas publiees),
raccordee sans marche au bord du karman deja modelise (racine.npy : bord releve sur le modele du fuselage). Winglet : silhouettes et bras mesures sur trois photos de TBM 960.

Deux facons de designer un point de la peau :
  (x, a, face)  face "h" (extrados) ou "b" (intrados), pour x <= X_DROIT (aile droite, avant le winglet) ;
  (u, v)        coordonnees a plat de la carte PEAU, vues de l'EXTERIEUR : u = -q (q = position en envergure, egale a x sur l'aile), v = longueur le long de la section depuis le bord d'attaque, negative sur l'extrados, positive sur l'intrados.
PEAU a l'interface des cartes de tolerie.py : PEAU.point(P, d), PEAU.normale(P)."""
import os, math
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
PI = math.pi
X_RACINE = 29.6                                   # plan de l'emplanture : bord du karman
X_DROIT = 232.0                                   # au-dela, la section commence a tourner vers le winglet
INCIDENCE = 2.65                                  # deg, dans H (officiel 2 deg par rapport a la reference fuselage, qui descend vers la queue dans H) : tient le profil du karman
DIEDRE = 6.5                                      # deg [O]


def spline(x, y, clampe=(None, None)):
    """spline cubique naturelle (ou pentes imposees aux bouts) ; y peut avoir plusieurs colonnes ; prolongee en ligne droite."""
    x = np.asarray(x, float); y = np.asarray(y, float); plat = y.ndim == 1; Y = y[:, None] if plat else y; n = len(x); h = np.diff(x); d = np.diff(Y, axis=0) / h[:, None]; M = np.zeros((n, n)); R = np.zeros((n, Y.shape[1]))
    for i in range(1, n - 1): M[i, i - 1], M[i, i], M[i, i + 1] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; R[i] = 6 * (d[i] - d[i - 1])
    M[0, 0] = M[-1, -1] = 1
    if clampe[0] is not None: M[0, 0], M[0, 1] = 2 * h[0], h[0]; R[0] = 6 * (d[0] - np.atleast_1d(clampe[0]))
    if clampe[1] is not None: M[-1, -1], M[-1, -2] = 2 * h[-1], h[-1]; R[-1] = 6 * (np.atleast_1d(clampe[1]) - d[-1])
    m = np.linalg.solve(M, R); p0 = d[0] - h[0] * (2 * m[0] + m[1]) / 6; p1 = d[-1] + h[-1] * (m[-2] + 2 * m[-1]) / 6

    def f(t):
        t = np.asarray(t, float); s = t.shape; t = t.ravel(); i = np.clip(np.searchsorted(x, t) - 1, 0, n - 2); a = (x[i + 1] - t)[:, None]; b = (t - x[i])[:, None]; hi = h[i][:, None]
        r = (m[i] * a ** 3 + m[i + 1] * b ** 3) / (6 * hi) + (Y[i] / hi - m[i] * hi / 6) * a + (Y[i + 1] / hi - m[i + 1] * hi / 6) * b
        g, k = t < x[0], t > x[-1]; r[g] = Y[0] + (t[g] - x[0])[:, None] * p0; r[k] = Y[-1] + (t[k] - x[-1])[:, None] * p1; return r[:, 0].reshape(s) if plat else r.reshape(s + (Y.shape[1],))
    return f


def pchip(x, y):
    """interpolation cubique monotone (pas de depassement), prolongee en ligne droite."""
    x, y = np.asarray(x, float), np.asarray(y, float); h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x)); w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; ok = d[:-1] * d[1:] > 0; m[1:-1] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, d[:-1], 1) + w2 / np.where(ok, d[1:], 1)), 0); m[0], m[-1] = d[0], d[-1]

    def f(t):
        t = np.asarray(t, float); i = np.clip(np.searchsorted(x, t) - 1, 0, len(x) - 2); u = (t - x[i]) / h[i]; r = y[i] * (1 + 2 * u) * (1 - u) ** 2 + y[i + 1] * u * u * (3 - 2 * u) + h[i] * (m[i] * u * (1 - u) ** 2 - m[i + 1] * u * u * (1 - u)); return np.where(t < x[0], y[0] + m[0] * (t - x[0]), np.where(t > x[-1], y[-1] + m[-1] * (t - x[-1]), r))
    return f


def lisse(t, a=0.0, b=1.0):
    u = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)


# ------------------------------------------------------------------ plan de l'aile (in) : fonctions de x
def corde(x): return 72.52382 - .1187583 * np.asarray(x, float)
def a_ba(x): return -126.39462 - .0296896 * np.asarray(x, float)      # bord d'attaque theorique
def a_bf(x): return -198.91846 + .0890687 * np.asarray(x, float)      # bord de fuite
def epaisseur(x):
    """epaisseur relative : lineaire en epaisseur absolue de 16 % a x = 25,59 a 13,3 % a x = 239,39."""
    x = np.asarray(x, float); e0, e1 = .16 * corde(25.59), .133 * corde(239.39); return (e0 + (e1 - e0) * (x - 25.59) / (239.39 - 25.59)) / corde(x)


def y_quart(x): return -21.4 + math.tan(math.radians(DIEDRE)) * (np.asarray(x, float) - 29.606)      # hauteur de la corde a 25 %


# ------------------------------------------------------------------ profil : NACA 5 chiffres, ligne moyenne 430
E_BF = .13                                        # epaisseur du bord de fuite (in) : 3,3 mm


def profil(tau, t, k=1.0, e_bf=.0025):
    """tau de -1 (bord de fuite, extrados) a 0 (bord d'attaque) a +1 (bord de fuite, intrados) -> (xi, zeta) en fraction de corde ; t epaisseur relative ; k cambrure (1 = ligne 430)."""
    tau = np.asarray(tau, float); x = tau * tau; r = np.abs(tau); m, k1 = .2025, 2 * 15.957 * np.asarray(k, float); av = x < m
    yc = np.where(av, k1 / 6 * (x ** 3 - 3 * m * x * x + m * m * (3 - m) * x), k1 * m ** 3 / 6 * (1 - x)); dy = np.where(av, k1 / 6 * (3 * x * x - 6 * m * x + m * m * (3 - m)), -k1 * m ** 3 / 6)
    yt = 5 * t * (.2969 * r - .1260 * x - .3516 * x * x + .2843 * x ** 3 - .1036 * x ** 4) + .5 * e_bf * x; th = np.arctan(dy); s = np.where(tau < 0, 1.0, -1.0); X, Z = x - s * yt * np.sin(th), yc + s * yt * np.cos(th)
    return X, (Z - np.where(tau > 0, _creux(X, t) * lisse(k, .5, 1), 0)) if _CREUX is not None else Z


_CREUX = None                                     # le dessous du profil theorique est legerement creux derriere le nez (0,1 a 2,5 mm) ; le contour releve a l'emplanture ne l'est pas : on tend une droite


def _table_creux():
    x = np.linspace(0, .5, 501); ts = np.linspace(.09, .17, 9); out = []
    for t in ts:
        xi, ze = profil(np.linspace(0, 1, 3001), t); i = int(xi.argmin()); H = []
        for p in zip(xi[i:], ze[i:]):
            while len(H) > 1 and (H[-1][0] - H[-2][0]) * (p[1] - H[-2][1]) - (H[-1][1] - H[-2][1]) * (p[0] - H[-2][0]) <= 0: H.pop()
            H.append(p)
        H = np.array(H); out.append(np.interp(x, xi[i:], ze[i:] - np.interp(xi[i:], H[:, 0], H[:, 1])))
    return x, ts, np.maximum(np.stack(out), 0)


def _creux(x, t):
    X, ts, V = _CREUX; x, t = np.broadcast_arrays(np.asarray(x, float), np.asarray(t, float)); u = np.clip((t - ts[0]) / (ts[1] - ts[0]), 0, len(ts) - 1.001); i = u.astype(int); w = np.clip(x / (X[1] - X[0]), 0, len(X) - 1.001); j = w.astype(int); u = u - i; w = w - j
    return (V[i, j] * (1 - w) + V[i, j + 1] * w) * (1 - u) + (V[i + 1, j] * (1 - w) + V[i + 1, j + 1] * w) * u


_CREUX = _table_creux()


# ------------------------------------------------------------------ winglet : cotes mesurees (m), h = distance sous le sommet
H_SOMMET = 23.5                                   # hauteur du sommet du winglet dans H (in) [M] +-0,8
SILHOUETTE_EXT = [(6.417, -.010), (6.408, -.050), (6.398, -.104), (6.388, -.145), (6.378, -.199), (6.368, -.239), (6.358, -.279), (6.347, -.333), (6.340, -.360), (6.331, -.386), (6.321, -.412), (6.308, -.436), (6.295, -.461), (6.279, -.483), (6.262, -.504), (6.242, -.523), (6.220, -.540), (6.197, -.555), (6.171, -.566), (6.145, -.575), (6.118, -.581), (6.105, -.585)]
SILHOUETTE_INT = [(6.385, -.011), (6.375, -.051), (6.363, -.091), (6.353, -.131), (6.346, -.186), (6.336, -.212), (6.323, -.251), (6.313, -.291), (6.303, -.318), (6.287, -.341), (6.274, -.365), (6.257, -.386), (6.236, -.403), (6.210, -.413), (6.183, -.415), (6.155, -.415), (6.100, -.417)]
# (|y| surface moyenne, h, bras du bord d'attaque, bras du bord de fuite) [M] photos AOPA 2024, F-HAHF, Essential Guide
TABLE_WINGLET = [(6.106, -.500, 4.611, 5.612), (6.165, -.490, 4.755, 5.614), (6.225, -.470, 4.890, 5.622), (6.253, -.450, 4.985, 5.630), (6.268, -.434, 5.045, 5.638), (6.291, -.400, 5.133, 5.652), (6.318, -.350, 5.190, 5.672), (6.333, -.300, 5.250, 5.690), (6.345, -.250, 5.299, 5.709), (6.360, -.200, 5.350, 5.728), (6.368, -.150, 5.397, 5.747), (6.380, -.100, 5.449, 5.765), (6.392, -.050, 5.499, 5.783), (6.405, 0.0, 5.550, 5.793)]
# chemin de la corde a 25 % vu de face : droite a 6,5 deg, virage de rayon variable, droite inclinee de DEVERS vers l'exterieur ; regle sur les silhouettes (voir essais)
DEVERS = 12.4                                     # deg par rapport a la verticale (surface moyenne) ; regle sur les silhouettes, photos : 11 a 14 [M]
VIRAGE = dict(x0=237.1, longueur=22.1, pointe=.353, mince=2.2)      # debut du virage (in), longueur developpee du virage, position du maximum de courbure, retard de l'amincissement


def _chemin():
    """stations q, points (x, y) de la corde a 25 % et angle de pente (rad), par integration de la courbure ; un point tous les .05 in."""
    pas = .05; q = np.arange(X_RACINE, 290, pas); x0, L = VIRAGE["x0"], VIRAGE["longueur"]; f = math.cos(math.radians(DIEDRE)); s = (q - X_RACINE) / f      # longueur developpee
    s0 = (x0 - X_RACINE) / f; u = np.clip((s - s0) / L, 0, 1); p = VIRAGE["pointe"]; g = np.where(u < p, u / p, (1 - u) / (1 - p)); g = g * g * (3 - 2 * g); G = np.cumsum(g); G = G / G[-1]      # part du virage deja faite
    an = math.radians(DIEDRE) + math.radians(90 - DEVERS - DIEDRE) * G; ds = pas / f; x = X_RACINE + np.r_[0, np.cumsum(.5 * (np.cos(an[1:]) + np.cos(an[:-1])) * ds)]; y = float(y_quart(X_RACINE)) + np.r_[0, np.cumsum(.5 * (np.sin(an[1:]) + np.sin(an[:-1])) * ds)]; return q, x, y, an, G


_Q, _X, _Y, _AN, _G = _chemin()


def _k(v, q): return np.interp(q, _Q, v)


def _bord(col):
    """a du bord d'attaque (2) ou de fuite (3) le long de q : droite de l'aile, puis table du winglet rapportee au chemin par la hauteur ou l'envergure."""
    T = np.array(TABLE_WINGLET); xm, ym, a = T[:, 0] / .0254, H_SOMMET + T[:, 1] / .0254, 43.25 - T[:, col] / .0254; d = np.hypot(_X[None] - xm[:, None], _Y[None] - ym[:, None]); q = _Q[d.argmin(1)]; q = np.maximum.accumulate(q + np.arange(len(q)) * 1e-6); return q, a


Q_BA, A_BA_W = _bord(2); Q_BF, A_BF_W = _bord(3)
Q_SOMMET = float(np.interp(H_SOMMET, _Y, _Q))     # sommet du winglet
Q_BA0 = 5.95 / .0254                              # ici le bord d'attaque quitte la droite de l'aile
_n = np.linspace(X_RACINE, Q_BA0, 60)
_FBA = pchip(np.r_[_n, Q_BA[1:]], np.r_[a_ba(_n), A_BA_W[1:]]); _m = np.linspace(X_RACINE, 239.4, 60); _FBF = pchip(np.r_[_m, Q_BF[2:]], np.r_[a_bf(_m), A_BF_W[2:]])


def _adoucit(f, larg, a, b):
    """filtre gaussien d'une fonction de q, actif entre a et b (les bouts restent exacts)."""
    g = np.arange(X_RACINE - 20, 285, .1); v = f(g); k = np.arange(-60, 61) * .1; w = np.exp(-.5 * (k / larg) ** 2); w /= w.sum(); z = np.convolve(np.pad(v, 60, mode="reflect", reflect_type="odd"), w, "valid"); p = lisse(g, a, a + 4) * (1 - lisse(g, b - 3, b)); z = v + p * (z - v); return lambda q: np.interp(q, g, z)


BA = _adoucit(_FBA, 1.1, 226.0, 262.0); BF = _adoucit(_FBF, 1.1, 232.0, 262.0)      # a du bord d'attaque et du bord de fuite, fonctions de q


def _t(q):
    """epaisseur relative le long de q : loi de l'aile, puis winglet mince [M]."""
    g = lisse(np.clip(_k(_G, q), 0, 1) ** VIRAGE["mince"]); return (1 - g) * epaisseur(np.minimum(q, 250)) + g * .105


def _cambrure(q): return 1 - .55 * lisse(_k(_G, q))      # le winglet est moins cambre [E]
def _calage(q): return math.radians(INCIDENCE) * (1 - .8 * lisse(_k(_G, q)))      # et presque dans le lit du vent [E]
def _rot(q):
    """angle (rad) de la direction d'epaisseur avec la verticale : 0 sur l'aile (sections paralleles au plan de symetrie), pente du chemin sur le winglet."""
    g = _k(_G, q); return _k(_AN, q) - math.radians(DIEDRE) * (1 - g)


def _theorie(q, tau):
    q, tau = np.broadcast_arrays(np.asarray(q, float), np.asarray(tau, float)); A0, A1 = BA(q), BF(q); c = A0 - A1; xi, ze = profil(tau, _t(q), _cambrure(q), E_BF / c); h = ze * c + (.25 - xi) * c * np.tan(_calage(q)); w = _rot(q); return np.stack([_k(_X, q) - h * np.sin(w), _k(_Y, q) + h * np.cos(w), A0 - xi * c], -1)


# ------------------------------------------------------------------ raccord avec le karman
_NT = 1201                                        # points par section dans les tables
_TAU = np.linspace(-1, 1, _NT); L_RACCORD = 56.0  # le profil de l'emplanture revient a la theorie sur cette longueur (in)


def _ecart():
    f = os.path.join(ICI, "racine.npy")
    if not os.path.exists(f): return np.zeros((_NT, 2))
    K = np.load(f); T = _theorie(np.full(_NT, X_RACINE), _TAU)[:, 1:]; ab = lambda P: np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = ab(T); k = ab(K[:, 1:]); R = np.stack([np.interp(s / s[-1], k / k[-1], K[:, i]) for i in (1, 2)], 1)
    c = float(corde(X_RACINE)); r = lisse(np.abs(_TAU), .90, 1.0) * E_BF / 2; R[:, 0] += np.where(_TAU < 0, r, -r)      # garde l'epaisseur du bord de fuite
    D = R - T; k = np.exp(-.5 * (np.arange(-30, 31) / 9.0) ** 2); k /= k.sum(); return np.stack([np.convolve(np.pad(D[:, i], 30, mode="edge"), k, "valid") for i in (0, 1)], 1)


_ECART = _ecart()


def brut(q, tau):
    """point de la peau : q position en envergure, tau dans la section (-1 bord de fuite extrados, 0 bord d'attaque, +1 bord de fuite intrados)."""
    q, tau = np.broadcast_arrays(np.asarray(q, float), np.asarray(tau, float)); P = _theorie(q, tau); w = 1 - lisse(q, X_RACINE, X_RACINE + L_RACCORD); P[..., 1] += w * np.interp(tau, _TAU, _ECART[:, 0]); P[..., 2] += w * np.interp(tau, _TAU, _ECART[:, 1]); return P


def normale_brute(q, tau, dq=.02, dt=.0008):
    q, tau = np.broadcast_arrays(np.asarray(q, float), np.asarray(tau, float)); t0, t1 = np.maximum(tau - dt, -1), np.minimum(tau + dt, 1); a = brut(q + dq, tau) - brut(q - dq, tau); b = brut(q, t1) - brut(q, t0); n = np.cross(b, a); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)


# ------------------------------------------------------------------ carte a plat (u, v) = (-q, longueur de section)
_QG = np.r_[np.arange(X_RACINE, VIRAGE["x0"] - 2, 2.0), np.arange(VIRAGE["x0"] - 2, Q_SOMMET + 1.0, .2)]


def _tables():
    P = brut(_QG[:, None], _TAU[None]); s = np.concatenate([np.zeros((len(_QG), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); i0 = _NT // 2; s = s - s[:, i0:i0 + 1]; su, sl = -s[:, 0], s[:, -1]; g = np.linspace(-1, 1, 1601)
    T = np.stack([np.interp(g, np.where(r < 0, r / a, r / b), _TAU) for r, a, b in zip(s, su, sl)]); f = np.linspace(0, 1, 801) ** 2; H, B = [], []      # f : fraction de corde
    for i, p in enumerate(P):
        o = p[:i0 + 1][::-1]; h = o; h = h[np.r_[True, np.diff(np.minimum.accumulate(h[:, 2])) < 0]]; b = p[i0:]; b = b[np.r_[True, np.diff(np.minimum.accumulate(b[:, 2])) < 0]]; aa = p[:, 2].max() - f * (p[:, 2].max() - p[-1, 2]); nu = np.interp
        th = _TAU[:i0 + 1][::-1][np.r_[True, np.diff(np.minimum.accumulate(o[:, 2])) < 0]]; tb = _TAU[i0:][np.r_[True, np.diff(np.minimum.accumulate(p[i0:][:, 2])) < 0]]; H.append(nu(-aa, -h[:, 2], th)); B.append(nu(-aa, -b[:, 2], tb))
    return s, su, sl, g, T, f, np.stack(H), np.stack(B), P[:, :, 2].max(1), P[:, -1, 2]


_S, _SU, _SL, _GR, _TG, _FC, _TH, _TB, _AMAX, _AMIN = _tables()


def _bil(V, G, q, g):
    """interpolation de la table V (stations _QG, abscisses G croissantes)."""
    i = np.clip(np.searchsorted(_QG, q) - 1, 0, len(_QG) - 2); u = np.clip((q - _QG[i]) / (_QG[i + 1] - _QG[i]), -.5, 1.5); j = np.clip(np.searchsorted(G, g) - 1, 0, len(G) - 2); w = np.clip((g - G[j]) / (G[j + 1] - G[j]), 0, 1); a = V[i, j] * (1 - w) + V[i, j + 1] * w; b = V[i + 1, j] * (1 - w) + V[i + 1, j + 1] * w; return a + u * (b - a)


def _long(q): return np.interp(q, _QG, _SU), np.interp(q, _QG, _SL)


class CarteAile:
    """carte de la peau entiere, vue de l'exterieur : u = -q, v = longueur de section (extrados < 0 < intrados). Au-dela du bord de fuite la peau est prolongee par sa tangente."""

    def _qt(self, P):
        P = np.asarray(P, float).reshape(-1, 2); q = -P[:, 0]; su, sl = _long(q); v = P[:, 1]; return q, _bil(_TG, _GR, q, np.where(v < 0, v / su, v / sl)), np.where(v < -su, v + su, np.where(v > sl, v - sl, 0))

    def normale(self, P): q, t, _ = self._qt(P); return normale_brute(q, t)

    def point(self, P, d=0.0):
        q, t, o = self._qt(P); X = brut(q, t); d = np.broadcast_to(np.asarray(d, float), (len(q),))
        if np.any(o != 0): e = brut(q, np.clip(t + 1e-3, -1, 1)) - brut(q, np.clip(t - 1e-3, -1, 1)); X = X + o[:, None] * e / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9)
        return X + d[:, None] * normale_brute(q, t) if np.any(d != 0) else X


PEAU = CarteAile()


def tau_xa(x, a, face):
    """position dans la section du point de bras axial a (x <= X_DROIT)."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); s = x.shape; x, a = x.ravel(), a.ravel(); am, an = np.interp(x, _QG, _AMAX), np.interp(x, _QG, _AMIN); f = np.clip((am - a) / (am - an), 0, 1); return _bil(_TH if face == "h" else _TB, _FC, x, f).reshape(s)


def uv(x, a, face):
    """(x, a, face) -> coordonnees a plat (n, 2)."""
    x, a = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(a, float))); t = tau_xa(x, a, face); i = np.clip(np.searchsorted(_QG, x) - 1, 0, len(_QG) - 2); return np.stack([-x, _bil(_S, _TAU, x, t)], 1)


def xa(P):
    """coordonnees a plat -> (x, a)."""
    X = PEAU.point(P); return X[:, [0, 2]]


def peau(x, a, face, d=0.0):
    """point de la peau (n, 3) a la verticale de (x, a), a la hauteur d hors de la surface."""
    x, a = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(a, float))); t = tau_xa(x, a, face); X = brut(x, t); return X + np.asarray(d) * normale_brute(x, t) if np.any(np.asarray(d) != 0) else X


def norm(x, a, face):
    x, a = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(a, float))); return normale_brute(x, tau_xa(x, a, face))


def y_haut(x, a): return peau(x, a, "h")[:, 1] if np.ndim(x) or np.ndim(a) else float(peau(x, a, "h")[0, 1])
def y_bas(x, a): return peau(x, a, "b")[:, 1] if np.ndim(x) or np.ndim(a) else float(peau(x, a, "b")[0, 1])


def ligne(P, face, pas=1.5):
    """ligne brisee [(x, a), ...] -> points a plat (u, v), un tous les pas au plus, coins gardes."""
    P = np.asarray(P, float); Q = [P[:1]]
    for p, q in zip(P[:-1], P[1:]): n = max(1, int(math.ceil(np.linalg.norm(q - p) / pas))); Q.append(p + (q - p) * (np.arange(1, n + 1) / n)[:, None])
    Q = np.concatenate(Q); return uv(Q[:, 0], Q[:, 1], face)


def plat(P):
    """points quelconques de l'espace proches de la peau -> (u, v) (recherche du point le plus proche, pour l'aile droite comme pour le winglet)."""
    P = np.asarray(P, float).reshape(-1, 3); G = brut(_QG[:, None], _TAU[None, ::8]); X = G.reshape(-1, 3); out = []
    for k in range(0, len(P), 400):
        p = P[k:k + 400]; i = ((p[:, None] - X[None]) ** 2).sum(2).argmin(1); q = _QG[i // G.shape[1]].copy(); t = _TAU[::8][i % G.shape[1]].copy()
        for _ in range(12):                       # descente de Gauss-Newton
            X0 = brut(q, t); Dq = (brut(q + .02, t) - X0) / .02; Dt = (brut(q, np.clip(t + 5e-4, -1, 1)) - brut(q, np.clip(t - 5e-4, -1, 1))) / 1e-3; r = p - X0; a, b, c = (Dq * Dq).sum(1), (Dq * Dt).sum(1), (Dt * Dt).sum(1) + 1e-9; e, f = (Dq * r).sum(1), (Dt * r).sum(1); de = a * c - b * b; q = np.clip(q + np.clip((c * e - b * f) / de, -2, 2), X_RACINE, Q_SOMMET); t = np.clip(t + np.clip((a * f - b * e) / de, -.05, .05), -1, 1)
        out.append(np.stack([-q, _bil(_S, _TAU, q, t)], 1))
    return np.concatenate(out)
