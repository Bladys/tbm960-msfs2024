# -*- coding: utf-8 -*-
"""Partie souple du flexible de frein du train principal : du collier bleu clair du fut (fixe) a travers l'anneau blanc du compas superieur, boucle libre en S, jusqu'au collier P du bloc dore de l'axe bas (qui suit la fourche).
Longueur constante ; le flexible coulisse dans l'anneau. Poses donnees train SORTI, par rapport au groupe JAMBE au repos. numpy seul.
La boucle : courbe de Bezier de degre 5 dont les points ont ete cherches une fois pour toutes (flexion la plus faible a longueur donnee, tous les 10 % de course), puis comparee a la boucle relevee sur la photo Daher b (amortisseur a .64)."""
from math import comb
import numpy as np
import cotes_aile as G

BASE = np.array([G.X_JAMBE, G.Y_BAS_FUT, G.A_JAMBE])                                   # repere jambe : u vers l'exterieur, h au-dessus du bas du fut, d devant l'axe du fut
N_OS = 24
DEPART, T_DEPART = np.array([1.50, 2.46, 3.95]), np.array([-.05, -.80, .60])            # sortie du collier bleu clair [P] photo Daher b
GUIDE, AXE_GUIDE = np.array([2.10, 2.995, .872]), np.array([.172, .983, -.062])          # centre et axe de l'anneau blanc, repere du compas superieur : (u, distance a l'axe haut le long du bras, vers l'avant) [M] contour de l'anneau cale sur la photo Daher b a .5 px pres
R_GUIDE, L_GUIDE = (.65, .737), .604                                                     # rayons et longueur de l'anneau [M] idem
ANNEAU, T_ANNEAU = np.array([2.195, 3.002, 1.240]), np.array([.239, .966, .098])         # le flexible y passe colle a la paroi exterieure [M] photo Daher b
PINCE, T_PINCE = np.array([3.52, G.COMPAS_B0[1] - G.Y_BAS_FUT + .19, 3.67]), np.array([.04, -.968, -.239])      # collier P du bas, amortisseur detendu [M] photo Daher b
LONGUEUR = 13.1
H0 = G.COMPAS_H0 - BASE; B0 = G.COMPAS_B0 - BASE
_u = lambda v: np.asarray(v, float) / np.linalg.norm(v)
# enfoncement 0, .1 ... 1 : depart de l'anneau, arrivee au collier, puis les deux points libres (u, h, d) de la courbe
TABLE = np.array([
    [1.735, 2.637, 2.840, -3.158, 6.607, 3.612, -6.911, 8.349], [1.831, 2.798, 2.898, -2.497, 7.170, 3.649, -6.700, 8.869], [1.837, 2.895, 2.872, -1.907, 7.772, 3.607, -6.477, 9.262],
    [1.790, 2.947, 2.790, -1.376, 8.376, 3.519, -6.259, 9.553], [1.723, 2.975, 2.681, -0.894, 8.942, 3.416, -6.060, 9.768], [1.673, 2.999, 2.573, -0.453, 9.433, 3.329, -5.896, 9.929],
    [1.675, 3.040, 2.495, -0.043, 9.810, 3.289, -5.781, 10.063], [1.763, 3.119, 2.476, 0.348, 10.036, 3.329, -5.732, 10.193], [1.974, 3.255, 2.545, 0.728, 10.072, 3.480, -5.763, 10.345],
    [2.343, 3.469, 2.729, 1.107, 9.880, 3.773, -5.890, 10.542], [2.904, 3.781, 3.058, 1.496, 9.421, 4.240, -6.128, 10.810]])
_t = np.linspace(0, 1, 91)[:, None]; _BZ = np.hstack([comb(5, k) * _t ** k * (1 - _t) ** (5 - k) for k in range(6)])


def anneau(v):
    """passage du flexible dans l'anneau et sa direction pour un enfoncement v"""
    z = np.array([0, G.COURSE_AMORTI * v, 0]); S = G._coude(H0, B0 + z, G.L_COMPAS, (0, 0, 1)); s = _u(S - H0); w = np.cross(np.array([1.0, 0, 0]), s); w = w if w[2] > 0 or w[1] > 0 else -w
    return H0 + ANNEAU[0] * np.array([1.0, 0, 0]) + ANNEAU[1] * s + ANNEAU[2] * w, _u(T_ANNEAU[0] * np.array([1.0, 0, 0]) + T_ANNEAU[1] * s + T_ANNEAU[2] * w)


def _hermite(P, Tp, Q, Tq, n=60):
    t = np.linspace(0, 1, n)[:, None]; return (2 * t ** 3 - 3 * t ** 2 + 1) * P + (t ** 3 - 2 * t ** 2 + t) * Tp + (-2 * t ** 3 + 3 * t ** 2) * Q + (t ** 3 - t ** 2) * Tq


def _lg(P): return float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())


def _regle(v):
    """valeurs de la table pour un enfoncement v (cubique passant par les lignes, sans cassure)"""
    x = min(max(float(v), 0.0), 1.0) * 10; i = min(int(x), 9); f = x - i; T = TABLE; p1, p2 = T[i], T[i + 1]; p0 = T[i - 1] if i else 2 * p1 - p2; p3 = T[i + 2] if i < 9 else 2 * p2 - p1
    return p1 + .5 * f * (p2 - p0 + f * (2 * p0 - 5 * p1 + 4 * p2 - p3 + f * (3 * (p1 - p2) + p3 - p0)))


def courbe(v):
    """trajet complet, du collier du fut au collier P ; les deux points libres s'ecartent un peu plus ou un peu moins de la corde pour garder la longueur"""
    A, ta = anneau(v); C = PINCE + np.array([0, G.COURSE_AMORTI * v, 0]); tc = _u(T_PINCE); d = np.linalg.norm(A - DEPART); a = _hermite(DEPART, _u(T_DEPART) * d, A, ta * d, 40); q = _regle(v); M = (A + C) / 2; reste = LONGUEUR - _lg(a)

    def b(k): return _BZ @ np.array([A, A + ta * q[0], M + (q[2:5] - M) * k, M + (q[5:8] - M) * k, C - tc * q[1], C])
    lo, hi = .5, 1.6
    for _ in range(44):
        k = (lo + hi) / 2
        if _lg(b(k)) > reste: hi = k
        else: lo = k
    return np.vstack([a[:-1], b((lo + hi) / 2)])


def poses(v):
    """N_OS reperes regulierement espaces le long du flexible, sans vrille ; Z suit le flexible"""
    P = courbe(float(v)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.linspace(0, L[-1], N_OS); O = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1)
    e = .06; T = np.stack([np.interp(np.minimum(s + e, L[-1]), L, P[:, i]) - np.interp(np.maximum(s - e, 0), L, P[:, i]) for i in range(3)], 1); T /= np.linalg.norm(T, axis=1)[:, None]
    x = np.array([1.0, 0, 0]); R = []
    for o, t in zip(O, T):
        x = _u(x - (x @ t) * t); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(t, x), t, o + BASE; R.append(M)
    return np.array(R)


CHAINES = {"FLEXIBLE_FREIN": dict(cle="amorti", parent="JAMBE", repos=poses(0.0), poses=poses)}

if __name__ == "__main__":
    REL = np.array([(2.30, .29, 7.07), (2.34, .12, 7.41), (2.44, -.29, 8.06), (2.57, -.83, 8.65), (2.70, -1.40, 8.84), (2.83, -2.05, 8.70), (2.95, -2.63, 8.02), (3.07, -3.13, 6.92), (3.20, -3.53, 5.54), (3.32, -4.03, 4.49), (3.42, -4.53, 3.98)])      # boucle relevee sur la photo b
    for v in (0, .05, .2, .35, .5, .64, .8, .95, 1):
        P = courbe(v); d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); k = np.linalg.norm(np.diff(d / l[:, None], axis=0), axis=1) / (.5 * (l[1:] + l[:-1])); print(v, "long. %.3f" % _lg(P), "rayon mini %.2f" % (1 / k.max()), "anneau", np.round(anneau(v)[0], 2), "plus en avant", np.round(P[P[:, 2].argmax()], 2), "u %.2f a %.2f" % (P[:, 0].min(), P[:, 0].max()), "h %.2f a %.2f" % (P[:, 1].min(), P[:, 1].max()))
    P = courbe(.64); e = np.linalg.norm(REL[:, None] - P[None], axis=2).min(1); print("ecart a la boucle de la photo b :", np.round(e, 2), "moyen %.2f" % e.mean())
