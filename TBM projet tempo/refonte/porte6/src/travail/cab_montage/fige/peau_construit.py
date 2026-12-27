# -*- coding: utf-8 -*-
"""peau_construit.py : calcule la surface interieure S et l'ecrit dans peau_table.npz (lu par peau.py). A relancer seulement si on change une ancre (scipy, 1 minute).
  . refonte/env.sh; $PY refonte/porte6/src/peau_construit.py
S(s, a) = X(s, a) - D(s, a) N(s, a) ; X, N : peau exterieure ; s : longueur d'arc sur la peau depuis l'axe du toit (pouces, + a gauche) ; a : axe vers le nez.
D est la plaque mince qui passe au mieux par les ancres ci-dessous ; S est ensuite passee dans un filtre passe-bas (longueurs d'onde < 5 po effacees). Gauche et droite sont symetriques.
Ancres : garnitures de cabine 2,60 po ; creux des masques 2,30 po (ils sont poses la-dessus) ; plafond du poste y_bloc de `coque` (accessoires de plafond poses dessus) ; panneau central de cabine ; murs bas mesures."""
import os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); T = ICI.split("refonte/porte6")[0]; sys.dont_write_bytecode = True
sys.path[:0] = [T + "refonte/avion/src/fuselage", ICI]
import surface_fuselage as SF, tolerie as TO
from scipy import sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.ndimage import gaussian_filter1d, spline_filter
H = .5; S_ = np.arange(-80, 80 + H / 2, H); A_ = np.arange(-284, -86 + H / 2, H)                      # grille des tables


def peau_ext():
    A, B = np.meshgrid(S_, A_, indexing="ij"); z0 = TO._long(np.zeros(A.size), B.ravel()); th = TO.tour(TO._angle(A.ravel() + z0, B.ravel()))
    return SF.point(th, B.ravel()).reshape(A.shape + (3,)), SF.normale(th, B.ravel()).reshape(A.shape + (3,))


lis = lambda t: (lambda u: u * u * u * (10 - 15 * u + 6 * u * u))(np.clip(t, 0, 1))
ip = lambda x, *t: np.interp(x, *np.array(sorted(t), float).T)
# --- plafond du poste, meme formule que cockpit_d/zones/coque/travail/parois.py (y_bloc), partie arriere seulement
def y_poste(x, a): ap = a + .01798 * x * x; return 32.45 - .0080 * x * x - .908 * (np.maximum(ap + 136.5, 0) / 3.67) ** 2
# --- panneau central de cabine : axe mesure (pieces_fus_cabine.plan_c), voute d'environ 0,8 po de fleche a |x| = 9
def y_cabine(x, a): return ip(a, (-262.5, 29.21), (-240, 30.02), (-222, 30.95), (-215, 31.19), (-190, 31.70), (-174, 32.17), (-168, 32.42), (-166, 32.45), (-146, 32.45)) - ip(a, (-184, .0092), (-167, .0080)) * x * x
# --- murs bas : |x| a y = 4,5, puis fruit de 0,06
def x_mur(y, a): return ip(a, (-246, 20.2), (-235, 20.7), (-217, 21.65), (-195, 21.95), (-172, 22.15), (-150, 22.3), (-118, 22.4), (-108, 21.7), (-96, 21.4)) + .06 * (y - 4.5)


def ancres(X, N):
    """(poids, D) sur la demi-grille s >= 0"""
    i0 = len(S_) // 2; X, N = X[i0:], N[i0:]; s, a = np.meshgrid(S_[i0:], A_, indexing="ij"); W, D = np.zeros(s.shape), np.zeros(s.shape)
    def met(m, d, w): m = m & (W < w); W[m] = w; D[m] = np.broadcast_to(d, s.shape)[m]
    x, y = X[..., 0], X[..., 1]
    met((a < -124) & (a > -262), 2.60, .002)                                                          # rappel tres faible
    yt = np.where(a > -166.5, y_poste(x, a), y_cabine(x, a)); dp = (y - yt) / np.maximum(N[..., 1], .3)
    for _ in range(4): xi = np.clip(x - dp * N[..., 0], -30, 30); dp = (y - np.where(a > -166.5, y_poste(xi, a), y_cabine(xi, a))) / np.maximum(N[..., 1], .3)
    met((s < 14) & (x - dp * N[..., 0] < 9.2) & (a <= -134.6) & (a > -262), dp, 1.0)
    met((s > 15.5) & (y > 12.5) & (a < -178) & (a > -240), 2.60, 1.0)                                  # garniture haute de cabine
    met((s > 17.0) & (y > 12.5) & (a < -166) & (a > -178), 2.52, .03)
    met((s > 18.2) & (s < 28.5) & (a < -146.6) & (a > -162.5), 2.30, 1.0)                              # masques d'equipage
    met((s > 28.5) & (y > 12.5) & (a < -146.0) & (a > -160.0), 2.42, .05)
    met((s > 24) & (y > 12.5) & (a < -112) & (a > -143.5), 2.62, .15)                                  # porte pilote, glace droite
    met((s > 19) & (s < 25) & (a > -140) & (a < -114), 2.70, .15)                                      # montant oblique
    met((s < 19) & (a > -126.5) & (a < -118), 2.85, .4); met((s < 26) & (a >= -118), 2.30, .05)         # au-dessus du pare-brise ; glace (surface fictive)
    xm = x_mur(y, a); dm = (x - xm) / np.maximum(N[..., 0], .3)
    for _ in range(4): yi = y - dm * N[..., 1]; dm = (x - x_mur(yi, a)) / np.maximum(N[..., 0], .3)
    met((s > 30) & (y < 4.5) & (y > -13) & (a > -245), dm, 1.0)
    met((s > 10) & (y > 8) & (a < -246), 2.85, .05); met((y < 6) & (y > -9) & (a < -248), 2.6, .05)   # soute arriere
    W *= np.where((s < 14) & (y > 20) & (a < -130), 1 + 24 * lis((-134.5 - a) / 2.0) * lis((a + 173) / 6), 1.0)      # les accessoires du plafond du poste sont poses la-dessus
    return W, D


def plaque(W, D, L=7.0):
    """D qui minimise somme W (D - ancre)^2 + (L^4) |courbure|^2 ; symetrique en s = 0"""
    n, m = W.shape; d2 = lambda k: sp.diags([np.ones(k - 1), -2 * np.ones(k), np.ones(k - 1)], [-1, 0, 1], format="lil")
    Ds = d2(n); Ds[0, 1] = 2; Ds[n - 1, :] = 0; Da = d2(m); Da[0, :] = 0; Da[m - 1, :] = 0; G = lambda k: sp.diags([-np.ones(k), np.ones(k - 1)], [0, 1], format="lil")[: k - 1]
    I, J = sp.identity(n), sp.identity(m); K = lambda M: (M.T @ M); k = (L / H) ** 4 * 1.0; w = sp.diags(W.ravel())
    M = w + k * .02 * (K(sp.kron(Ds.tocsr(), J)) + K(sp.kron(I, Da.tocsr())) + 2 * K(sp.kron(G(n).tocsr(), G(m).tocsr()))); return spsolve(M.tocsc(), (W * D).ravel()).reshape(n, m)


def passe_bas(S, lam=5.0):
    """filtre d'ordre 4 (2G - GG), bords prolonges par une symetrie de point"""
    sg = lam / (2 * np.pi) / H * 1.2; k = int(5 * sg) + 1
    def g(V, ax):
        V = np.moveaxis(V, ax, 0); P = np.concatenate([2 * V[:1] - V[k:0:-1], V, 2 * V[-1:] - V[-2:-k - 2:-1]]); f = lambda q: gaussian_filter1d(q, sg, axis=0, mode="nearest"); q = f(P); return np.moveaxis((2 * q - f(q))[k:-k], 0, ax)
    return g(g(S, 0), 1)


def contours_ext():
    """contours EXTERIEURS des ouvertures (cotes_fuselage), dans la carte (s, a), un point tous les 0,02 po, sens direct ; arrondis repris a pas fin"""
    import cotes_fuselage as F
    z = lambda a: TO._long(np.zeros(len(a)), a)
    def carte(P): th = np.arctan2(P[:, 0], P[:, 1] - SF.YC(P[:, 2])); return np.stack([TO._long(th, P[:, 2]) - z(P[:, 2]), P[:, 2]], 1)
    def de_ya(Q, c): return np.stack([TO._long(SF.theta_y(Q[:, 0 + 1], Q[:, 0], c), Q[:, 0]) - z(Q[:, 0]), Q[:, 0]], 1)
    R = {}
    for n in F.NOMS:
        if n in F._PAN: c, _, V, r = F._PAN[n]; C = de_ya(TO.arrondi(V, r, .02), c)
        elif n in F._HG or n in F._HD: c = F.cote(n); C = de_ya(TO.arrondi(F._incline((F._HG if c > 0 else F._HD)[n], F._HUBLOT), F._RH, .02), c)
        elif n == "cabine": V = np.array([(float(TO._long(SF.theta_x(v, a) if g == "x" else SF.theta_y(v, a, 1), np.array([a]))[0] - z(np.array([a]))[0]), a) for g, v, a, _ in F._CABINE]); C = TO.arrondi(V, [q for *_, q in F._CABINE], .02)
        else: k, q = F.contour(n); C = carte(k.point(q))
        R[n] = reechantillonne(TO.direct(C), .02, .22 if n.startswith("pare") else .12)
    return R


def reechantillonne(C, pas, sigma):
    """boucle : pas constant dans la carte, puis lissage gaussien le long de l'arc (courbure continue)"""
    from scipy.interpolate import CubicSpline
    P = np.r_[C, C[:1]]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.r_[True, np.diff(l) > 1e-9]; P, l = P[g], l[g]; n = int(l[-1] / pas); q = np.arange(n) * l[-1] / n; Q = np.stack([np.interp(q, l, P[:, k]) for k in (0, 1)], 1); sg = sigma / (l[-1] / n); f = lambda V: gaussian_filter1d(V, sg, axis=0, mode="wrap"); G = f(Q); return 2 * G - f(G)


def construit():
    X, _ = peau_ext(); Xl = passe_bas((X + X[::-1] * [-1, 1, 1]) / 2, 7.0); f = passe_bas(Xl, 16.0); sa = np.meshgrid(S_, A_, indexing="ij"); w = (lis((np.abs(sa[0]) - 54) / 5) * lis((sa[1] + 160) / 12))[..., None]; Xl = Xl * (1 - w) + f * w; N = np.cross(np.gradient(Xl, H, axis=1), np.gradient(Xl, H, axis=0)); N /= np.linalg.norm(N, axis=2)[..., None]      # la table de la verriere finit par un faux pli vers |s| = 62 : efface ici
    W, D = ancres(Xl, N); d = plaque(W, D); i0 = len(S_) // 2; d = np.concatenate([d[:0:-1], d]); S = Xl - d[..., None] * N; S = passe_bas(S, 6.0); M = S[::-1] * [-1, 1, 1]; S = (S + M) / 2
    X = (X + X[::-1] * [-1, 1, 1]) / 2; c = lambda V: np.stack([spline_filter(V[..., k], 3, mode="mirror") for k in range(3)], -1)
    np.savez(ICI + "/peau_table.npz", s0=S_[0], a0=A_[0], h=H, S=c(S).astype(np.float64), X=c(X).astype(np.float64), D=d, **{"c_" + n: C for n, C in contours_ext().items()}); return X, N, S, d, W, D


if __name__ == "__main__":
    X, N, S, d, W, D = construit(); i0 = len(S_) // 2; e = np.abs(d[i0:] - D)[W >= 1.0]; print("ecart aux ancres fortes : max %.3f, moyen %.3f po" % (e.max(), e.mean()))
    j = [int((q - A_[0]) / H) for q in range(-262, -94, 8)]; print("s\\a   " + " ".join("%5d" % A_[q] for q in j))
    for q in range(0, 73, 4): print("%3d  " % q + " ".join("%5.2f" % d[i0 + 2 * q, k] for k in j))
